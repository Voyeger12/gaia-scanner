"""Wie viele Infrarot-Treffer stammen von Hintergrundgalaxien, die zufällig hinter einem Stern stehen? (Rechnung: scanner/hintergrund.py)"""

from __future__ import annotations

import numpy as np
import pandas as pd

from .. import hintergrund
from .infrarot_messung import wise_verschmolzen

# ueberschuss_mag: um so viel heller als erwartet; p_hintergrund: Zufall für diesen einen Stern; hintergrund_faelle /
# hintergrund_treffer: so viele mindestens so starke Treffer sind durch Zufall zu erwarten / gibt es; wise_versatz_rang
HINTERGRUND_SPALTEN = ["ueberschuss_mag", "p_hintergrund", "hintergrund_faelle", "hintergrund_treffer", "wise_versatz_rang"]


def stuetzstellen(x: np.ndarray) -> np.ndarray:
    """Überschüsse, für die die erwartete Zahl ausgerechnet wird; dazwischen linear in log10. Halb nach der Verteilung der Treffer, halb
    gleichmäßig: Nur nach der Verteilung lagen bei den wenigen sehr starken Treffern bis zu 9 % Fehler, so höchstens 0,2 %."""
    return np.unique(np.r_[np.quantile(x, np.linspace(0, 1, min(len(x), 40))), np.linspace(x.min(), x.max(), 40)])


