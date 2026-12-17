"""Argus 1.0: zehn Netze, zwei je Sterngruppe (.venv-ki: python -m argus.endgueltig trainieren | bewerten | schluss SATZ | probe).

Jedes Netz lernt nur aus den vier anderen Sterngruppen (aufteilung.py). Beide Netze einer Gruppe sehen dieselben Sterne, aber
Anfangswerte, Reihenfolge und Verdecken sind unabhängig. Fertige Netze werden nach einem Abbruch nicht noch einmal trainiert.
"schluss" bewertet einen mit schluss.py vorbereiteten Satz. "probe" spielt den ganzen Ablauf mit wenigen Sternen und einem Durchgang in einem eigenen Ordner durch.
"""

import hashlib
import json
import os
import platform
import subprocess
import sys
import time
from dataclasses import asdict

PROBE = "probe" in sys.argv
os.environ.setdefault("ARGUS_ORDNER", "daten/argus1")   # muss vor dem Laden von training.py stehen

import numpy as np  # noqa: E402
import torch  # noqa: E402

from argus import seltenheit as S  # noqa: E402
from argus import training as T  # noqa: E402
from argus.aufteilung_pruefen import ANZAHL, eigene_zeilen, lernzeilen, pruefe_eingefroren  # noqa: E402

NETZE_JE_GRUPPE = 2
ZIEL = T.ORDNER / "probe" if PROBE else T.ORDNER


def rezept(gruppe: int, nr: int) -> T.Rezept:
    r = T.Rezept(f"argus1_g{gruppe}{'ab'[nr]}", durchgaenge=30, stapel=2048, lernrate=0.003, muon=True, buendeln=3, samen=1000 + 10 * gruppe + nr)
    if PROBE:
        r.durchgaenge, r.sterne = 1, 100_000
    return r


class GruppenDaten(T.Daten):
    """Sterne einer Aufteilung. Auch der Maßstab (Mitte, Breite) stammt nur von den erlaubten Lernsternen."""

    def __init__(self, r: T.Rezept, geraet: torch.device, gruppe: int) -> None:
        self.rezept, self.geraet = r, geraet
        self.m, self.f = (np.load(T.ORDNER / f"{a}_alle.npy", mmap_mode="r") for a in "mf")
        self.teil = np.load(T.ORDNER / "teil.npy")
        self.lernen = lernzeilen(self.teil, gruppe)
        self.norme(self.m[self.lernen[:500_000]])

    def lade(self, name: str, grenze: int | None = None) -> tuple[torch.Tensor, torch.Tensor, torch.Tensor]:
        assert name == "lernen"
        return self.zeilen(self.lernen[:grenze])

    def zeilen(self, z: np.ndarray) -> tuple[torch.Tensor, torch.Tensor, torch.Tensor]:
        return self.genormt(self.m[z], self.f[z])


def herkunft(r: T.Rezept, gruppe: int, lernen: np.ndarray, sekunden: float) -> dict:
    """Womit dieses Netz entstanden ist: genug, um es nachzubauen."""
    def git(*a: str) -> str:
        return subprocess.run(["git", *a], capture_output=True, text=True).stdout.strip()
    return {"rezept": asdict(r), "gruppe": gruppe, "lernsterne": len(lernen), "lernzeilen_sha256": hashlib.sha256(lernen.tobytes()).hexdigest(),
            "aufteilung": json.loads((T.ORDNER / "aufteilung.json").read_text(encoding="utf-8"))["sha256"], "sekunden": round(sekunden),
            "commit": git("rev-parse", "HEAD"), "ungespeicherte_aenderungen": bool(git("status", "--porcelain", "argus")),
            "torch": str(torch.__version__), "numpy": np.__version__, "python": platform.python_version(), "karte": torch.cuda.get_device_name(T.groesste_karte())}


def trainieren() -> None:
    ZIEL.mkdir(exist_ok=True)
    geraet = T.groesste_karte()
    for nr in range(NETZE_JE_GRUPPE):         # erst je ein Netz für alle Gruppen, dann das zweite: nach der Hälfte ist schon alles bewertbar
        for gruppe in range(ANZAHL):
            r = rezept(gruppe, nr)
            datei = ZIEL / f"netz_{r.name}.pt"
            if datei.exists():
                print(f"{r.name}: schon fertig", flush=True)
                continue
            torch.manual_seed(r.samen)
            daten, start = GruppenDaten(r, geraet, gruppe), time.time()
            netz = T.trainiere(daten, r)
            stand = {"rezept": asdict(r), "netz": netz.state_dict(), "mitte": daten.mitte.tolist(), "breite": daten.breite.tolist(),
                     "herkunft": herkunft(r, gruppe, daten.lernen[:r.sterne], time.time() - start)}
            torch.save(stand, datei.with_suffix(".teil"))
            datei.with_suffix(".teil").replace(datei)   # erst vollständig schreiben, dann umbenennen: ein Abbruch hinterlässt kein halbes Netz
            print(f"{r.name}: fertig nach {time.time() - start:.0f} s", flush=True)


def lade(gruppe: int, nr: int, geraet: torch.device) -> tuple[T.ArgusNetz, GruppenDaten]:
    r = rezept(gruppe, nr)
    stand = torch.load(ZIEL / f"netz_{r.name}.pt", map_location=geraet)
    daten = GruppenDaten(r, geraet, gruppe)
    if not np.allclose(daten.mitte, stand["mitte"]) or stand["herkunft"]["lernzeilen_sha256"] != hashlib.sha256(daten.lernen[:r.sterne].tobytes()).hexdigest():
        raise RuntimeError(f"{r.name} gehört zu einer anderen Aufteilung")
    netz = T.baue(r).to(geraet)
    netz.load_state_dict(stand["netz"])
    return netz.eval(), daten


