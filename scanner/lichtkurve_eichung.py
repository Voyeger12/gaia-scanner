"""Eichung der Schwelle „schwankt dauernd“ nachrechnen (Plan und Ergebnis: docs/eichung_lichtkurven.md).

    python -m scanner.lichtkurve_eichung            lädt fehlende Vergleichskurven aus dem Gaia-Archiv (80 Sterne, rund 10 Minuten)
"""

from __future__ import annotations

from pathlib import Path

import numpy as np
import pandas as pd
from scipy.stats import beta

from . import lichtkurve
from .konfiguration import lade_konfiguration

STERNE = Path(__file__).resolve().parents[1] / "docs" / "eichung_lichtkurven.csv"
FAKTOREN = [float(f) for f in np.arange(1.5, 6.01, 0.5)]
AUFFAELLIG = ("dips", "schwankt")


def bereich(treffer: int, n: int) -> tuple[float, float]:
    """95-%-Bereich eines Anteils (Clopper & Pearson 1934)."""
    return (0.0 if treffer == 0 else float(beta.ppf(0.025, treffer, n - treffer + 1)), 1.0 if treffer == n else float(beta.ppf(0.975, treffer + 1, n - treffer)))


def waehle_faktor(ruhige: list[pd.DataFrame], k: dict, erlaubt: int = 1) -> float | None:
    """Der kleinste Faktor, bei dem höchstens so viele ruhige Sterne auffallen. None: keiner genügt."""
    for f in FAKTOREN:
        if sum(lichtkurve.bewerte(d, {**k, "schwankt_faktor": f})["status"] in AUFFAELLIG for d in ruhige) <= erlaubt:
            return f
    return None


def main() -> None:
    konfig = lade_konfiguration()
    k, sterne = konfig["lichtkurve"], pd.read_csv(STERNE)
    kurven = {int(n): lichtkurve.lade(int(n), konfig["webapp"]["cache_ordner"]) for n in sterne["source_id"]}
    ruhig = sterne["gruppe"].eq("ruhig")
    faktor = waehle_faktor([kurven[int(n)] for n in sterne.loc[ruhig & sterne["haelfte"].eq("Eichung"), "source_id"]], k)
    print(f"Faktor aus der Eichhälfte: {faktor} (eingestellt: {k['schwankt_faktor']})")
    for name, k_ in (("alte Fehler, Faktor 5", {**k, "zusatzfehler": False, "schwankt_faktor": 5.0}), ("neue Fehler", k)):
        e = [lichtkurve.bewerte(kurven[int(n)], k_) for n in sterne["source_id"]]
        q = pd.Series([x["streuung"] / x["fehler_median"] if "streuung" in x else np.nan for x in e])
        status = pd.Series([x["status"] for x in e])
        print(f"{name}: Streuung/Messfehler ruhiger Sterne im Median {q[ruhig].median():.2f}")
        for (haelfte, gruppe), i in sterne.groupby(["haelfte", "gruppe"]).groups.items():
            s = status[i][status[i] != "zu_wenig"]
            x, n = int(s.isin(AUFFAELLIG).sum()), len(s)
            von, bis = bereich(x, n)
            print(f"   {haelfte:9} {gruppe:10} auffällig {x}/{n} ({100 * von:.0f}–{100 * bis:.0f} %)")


if __name__ == "__main__":
    main()
