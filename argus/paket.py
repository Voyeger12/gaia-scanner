"""Baut aus den fertigen Ergebnissen von Argus 1.0 das Datenpaket für die App (daten/argus_app). Kein Training, keine neue Eichung.

.venv:    python -m argus.paket rest       welches Netzpaar über die 10 259 bisher ausgelassenen Verwandten urteilt
.venv-ki: python -m argus.paket netze      Gewichte ohne PyTorch, innere Sternkarte, Bewertung dieser Verwandten
.venv:    python -m argus.paket urteile    ein Urteil je Stern: immer vom Netzpaar, das weder ihn noch seine Verwandten gelernt hat

    modelle.npz       Gewichte und Maßstab der zehn Netze           urteile.parquet   Urteil je Stern und Frage
    karte.npy         Ort je Stern auf der inneren Karte (8 Bit)     meta.json         Herkunft, Prüfsummen, Prüfergebnisse
"""

import json
import os
import subprocess
import sys
import time
from pathlib import Path

import numpy as np

A1, ZIEL = Path("daten/argus1"), Path("daten/argus_app")
REST = A1 / "rest"                # Sterne mit gemeinsamer Infrarotquelle zu einem Schlussstern: in keinem Training, bisher ohne Urteil
KARTENNETZ = (0, 0)               # dieses eine Netz macht die gemeinsame Karte (Karten verschiedener Netze sind nicht vergleichbar)
PLAETZE = 50_000                  # so lang ist die Rangliste je Frage
MIT_ABWEICHUNG = 5_000            # für so viele Plätze steht auch dabei, wie weit und in welche Richtung der Wert abweicht
FRAGEN = ("Staub", "Infrarot", "Licht", "Bewegung", "Seltenheit")          # Reihenfolge = Bit in "gemeldet" und "beurteilbar"
GRUND = {"ohne_farbe": 1, "wenig_infrarot": 2, "begleitwerte": 4, "ohne_w3_w4": 8, "messlage": 16}


def rest() -> None:
    """Zuteilung wie bei den Schlusssternen über die Sternnummer (aufteilung.py braucht pandas, das in der KI-Umgebung fehlt)."""
    import pandas as pd

    from argus.aufteilung import streuzahl
    REST.mkdir(exist_ok=True)
    d = pd.read_parquet(A1 / "sterne.parquet", columns=["source_id", "teil"])
    np.save(REST / "urteilsgruppe.npy", (streuzahl(d.loc[d["teil"] == 6, "source_id"].to_numpy(np.int64)) % np.uint64(5)).astype(int))


