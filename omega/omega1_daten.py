"""Ω1 Grundlinie: Daten und Arme vorbereiten (.venv: python -m omega.omega1_daten). Nur über das Datentor.

Lernen: Trainingssterne der Gruppen 0 bis 2 ohne Explorationsprobe; davon ein kleiner Validierungsteil (ganze Verwandtschaften)
nur für die Kurzläufe, mit denen die MLP-Modelle eingestellt werden. Bewertet wird auf den Sätzen aus Ω0 (Entwicklung, Grenzen
aus der Eichung) und den Leckproben. Research-Vergleich, Holdout und Schlusssterne kommen nicht vor.

Arme (Forschungsplan Fassung 5, Freigabevorlage Ω1):
  e0_5    Rezept von Argus 1.0 unverändert
  r09_mlp, r09_resmlp, r09_tabm   MLP-Modelle mit derselben Schleife, denselben Zielen und Ausgaben
  e2      Messfehler und Kovarianzen als zusätzliche Eingaben
  masken  leckgerechte Masken aus dem Herkunftsgraphen
  klein   Rezept von Argus 1.0 mit Breite 64

Leckgerechte Masken: Wird ein Merkmal verdeckt, werden die sichtbaren Merkmale mitverdeckt, die eine seiner Rohmessungen über eine
feste Rechnung erreichen. **Ausgenommen ist G** (phot_g_mean_mag): Jede Farbe von Argus 1.0 ist „G minus Band“, und g_mag ist selbst
ein Merkmal. Mit G als Kriterium würde beim Verdecken jedes Merkmals fast alles mitverdeckt, und die Aufgabe wäre eine andere. G
ist außerdem auf wenige Millimagnituden genau; sein Rauschen trägt wenig. Ob trotzdem ein Umweg über G bleibt, misst die
G-Eingriffsprobe (alle Bänder und G zugleich verschoben, Farben gleich): Dort zeigt sich, wie stark die Vorhersage dem sichtbaren
G folgt.

E2: Zusätzliche Eingaben sind log10 der Messfehler der fünf Merkmale mit Fehlerangabe (unbekannt = fehlt) und die drei Korrelationen
der Astrometrie. Der Fehler eines Bandes hängt über das Fehlermodell von dessen Helligkeit ab; er verriete ein verdecktes Band.
Darum liegt jeder Fehler in derselben Maskengruppe wie sein Merkmal.
"""

from __future__ import annotations

import json
import shutil
import sys
from pathlib import Path

import numpy as np

from argus import merkmale as M
from omega import herkunft as H
from omega.datentor import Datentor, streuzahl
from omega.e0 import ORDNER as E0
from omega.e0 import entwicklungssterne
from omega.leckproben import ORDNER as LECK

ORDNER = Path("daten/omega/arbeit/omega1")
ZUFALL_VALIDIERUNG = 20261221_2
VALIDIERUNG_PROZENT = 3
KORRELATIONEN = ["parallax_pmra_corr", "parallax_pmdec_corr", "pmra_pmdec_corr"]
MIT_FEHLER = ["bp_rp", "g_ks", "g_w1", "g_w3", "g_w4"]
ZUSATZ = [f"lg_fehler_{m}" for m in MIT_FEHLER] + KORRELATIONEN
G_VERSATZ = 0.2

SAETZE_E0 = ["eichung", "dunkel_0.2", "dunkel_0.5", "dunkel_1.0", "staub_0.5", "staub_1.0", "staub_2.0", "vertauscht", "wise_0.2", "wise_0.5",
             "stimmig_schaerfe_dunkel_0.2", "stimmig_schaerfe_dunkel_0.5", "stimmig_schaerfe_dunkel_1.0",
             "stimmig_voll_dunkel_0.2", "stimmig_voll_dunkel_0.5", "stimmig_voll_dunkel_1.0",
             "paar_basis", "paar_w1_w2_gegen_0.025", "paar_w1_w2_gleich_0.025", "paar_j_h_gegen_0.035", "paar_j_h_gleich_0.035"]
SAETZE_LECK = ["rausch_dr4", "rausch_dr3", "eingriff_basis", "eingriff_tempo_3", "eingriff_schaerfe_2", "eingriff_g_0.2"]

ARME: dict[str, dict] = {
    "e0_5": {"modell": "argus", "laeufe": 8, "plan": "standard"},
    "r09_mlp": {"modell": "mlp", "laeufe": 4, "plan": "standard", "einstellen": True},
    "r09_resmlp": {"modell": "resmlp", "laeufe": 4, "plan": "standard", "einstellen": True},
    "r09_tabm": {"modell": "tabm", "laeufe": 4, "plan": "standard", "einstellen": True},
    "e2": {"modell": "argus", "laeufe": 4, "plan": "e2"},
    "masken": {"modell": "argus", "laeufe": 4, "plan": "masken"},
    "klein": {"modell": "argus", "laeufe": 4, "plan": "standard", "breite": 64},
}


