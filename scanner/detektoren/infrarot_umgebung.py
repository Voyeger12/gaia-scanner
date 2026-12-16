"""Leuchtet der Himmel selbst? Örtliche Messung fremden Infrarot-Lichts mit schwachen Sternen als Messfühlern.

Ein Stern, dessen Oberfläche mindestens eine Magnitude unter der Nachweisgrenze von WISE liegt, darf dort nicht zu sehen sein. Ist er es
doch, stammt das Licht fast immer von einer Quelle dahinter: einer Galaxie oder, nahe der Milchstraßenebene, einem Nebelknoten. Der Anteil
leuchtender Messfühler rund um einen Treffer sagt also, wie wahrscheinlich sein Überschuss von dort kommt. Gemessen (16.12.2026): In der Ebene
(|b| < 5°) leuchten bei drei von vier Treffern 2 bis über 40 der 300 nächsten Messfühler, abseits davon meist keiner.

Rechnung: Rate fremder Quellen mindestens dieser Helligkeit λ = (n + λ₀W) / (N + W), n von N Messfühlern leuchten. λ₀ ist die Rate aus der
Himmelszählung (hintergrund.py); sie zählt so viel wie W = 1/λ₀ Messfühler, höchstens VERTRAUEN. Ohne diese Obergrenze könnte bei hellen Quellen
(λ₀ winzig) selbst ein ganzer leuchtender Nebel die Himmelszählung nicht überstimmen. Dem
steht die Rate echter Überschüsse π gegenüber, gemessen abseits der Ebene: gefundene Treffer mindestens dieser Stärke minus erwartete fremde.
Wahrscheinlichkeit für fremdes Licht = λ / (λ + π)."""

from __future__ import annotations

import numpy as np
import pandas as pd

from .. import hintergrund
from ..physik import galaktisch_kartesisch

NACHBARN = 300
UNTER_GRENZE_MAG = 1.0
VERTRAUEN = 3000.0                       # so genau ist die Himmelszählung am einzelnen Ort höchstens; 1/3000 liegt unter der Rate echter Überschüsse
RUHIGER_HIMMEL_GRAD = 20.0              # dort wird die Rate echter Überschüsse gemessen


def fremdes_licht(gemessen_mag, stern_mag) -> np.ndarray:
    """Helligkeit (mag) des Lichts, das nicht vom Stern stammt. Nicht heller als der Stern allein: unendlich schwach."""
    g, s = np.asarray(gemessen_mag, float), np.asarray(stern_mag, float)
    with np.errstate(divide="ignore", invalid="ignore"):
        rest = 10.0 ** (-0.4 * g) - 10.0 ** (-0.4 * s)
        return np.where(rest > 0, -2.5 * np.log10(np.where(rest > 0, rest, 1.0)), np.inf)


def _richtung(l_grad, b_grad) -> np.ndarray:
    l_grad = np.asarray(l_grad, float)
    return np.column_stack(galaktisch_kartesisch(l_grad, np.asarray(b_grad, float), np.ones(len(l_grad))))


def oertliche_rate(band: str, fremd_mag, l_grad, b_grad, fuehler: pd.DataFrame) -> np.ndarray:
    """λ je Ort. fuehler: Spalten l, b, fremd (Helligkeit des fremden Lichts, inf = nichts zu sehen)."""
    from scipy.spatial import cKDTree
    m = np.asarray(fremd_mag, float)
    himmel = np.maximum(hintergrund.zahl_je_stern(band, m, l_grad, b_grad), 1e-12)
    if len(fuehler) < NACHBARN:
        return himmel
    _, i = cKDTree(_richtung(fuehler["l"], fuehler["b"])).query(_richtung(l_grad, b_grad), NACHBARN, workers=-1)
    leuchtend = (fuehler["fremd"].to_numpy(float)[i] <= m[:, None]).sum(axis=1)
    w = np.minimum(1.0 / himmel, VERTRAUEN)
    return (leuchtend + himmel * w) / (NACHBARN + w)


def fremd_wahrscheinlichkeit(band: str, treffer: pd.DataFrame, fuehler: pd.DataFrame, bewertet_b, massstab: pd.DataFrame | None = None) -> np.ndarray:
    """Je Treffer (Spalten l, b, fremd, ueberschuss in mag): Wahrscheinlichkeit, dass das Licht nicht vom Stern kommt. bewertet_b: galaktische
    Breiten aller bewerteten Sterne. massstab: Treffer (b, ueberschuss), an denen die Rate echter Überschüsse gemessen wird – ohne Angabe treffer selbst."""
    lam = oertliche_rate(band, treffer["fremd"], treffer["l"], treffer["b"], fuehler)
    x = treffer["ueberschuss"].to_numpy(float)
    ruhig = np.abs(treffer["b"].to_numpy(float)) > RUHIGER_HIMMEL_GRAD
    n_ruhig = int((np.abs(np.asarray(bewertet_b, float)) > RUHIGER_HIMMEL_GRAD).sum())
    m = treffer if massstab is None else massstab
    staerke = np.sort(m["ueberschuss"].to_numpy(float)[np.abs(m["b"].to_numpy(float)) > RUHIGER_HIMMEL_GRAD])
    if not n_ruhig or not len(staerke):
        return np.full(len(x), np.nan)                    # ohne ruhigen Himmel kein Maßstab
    ab_hier = len(staerke) - np.searchsorted(staerke, x, side="left")          # gefundene Treffer am ruhigen Himmel mindestens dieser Stärke
    # mindestens ein halber Fall: „nie gesehen“ heißt nicht „unmöglich“
    gefunden = np.maximum(ab_hier, 0.5) / n_ruhig
    echt = np.maximum(gefunden - np.minimum(lam, gefunden) * ruhig, 0.5 / n_ruhig)
    return lam / (lam + echt)
