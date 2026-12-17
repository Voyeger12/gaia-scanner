"""Packt Argus 1.0 für die Veröffentlichung und prüft die Pakete. Lädt nichts hoch.

.venv:    python -m argus.release bauen ZIEL [BERICHTE]   zwei Pakete, Modellkarte und SHA256SUMS.txt nach ZIEL
.venv:    python -m argus.release pruefen ZIEL            Prüfsummen außen und innen, Gewichte der App gleich den Originalen
.venv-ki: python -m argus.release nachrechnen             Stimmen die gespeicherten Bewertungen mit einer neuen Rechnung überein?
"""

import hashlib
import io
import json
import sys
import zipfile
from pathlib import Path
from typing import IO

import numpy as np

A1, APP = Path("daten/argus1"), Path("daten/argus_app")
NETZE = [f"g{g}{x}" for g in range(5) for x in "ab"]
EICHUNG = [f"{a}_g{g}{b}.npy" for g in range(5) for a, b in (("p", "_team_wahrsch"), ("p", "_team_abstand"), ("zeilen", ""), ("einsam", "a"), ("einsam", "b"))]


def summe(daten: IO[bytes]) -> str:
    h = hashlib.sha256()
    while block := daten.read(1 << 20):
        h.update(block)
    return h.hexdigest()


def packe(ziel: Path, dateien: dict[str, Path | bytes]) -> None:
    """Immer gleiche Zeitangabe, damit dieselben Dateien dasselbe Paket ergeben."""
    with zipfile.ZipFile(ziel, "w", zipfile.ZIP_DEFLATED, compresslevel=6) as z:
        for name, quelle in sorted(dateien.items()):
            info = zipfile.ZipInfo(name, (2026, 12, 17, 0, 0, 0))
            info.compress_type = zipfile.ZIP_DEFLATED
            if isinstance(quelle, bytes):
                z.writestr(info, quelle)
                continue
            info.file_size = quelle.stat().st_size
            with quelle.open("rb") as ein, z.open(info, "w") as aus:
                while block := ein.read(1 << 22):
                    aus.write(block)


def bauen(ziel: Path, berichte: Path | None) -> None:
    import pandas as pd
    ziel.mkdir(parents=True, exist_ok=True)
    fest = json.loads((A1 / "argus1.json").read_text(encoding="utf-8"))["sha256"]
    karte, lizenz = Path("argus/MODELLKARTE.md"), Path("LICENSE")
    kern = [f"netz_argus1_{n}.pt" for n in NETZE] + EICHUNG + ["aufteilung.json", "plan.json"]
    for name in kern:                                        # nur Dateien, die seit dem Einfrieren unverändert sind
        with (A1 / name).open("rb") as d:
            if summe(d) != fest[(A1 / name).as_posix()]:
                raise SystemExit(f"{name} ist nicht mehr die eingefrorene Datei.")
    puffer = io.BytesIO()
    pd.read_parquet(A1 / "sterne.parquet", columns=["source_id", "gruppe", "teil"]).to_parquet(puffer, index=False, compression="zstd")
    referenz: dict[str, Path | bytes] = {n: A1 / n for n in [*kern, "argus1.json"]}
    referenz |= {"aufteilung.parquet": puffer.getvalue(), "MODELLKARTE.md": karte, "PRUEFPLAN.md": Path("argus/PRUEFPLAN.md"), "LICENSE": lizenz, "schlusspruefung.json": A1 / "schluss" / "bericht.json"}
    if berichte:
        referenz |= {f"berichte/{p.name}": p for p in sorted(berichte.glob("*.md"))}
    app: dict[str, Path | bytes] = {f"argus_app/{n}": APP / n for n in ("modelle.npz", "karte.npy", "karte.json", "urteile.parquet", "meta.json")}
    app |= {"argus_app/MODELLKARTE.md": karte, "argus_app/LICENSE": lizenz}
    pakete = {"argus-1.0-app.zip": app, "argus-1.0-referenz.zip": referenz}
    for name, dateien in pakete.items():
        packe(ziel / name, dateien)
        print(f"{name}: {len(dateien)} Dateien, {(ziel / name).stat().st_size / 1e6:.0f} MB", flush=True)
    (ziel / "MODELLKARTE.md").write_bytes(karte.read_bytes())
    zeilen = []
    for name in [*pakete, "MODELLKARTE.md"]:
        with (ziel / name).open("rb") as d:
            zeilen.append(f"{summe(d)}  {name}\n")
    (ziel / "SHA256SUMS.txt").write_bytes("".join(zeilen).encode("ascii"))


def pruefen(ziel: Path) -> None:
    for zeile in (ziel / "SHA256SUMS.txt").read_text(encoding="ascii").splitlines():
        soll, name = zeile.split("  ")
        with (ziel / name).open("rb") as d:
            assert summe(d) == soll, name
    with zipfile.ZipFile(ziel / "argus-1.0-app.zip") as z:
        meta = json.loads(z.read("argus_app/meta.json"))
        for name, soll in meta["sha256"].items():
            with z.open(f"argus_app/{name}") as e:
                assert summe(e) == soll, name
    with zipfile.ZipFile(ziel / "argus-1.0-referenz.zip") as z:
        fest = json.loads(z.read("argus1.json"))["sha256"]
        geprueft = 0
        for name in z.namelist():
            soll = fest.get((A1 / name).as_posix())
            if soll:
                with z.open(name) as e:
                    assert summe(e) == soll, name
                geprueft += 1
    assert meta["sterne"] == 3_641_552 and geprueft == 37, geprueft
    print(f"Pakete in Ordnung: {len(meta['sha256'])} App-Dateien und {geprueft} eingefrorene Dateien stimmen.")


def nachrechnen() -> None:
    from argus import endgueltig as E
    from argus import training as T
    geraet = T.groesste_karte()
    app = np.load(APP / "modelle.npz")
    for g in range(5):
        paar = [E.lade(g, n, geraet) for n in range(2)]
        for n, (netz, _) in enumerate(paar):
            for k, v in netz.state_dict().items():
                assert np.array_equal(app[f"g{g}{'ab'[n]}/{k}"], v.cpu().numpy()), k
        z = np.load(A1 / f"zeilen_g{g}.npy")[:20_000]
        neu = T.bewerte([netz for netz, _ in paar], *paar[0][1].zeilen(z))
        for mass in ("wahrsch", "abstand"):
            alt = np.load(A1 / f"p_g{g}_team_{mass}.npy", mmap_mode="r")[:len(z)]
            assert np.array_equal(np.isfinite(alt), np.isfinite(neu[mass]))
            print(f"Paar {g}, {mass}: größte Abweichung {np.nanmax(np.abs(neu[mass] - alt) / np.maximum(1, np.abs(alt))):.2e}", flush=True)


if __name__ == "__main__":
    if sys.argv[1] == "bauen":
        bauen(Path(sys.argv[2]), Path(sys.argv[3]) if len(sys.argv) > 3 else None)
    else:
        {"pruefen": lambda: pruefen(Path(sys.argv[2])), "nachrechnen": nachrechnen}[sys.argv[1]]()
