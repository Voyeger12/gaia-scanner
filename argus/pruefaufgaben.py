"""Stellt Lern-, Eich- und Prüfsterne bereit und baut künstliche Sonderfälle ein (python -m argus.pruefaufgaben [Lernsterne]).

Läuft in der normalen Umgebung (.venv). Das Ergebnis sind einfache .npy-Dateien, die auch die KI-Umgebung lesen kann.
Zwei getrennte Prüfungen: "probe" zum Entwickeln, "schluss" erst für das Endergebnis. Sonst wählte man das Rezept aus,
das zufällig zu den Prüfsternen passt.
"""

import glob
import json
import sys
from pathlib import Path

import duckdb
import numpy as np
import pandas as pd

from argus.merkmale import BEWERTET, GRUPPEN, MERKMALE, PAARE, SPALTEN, berechne, messfehler

ORDNER = Path("daten/argus")
STAND = ORDNER / "sterne.parquet"   # eingefrorener Katalogstand: Der Download läuft sonst unter der Studie weiter
SAMEN = 20261216
# Die Sternnummer entscheidet, wozu ein Stern dient (Los 0 bis 999)
LOSE = {"eichen": "los < 70", "probe": "los between 70 and 139", "schluss": "los between 140 and 209", "lernen": "los >= 210"}
ANZAHL_FAELLE = 20_000


def heller(df: pd.DataFrame, baender: list[str], mag: float) -> pd.DataFrame:
    """Die Sterne leuchten in diesen Bändern um mag Größenklassen heller (negativ = schwächer)."""
    aus = df.copy()
    for b in baender:
        aus[b] = aus[b] - mag
    return aus


def vertauscht(tabelle: np.ndarray, rng: np.random.Generator) -> np.ndarray:
    """Je Stern stammt EIN gemessener Wert von einem zufälligen anderen Stern."""
    aus = tabelle.copy()
    for i in range(len(aus)):
        j = rng.choice(np.flatnonzero(np.isfinite(tabelle[i, :len(BEWERTET)])))
        spender = np.flatnonzero(np.isfinite(tabelle[:, j]))
        aus[i, j] = tabelle[rng.choice(spender), j]
    return aus


def schreibe_plan() -> None:
    """Merkmale, Gruppen und Paare als Nummern für die KI-Umgebung (dort gibt es kein pandas)."""
    nr = MERKMALE.index
    plan = {"merkmale": MERKMALE, "bewertet": len(BEWERTET), "gruppen": [[nr(m) for m in g] for g in GRUPPEN],
            "paare": [[g, nr(m)] for g, m in PAARE]}
    (ORDNER / "plan.json").write_text(json.dumps(plan), encoding="utf-8")


def friere_ein() -> None:
    dateien = sorted(glob.glob("daten/katalog_dr4/nah/*.parquet"))
    duckdb.sql(f"copy (select {', '.join(SPALTEN)}, hash(source_id + {SAMEN}) as h, h % 1000 as los "
               f"from read_parquet({dateien!r}, union_by_name=true) order by h) to '{STAND.as_posix()}' (format parquet)")


def grundsterne(normal: pd.DataFrame) -> tuple[np.ndarray, np.ndarray]:
    """Welche Zeilen zu Sonderfällen werden: (Staub: gutes W3, alle übrigen: gutes Ks, W1 und W2)."""
    guete = normal["ph_qual"].fillna("").astype(str)
    return (np.flatnonzero(guete.str[2:3].isin(["A", "B"]))[:ANZAHL_FAELLE],
            np.flatnonzero(normal["ks_m"].notna() & (guete.str[:2] == "AA"))[:ANZAHL_FAELLE])


def sonderfaelle(normal: pd.DataFrame) -> dict[str, tuple[np.ndarray, np.ndarray]]:
    """Künstlich veränderte Sterne: Name -> (Merkmale, Messfehler)."""
    w3, nah = (normal.iloc[i] for i in grundsterne(normal))
    neu = {f"staub_{m}": heller(w3, ["w3mpro", "w4mpro"], m) for m in (0.5, 1.0, 2.0)}
    neu |= {f"wise_{m}": heller(nah, ["w1mpro", "w2mpro", "w3mpro", "w4mpro"], m) for m in (0.2, 0.5)}
    # Verdunkelt im sichtbaren Licht, Infrarot unverändert (so wirkte eine teilweise Hülle)
    neu |= {f"dunkel_{m}": heller(nah, ["phot_g_mean_mag", "abs_g"], -m) for m in (0.2, 0.5, 1.0)}
    aus = {n: (berechne(t), messfehler(t)) for n, t in neu.items()}
    aus["vertauscht"] = (vertauscht(berechne(nah), np.random.default_rng(SAMEN)), messfehler(nah))
    return aus


def main() -> None:
    ORDNER.mkdir(parents=True, exist_ok=True)
    schreibe_plan()
    if not STAND.exists():
        friere_ein()
    for name, bedingung in LOSE.items():
        grenze = f" limit {int(sys.argv[1])}" if name == "lernen" and len(sys.argv) > 1 else ""
        df = duckdb.sql(f"select * from '{STAND.as_posix()}' where {bedingung} order by h{grenze}").df()
        assert df["source_id"].is_unique
        dateien = {name: (berechne(df), messfehler(df))}
        if name in ("probe", "schluss"):
            dateien |= {f"{name}_{n}": t for n, t in sonderfaelle(df).items()}
        for n, (merkmale, fehler) in dateien.items():
            np.save(ORDNER / f"m_{n}.npy", merkmale)
            np.save(ORDNER / f"f_{n}.npy", fehler)
        print(name, len(df), {n: len(t) for n, (t, _) in dateien.items() if n != name})


if __name__ == "__main__":
    main()
