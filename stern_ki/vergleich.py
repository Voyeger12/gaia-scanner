"""Vergleicht Verfahren bei gleicher Fehlalarmquote (python -m stern_ki.vergleich [probe|schluss] [Verfahren ...])."""

import json
import sys

import numpy as np

from stern_ki.merkmale import BEWERTET, MERKMALE, PAARE
from stern_ki.messlatte import pruefdateien
from stern_ki.pruefaufgaben import ORDNER

FEHLALARM = 0.001   # ein Fehlalarm je 1000 gewöhnliche Sterne
NAH = 15.0          # Bogensekunden: so nah stört eine zweite Infrarotquelle das WISE-Bild (Schärfe bei W4: 12 Bogensekunden)


def anteil_darueber(werte: np.ndarray, eichung: np.ndarray) -> np.ndarray:
    """Je Spalte der Anteil der Eichsterne, die mindestens so auffällig sind (NaN, wo nicht gemessen)."""
    p = np.full(werte.shape, np.nan)
    for j in range(werte.shape[1]):
        e = np.sort(eichung[np.isfinite(eichung[:, j]), j])
        da = np.isfinite(werte[:, j])
        p[da, j] = (1 + len(e) - np.searchsorted(e, werte[da, j], side="left")) / (1 + len(e))
    return p


def je_merkmal(p: np.ndarray) -> np.ndarray:
    """Mehrere Prüfungen desselben Merkmals zusammenfassen: die auffälligste zählt, mal der Zahl der Prüfungen."""
    if p.shape[1] != len(PAARE):
        return p
    aus = np.full((len(p), len(BEWERTET)), np.nan)
    for i, m in enumerate(BEWERTET):
        spalten = p[:, [k for k, (_, ziel) in enumerate(PAARE) if ziel == m]]
        da = np.isfinite(spalten)
        aus[:, i] = np.where(da.any(1), np.where(da, spalten, 1.0).min(1) * np.maximum(da.sum(1), 1), np.nan)
    return aus


def seltenheit(werte: np.ndarray, eichung: np.ndarray) -> np.ndarray:
    """Je Stern: wie selten ist sein auffälligstes Merkmal, mal der Zahl der geprüften Merkmale (Bonferroni)."""
    p = je_merkmal(anteil_darueber(werte, eichung))
    da = np.isfinite(p)
    return np.where(da, p, 1.0).min(axis=1) * np.maximum(da.sum(axis=1), 1)


def entdeckt(verfahren: str, pruefung: str, quote: float = FEHLALARM) -> tuple[dict[str, float], dict[str, float]]:
    """Anteil der gemeldeten Sterne je Prüfdatei (Grenze NUR aus den Eichsternen) und was die Gemeldeten stört."""
    lade = lambda n: np.load(ORDNER / f"p_{verfahren}_{n}.npy")  # noqa: E731
    e = lade("eichen")
    rang, rest = e[::2], e[1::2]   # an der einen Hälfte die Seltenheit, an der anderen die Grenze
    grenze = np.quantile(seltenheit(rest, rang), quote, method="lower")
    gemeldet = {n: seltenheit(lade(n), rang) <= grenze for n in pruefdateien(pruefung) if n != "eichen"}
    m = np.load(ORDNER / f"m_{pruefung}.npy")[gemeldet[pruefung]]
    stoerung = {"Nachbar < 15 Bogensek.": m[:, MERKMALE.index("nachbar")] < NAH, "ausgedehntes Objekt": m[:, MERKMALE.index("ausgedehnt")] > 0}
    return {n: float(g.mean()) for n, g in gemeldet.items()}, {n: float(s.mean()) for n, s in stoerung.items()}


def main() -> None:
    pruefung = sys.argv[1] if len(sys.argv) > 1 else "probe"
    da = sys.argv[2:] or sorted(p.stem[2:-len(pruefung) - 1] for p in ORDNER.glob(f"p_*_{pruefung}.npy"))
    tafel = {v: entdeckt(v, pruefung) for v in da}
    print(f"{'Aufgabe':<24}" + "".join(f"{v[-17:]:>18}" for v in da))
    for teil in (0, 1):
        for n in tafel[da[0]][teil]:
            print(f"{n:<24}" + "".join(f"{100 * tafel[v][teil][n]:>17.2f}%" for v in da))
    netze = sorted({v.split("-")[0] for v in da if (ORDNER / f"fehler_{v.split('-')[0]}.npy").exists()})
    fehler = {v: np.load(ORDNER / f"fehler_{v}.npy") for v in netze}
    print("\nMittlerer Vorhersagefehler (Median)\n" + " " * 24 + "".join(f"{v:>14}" for v in netze))
    for p, (g, ziel) in enumerate(PAARE):
        print(f"{ziel:<14}Gruppe {g:<3}" + "".join(f"{f[p]:>14.4f}" for f in fehler.values()))
    (ORDNER / f"vergleich_{pruefung}.json").write_text(json.dumps({"entdeckt": tafel, "fehler": {v: f.tolist() for v, f in fehler.items()}}, indent=1), encoding="utf-8")


if __name__ == "__main__":
    main()
