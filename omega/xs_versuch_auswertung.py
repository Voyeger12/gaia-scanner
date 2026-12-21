"""Auswertung der Versuche A1 und B (python -m omega.xs_versuch_auswertung; nur numpy). Versuchsplan vom 21.12.2026 samt Korrekturen.

Unsicherheit getrennt (Korrektur 6):
  über Trainingssamen: Mittel, Streuung (ddof 1) und 95-%-Bereich mit t(n−1); bei n = 3 ist t(2) = 4,30, der Bereich also breit und
                        die Streuung nur grob geschätzt.
  über Prüfbeispiele:  95-%-Bereich je Netz aus dem Ziehen der Prüfbeispiele (A1: Binomial, Wilson; B: 200 Ziehungen), gemittelt.
Entscheidungen in B nach den Regeln vor dem Versuch: „mindestens halb zum Ziel“ heißt, der 95-%-Bereich über Samen liegt ganz
jenseits der Hälfte zwischen Ausgangswert (B0) und Ziel. Ohne Erfolg von Omega und MLP bleibt die Ursache ungeklärt (Korrektur 5).
"""

from __future__ import annotations

import json
from pathlib import Path

import numpy as np

A1 = Path("daten/omega/arbeit/omegaA/tiefe_noetig/kette/ergebnis.json")
B = Path("daten/omega/arbeit/omegaA/faehigkeiten/ergebnis.json")
AUS = Path("daten/omega/arbeit/omegaA/versuch_auswertung.json")
T_WERT = {1: 12.71, 2: 4.303, 3: 3.182, 4: 2.776, 5: 2.571}


def ueber_samen(werte: list[float]) -> dict:
    v = np.asarray(werte, float)
    n = len(v)
    s = float(v.std(ddof=1)) if n > 1 else float("nan")
    h = T_WERT.get(n - 1, 1.96) * s / np.sqrt(n) if n > 1 else float("nan")
    return {"mittel": float(v.mean()), "streuung": s, "bereich_95": [float(v.mean() - h), float(v.mean() + h)], "n": n}


def wilson(k: int, n: int) -> tuple[float, float]:
    p, z = k / n, 1.96
    m = (p + z * z / (2 * n)) / (1 + z * z / n)
    h = z * np.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / (1 + z * z / n)
    return m - h, m + h


def auswerten_a1() -> dict:
    r = json.loads(A1.read_text(encoding="utf-8"))
    aus: dict = {"zufallsrate": 1 / 7}
    for arm in sorted({x["arm"] for x in r}):
        laeufe = [x for x in r if x["arm"] == arm]
        eintrag: dict = {"samen": len(laeufe), "sekunden_je_lauf": float(np.mean([x["sekunden"] for x in laeufe])),
                         "parameter": laeufe[0]["parameter"], "je_k": {}}
        for k in map(str, range(1, 7)):
            acc = np.array([np.mean(np.asarray(x["richtig"][k]), 0) for x in laeufe])          # (Samen, Schritte)
            n_bsp = len(laeufe[0]["richtig"][k])
            je_t = {}
            for t in (1, 2, 3, 4, 6, 8, 12, 16):
                bsp = [wilson(int(round(a * n_bsp)), n_bsp) for a in acc[:, t - 1]]
                je_t[str(t)] = {"samen": ueber_samen(acc[:, t - 1].tolist()),
                                "pruefbeispiele_95": [float(np.mean([b[0] for b in bsp])), float(np.mean([b[1] for b in bsp]))]}
            mittel = acc.mean(0)
            erreicht = [t + 1 for t in range(16) if mittel[t] >= 0.9]
            eintrag["je_k"][k] = {"je_schritt": je_t, "gewinn_gegen_t1": {str(t): float(mittel[t - 1] - mittel[0]) for t in (2, 4, 8, 16)},
                                  "kleinstes_t_mit_90": erreicht[0] if erreicht else None, "bestes_t": int(np.argmax(mittel)) + 1,
                                  "beste_quote": float(np.max(mittel)), "quote_t16": float(mittel[15])}
        aus[arm] = eintrag
    return aus


