"""Vergleicht Verfahren bei gleicher Fehlalarmquote (python -m argus.vergleich [probe|schluss] [Verfahren ...])."""

import json
import sys
from functools import lru_cache

import duckdb
import numpy as np

from argus.merkmale import BEWERTET, FRAGEN, MERKMALE, PAARE
from argus.messlatte import pruefdateien
from argus.pruefaufgaben import LOSE, ORDNER, STAND, grundsterne

FEHLALARM = 0.001   # je Frage ein Fehlalarm auf 1000 gewöhnliche Sterne
NAH = 15.0          # Bogensekunden: so nah stört eine zweite Infrarotquelle das WISE-Bild (Schärfe bei W4: 12 Bogensekunden)


def anteil_darueber(werte: np.ndarray, eichung: np.ndarray, selbst: bool = False) -> np.ndarray:
    """Je Spalte der Anteil der Eichsterne, die mindestens so auffällig sind (NaN, wo nicht gemessen).

    selbst: werte SIND die Eichsterne; jeder wird dann nur mit den übrigen verglichen (Leave-one-out)."""
    p = np.full(werte.shape, np.nan)
    for j in range(werte.shape[1]):
        e = np.sort(eichung[np.isfinite(eichung[:, j]), j])
        da = np.isfinite(werte[:, j])
        p[da, j] = (1 + len(e) - selbst - np.searchsorted(e, werte[da, j], side="left")) / (1 + len(e) - selbst)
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


def seltenheit(werte: list[np.ndarray], eichung: list[np.ndarray], selbst: bool = False) -> dict[str, np.ndarray]:
    """Je Frage und Stern: wie selten ist das auffälligste Merkmal, mal der Zahl der geprüften Merkmale (Bonferroni).

    Mehrere Maße (Listen): Jedes wird für sich nach Seltenheit geordnet, das auffälligere zählt. Das Ergebnis ist dann KEIN
    p-Wert mehr (die Maße hängen voneinander ab). Deshalb kommt die Grenze immer aus Eichsternen, die genauso behandelt wurden."""
    p = np.fmin.reduce([je_merkmal(anteil_darueber(w, e, selbst)) for w, e in zip(werte, eichung)])
    aus = {}
    for frage, namen in FRAGEN.items():
        q = p[:, [BEWERTET.index(m) for m in namen]]
        da = np.isfinite(q)
        aus[frage] = np.where(da, q, 1.0).min(axis=1) * np.maximum(da.sum(axis=1), 1)
    return aus


@lru_cache
def unabhaengig(pruefung: str) -> dict[str, np.ndarray]:
    """Je Prüfdatei die Sterne, die sich keine Infrarotquelle mit einem Lernstern teilen (argus/verwandte.py)."""
    frei = {n: ~np.load(ORDNER / f"verwandt_{n}.npy") for n in ("eichen", pruefung)}
    w3, nah = grundsterne(duckdb.sql(f"select ph_qual, ks_m from '{STAND.as_posix()}' where {LOSE[pruefung]} order by h").df())
    for n in pruefdateien(pruefung)[2:]:
        frei[n] = frei[pruefung][w3 if "_staub_" in n else nah]
    return frei


def entdeckt(verfahren: str, pruefung: str, quote: float = FEHLALARM) -> dict[str, dict[str, float]]:
    """Je Prüfdatei: Anteil der gemeldeten Sterne je Frage und insgesamt (Grenzen NUR aus den Eichsternen).

    verfahren: "a+b" nimmt je Stern das auffälligere der Verfahren a und b, "a&b" mittelt ihre Punkte.
    "a;Staub=a+b" beantwortet nur die Staubfrage mit beiden."""
    haupt, *besonders = verfahren.split(";")
    if besonders:
        je_frage = {f: haupt for f in FRAGEN} | dict(b.split("=") for b in besonders)
        teile = {v: gemeldet(v, pruefung, quote) for v in set(je_frage.values())}
        ja_je_datei = {n: {f: teile[v][n][f] for f, v in je_frage.items()} for n in teile[haupt]}
    else:
        ja_je_datei = gemeldet(haupt, pruefung, quote)
    aus = {}
    for n, ja in ja_je_datei.items():
        ja["insgesamt"] = np.any(list(ja.values()), axis=0)
        aus[n] = {f: float(j.mean()) for f, j in ja.items()}
        if n == pruefung:
            m = np.load(ORDNER / f"m_{pruefung}.npy")[unabhaengig(pruefung)[n]]
            for name, stoerung in (("Nachbar < 15 Bogensek.", m[:, MERKMALE.index("nachbar")] < NAH), ("ausgedehnt", m[:, MERKMALE.index("ausgedehnt")] > 0)):
                aus[f"davon {name}"] = {f: float(stoerung[j].mean()) for f, j in ja.items()}
    return aus


