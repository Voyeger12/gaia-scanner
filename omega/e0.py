"""E0 und E1 mit den Netzen von Argus 1.0 (Forschungsplan 14 und 15), nur Entwicklungs- und Eichsterne der Gruppe 3.

    .venv:    python -m omega.e0 vorbereiten       Sätze über das Datentor nach daten/omega/arbeit/e0
    .venv-ki: python -m omega.argus1_lauf daten/omega/arbeit/e0 3
    .venv:    python -m omega.e0 auswerten         Ergebnisse nach daten/omega/arbeit/e0/ergebnis.json

Jeder Stern wird nur vom Netzpaar seiner Gruppe beurteilt (beide Rollen gehören zu Gruppe 3, die das Paar nie gelernt hat).
Die Prüfaufgaben entstehen mit dem unveränderten Code von Argus 1.0 (argus/pruefaufgaben.py) aus Entwicklungssternen, in der
Reihenfolge der Sterne von Argus 1.0, also genauso ausgewählt wie dort.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

from argus import merkmale as M
from omega.datentor import Datentor
from omega.herkunft import EINGABE

GRUPPE = 3
ORDNER = Path("daten/omega/arbeit/e0")
KONTROLLE = 20_000


def entwicklungssterne(tor: Datentor, spalten: list[str]) -> tuple[pd.DataFrame, np.ndarray]:
    """Alle Entwicklungssterne in der Reihenfolge von Argus 1.0 (Zeilen von m_alle) und ihre Zeilen."""
    pos, zeilen = tor.zeilen_der_gruppe(GRUPPE, "entwicklung")
    reihe = np.argsort(zeilen, kind="stable")
    pos, zeilen = pos[reihe], zeilen[reihe]
    nummern = tor._zeilen_nummer[zeilen]
    df = tor.lade(nummern, spalten, "eingabe").set_index("source_id").loc[nummern].reset_index()
    return df, zeilen


def vorbereiten(tor: Datentor, ordner: Path = ORDNER) -> dict:
    from argus.pruefaufgaben import sonderfaelle, zusatzfaelle
    ordner.mkdir(parents=True, exist_ok=True)
    saetze: dict[str, tuple[np.ndarray, np.ndarray]] = {}
    for rolle in ("entwicklung", "eichung"):
        pos, zeilen = tor.zeilen_der_gruppe(GRUPPE, rolle)
        saetze[rolle] = (tor.lade_zeilen("argus1/m_alle.npy", zeilen), tor.lade_zeilen("argus1/f_alle.npy", zeilen))
        np.save(ordner / f"positionen_{rolle}.npy", pos)
        np.save(ordner / f"zeilen_{rolle}.npy", zeilen)
    # Kontrolle: die ersten Entwicklungssterne, deren S0-Werte Argus 1.0 schon gespeichert hat
    saetze["kontrolle"] = tuple(a[:KONTROLLE] for a in saetze["entwicklung"])  # type: ignore[assignment]
    df, zeilen = entwicklungssterne(tor, [s for s in M.SPALTEN if s != "source_id"])
    if not np.array_equal(zeilen, np.sort(np.load(ordner / "zeilen_entwicklung.npy"))):
        raise RuntimeError("Entwicklungssterne stimmen nicht überein")
    breite = len(EINGABE)
    for name, (m, f) in {**sonderfaelle(df), **{f"plus_{n}": t for n, t in zusatzfaelle(df).items()}}.items():
        saetze[name] = (m[:, :breite], f)
    for name, (m, f) in saetze.items():
        np.save(ordner / f"m_{name}.npy", np.ascontiguousarray(m, dtype=np.float32))
        np.save(ordner / f"f_{name}.npy", np.ascontiguousarray(f, dtype=np.float32))
    np.save(ordner / "zeilen_entwicklung_sortiert.npy", zeilen)
    (ordner / "gruppe.json").write_text(json.dumps({"gruppe": GRUPPE, "stand": tor.stand_sha, "saetze": {n: len(m) for n, (m, _) in saetze.items()}},
                                                   indent=1), encoding="utf-8")
    return {n: len(m) for n, (m, _) in saetze.items()}


def stimmig(tor: Datentor, ordner: Path = ORDNER) -> dict:
    """Verdunkelungsaufgaben mit stimmiger Messschärfe über den Herkunftsgraphen (F7): G schwächer, Messschärfe von G, BP, RP und
    Parallaxe über die Fehlermodelle nachgeführt (Bezug: alle Entwicklungssterne). "voll" streut die Werte zusätzlich.
    Dieselben Grundsterne wie die Aufgaben dunkel_* von Argus 1.0."""
    from argus.pruefaufgaben import grundsterne
    from omega import herkunft as H
    spalten = list(dict.fromkeys([*(s for s in M.SPALTEN if s != "source_id"), "parallax", "parallax_error", "parallaxe_nullpunkt", "pmra", "pmdec",
                                  "distanz_pc"]))
    df, _ = entwicklungssterne(tor, spalten)
    nah = df.iloc[grundsterne(df)[1]].reset_index(drop=True)
    aus = {}
    for m in (0.2, 0.5, 1.0):
        for art, rng in (("schaerfe", None), ("voll", np.random.default_rng(20261218_4))):
            e = H.eingriff(nah, {"phot_g_mean_mag": m}, bezug=df, rng=rng)
            name = f"stimmig_{art}_dunkel_{m}"
            np.save(ordner / f"m_{name}.npy", np.ascontiguousarray(M.berechne(e.sterne)[:, :len(EINGABE)], dtype=np.float32))
            np.save(ordner / f"f_{name}.npy", M.messfehler(e.sterne))
            aus[name] = {"sterne": len(nah), "nicht_nachrechenbar": e.nicht_nachrechenbar,
                         "messschaerfe_g_faktor_median": float(np.median(e.sterne["phot_g_mean_flux_over_error"] / nah["phot_g_mean_flux_over_error"])),
                         "parallaxenschaerfe_faktor_median": float(np.median(e.sterne["parallax_over_error"] / nah["parallax_over_error"])),
                         "noch_im_katalog_anteil": float((e.sterne["parallax_over_error"] > 10).mean())}
    (ordner / "stimmig.json").write_text(json.dumps(aus, indent=1), encoding="utf-8")
    return aus


ZUFALL_HAELFTE = 20261218_6


def ordner_gruppe(gruppe: int) -> Path:
    return ORDNER if gruppe == GRUPPE else ORDNER.with_name(f"e0_g{gruppe}")


def vorbereiten_gruppe(tor: Datentor, gruppe: int) -> dict:
    """E0.1 für die Gruppen 0 bis 2 (Freigabe vom 18.12.2026): Trainingssterne der eigenen Gruppe, ohne Explorationsprobe.

    Die Sterne werden nach ganzen Verwandtschaften halbiert: eine Hälfte nur für Meldegrenzen (gespeicherte Bewertungen von
    Argus 1.0), aus der anderen entstehen die neun Aufgaben. Das Netzpaar dieser Gruppe hat keinen dieser Sterne gelernt."""
    from argus.pruefaufgaben import sonderfaelle
    from omega.datentor import streuzahl
    if gruppe == GRUPPE or not 0 <= gruppe < GRUPPE:
        raise ValueError("Nur die Gruppen 0 bis 2; Gruppe 3 nutzt Entwicklung und Eichung, Gruppe 4 ist der Research-Vergleich")
    ordner = ordner_gruppe(gruppe)
    ordner.mkdir(parents=True, exist_ok=True)
    pos, zeilen = tor.zeilen_der_gruppe(gruppe, "training")
    reihe = np.argsort(zeilen, kind="stable")
    pos, zeilen = pos[reihe], zeilen[reihe]
    nummern = tor._zeilen_nummer[zeilen]
    verwandt = tor.rollen.set_index("source_id").loc[nummern, "gruppe"].to_numpy()
    eich = streuzahl(verwandt.astype(np.int64), ZUFALL_HAELFTE) % np.uint64(2) == 0
    np.save(ordner / "positionen_eichung.npy", pos[eich])
    np.save(ordner / "positionen_aufgaben.npy", pos[~eich])
    np.save(ordner / "zeilen_aufgaben.npy", zeilen[~eich])
    df = tor.lade(nummern[~eich], [s for s in M.SPALTEN if s != "source_id"], "eingabe").set_index("source_id").loc[nummern[~eich]].reset_index()
    saetze = {n: (m[:, :len(EINGABE)], f) for n, (m, f) in sonderfaelle(df).items()}
    for name, (m, f) in saetze.items():
        np.save(ordner / f"m_{name}.npy", np.ascontiguousarray(m, dtype=np.float32))
        np.save(ordner / f"f_{name}.npy", np.ascontiguousarray(f, dtype=np.float32))
    info = {"gruppe": gruppe, "stand": tor.stand_sha, "sterne_eichhaelfte": int(eich.sum()), "sterne_aufgabenhaelfte": int((~eich).sum()),
            "verwandtschaften": int(len(np.unique(verwandt))), "saetze": {n: len(m) for n, (m, _) in saetze.items()}}
    (ordner / "gruppe.json").write_text(json.dumps(info, indent=1), encoding="utf-8")
    return info


PAARFAELLE = {"w1_w2": ("w1mpro", "w2mpro"), "j_h": ("j_m", "h_m")}
# mag je Band. Der kleinere Versatz liegt im Median unter 2 halben Vorhersagespannen je Merkmal (Plan 15.2: je höchstens 2 σ);
# 0,05 mag lag bei W1 und W2 im Median bei 3,0 und 3,7, bei J und H bei 2,2 und 2,0 (Messung vom 18.12.2026) und bleibt als größerer Fall.
PAAR_VERSAETZE = {"w1_w2": (0.025, 0.05), "j_h": (0.035, 0.05)}


def paarfaelle(tor: Datentor, ordner: Path = ORDNER) -> dict:
    """Gemeinsame Anomalie (Plan 15.2, F5): A heller und B schwächer um je PAAR_VERSATZ, also klein je Merkmal, aber gegen den
    üblichen Zusammenhang. Gemeinsames Rauschen: beide gleich heller, das soll nicht melden. Grundsterne: Ks, W1 und W2 gut
    gemessen wie bei den Aufgaben von Argus 1.0. Messschärfe über das Fehlermodell nachgeführt."""
    from argus.pruefaufgaben import grundsterne
    from omega import herkunft as H
    df, _ = entwicklungssterne(tor, [s for s in M.SPALTEN if s != "source_id"])
    nah = df.iloc[grundsterne(df)[1]].reset_index(drop=True)
    aus = {}
    for name, (a, b) in PAARFAELLE.items():
        for v in PAAR_VERSAETZE[name]:
          for art, vb in (("gegen", +v), ("gleich", -v)):
            satz = f"paar_{name}_{art}_{v}"
            if (ordner / f"m_{satz}.npy").exists():
                continue
            e = H.eingriff(nah, {a: -v, b: vb}, bezug=df)
            np.save(ordner / f"m_{satz}.npy", np.ascontiguousarray(M.berechne(e.sterne)[:, :len(EINGABE)], dtype=np.float32))
            np.save(ordner / f"f_{satz}.npy", M.messfehler(e.sterne))
            aus[satz] = len(nah)
    np.save(ordner / "m_paar_basis.npy", np.ascontiguousarray(M.berechne(nah)[:, :len(EINGABE)], dtype=np.float32))
    np.save(ordner / "f_paar_basis.npy", M.messfehler(nah))
    return aus


if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "paare":
        print(json.dumps(paarfaelle(Datentor()), indent=1))
    if len(sys.argv) > 1 and sys.argv[1] == "gruppen":
        t = Datentor()
        print(json.dumps({g: vorbereiten_gruppe(t, g) for g in range(GRUPPE)}, indent=1))
    if sys.argv[1] == "vorbereiten":
        print(json.dumps(vorbereiten(Datentor()), indent=1))
    elif sys.argv[1] == "stimmig":
        print(json.dumps(stimmig(Datentor()), indent=1))