def netze() -> None:
    os.environ["ARGUS_ORDNER"] = str(A1)
    import torch

    from argus import endgueltig as E
    from argus import seltenheit as S
    from argus import training as T
    ZIEL.mkdir(parents=True, exist_ok=True)
    geraet = T.groesste_karte()
    gewichte = {}
    for g in range(5):
        for n in range(2):
            stand = torch.load(A1 / f"netz_argus1_g{g}{'ab'[n]}.pt", map_location="cpu")
            kurz = f"g{g}{'ab'[n]}"
            gewichte |= {f"{kurz}/{k}": v.numpy().astype(np.float32) for k, v in stand["netz"].items()}
            gewichte |= {f"{kurz}/norm_mitte": np.array(stand["mitte"], np.float64), f"{kurz}/norm_breite": np.array(stand["breite"], np.float64)}
    np.savez(ZIEL / "modelle.npz", **gewichte)

    netz, daten = E.lade(*KARTENNETZ, geraet)
    start, teile = time.time(), []
    for i in range(0, len(daten.teil), 200_000):
        teile.append(E.karte(netz, *daten.zeilen(np.arange(i, min(i + 200_000, len(daten.teil))))))
    alle = torch.from_numpy(np.concatenate(teile)).float()
    bezug = alle[daten.teil == KARTENNETZ[0]].to(geraet)         # Maßstab und Richtungen wie bei Argus 1.0: aus der eigenen Sterngruppe
    k = torch.cat([S.hauptrichtungen(bezug, neue=t.to(geraet)).cpu() for t in alle.split(500_000)]).numpy()
    stufe = np.abs(np.quantile(k, [0.0005, 0.9995], axis=0)).max() / 127                  # ein gemeinsamer Schritt, damit Abstände Abstände bleiben
    np.save(ZIEL / "karte.npy", np.clip(np.round(k / stufe), -127, 127).astype(np.int8))
    (ZIEL / "karte.json").write_text(json.dumps({"stufe": float(stufe), "netz": "g0a", "abgeschnitten": float((np.abs(k) > 127 * stufe).mean())}), encoding="utf-8")
    print(f"Karte: {k.shape} in {time.time() - start:.0f} s", flush=True)

    REST.mkdir(exist_ok=True)
    z = np.flatnonzero(daten.teil == 6)
    urteil = np.load(REST / "urteilsgruppe.npy")
    assert len(z) == len(urteil)
    np.save(REST / "zeilen.npy", z)
    for g in range(5):
        paar = [E.lade(g, n, geraet) for n in range(2)]
        sterne = paar[0][1].zeilen(z[urteil == g])
        for mass, w in T.bewerte([n for n, _ in paar], *sterne).items():
            if mass != "fehler":
                np.save(REST / f"p_sterne_g{g}_team_{mass}.npy", w)
        for n, (netz, _) in enumerate(paar):
            bezug = torch.from_numpy(np.load(A1 / f"karte_g{g}{'ab'[n]}.npy")).float().to(geraet)
            neu = S.hauptrichtungen(bezug, neue=torch.from_numpy(E.karte(netz, *sterne)).float().to(geraet))
            leer = torch.full((len(neu),), -1, device=geraet)
            weite, _ = S.nachbarn(neu, S.hauptrichtungen(bezug), leer, torch.zeros(len(bezug), dtype=torch.long, device=geraet), S.NACHBAR)
            np.save(REST / f"einsam_g{g}{'ab'[n]}.npy", weite[:, -1].cpu().numpy())
    print("Rest:", np.bincount(urteil), flush=True)


def staerkstes(p_wahrsch: np.ndarray, p_abstand: np.ndarray, eich: list[np.ndarray]) -> dict[str, tuple[np.ndarray, np.ndarray]]:
    """Je Frage: (Nummer des auffälligsten Merkmals in BEWERTET, seine Auffälligkeit als Entscheidung bei Gleichstand)."""
    from argus.merkmale import BEWERTET, PAARE
    from argus.merkmale import FRAGEN as GRUPPEN
    from argus.vergleich import anteil_darueber, je_merkmal
    aus = {}
    w = je_merkmal(anteil_darueber(p_wahrsch, eich[0]))
    a = je_merkmal(anteil_darueber(p_abstand, eich[1]))
    roh = np.full((len(p_wahrsch), len(BEWERTET)), -1.0)
    for k, (_, m) in enumerate(PAARE):
        roh[:, BEWERTET.index(m)] = np.fmax(roh[:, BEWERTET.index(m)], p_wahrsch[:, k])
    for frage, namen in GRUPPEN.items():
        nr = np.array([BEWERTET.index(m) for m in namen])
        q = np.fmin(w[:, nr], a[:, nr]) if frage == "Staub" else w[:, nr]
        # Bei Gleichstand (mehrere Merkmale auffälliger als alle Eichsterne) zählt das mit der kleineren vorhergesagten Wahrscheinlichkeit
        wahl = np.where(np.isfinite(q), q, 9.0) - 1e-9 * np.nan_to_num(roh[:, nr], nan=0.0)
        merkmal = nr[wahl.argmin(1)]
        aus[frage] = (merkmal, np.take_along_axis(roh, merkmal[:, None], 1)[:, 0])
    return aus