def leckgerechte_gruppen() -> list[list[str]]:
    """Maskengruppen von Argus 1.0, erweitert um sichtbare Merkmale, die eine Rohmessung der verdeckten fest berechnet erreichen
    (ohne G, siehe Modulbeschreibung)."""
    aus = []
    for g in M.GRUPPEN:
        sichtbar = [m for m in H.EINGABE if m not in g]
        d = H.deckung(g, sichtbar)
        dazu = sorted({s for roh, w in d.items() if roh != "phot_g_mean_mag" for s, art in w.items() if art == "rechnung"})
        aus.append(list(g) + [s for s in H.EINGABE if s in dazu])
    return aus


def plan(art: str) -> dict:
    """plan.json für argus.training: Merkmale, Zahl der bewerteten, Maskengruppen (Nummern), Prüfpaare (unverändert)."""
    merkmale = list(H.EINGABE) + (ZUSATZ if art == "e2" else [])
    gruppen = [list(g) for g in M.GRUPPEN]
    if art == "masken":
        gruppen = leckgerechte_gruppen()
    if art == "e2":
        gruppen = [g + [f"lg_fehler_{m}" for m in g if m in MIT_FEHLER] for g in gruppen]
    nr = merkmale.index
    return {"merkmale": merkmale, "bewertet": len(M.BEWERTET), "gruppen": [[nr(m) for m in g] for g in gruppen],
            "paare": [[g, nr(m)] for g, m in M.PAARE], "art": art}


def zusatz(f: np.ndarray, korrelation: np.ndarray) -> np.ndarray:
    """E2-Eingaben: log10 der bekannten Messfehler (0 = unbekannt -> NaN) und die drei Korrelationen."""
    spalten = [M.BEWERTET.index(m) for m in MIT_FEHLER]
    fehler = f[:, spalten].astype(float)
    return np.c_[np.log10(np.where(fehler > 0, fehler, np.nan)), korrelation].astype(np.float32)


def _korrelationen(tor: Datentor, nummern: np.ndarray, katalog: str = "dr4") -> np.ndarray:
    k = tor.lade(nummern, KORRELATIONEN, "eingabe", katalog=katalog).set_index("source_id")
    return k.loc[nummern, KORRELATIONEN].to_numpy(np.float32)


def g_eingriff(tor: Datentor, ordner: Path = LECK) -> None:
    """G-Eingriffsprobe: G und alle Infrarotbänder um G_VERSATZ schwächer, die Farben bleiben gleich, die wahre absolute
    Helligkeit ändert sich um G_VERSATZ. Messschärfen bleiben (fehler="festhalten"), damit nur der Wert von G wirkt."""
    if (ordner / "m_eingriff_g_0.2.npy").exists():
        return
    spalten = list(dict.fromkeys([*(s for s in M.SPALTEN if s != "source_id"), "parallax", "parallax_error", "parallaxe_nullpunkt", "pmra", "pmdec",
                                  "distanz_pc"]))
    zeilen = np.load(ordner / "eingriff_zeilen.npy")
    nummern = tor._zeilen_nummer[zeilen]
    basis = tor.lade(nummern, spalten, "eingabe").set_index("source_id").loc[nummern].reset_index()
    baender = ["phot_g_mean_mag", "j_m", "h_m", "ks_m", "w1mpro", "w2mpro", "w3mpro", "w4mpro"]
    e = H.eingriff(basis, {b: G_VERSATZ for b in baender}, fehler="festhalten")
    np.save(ordner / "m_eingriff_g_0.2.npy", np.ascontiguousarray(M.berechne(e.sterne)[:, :len(H.EINGABE)], dtype=np.float32))
    np.save(ordner / "f_eingriff_g_0.2.npy", M.messfehler(e.sterne))
    probe = M.berechne(basis)[:, :len(H.EINGABE)]
    farben = [H.EINGABE.index(n) for n in M.INFRAROT]
    neu = np.load(ordner / "m_eingriff_g_0.2.npy")
    assert np.allclose(neu[:, farben], probe[:, farben], atol=1e-5, equal_nan=True), "Farben müssen gleich bleiben"