def gemeldet(verfahren: str, pruefung: str, quote: float) -> dict[str, dict[str, np.ndarray]]:
    """Je Prüfdatei und Frage: welche Sterne gemeldet werden."""
    frei = unabhaengig(pruefung)
    lade = lambda n: [np.mean([np.load(ORDNER / f"p_{v}_{n}.npy")[frei[n]] for v in teil.split("&")], axis=0) for teil in verfahren.split("+")]  # noqa: E731
    # Seltenheit und Grenze aus ALLEN Eichsternen: an der Hälfte hinge die Grenze an nur 100 Sternen und schwankte stark.
    # Die tatsächliche Fehlalarmquote wird unten an eigenen, gewöhnlichen Prüfsternen gemessen.
    e = lade("eichen")
    grenzen = {f: np.quantile(s, quote, method="lower") for f, s in seltenheit(e, e, selbst=True).items()}
    vorhanden = [n for n in pruefdateien(pruefung)[1:] if all((ORDNER / f"p_{v}_{n}.npy").exists() for v in verfahren.replace("&", "+").split("+"))]
    return {n: {f: s <= grenzen[f] for f, s in seltenheit(lade(n), e).items()} for n in vorhanden}


# Welche Frage für welche Aufgabe zuständig ist
ZUSTAENDIG = {"staub": "Staub", "wise": "Infrarot", "dunkel": "Licht", "vertauscht": "insgesamt"}


def main() -> None:
    pruefung = sys.argv[1] if len(sys.argv) > 1 else "probe"
    da = sys.argv[2:] or sorted(p.stem[2:-len(pruefung) - 1] for p in ORDNER.glob(f"p_*_{pruefung}.npy"))
    tafel = {v: entdeckt(v, pruefung) for v in da}
    print(f"{'Aufgabe und Frage':<42}" + "".join(f"{v[:4] + '..' + v[-7:] if len(v) > 13 else v:>14}" for v in da))
    for n in max(tafel.values(), key=len):
        frage = next((f for kuerzel, f in ZUSTAENDIG.items() if f"_{kuerzel}" in n), None)
        for f in ([frage, "insgesamt"] if frage not in (None, "insgesamt") else [frage] if frage else [*FRAGEN, "insgesamt"]):
            print(f"{n.removeprefix('plus-').removeprefix(pruefung + '_')[:30] + ' ' + f:<42}" + "".join(f"{100 * tafel[v][n][f]:>13.2f}%" if n in tafel[v] else f"{'-':>14}" for v in da))
    netze = sorted({v.split("-")[0] for v in da if (ORDNER / f"fehler_{v.split('-')[0]}.npy").exists()})
    fehler = {v: np.load(ORDNER / f"fehler_{v}.npy") for v in netze}
    print("\nMittlerer Vorhersagefehler (Median)\n" + " " * 24 + "".join(f"{v:>14}" for v in netze))
    for p, (g, ziel) in enumerate(PAARE):
        print(f"{ziel:<14}Gruppe {g:<3}" + "".join(f"{f[p]:>14.4f}" for f in fehler.values()))
    (ORDNER / f"vergleich_{pruefung}.json").write_text(json.dumps({"entdeckt": tafel, "fehler": {v: f.tolist() for v, f in fehler.items()}}, indent=1), encoding="utf-8")


if __name__ == "__main__":
    main()