def urteile() -> None:
    import pandas as pd

    from argus import schluss as S
    from argus.aufteilung_pruefen import pruefsumme
    from argus.merkmale import BEWERTET
    from argus.messlage import MINDESTENS, beurteilbar, messlage
    alle = np.load(A1 / "m_alle.npy", mmap_mode="r")
    teil = np.load(A1 / "teil.npy")
    sterne = pd.read_parquet(A1 / "sterne.parquet", columns=["source_id", "gruppe", "teil"])
    n = len(sterne)
    paar, gemeldet, darf, grund = np.full(n, 255, np.uint8), np.zeros(n, np.uint8), np.zeros(n, np.uint8), np.zeros(n, np.uint8)
    anteil, staerke, merkmal = (np.full((n, 5), w, t) for w, t in ((np.nan, np.float32), (-1.0, np.float32), (255, np.uint8)))
    schluss, rest = A1 / "schluss", REST
    for g in range(5):
        gruppe = S.Gruppe(g, schluss)
        eich = gruppe.eich["team"]
        bezug = {f: np.sort(r) for f, r in gruppe.rang["team"].items()}
        haeufig = np.bincount(gruppe.klasse, minlength=32 * 12) >= MINDESTENS
        saetze = [("eigene", np.load(A1 / f"zeilen_g{g}.npy"))]
        saetze += [(o, z[np.load(o / "urteilsgruppe.npy") == g]) for o, z in ((schluss, np.flatnonzero(teil == 5)), (rest, np.load(rest / "zeilen.npy")))]
        for ort, zeilen in saetze:
            m = np.asarray(alle[zeilen])
            klasse = messlage(m)
            if ort == "eigene":
                p, rang = eich, gruppe.rang["team"]
            else:
                p = [np.load(ort / f"p_sterne_g{g}_team_{x}.npy") for x in ("wahrsch", "abstand")]
                rang = gruppe.fragen("team", p, False)
                s = [S.rang_gegen(np.load(ort / f"einsam_g{g}{x}.npy"), klasse, e, gruppe.klasse, False) for x, e in zip("ab", gruppe.einsam)]
                rang["Seltenheit"] = np.sqrt(s[0] * s[1])
            erlaubt = beurteilbar(m, gruppe.kontext)
            erlaubt["Seltenheit"] = erlaubt["Infrarot"] & haeufig[klasse]
            paar[zeilen] = g
            stark = staerkstes(*p, eich)
            for i, f in enumerate(FRAGEN):
                ok = erlaubt[f]
                gemeldet[zeilen] |= ((rang[f] <= gruppe.grenze[f]) & ok).astype(np.uint8) << i
                darf[zeilen] |= ok.astype(np.uint8) << i
                anteil[zeilen, i] = np.where(ok, np.searchsorted(bezug[f], rang[f], "right") / len(bezug[f]), np.nan)
                if f in stark:
                    merkmal[zeilen, i], staerke[zeilen, i] = np.where(ok, stark[f][0], 255), stark[f][1]
                else:
                    staerke[zeilen, i] = -rang[f]
            k = m[:, len(BEWERTET):]
            da = lambda *namen: np.isfinite(m[:, [BEWERTET.index(x) for x in namen]])  # noqa: B023, E731
            for name, schlecht in (("ohne_farbe", ~da("bp_rp")[:, 0]), ("wenig_infrarot", da("g_j", "g_h", "g_ks", "g_w1", "g_w2").sum(1) < 3),
                                   ("begleitwerte", ((k < gruppe.kontext[0]) | (k > gruppe.kontext[1])).any(1)), ("ohne_w3_w4", ~da("g_w3", "g_w4").any(1)), ("messlage", ~haeufig[klasse])):
                grund[zeilen] |= schlecht.astype(np.uint8) * np.uint8(GRUND[name])
        print(f"Paar {g}: fertig", flush=True)
    if (paar == 255).any():
        raise RuntimeError("Nicht jeder Stern hat ein Urteil")
    from argus.anwenden import ArgusPaket
    paket, fehler = ArgusPaket(ZIEL), np.load(A1 / "f_alle.npy", mmap_mode="r")
    aus = {"source_id": sterne["source_id"], "gruppe": sterne["gruppe"].astype("int32"), "paar": paar, "gemeldet": gemeldet, "beurteilbar": darf, "grund": grund}
    for i, f in enumerate(FRAGEN):
        reihe = np.lexsort((-staerke[:, i], np.where(np.isfinite(anteil[:, i]), anteil[:, i], 9)))[:PLAETZE]
        platz = np.zeros(n, np.int32)
        platz[reihe] = np.arange(1, len(reihe) + 1)
        aus |= {f"anteil_{f.lower()}": anteil[:, i], f"platz_{f.lower()}": pd.array(np.where(platz > 0, platz, -1), dtype="int32")}
        if i < 4:
            aus[f"merkmal_{f.lower()}"] = merkmal[:, i]
            weit = np.full(n, np.nan, np.float32)
            vorn = reihe[:MIT_ABWEICHUNG]
            for g in range(5):
                z = vorn[paar[vorn] == g]
                weit[z] = paket.abweichung(g, np.asarray(alle[np.sort(z)])[np.argsort(np.argsort(z))], np.asarray(fehler[np.sort(z)])[np.argsort(np.argsort(z))], merkmal[z, i])
            aus[f"abweichung_{f.lower()}"] = weit
            print(f, "Abweichungen berechnet", flush=True)
    pd.DataFrame(aus).to_parquet(ZIEL / "urteile.parquet", index=False, compression="zstd")

    bericht = json.loads((schluss / "bericht.json").read_text(encoding="utf-8"))
    nach = json.loads(Path("daten/argus1_nachpruefung/ergebnis.json").read_text(encoding="utf-8"))
    ok = darf > 0
    meta = {"version": "Argus 1.0", "gebaut": time.strftime("%Y-%m-%d %H:%M:%S"), "commit": subprocess.run(["git", "rev-parse", "HEAD"], capture_output=True, text=True).stdout.strip(),
            "eingefroren": json.loads((A1 / "argus1.json").read_text(encoding="utf-8"))["commit"], "sterne": n, "beurteilbar": int(ok.sum()), "max_pc": 250,
            "je_frage": {f: {"gemeldet": int((gemeldet >> i & 1).sum()), "beurteilbar": int((darf >> i & 1).sum())} for i, f in enumerate(FRAGEN)}, "grund_bits": GRUND, "fragen": list(FRAGEN),
            "guete": {"pruefsterne": bericht["sterne"], "treffer": bericht["mittel_neun"]["team"], "meldequote_vier": bericht["vier_fragen"]["wert"], "luecken": bericht["aufgaben"]["stoerung_luecken"]["wert"],
                      "rauschen": bericht["aufgaben"]["stoerung_rauschen"]["wert"], "staubscheiben": {k: bericht["echte_staubscheiben"][k] for k in ("anzahl", "roc", "von", "bis")},
                      "aufgaben": {k: bericht["aufgaben"][k]["wert"] for k in S.NEUN}, "baeume": bericht["entscheidungsbaeume"]["mittel_neun"],
                      "verdunkelung_nachgeprueft": {k.split("_")[1]: v["schaerfe"]["treffer"] / 100 for k, v in nach["aufgaben"].items() if k.startswith("dunkel")}},
            "sha256": {d: pruefsumme(ZIEL / d) for d in ("modelle.npz", "karte.npy", "urteile.parquet")}} | {"karte": json.loads((ZIEL / "karte.json").read_text(encoding="utf-8"))}
    (ZIEL / "meta.json").write_text(json.dumps(meta, indent=1, ensure_ascii=False), encoding="utf-8")
    print(json.dumps({k: meta[k] for k in ("sterne", "beurteilbar", "je_frage")}, indent=1))


if __name__ == "__main__":
    {"rest": rest, "netze": netze, "urteile": urteile}[sys.argv[1]]()
