"""Die einfachen Verfahren, die das Netz schlagen muss (python -m argus.messlatte [probe|schluss], normale Umgebung).

1. Isolation Forest (Liu et al. 2008): das übliche Verfahren zur Suche nach Auffälligem in Tabellen.
2. Entscheidungsbäume (HistGradientBoosting): sagen wie das Netz jeden verdeckten Wert voraus, samt Streuung.
"""

import sys
import time
from pathlib import Path

import numpy as np
from sklearn.ensemble import HistGradientBoostingRegressor, IsolationForest

from argus.merkmale import GRUPPEN, MERKMALE, PAARE
from argus.pruefaufgaben import ORDNER, SAMEN


def pruefdateien(pruefung: str) -> list[str]:
    """Eichsterne, gewöhnliche Sterne, die neun festen Aufgaben, dann die Zusatzaufgaben ("plus-")."""
    return ["eichen", pruefung, *(p.stem[2:] for muster in (f"m_{pruefung}_*.npy", f"m_plus-{pruefung}_*.npy") for p in sorted(Path(ORDNER).glob(muster)))]


def lerne_baeume(lernen: np.ndarray) -> list[tuple]:
    """Je Paar (sichtbare Spalten, Ziel, Modell der Mitte, Modell der Streuung)."""
    modelle, halb = [], len(lernen) // 2
    for p, (gruppe, ziel) in enumerate(PAARE):
        z = MERKMALE.index(ziel)
        sichtbar = [i for i, m in enumerate(MERKMALE[:lernen.shape[1]]) if m not in GRUPPEN[gruppe]]
        da = np.isfinite(lernen[:, z])
        a, b = np.flatnonzero(da[:halb]), halb + np.flatnonzero(da[halb:])
        mitte = HistGradientBoostingRegressor(loss="absolute_error", max_iter=1000, early_stopping=True, max_leaf_nodes=63, random_state=SAMEN)
        mitte.fit(lernen[a][:, sichtbar], lernen[a, z])
        # Streuung an der anderen Hälfte lernen: an den eigenen Lernsternen wäre sie zu klein
        rest = np.abs(lernen[b, z] - mitte.predict(lernen[b][:, sichtbar]))
        streuung = HistGradientBoostingRegressor(max_iter=1000, early_stopping=True, max_leaf_nodes=31, random_state=SAMEN)
        streuung.fit(lernen[b][:, sichtbar], np.log(rest + 1e-4))
        modelle.append((sichtbar, z, mitte, streuung))
        print(f"{p + 1}/{len(PAARE)} {ziel} (Gruppe {gruppe})", flush=True)
    return modelle


def beurteile_baeume(modelle: list[tuple], t: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    """(Auffälligkeit, Vorhersagefehler) je Stern und Paar: Abstand zur Vorhersage, gemessen in der vorhergesagten Streuung."""
    roh = np.column_stack([np.abs(t[:, z] - mitte.predict(t[:, sichtbar])) for sichtbar, z, mitte, _ in modelle])
    breite = np.column_stack([np.exp(streuung.predict(t[:, sichtbar])) for sichtbar, _, _, streuung in modelle])
    return (roh / breite).astype(np.float32), roh


def baeume(lernen: np.ndarray, pruefen: dict[str, np.ndarray]) -> dict[str, np.ndarray]:
    modelle, aus = lerne_baeume(lernen), {}
    for n, t in pruefen.items():
        aus[n], roh = beurteile_baeume(modelle, t)
        if n in ("probe", "schluss"):
            np.save(ORDNER / "fehler_baeume.npy", np.nanmedian(roh, axis=0))
    return aus


def wald(lernen: np.ndarray, pruefen: dict[str, np.ndarray]) -> dict[str, np.ndarray]:
    """Isolation Forest kennt keine Lücken: Fehlendes bekommt den mittleren Wert und ein Lücken-Merkmal."""
    mitte = np.nanmedian(lernen, axis=0)
    fuelle = lambda t: np.hstack([np.where(np.isfinite(t), t, mitte), ~np.isfinite(t)])  # noqa: E731
    f = IsolationForest(n_estimators=300, max_samples=4096, random_state=SAMEN, n_jobs=-1).fit(fuelle(lernen))
    return {n: -f.score_samples(fuelle(t))[:, None].astype(np.float32) for n, t in pruefen.items()}


def main() -> None:
    lernen = np.load(ORDNER / "m_lernen.npy")
    pruefen = {n: np.load(ORDNER / f"m_{n}.npy") for n in pruefdateien(sys.argv[1] if len(sys.argv) > 1 else "probe")}
    for name, verfahren in (("wald", wald), ("baeume", baeume)):
        start = time.time()
        for n, werte in verfahren(lernen, pruefen).items():
            np.save(ORDNER / f"p_{name}_{n}.npy", werte)
        print(f"{name}: {time.time() - start:.0f} s", flush=True)


if __name__ == "__main__":
    main()