def vorbereiten(tor: Datentor, ordner: Path = ORDNER) -> dict:
    daten = ordner / "daten"
    daten.mkdir(parents=True, exist_ok=True)
    # ------------------------------------------------ Lernsterne und Validierungsteil
    zeilen = tor.zeilen("training")
    nummern = tor._zeilen_nummer[zeilen]
    verwandt = tor.rollen.set_index("source_id").loc[nummern, "gruppe"].to_numpy()
    valid = streuzahl(verwandt.astype(np.int64), ZUFALL_VALIDIERUNG) % np.uint64(100) < VALIDIERUNG_PROZENT
    mischung = np.argsort(streuzahl(nummern, ZUFALL_VALIDIERUNG + 1), kind="stable")    # feste Reihenfolge, unabhängig von der Kachel
    zeilen, nummern, valid = zeilen[mischung], nummern[mischung], valid[mischung]
    m = tor.lade_zeilen("argus1/m_alle.npy", zeilen)
    f = tor.lade_zeilen("argus1/f_alle.npy", zeilen)
    x = zusatz(f, _korrelationen(tor, nummern))
    for name, w in (("lernen", ~valid), ("valid", valid)):
        np.save(daten / f"m_{name}.npy", m[w])
        np.save(daten / f"f_{name}.npy", f[w])
        np.save(daten / f"x_{name}.npy", x[w])
    # ------------------------------------------------ Zusatzeingaben (E2) für die Bewertungssätze
    g_eingriff(tor)
    df, ez = entwicklungssterne(tor, [s for s in M.SPALTEN if s != "source_id"])
    from argus.pruefaufgaben import grundsterne
    staub_i, nah_i = grundsterne(df)
    k_entw = _korrelationen(tor, df["source_id"].to_numpy(np.int64))
    basis = {"staub": staub_i, "nah": nah_i}
    k_eich = _korrelationen(tor, tor._zeilen_nummer[np.load(E0 / "zeilen_eichung.npy")])
    eingriff_nr = tor._zeilen_nummer[np.load(LECK / "eingriff_zeilen.npy")]
    rausch_nr = tor._zeilen_nummer[np.load(LECK / "rausch_zeilen.npy")]
    dr3 = tor.lade(rausch_nr, ["dr3_source_id"], "eingabe").set_index("source_id").loc[rausch_nr, "dr3_source_id"].astype(np.int64).to_numpy()
    korrelation = {"eichung": k_eich, "rausch_dr4": _korrelationen(tor, rausch_nr), "rausch_dr3": _korrelationen(tor, dr3, "dr3")}
    saetze: dict[str, dict] = {}
    for s in SAETZE_E0:
        if s == "eichung":
            k = korrelation["eichung"]
        else:
            k = k_entw[basis["staub" if s.startswith("staub") else "nah"]]
        saetze[s] = {"m": str(E0 / f"m_{s}.npy"), "f": str(E0 / f"f_{s}.npy"), "korrelation": k}
    for s in SAETZE_LECK:
        k = korrelation[s] if s in korrelation else _korrelationen(tor, eingriff_nr)
        saetze[s] = {"m": str(LECK / f"m_{s}.npy"), "f": str(LECK / f"f_{s}.npy"), "korrelation": k}
    liste: dict[str, dict] = {}
    for s, w in saetze.items():
        m_s, f_s = np.load(w["m"]), np.load(w["f"])
        if len(w["korrelation"]) != len(m_s):
            raise RuntimeError(f"{s}: Zusatzeingaben passen nicht zur Zahl der Sterne")
        np.save(daten / f"x_{s}.npy", zusatz(f_s, w["korrelation"]))
        liste[s] = {"m": w["m"], "f": w["f"], "x": str(daten / f"x_{s}.npy"), "sterne": len(m_s)}
    (ordner / "saetze.json").write_text(json.dumps(liste, indent=1), encoding="utf-8")
    # ------------------------------------------------ Arme (die Reihenfolge legt die Startwerte fest)
    (ordner / "arme").mkdir(parents=True, exist_ok=True)
    (ordner / "arme" / "reihenfolge.json").write_text(json.dumps(list(ARME)), encoding="utf-8")
    for name, arm in ARME.items():
        o = ordner / "arme" / name
        o.mkdir(parents=True, exist_ok=True)
        (o / "plan.json").write_text(json.dumps(plan(arm["plan"])), encoding="utf-8")
        (o / "arm.json").write_text(json.dumps({**arm, "name": name, "daten": str(daten), "saetze": str(ordner / "saetze.json")}, indent=1),
                                    encoding="utf-8")
    info = {"lernsterne": int((~valid).sum()), "validierung": int(valid.sum()), "saetze": {s: v["sterne"] for s, v in liste.items()},
            "leckgerechte_gruppen": {"+".join(g): [m for m in lg if m not in g] for g, lg in zip(M.GRUPPEN, leckgerechte_gruppen())}}
    (ordner / "vorbereitung.json").write_text(json.dumps(info, indent=1, ensure_ascii=False), encoding="utf-8")
    shutil.copyfile(Path(__file__), ordner / "omega1_daten.py.kopie")
    return info


if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "gruppen":
        print(json.dumps({"+".join(g): [m for m in lg if m not in g] for g, lg in zip(M.GRUPPEN, leckgerechte_gruppen())}, indent=1))
    else:
        print(json.dumps(vorbereiten(Datentor()), indent=1, ensure_ascii=False))
