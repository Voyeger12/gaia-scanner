"""Falsche Radialgeschwindigkeiten erkennen.

Bei lichtschwachen Sternen ist Gaias Spektrum manchmal so verrauscht, dass die Auswertung eine zufällige Linie trifft. Der gemeldete Wert
liegt dann irgendwo im Suchbereich von ±1000 km/s – mit einem harmlos aussehenden Fehler von ~10 km/s. In DR4 (2,06 Mio. Sterne bis 250 pc)
kamen so 4 300 von 7 700 Schnellläufern mit Radialgeschwindigkeit zustande. Verraten hat sie die Richtung: 98 % der angeblich ungebundenen
Sterne flogen fast genau auf uns zu oder von uns weg; bei zufälliger Richtung wären es 1,7 %.

Für jeden Stern werden zwei Erklärungen verglichen (Satz von Bayes):
  Messfehler  Der Wert ist im Suchbereich gleichverteilt. Wie oft das vorkommt, wird am Katalog selbst gemessen, je nach angegebenem Fehler:
              Werte über 550 km/s (Fluchtgeschwindigkeit) bei kleiner Querbewegung gibt es praktisch nur durch Messfehler.
  echt        Der Wert folgt der Geschwindigkeitsverteilung der Sternpopulationen (Bensby et al. 2014) – bedingt auf die GEMESSENE
              Querbewegung. Wer quer schnell ist, gehört wahrscheinlich zum Halo und darf auch längs schnell sein.
"""

from __future__ import annotations

import numpy as np
import pandas as pd

from .physik import galaktisch_kartesisch, geschwindigkeit_lsr
from .physik.bewegung import POPULATIONEN

SUCHBEREICH_KMS = 1000.0               # Gaia sucht die Linienverschiebung in ± diesem Bereich; gemeldet werden Werte bis ±940
FLUCHT_KMS = 550.0                     # Fluchtgeschwindigkeit am Ort der Sonne, rund 530–580 km/s (Deason et al. 2019; Koppelman & Helmi 2021)
LANGSAM_QUER_KMS = 100.0               # Eichsterne: quer so langsam wie ein Scheibenstern
FEHLERKLASSEN_KMS = np.array([0, 0.5, 1, 2, 3, 4, 5, 6, 8, 10, 12, 15, 20, np.inf])
MIN_FAELLE = 5                         # weniger Eichsterne in einer Klasse beweisen nichts: Rate 0, es wird nichts verworfen


def dichte_wenn_echt(v_laengs, v_quer, richtung, fehler) -> np.ndarray:
    """Wahrscheinlichkeitsdichte (je km/s) der Geschwindigkeit entlang der Blickrichtung, bedingt auf die Querbewegung.

    v_laengs: km/s gegen den LSR; v_quer: (n, 3) Anteil quer zur Blickrichtung gegen den LSR; richtung: (n, 3) Einheitsvektoren (galaktisch).
    Jede Population ist eine dreidimensionale Normalverteilung N(μ, Σ). Entlang der Geraden v = quer + s · r ist ihr Exponent quadratisch in s:
    A s² + 2 B s + C. Daraus folgen geschlossen die Randdichte der Querbewegung (Gewicht der Population) und die bedingte Verteilung von s."""
    s, q, r = np.asarray(v_laengs, float), np.asarray(v_quer, float), np.asarray(richtung, float)
    e2 = np.asarray(fehler, float) ** 2
    gewicht, summe = np.zeros(len(s)), np.zeros(len(s))
    for anteil, su, sv, sw, nachlauf in POPULATIONEN.values():
        inv = 1.0 / np.array([su, sv, sw], float) ** 2
        d = q - np.array([0.0, nachlauf, 0.0])
        a, b, c = (r * r * inv).sum(axis=1), (r * d * inv).sum(axis=1), (d * d * inv).sum(axis=1)
        rand = anteil * np.sqrt(np.prod(inv) / a) * np.exp(-0.5 * (c - b * b / a))
        streuung2 = 1.0 / a + e2
        gewicht += rand
        summe += rand * np.exp(-0.5 * (s + b / a) ** 2 / streuung2) / np.sqrt(2.0 * np.pi * streuung2)
    return summe / np.maximum(gewicht, 1e-300)


def fehlerrate(rv, fehler, v_quer_kms) -> np.ndarray:
    """Anteil falscher Radialgeschwindigkeiten je Stern, gemessen an allen Sternen mit ähnlichem angegebenem Fehler."""
    rv, fehler, quer = (np.asarray(x, float) for x in (rv, fehler, v_quer_kms))
    klasse = np.digitize(fehler, FEHLERKLASSEN_KMS) - 1
    beweis = (np.abs(rv) > FLUCHT_KMS) & (quer < LANGSAM_QUER_KMS)
    n = len(FEHLERKLASSEN_KMS) - 1
    sterne, faelle = np.bincount(klasse, minlength=n)[:n], np.bincount(klasse[beweis], minlength=n)[:n]
    jenseits = 1.0 - FLUCHT_KMS / SUCHBEREICH_KMS                      # dieser Teil der Fehlmessungen liegt über der Fluchtgeschwindigkeit
    return np.where(faelle >= MIN_FAELLE, np.minimum(faelle / jenseits / np.maximum(sterne, 1), 1.0), 0.0)[klasse]


def ausreisser_wahrscheinlichkeit(df: pd.DataFrame, sonne_pekuliar_kms) -> pd.Series:
    """Wahrscheinlichkeit je Stern, dass Gaias Radialgeschwindigkeit eine Fehlmessung ist. NaN: keine Gaia-Radialgeschwindigkeit.

    df: l, b, vx, vy, vz (km/s, relativ zur Sonne, mit Radialanteil), radial_velocity, radial_velocity_error; wahlweise rv_quelle
    (Werte aus anderen Durchmusterungen werden nicht beurteilt). Ohne Fehlerangabe lässt sich die Rate nicht messen: 0."""
    p = pd.Series(np.nan, index=df.index, dtype=float)
    rv = pd.to_numeric(df["radial_velocity"], errors="coerce").astype(float)
    gaia = rv.notna() & np.isfinite(df[["vx", "vy", "vz"]].astype(float)).all(axis=1)
    if "rv_quelle" in df.columns:
        gaia &= df["rv_quelle"].fillna("gaia").eq("gaia")
    if not gaia.any():
        return p
    if "radial_velocity_error" not in df.columns:
        p[gaia] = 0.0
        return p
    w = df[gaia]
    e = pd.to_numeric(w["radial_velocity_error"], errors="coerce").astype(float).fillna(0.0).to_numpy()
    r = np.column_stack(galaktisch_kartesisch(w["l"], w["b"], 1.0))
    v = np.column_stack(geschwindigkeit_lsr(w["vx"], w["vy"], w["vz"], sonne_pekuliar_kms))
    laengs = (v * r).sum(axis=1)
    quer = v - laengs[:, None] * r
    rate = fehlerrate(rv[gaia], e, np.linalg.norm(quer, axis=1))
    falsch = rate / (2.0 * SUCHBEREICH_KMS)
    p[gaia] = falsch / (falsch + (1.0 - rate) * dichte_wenn_echt(laengs, quer, r, e) + 1e-300)
    return p