@torch.no_grad()
def karte(netz: T.ArgusNetz, x: torch.Tensor, da: torch.Tensor, f: torch.Tensor) -> np.ndarray:
    """Ort auf der inneren Sternkarte: Mittel der Zwischenschicht über die gemessenen Merkmale (nichts verdeckt)."""
    halt: list[torch.Tensor] = []
    griff = netz.norm.register_forward_hook(lambda m, e, a: halt.append(a[:, :T.BEWERTET].float()))
    aus = []
    for i in range(0, len(x), 16384):
        d = da[i:i + 16384]
        netz(x[i:i + 16384], d, torch.zeros_like(d), f[i:i + 16384])
        w = d[:, :T.BEWERTET, None].float()
        aus.append(((halt.pop() * w).sum(1) / w.sum(1).clamp(min=1)).half().cpu())
    griff.remove()
    return torch.cat(aus).numpy()


def bewerten() -> None:
    """Jede Sterngruppe nur mit ihren eigenen zwei Netzen. Schlusssterne werden hier NICHT angefasst."""
    geraet = T.groesste_karte()
    for gruppe in range(ANZAHL):
        netze = [lade(gruppe, nr, geraet) for nr in range(NETZE_JE_GRUPPE)]
        daten = netze[0][1]
        z = eigene_zeilen(daten.teil, gruppe)[:20_000 if PROBE else None]
        np.save(ZIEL / f"zeilen_g{gruppe}.npy", z)
        sterne, start = daten.zeilen(z), time.time()
        for name, team in (("a", [netze[0][0]]), ("b", [netze[1][0]]), ("team", [n for n, _ in netze])):
            for mass, w in T.bewerte(team, *sterne).items():
                if mass != "fehler":
                    np.save(ZIEL / f"p_g{gruppe}_{name}_{mass}.npy", w)
        verwandt = torch.from_numpy(np.load(T.ORDNER / "gruppe.npy")[z]).to(geraet)
        for nr, (netz, _) in enumerate(netze):
            k = karte(netz, *sterne)
            np.save(ZIEL / f"karte_g{gruppe}{'ab'[nr]}.npy", k)
            h = S.hauptrichtungen(torch.from_numpy(k).float().to(geraet))
            weite, nachbar = S.nachbarn(h, h, verwandt, verwandt, S.NACHBAR)
            np.save(ZIEL / f"einsam_g{gruppe}{'ab'[nr]}.npy", weite[:, -1].cpu().numpy())
            np.save(ZIEL / f"nachbarn_g{gruppe}{'ab'[nr]}.npy", nachbar.cpu().numpy().astype(np.int32))
        print(f"Gruppe {gruppe}: {len(z)} Sterne in {time.time() - start:.0f} s bewertet", flush=True)


@torch.no_grad()
def schluss(satz: str) -> None:
    """Bewertet einen Satz aus schluss.py. Jeden Stern beurteilt genau ein Netzpaar, das ihn nicht kennt."""
    ordner, geraet = ZIEL / satz, T.groesste_karte()
    if (ordner / "fertig.txt").exists():
        raise SystemExit(f"{satz} wurde schon bewertet. Die Schlussprüfung gibt es nur einmal.")
    if satz == "schluss":
        pruefe_eingefroren(ZIEL / "argus1.json")
    urteil = np.load(ordner / "urteilsgruppe.npy")
    for gruppe in range(ANZAHL):
        netze = [lade(gruppe, nr, geraet) for nr in range(NETZE_JE_GRUPPE)]
        for datei in sorted(ordner.glob("m_*.npy")):
            name = datei.stem[2:]
            mein = np.flatnonzero(urteil[np.load(ordner / f"basis_{name}.npy")] == gruppe)
            sterne = netze[0][1].genormt(np.load(datei)[mein], np.load(ordner / f"f_{name}.npy")[mein])
            for wer, team in (("a", [netze[0][0]]), ("b", [netze[1][0]]), ("team", [n for n, _ in netze])):
                for mass, w in T.bewerte(team, *sterne).items():
                    if mass != "fehler":
                        np.save(ordner / f"p_{name}_g{gruppe}_{wer}_{mass}.npy", w)
            if name == "sterne":
                for nr, (netz, _) in enumerate(netze):
                    bezug = torch.from_numpy(np.load(ZIEL / f"karte_g{gruppe}{'ab'[nr]}.npy")).float().to(geraet)
                    neu = S.hauptrichtungen(bezug, neue=torch.from_numpy(karte(netz, *sterne)).float().to(geraet))
                    leer = torch.full((len(neu),), -1, device=geraet)   # keine Verwandten: die Aufteilung schließt sie aus
                    weite, _ = S.nachbarn(neu, S.hauptrichtungen(bezug), leer, torch.zeros(len(bezug), dtype=torch.long, device=geraet), S.NACHBAR)
                    np.save(ordner / f"einsam_g{gruppe}{'ab'[nr]}.npy", weite[:, -1].cpu().numpy())
        print(f"{satz}: Gruppe {gruppe} bewertet", flush=True)
    (ordner / "fertig.txt").write_text(time.strftime("%Y-%m-%d %H:%M:%S"), encoding="utf-8")


if __name__ == "__main__":
    if "schluss" in sys.argv:
        schluss(sys.argv[sys.argv.index("schluss") + 1])
        raise SystemExit
    if PROBE or "trainieren" in sys.argv:
        trainieren()
    if PROBE or "bewerten" in sys.argv:
        bewerten()
