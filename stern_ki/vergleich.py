"""Vergleicht alle Verfahren bei gleicher Fehlalarmquote (python -m stern_ki.vergleich, normale Umgebung)."""

import json

import numpy as np

from stern_ki.merkmale import PAARE
from stern_ki.messlatte import pruefdateien
from stern_ki.pruefaufgaben import ORDNER

FEHLALARM = 0.001   # ein Fehlalarm je 1000 gewöhnliche Sterne


def seltenheit(werte: np.ndarray, eichung: np.ndarray) -> np.ndarray:
    """Je Stern: wie selten ist sein auffälligster Wert? Der Anteil der Eichsterne, die dort mindestens so auffällig sind,
    mal der Zahl der geprüften Werte (Bonferroni), damit viele Messungen keinen Stern verdächtiger machen."""
    p = np.full(werte.shape, np.nan)
    for j in range(werte.shape[1]):
        e = np.sort(eichung[np.isfinite(eichung[:, j]), j])
        da = np.isfinite(werte[:, j])
        p[da, j] = (1 + len(e) - np.searchsorted(e, werte[da, j], side="left")) / (1 + len(e))
    return np.where(np.isfinite(p), p, 1.0).min(axis=1) * np.maximum(np.isfinite(p).sum(axis=1), 1)


def entdeckt(verfahren: str, quote: float = FEHLALARM) -> dict[str, float]:
    """Anteil der gemeldeten Sterne je Prüfdatei. Die Grenze kommt NUR aus den Eichsternen."""
    lade = lambda n: np.load(ORDNER / f"punkte_{verfahren}_{n}.npy")  # noqa: E731
    e = lade("eichen")
    # Eichsterne halbieren: an der einen Hälfte die Seltenheit, an der anderen die Grenze
    rang, rest = e[::2], e[1::2]
    grenze = np.quantile(seltenheit(rest, rang), quote, method="lower")
    return {n: float((seltenheit(lade(n), rang) <= grenze).mean()) for n in pruefdateien() if n != "eichen"}


def main() -> None:
    da = [v for v in ("wald", "baeume", "netz", "netzabstand") if (ORDNER / f"punkte_{v}_normal.npy").exists()]
    tafel = {v: entdeckt(v) for v in da}
    print(f"{'Aufgabe':<18}" + "".join(f"{v:>12}" for v in da))
    for n in tafel[da[0]]:
        print(f"{n:<18}" + "".join(f"{100 * tafel[v][n]:>11.2f}%" for v in da))
    fehler = {v: np.load(ORDNER / f"fehler_{v}.npy") for v in ("baeume", "netz") if (ORDNER / f"fehler_{v}.npy").exists()}
    print("\nMittlerer Vorhersagefehler (Median, gewöhnliche Sterne)\n" + " " * 26 + "".join(f"{v:>12}" for v in fehler))
    for p, (g, ziel) in enumerate(PAARE):
        print(f"{ziel:<14}Gruppe {g:<5}" + "".join(f"{f[p]:>12.4f}" for f in fehler.values()))
    lernsterne = len(np.load(ORDNER / "lernen.npy", mmap_mode="r"))
    ergebnis = {"lernsterne": lernsterne, "entdeckt": tafel, "fehler": {v: f.tolist() for v, f in fehler.items()}}
    (ORDNER / f"vergleich_{lernsterne}.json").write_text(json.dumps(ergebnis, indent=1), encoding="utf-8")


if __name__ == "__main__":
    main()
