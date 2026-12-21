"""Lineare Sonden auf eingefrorenen Embeddings von Argus 1.0 (python -m omega.sonden). Nur Prozessor, kein Training eines Netzes.

Frage (Forschungsnotiz vom 19.12.2026, H-ORO-04; Fundbuch Nr. 1): Lassen sich physikalische Größen aus der inneren Sternkarte
LINEAR ablesen, und besser als aus den Rohmerkmalen oder ihrer PCA? Zielgrößen sind Gaias Temperatur, Schwerebeschleunigung und
Metallgehalt (Klasse B, nur als Zeuge, nie Eingabe). Entwicklungssterne der Gruppe 3, Cross-Fitting über ganze Verwandtschaften.

Grenze der Aussage: Die Karte entsteht aus denselben 22 Eingaben. Sie kann keine Information enthalten, die nicht schon in den
Eingaben steckt. Gemessen wird, wie LINEAR zugänglich sie ist. Die nichtlineare Obergrenze aus denselben Eingaben liefern Bäume.
"""

from __future__ import annotations

import json
from pathlib import Path

import numpy as np

from omega.datentor import Datentor
from omega.e0 import GRUPPE, ORDNER

ZIELE = ("teff", "logg", "mh")
ANZAHL = 120_000
ZUFALL = 20261221_1


def _lineare_sonde(x: np.ndarray, y: np.ndarray, teile) -> float:
    from sklearn.linear_model import RidgeCV
    from sklearn.metrics import r2_score
    from sklearn.pipeline import make_pipeline
    from sklearn.preprocessing import StandardScaler
    v = np.full(len(y), np.nan)
    for lern, pruef in teile:
        m = make_pipeline(StandardScaler(), RidgeCV(alphas=np.logspace(-3, 3, 13))).fit(x[lern], y[lern])
        v[pruef] = m.predict(x[pruef])
    return float(r2_score(y, v))


def _baeume(x: np.ndarray, y: np.ndarray, teile) -> float:
    from sklearn.ensemble import HistGradientBoostingRegressor
    from sklearn.metrics import r2_score
    v = np.full(len(y), np.nan)
    for lern, pruef in teile:
        v[pruef] = HistGradientBoostingRegressor(random_state=ZUFALL).fit(x[lern], y[lern]).predict(x[pruef])
    return float(r2_score(y, v))


def main(tor: Datentor) -> dict:
    from sklearn.decomposition import PCA
    from sklearn.model_selection import GroupKFold
    pos = np.load(ORDNER / "positionen_entwicklung.npy")
    zeilen = np.load(ORDNER / "zeilen_entwicklung.npy")
    nummern = tor._zeilen_nummer[zeilen]
    ziel = tor.lade(nummern, list(ZIELE), "zeuge").set_index("source_id").loc[nummern]
    gut = ziel[list(ZIELE)].notna().all(axis=1).to_numpy()
    wahl = np.sort(np.random.default_rng(ZUFALL).choice(np.flatnonzero(gut), min(ANZAHL, gut.sum()), replace=False))
    roh = np.load(ORDNER / "m_entwicklung.npy")[wahl].astype(float)
    luecke = ~np.isfinite(roh)
    gefuellt = np.where(luecke, np.nanmedian(roh, 0), roh)
    roh_lin = np.c_[gefuellt, luecke[:, luecke.any(0)]]
    darstellungen = {"karte_a": tor.lade_gruppenwerte(f"argus1/karte_g{GRUPPE}a.npy", GRUPPE, pos[wahl]).astype(float),
                     "karte_b": tor.lade_gruppenwerte(f"argus1/karte_g{GRUPPE}b.npy", GRUPPE, pos[wahl]).astype(float),
                     "roh": roh_lin}
    from sklearn.preprocessing import StandardScaler
    skaliert = StandardScaler().fit_transform(roh_lin)
    for k in (4, 8, 16):
        darstellungen[f"roh_pca{k}"] = PCA(k, random_state=ZUFALL).fit_transform(skaliert)
    verwandt = tor.rollen.set_index("source_id").loc[nummern[wahl], "gruppe"].to_numpy()
    teile = list(GroupKFold(5).split(roh, groups=verwandt))
    aus: dict = {"sterne": int(len(wahl)), "mit_allen_zielen_unter_entwicklung": float(gut.mean()),
                 "dimension": {n: int(x.shape[1]) for n, x in darstellungen.items()}, "r2": {}}
    for z in ZIELE:
        y = ziel[z].to_numpy(float)[wahl]
        aus["r2"][z] = {n: _lineare_sonde(x, y, teile) for n, x in darstellungen.items()}
        aus["r2"][z]["baeume_auf_roh"] = _baeume(roh, y, teile)
    (ORDNER / "sonden.json").write_text(json.dumps(aus, indent=1), encoding="utf-8")
    return aus


if __name__ == "__main__":
    print(json.dumps(main(Datentor()), indent=1))
