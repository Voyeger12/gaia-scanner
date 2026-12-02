"""Teilt die Sonnenumgebung in Sektoren und berechnet die Sterndichte.

Koordinatensystem: galaktische Koordinaten.
  l = galaktische Länge  (0° = Richtung Milchstraßenzentrum, 0..360°)
  b = galaktische Breite (0° = Milchstraßenebene, -90..+90°)
"""

from __future__ import annotations

import numpy as np
import pandas as pd

from .physik import sektor_volumen


def ordne_sektoren_zu(df: pd.DataFrame, konfig_sektoren: dict) -> pd.DataFrame:
    """Fügt die Spalten l_sektor, b_band und schale hinzu.

    Sterne außerhalb der letzten Distanzschale bekommen NaN (werden später ignoriert).
    """
    df = df.copy()
    n_l = int(konfig_sektoren["anzahl_laengen_sektoren"])
    l_breite = 360.0 / n_l

    # l kann exakt 360.0 sein -> mit % 360 auf 0 abbilden
    df["l_sektor"] = np.floor((df["l"] % 360.0) / l_breite).astype(int).clip(0, n_l - 1)

    b_grenzen = konfig_sektoren["breiten_grenzen_grad"]
    df["b_band"] = pd.cut(df["b"], bins=b_grenzen, labels=False, include_lowest=True)

    schalen = konfig_sektoren["distanz_schalen_pc"]
    df["schale"] = pd.cut(df["distanz_pc"], bins=schalen, labels=False, include_lowest=True)
    return df


def dichte_tabelle(df: pd.DataFrame, konfig_sektoren: dict) -> pd.DataFrame:
    """Zählt Sterne pro Sektor und vergleicht mit der Erwartung.

    Erwartung: mittlere Dichte DERSELBEN Entfernungsschale × Sektorvolumen.
    (Pro Schale vergleichen, weil weiter entfernte, lichtschwache Sterne von Gaia
    seltener erfasst werden – so wird dieser Effekt herausgerechnet.)

    poisson_z: Abweichung in Einheiten der statistischen Zufallsschwankung
               (Wurzel der erwarteten Anzahl). |z| > 3 ist bemerkenswert.
    """
    n_l = int(konfig_sektoren["anzahl_laengen_sektoren"])
    l_breite = 360.0 / n_l
    b_grenzen = konfig_sektoren["breiten_grenzen_grad"]
    schalen = konfig_sektoren["distanz_schalen_pc"]

    # Nach dropna sicher in Ganzzahlen umwandeln (pd.cut liefert Kommazahlen mit NaN),
    # damit die Suche nach (0, 1, 2) im Index zuverlässig funktioniert.
    zugeordnet = df.dropna(subset=["b_band", "schale"]).astype(
        {"l_sektor": int, "b_band": int, "schale": int})
    gezaehlt = zugeordnet.groupby(["l_sektor", "b_band", "schale"]).size()

    zeilen = []
    for s in range(len(schalen) - 1):
        for bb in range(len(b_grenzen) - 1):
            for ls in range(n_l):
                volumen = sektor_volumen(l_breite, b_grenzen[bb], b_grenzen[bb + 1],
                                         schalen[s], schalen[s + 1])
                anzahl = int(gezaehlt.get((ls, bb, s), 0))
                zeilen.append({
                    "l_sektor": ls,
                    "l_von_grad": ls * l_breite,
                    "l_bis_grad": (ls + 1) * l_breite,
                    "b_band": bb,
                    "b_von_grad": b_grenzen[bb],
                    "b_bis_grad": b_grenzen[bb + 1],
                    "schale": s,
                    "r_von_pc": schalen[s],
                    "r_bis_pc": schalen[s + 1],
                    "anzahl": anzahl,
                    "volumen_pc3": volumen,
                })

    tab = pd.DataFrame(zeilen)
    tab["dichte_pro_pc3"] = tab["anzahl"] / tab["volumen_pc3"]

    # Mittlere Dichte je Schale (Summe Sterne / Summe Volumen)
    summen = tab.groupby("schale")[["anzahl", "volumen_pc3"]].transform("sum")
    schalen_dichte = summen["anzahl"] / summen["volumen_pc3"]
    tab["erwartet"] = schalen_dichte * tab["volumen_pc3"]

    with np.errstate(divide="ignore", invalid="ignore"):
        tab["poisson_z"] = np.where(
            tab["erwartet"] > 0,
            (tab["anzahl"] - tab["erwartet"]) / np.sqrt(tab["erwartet"]),
            np.nan,
        )
    return tab


def gesamt_dichte_nach_richtung(tab: pd.DataFrame) -> pd.DataFrame:
    """Fasst alle Entfernungsschalen zusammen: eine Zeile pro Himmelsrichtung."""
    g = tab.groupby(["l_sektor", "b_band", "l_von_grad", "l_bis_grad",
                     "b_von_grad", "b_bis_grad"], as_index=False)[
        ["anzahl", "erwartet", "volumen_pc3"]].sum()
    g["dichte_pro_pc3"] = g["anzahl"] / g["volumen_pc3"]
    with np.errstate(divide="ignore", invalid="ignore"):
        g["poisson_z"] = np.where(g["erwartet"] > 0,
                                  (g["anzahl"] - g["erwartet"]) / np.sqrt(g["erwartet"]),
                                  np.nan)
    return g
