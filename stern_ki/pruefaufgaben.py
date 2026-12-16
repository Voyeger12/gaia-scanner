"""Stellt Lern-, Eich- und Prüfsterne bereit und baut künstliche Sonderfälle ein (python -m stern_ki.pruefaufgaben).

Läuft in der normalen Umgebung (.venv). Das Ergebnis sind einfache .npy-Dateien, die auch die KI-Umgebung lesen kann.
"""

import glob
import json
from pathlib import Path

import duckdb
import numpy as np
import pandas as pd

from stern_ki.merkmale import BEWERTET, GRUPPEN, INFRAROT, MERKMALE, PAARE, SPALTEN, berechne

ORDNER = Path("daten/stern_ki")
SAMEN = 20261216
ANZAHL = {"lernen": 500_000, "eichen": 200_000, "normal": 200_000}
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


def main() -> None:
    ORDNER.mkdir(parents=True, exist_ok=True)
    schreibe_plan()
    dateien = sorted(glob.glob("daten/katalog_dr4/nah/*.parquet"))
    # Reihenfolge aus der Sternnummer (hash), damit dieselben Daten immer dieselbe Aufteilung ergeben
    df = duckdb.sql(f"select {', '.join(SPALTEN)} from read_parquet({dateien!r}, union_by_name=true) "
                    f"order by hash(source_id + {SAMEN}) limit {sum(ANZAHL.values())}").df()
    assert df["source_id"].is_unique and len(df) == sum(ANZAHL.values())
    anfang = 0
    for name, n in ANZAHL.items():
        teil = df.iloc[anfang:anfang + n]
        np.save(ORDNER / f"{name}.npy", berechne(teil))
        anfang += n
    normal = df.iloc[-ANZAHL["normal"]:]
    rng = np.random.default_rng(SAMEN)
    gut = normal["ph_qual"].fillna("").astype(str)
    w3 = normal[gut.str[2:3].isin(["A", "B"])].head(ANZAHL_FAELLE)
    nah = normal[normal["ks_m"].notna() & gut.str[:2].isin(["AA"])].head(ANZAHL_FAELLE)
    faelle = {f"staub_{m}": berechne(heller(w3, ["w3mpro", "w4mpro"], m)) for m in (0.5, 1.0, 2.0)}
    faelle |= {f"wise_{m}": berechne(heller(nah, ["w1mpro", "w2mpro", "w3mpro", "w4mpro"], m)) for m in (0.2, 0.5)}
    # Verdunkelt im sichtbaren Licht, Infrarot unverändert (so wirkte eine teilweise Hülle)
    faelle |= {f"dunkel_{m}": berechne(heller(nah, ["phot_g_mean_mag", "abs_g"], -m)) for m in (0.2, 0.5, 1.0)}
    faelle["vertauscht"] = vertauscht(berechne(nah), rng)
    for name, tabelle in faelle.items():
        np.save(ORDNER / f"fall_{name}.npy", tabelle)
    t = np.load(ORDNER / "lernen.npy")
    print({m: f"{100 * np.isfinite(t[:, i]).mean():.0f} %" for i, m in enumerate(MERKMALE)})
    print({n: len(v) for n, v in faelle.items()}, "Infrarot-Merkmale:", len(INFRAROT))


if __name__ == "__main__":
    main()