# Ziele und Richtung je Lücke (Versuchsplan, Teil B)
LUECKEN = {
    "L1_uebertragung_betrag": {"ziel": 0.2, "besser": "kleiner"},
    "L1_anstieg_p": {"ziel": 0.2, "besser": "groesser"},
    "L2_wiedergabe": {"ziel": 0.5, "besser": "groesser"},
    "L3_abstand_68_drei_entfernt": {"ziel": 0.05, "besser": "kleiner"},
    "L3_breitenzuwachs": {"ziel": 0.10, "besser": "groesser"},
    "L4_r2_median": {"ziel": 0.5, "besser": "groesser"},
    "L4_r2_mittel": {"ziel": 0.5, "besser": "groesser"},
}


def _abgeleitet(k: dict) -> dict:
    k = dict(k)
    k["L1_uebertragung_betrag"] = abs(k["L1_uebertragung"])
    k["L3_abstand_68_drei_entfernt"] = abs(k["L3_drei_entfernt_in68"] - 0.68)
    return k


def auswerten_b() -> dict:
    r = json.loads(B.read_text(encoding="utf-8"))
    arme = sorted({x["arm"] for x in r})
    aus: dict = {"arme": {}, "entscheidung": {}}
    werte: dict = {}
    for arm in arme:
        laeufe = [x for x in r if x["arm"] == arm]
        kz = [_abgeleitet(x["kennzahlen"]) for x in laeufe]
        bpb = [x["bereich_pruefbeispiele"] for x in laeufe]
        eintrag: dict = {"samen": len(laeufe), "info": [x["info"] for x in laeufe], "kennzahlen": {}}
        for name in kz[0]:
            e: dict = {"samen": ueber_samen([k[name] for k in kz])}
            if name in bpb[0]:
                e["pruefbeispiele_95"] = [float(np.mean([b[name][0] for b in bpb])), float(np.mean([b[name][1] for b in bpb]))]
            eintrag["kennzahlen"][name] = e
        aus["arme"][arm] = eintrag
        werte[arm] = eintrag["kennzahlen"]
    if "B0_ausgang" not in werte:
        return aus
    for luecke, regel in LUECKEN.items():
        start = werte["B0_ausgang"][luecke]["samen"]["mittel"]
        haelfte = start + 0.5 * (regel["ziel"] - start)
        urteil = {}
        for arm in arme:
            if arm == "B0_ausgang":
                continue
            lo, hi = werte[arm][luecke]["samen"]["bereich_95"]
            if regel["besser"] == "groesser":
                erreicht, verfehlt = lo > haelfte, hi < haelfte
            else:
                erreicht, verfehlt = hi < haelfte, lo > haelfte
            urteil[arm] = "halb erreicht" if erreicht else "nicht erreicht" if verfehlt else "unklar (Bereich schneidet die Grenze)"
        omega = [a for a in ("B1_lang", "B2_daten", "B3_ziele", "B4_alles") if urteil.get(a) == "halb erreicht"]
        if omega:
            schluss = "trainingsbedingt (" + ", ".join(omega) + ")"
        elif urteil.get("B5_mlp") == "halb erreicht" and urteil.get("B4_alles") == "nicht erreicht":
            schluss = "Architekturgrenze vermutet (MLP erreicht es, Omega mit allen Faktoren nicht)"
        elif any(v.startswith("unklar") for v in urteil.values()):
            schluss = "unentschieden: Bereich schneidet die Grenze (weitere Samen nach Plan)"
        else:
            schluss = "ungeklärt (weder Omega noch MLP erreichen es; unzureichende Information ist möglich, nicht nachgewiesen)"
        aus["entscheidung"][luecke] = {"ausgang_b0": start, "ziel": regel["ziel"], "haelfte": haelfte, "je_arm": urteil, "schluss": schluss}
    return aus


def main() -> dict:
    ergebnis = {"A1": auswerten_a1() if A1.exists() else None, "B": auswerten_b() if B.exists() else None}
    AUS.write_text(json.dumps(ergebnis, indent=1, ensure_ascii=False), encoding="utf-8")
    return ergebnis


if __name__ == "__main__":
    e = main()
    if e["A1"]:
        for arm, x in e["A1"].items():
            if arm == "zufallsrate":
                continue
            print(arm, {k: (round(v["je_schritt"]["1"]["samen"]["mittel"], 2), round(v["beste_quote"], 2), v["bestes_t"], v["kleinstes_t_mit_90"],
                            round(v["quote_t16"], 2)) for k, v in x["je_k"].items()})
    if e["B"]:
        for l, d in e["B"]["entscheidung"].items():
            print(f"{l:30s} B0 {d['ausgang_b0']:+.3f} Hälfte {d['haelfte']:+.3f} | {d['schluss']} | {d['je_arm']}")