def ergaenze_hintergrund(kandidaten: pd.DataFrame, alle: pd.DataFrame, konfig: dict, schwelle: float) -> dict:
    """Ergänzt die Treffer um HINTERGRUND_SPALTEN (scanner/hintergrund.py). Rückgabe für den Bericht: erwartete Zufallstreffer
    mit 1-σ-Fehler, davon in der Milchstraßenebene (|b| < 10°). Nur für die gleitende Methode (kennt die Streuung in mag).

    Jeder Stern wird in seinem Band mit dem größten z gezählt, wie beim Treffer selbst. Über W4 kommen Galaxien dazu, die W3
    allein nicht über die Schwelle hebt; gezählt wird darum je Stern das Band, in dem die Zufallszahl größer ist."""
    for s in HINTERGRUND_SPALTEN:
        kandidaten[s] = np.nan
    if schwelle <= 0:                      # literatur.infrarot_bewertung fragt so den z-Wert ALLER Sterne ab – keine echten Treffer
        return {}
    paare = [(n, b) for n in ("ks", "w1") for b in ("w3", "w4")]
    if not {"l", "b"} <= set(alle.columns) or not any(alle[f"_sigma_{n}_{b}"].notna().any() for n, b in paare):
        return {}
    if "wise_abstand" in alle.columns:
        rang = pd.Series(hintergrund.versatz_rang(alle["wise_abstand"], alle["w1mpro"]), index=alle.index)
        kandidaten["wise_versatz_rang"] = rang.loc[kandidaten.index]
    geprueft = alle[~wise_verschmolzen(alle, konfig)] if konfig.get("verschmolzene_ausschliessen", False) else alle
    geprueft = geprueft[geprueft["_schwach_w3"].isna() & geprueft["_schwach_w4"].isna()]
    l_grad, b_grad = geprueft["l"].to_numpy(float), geprueft["b"].to_numpy(float)

    def ueberschuss(df: pd.DataFrame, band: str) -> tuple[np.ndarray, np.ndarray]:
        """(Überschuss in mag, Streuung in mag) je Stern: über Ks, sonst über W1 – jeder Stern gehört zu genau einer Gruppe."""
        x = {n: (df[f"z_{n}_{band}"] * df[f"_sigma_{n}_{band}"]) for n in ("ks", "w1")}
        return x["ks"].fillna(x["w1"]).to_numpy(float), df[f"_sigma_ks_{band}"].fillna(df[f"_sigma_w1_{band}"]).to_numpy(float)

    # Erwartete Zahl je Stern und Band an der Meldeschwelle -> welches Band zählt, und die Summe
    stern = {}
    for band in ("w3", "w4"):
        x, sigma = ueberschuss(geprueft, band)
        stern[band] = (geprueft[f"{band}mpro"].to_numpy(float) + x, sigma)        # Helligkeit OHNE Überschuss, Streuung
    zahl = {b: np.nan_to_num(hintergrund.zufall(b, m, schwelle * s, l_grad, b_grad)) for b, (m, s) in stern.items()}
    in_w4 = zahl["w4"] > zahl["w3"]
    summe = {"alle": 0.0, "ebene": 0.0, "quadrat": 0.0}
    z = kandidaten[[f"z_{n}_{b}" for n, b in paare]].to_numpy(float)
    bestes = np.argmax(np.where(np.isfinite(z), z, -np.inf), axis=1) if len(kandidaten) else np.zeros(0, int)
    for band, dort in (("w3", ~in_w4), ("w4", in_w4)):
        m, s = (v[dort] for v in stern[band])
        lo, br = l_grad[dort], b_grad[dort]
        nah = np.abs(br) < hintergrund.EBENE_GRAD
        n_alle, n_ebene = (float(hintergrund.erwartete_faelle(band, m[w], s[w], lo[w], br[w], schwelle, [0.0])[0]) for w in (np.ones(len(m), bool), nah))
        summe = {"alle": summe["alle"] + n_alle, "ebene": summe["ebene"] + n_ebene, "quadrat": summe["quadrat"]
                 + ((n_alle - n_ebene) * hintergrund.unsicherheit(band)) ** 2}
        if nah.any():                       # Ebene: Fehler je Gitterfeld, dann quadratisch addiert (Anteile wie bei der Einzelzahl je Stern)
            je_feld = np.bincount(hintergrund.gitterfeld(lo[nah], br[nah]), weights=zahl[band][dort][nah])
            anteile = je_feld / max(je_feld.sum(), 1e-12)
            summe["quadrat"] += float(np.sum((n_ebene * anteile * hintergrund.unsicherheit("ebene")) ** 2))
        # Verglichen wird innerhalb des Bandes, das den Treffer trägt, und getrennt für die Milchstraßenebene und den übrigen Himmel (in der
        # Ebene gibt es je Stern vielfach mehr fremde Quellen): erwartet und gefunden ab derselben Stärke
        k_nah = kandidaten["b"].abs().to_numpy(float) < hintergrund.EBENE_GRAD
        for gebiet, k_gebiet in ((nah, k_nah), (~nah, ~k_nah)):
            hier = np.array([paare[i][1] == band for i in bestes], dtype=bool) & k_gebiet
            if not hier.any():
                continue
            k = kandidaten[hier]
            x, _ = ueberschuss(k, band)
            kandidaten.loc[k.index, "ueberschuss_mag"] = x
            kandidaten.loc[k.index, "p_hintergrund"] = hintergrund.zufall(band, k[f"{band}mpro"].to_numpy(float) + x, x, k["l"].to_numpy(float), k["b"].to_numpy(float))
            stufen = stuetzstellen(x)
            faelle = hintergrund.erwartete_faelle(band, m[gebiet], s[gebiet], lo[gebiet], br[gebiet], schwelle, stufen)
            kandidaten.loc[k.index, "hintergrund_faelle"] = 10.0 ** np.interp(x, stufen, np.log10(np.maximum(faelle, 1e-12)))
            kandidaten.loc[k.index, "hintergrund_treffer"] = [float(np.sum(x >= w)) for w in x]
    # Schwache Sterne (infrarot_schwach.py): Ihre Zufallszahl zählt auch alle Sterne mit, die WISE gar nicht sieht
    for band in ("w3", "w4"):
        traegt = np.array([paare[i][1] == band for i in bestes], dtype=bool)
        k = kandidaten[traegt & kandidaten[f"_schwach_{band}"].notna().to_numpy(bool)]
        kandidaten.loc[k.index, "hintergrund_faelle"] = k[f"_schwach_{band}"]
        kandidaten.loc[k.index, "hintergrund_treffer"] = k[f"_schwach_{band}_treffer"]
        for gebiet in (k["b"].abs() < hintergrund.EBENE_GRAD, k["b"].abs() >= hintergrund.EBENE_GRAD):
            n = float(k.loc[gebiet, f"_schwach_{band}"].max()) if gebiet.any() else 0.0
            summe["alle"] += n
            summe["ebene"] += n if gebiet.any() and abs(float(k.loc[gebiet, "b"].iloc[0])) < hintergrund.EBENE_GRAD else 0.0
            summe["quadrat"] += (n * hintergrund.unsicherheit(band)) ** 2
    return {"hintergrund_erwartet": round(summe["alle"], 1), "hintergrund_ebene": round(summe["ebene"], 1),
            # Zufall der Zahl selbst (Poisson) und Unsicherheit der Galaxien-Zählung
            "hintergrund_fehler": round(float(np.sqrt(summe["alle"] + summe["quadrat"])), 1)}
