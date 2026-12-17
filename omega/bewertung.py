"""Bewertung getrennt vom Modell (Forschungsplan 10.8): S0 unverändert aus Argus 1.0, S1 und S2 daneben.

  S0  Randwahrscheinlichkeit (und beim Staub der Abstand), je Merkmal als Rang gegen Eichsterne, je Frage das auffälligste
      Merkmal mal der Zahl der Merkmale. Ausschließlich die eingefrorenen Funktionen argus.schluss.Gruppe.fragen und
      argus.vergleich.seltenheit.
  S1  negative Log-Likelihood des verdeckten Werts, sonst gleich wie S0 zu Rängen und Fragen zusammengefasst
  S2  gemeinsamer Score zweier Merkmale über die Kettenregel: −log p(A) − log p(B | A), je Paar als Rang gegen Eichsterne.
      Heißt Anomaliescore, nicht gemeinsame Wahrscheinlichkeit: Die Netze wurden nie darauf trainiert, dass ihre bedingten
      Verteilungen zusammenpassen (Plan 15.2).

Welcher Score gilt, entscheidet der Schalter "score" (neutral: S0). Rang 0,001 heißt: nur 0,1 % der Eichsterne sind so auffällig.
"""

from __future__ import annotations

import hashlib
from pathlib import Path
from types import SimpleNamespace

import numpy as np

from omega import schalter

# Gemeinsame Paare für S2 (Plan 15.2). W3 mit W4 nur als Kontrolle, weil W4 meist fehlt.
KETTEN = {"w1_w2": ("g_w1", "g_w2"), "j_h": ("g_j", "g_h"), "h_ks": ("g_h", "g_ks"), "absg_bprp": ("abs_g", "bp_rp"), "w3_w4": ("g_w3", "g_w4")}

# SHA-256 der eingefrorenen Bewertungsdateien (Tag argus-1.0-eingefroren, Zeilenenden als LF). S0 gilt nur, solange sie gleich sind.
EINGEFROREN = {
    "argus/netz.py": "c5cfdf6c86f51aa8b7a15872ec160e55fddb260d3ec520238cea7f7d97841945",
    "argus/training.py": "32bb32cf0c4d0e3be88c73c851bc9c3cebcd527d8ac4cc32204a79a65be2e9f3",
    "argus/vergleich.py": "4727ad9bd280cf86c70ee9ec544a710363688992d5d3b8e6d468fa3439591a37",
    "argus/schluss.py": "259e47437d7cfe58791db44659fc6dee15eea72678489bc5cdb59cfde2c50d5e",
    "argus/merkmale.py": "1a24790224e39b3f626606f170c10013b143d437e09c03e329b64f02c670383a",
}


def quelltext_sha(datei: Path) -> str:
    return hashlib.sha256(Path(datei).read_bytes().replace(b"\r\n", b"\n")).hexdigest()


def _frozen():
    from argus import schluss
    from argus.vergleich import anteil_darueber, seltenheit
    return schluss, seltenheit, anteil_darueber


def s0_raenge(werte: list[np.ndarray], eich: list[np.ndarray], selbst: bool = False) -> dict[str, np.ndarray]:
    """werte, eich: [wahrsch, abstand] je Stern und Prüfpaar (Ausgabe von argus.training.bewerte). Genau schluss.Gruppe.fragen."""
    schluss, _, _ = _frozen()
    return schluss.Gruppe.fragen(SimpleNamespace(eich={"team": eich}), "team", werte, selbst)


def s1_raenge(nll: np.ndarray, nll_eich: np.ndarray, selbst: bool = False) -> dict[str, np.ndarray]:
    _, seltenheit, _ = _frozen()
    return seltenheit([nll], [nll_eich], selbst)


def s2_raenge(kette: np.ndarray, kette_eich: np.ndarray, selbst: bool = False) -> dict[str, np.ndarray]:
    """kette: Sterne x Paare in der Reihenfolge von KETTEN. Ein Rang je Paar."""
    _, _, anteil_darueber = _frozen()
    p = anteil_darueber(kette, kette_eich, selbst)
    return {n: p[:, i] for i, n in enumerate(KETTEN)}


def raenge(roh: dict[str, np.ndarray], eich: dict[str, np.ndarray], selbst: bool = False, stellung: dict | None = None) -> dict[str, np.ndarray]:
    """Ränge im eingestellten Score. roh/eich: Ausgaben von omega/argus1_lauf.py (wahrsch, abstand, nll, kette)."""
    s = schalter.stellung(stellung, "score")
    if s == "S0":
        return s0_raenge([roh["wahrsch"], roh["abstand"]], [eich["wahrsch"], eich["abstand"]], selbst)
    if s == "S1":
        return s1_raenge(roh["nll"], eich["nll"], selbst)
    return s2_raenge(roh["kette"], eich["kette"], selbst)


def grenzen(eich_raenge: dict[str, np.ndarray], budget: float | None = None) -> dict[str, float]:
    """Meldegrenze je Frage: der Rang, unter dem dieser Anteil der Eichsterne liegt (Argus 1.0: 0,1 %)."""
    schluss, _, _ = _frozen()
    b = schluss.BUDGET if budget is None else budget
    return {f: float(np.quantile(r, b, method="lower")) for f, r in eich_raenge.items()}


def gemeldet(r: dict[str, np.ndarray], g: dict[str, float]) -> dict[str, np.ndarray]:
    return {f: r[f] <= g[f] for f in g}
