"""Detektor 1: Infrarot-Überschuss."""

from __future__ import annotations

import logging

from typing import Callable

import numpy as np
import pandas as pd

from ..physik import empirische_fdr, gespiegelte_fehlalarme, wahrscheinlichkeit_ueber_schwelle, z_werte_gleitend, z_werte_in_farbklassen

log = logging.getLogger(__name__)


# Position des jeweiligen WISE-Bandes in den 4-Zeichen-Codes ph_qual / cc_flags
WISE_BAND_INDEX = {"w1": 0, "w2": 1, "w3": 2, "w4": 3}


def _je_code(spalte: pd.Series, erfuellt: Callable[[str], bool]) -> np.ndarray:
    """Bedingung für jeden Stern – geprüft wird jeder vorkommende Code nur einmal (Millionen Sterne, aber wenige hundert Codes).

    Das Ergebnis sind ausdrücklich Wahrheitswerte: pandas gibt bei einer ganz leeren Textspalte sonst Text zurück, und das & scheitert –
    der Infrarot-Detektor fiel dann für Kacheln ohne WISE-Werte stillschweigend aus."""
    nummer, codes = pd.factorize(spalte)
    ergebnis = np.array([isinstance(c, str) and erfuellt(c) for c in codes] + [False], dtype=bool)      # letzter Platz: ohne Code (−1)
    return ergebnis[nummer]


def wise_band_sauber(df: pd.DataFrame, band: str, erlaubte_qualitaet: list[str]) -> pd.Series:
    """True, wenn die WISE-Messung im Band gültig, gut (A/B) und artefaktfrei ist."""
    i = WISE_BAND_INDEX[band]
    qualitaet_ok = _je_code(df["ph_qual"], lambda c: len(c) == 4 and c[i] in erlaubte_qualitaet)
    flags_ok = _je_code(df["cc_flags"], lambda c: len(c) == 4 and c[i] == "0")
    wert_ok = df[f"{band}mpro"].notna().to_numpy(dtype=bool)
    return pd.Series(qualitaet_ok & flags_ok & wert_ok, index=df.index)


# ------------------------------------------------------------------ Detektoren
def tmass_ks_sauber(df: pd.DataFrame, erlaubte_qualitaet: list[str], saettigung_mag: float) -> pd.Series:
    """True, wenn das 2MASS-Ks gemessen, gut (A/B) und nicht überbelichtet ist."""
    if "ks_m" not in df.columns or "tmass_ph_qual" not in df.columns:
        return pd.Series(False, index=df.index)
    qual = _je_code(df["tmass_ph_qual"], lambda c: len(c) == 3 and c[2] in erlaubte_qualitaet)
    ks = pd.to_numeric(df["ks_m"], errors="coerce")
    return pd.Series(qual & ks.notna().to_numpy(dtype=bool) & (ks > saettigung_mag).to_numpy(dtype=bool), index=df.index)


FEHLER_SPALTE = {"w1": "w1mpro_error", "w3": "w3mpro_error", "w4": "w4mpro_error", "ks": "ks_msigcom"}


def farb_fehler(df: pd.DataFrame, nah_ir: str, band: str) -> pd.Series:
    """Messfehler einer Farbe wie Ks − W3 (mag): beide Fehler quadratisch addiert. Fehlt einer: NaN."""
    def fehler(b):
        s = FEHLER_SPALTE[b]
        return pd.to_numeric(df[s], errors="coerce") if s in df.columns else pd.Series(np.nan, index=df.index)
    return np.sqrt(fehler(nah_ir) ** 2 + fehler(band) ** 2)


def infrarot_roetung(staub_e, konfig: dict, n: int) -> dict[str, np.ndarray]:
    """Rötung der vier Infrarot-Farben (mag) aus der Staubmenge E der Karte: E(X−Y) = A_X − A_Y.
    A_λ/A_V nach Wang & Chen (2019, Tab. 3); W4 ohne veröffentlichten Wert -> 0. Ohne E (keine Karte): 0."""
    e = np.zeros(n) if staub_e is None else np.nan_to_num(pd.to_numeric(pd.Series(staub_e), errors="coerce").to_numpy(float))
    av = e * float(konfig.get("av_je_e", 2.8)) if konfig.get("staub_korrektur", True) else np.zeros(n)
    a = {"ks": float(konfig.get("a_ks_je_av", 0.078)), "w1": float(konfig.get("a_w1_je_av", 0.039)),
         "w3": float(konfig.get("a_w3_je_av", 0.040))}
    return {f"{x}_{y}": (av * (a[x] - a[y]) if y in a else np.zeros(n)) for x in ("w1", "ks") for y in ("w3", "w4")}


def finde_infrarot_ueberschuss(df: pd.DataFrame, konfig: dict) -> pd.DataFrame:
    """Sterne, die im mittleren Infrarot heller leuchten als erwartet.

    Idee (wie bei Project Hephaistos): Eine Dyson-Sphäre schluckt Sternlicht und
    gibt es als Wärme (~300 K) wieder ab -> zusätzliche Strahlung bei 12 µm (W3)
    und 22 µm (W4). Wir vergleichen die Farben W1-W3 und W1-W4 mit Sternen
    gleicher optischer Farbe.

    Natürliche Erklärungen: Staubscheiben junger Sterne, Trümmerscheiben,
    Hintergrundgalaxien im selben Bildpunkt, Messartefakte.
    """
    erlaubt = list(konfig["erlaubte_qualitaet"])
    # W1 muss sauber UND nicht überbelichtet sein
    w1_ok = wise_band_sauber(df, "w1", erlaubt) & (df["w1mpro"] > konfig["w1_saettigung_mag"])
    ks_ok = (tmass_ks_sauber(df, list(konfig.get("tmass_erlaubte_qualitaet", ["A", "B"])), float(konfig.get("ks_saettigung_mag", 4.5)))
             if konfig.get("basis", "w1") == "ks" else pd.Series(False, index=df.index))
    ergebnis = df.copy()
    ks = pd.to_numeric(ergebnis["ks_m"], errors="coerce") if "ks_m" in ergebnis.columns else pd.Series(np.nan, index=ergebnis.index)
    # Staub im Infrarot (Wang & Chen 2019, ApJ 877, 116, Tab. 3): A_λ/A_V für Ks 0,078, W1 0,039, W3 0,040; A_V aus
    # der Karte (A_V ≈ 2,8 · E, Edenhofer et al. 2024). Rötung E(Ks−W3) = A_Ks − A_W3. Für W4 gibt es dort keinen
    # Wert -> unkorrigiert (bei unseren Entfernungen ohnehin < 0,01 mag).
    roetung = infrarot_roetung(ergebnis.get("staub_e"), konfig, len(ergebnis))
    roetung_sigma = infrarot_roetung(ergebnis.get("staub_e_sigma"), konfig, len(ergebnis))   # gleiche Faktoren, für σ_E
    for nah_ir in ("w1", "ks"):
        start = ergebnis["w1mpro"] if nah_ir == "w1" else ks
        for band in ("w3", "w4"):
            ergebnis[f"{nah_ir}_{band}"] = start - ergebnis[f"{band}mpro"] - roetung[f"{nah_ir}_{band}"]
            ergebnis[f"z_{nah_ir}_{band}"] = np.nan
            ergebnis[f"_sigma_{nah_ir}_{band}"] = np.nan

    # Vergleichsgruppe nach der Farbe OHNE Staub (Staub rötet BP−RP, W1−W3 kaum).
    # Sterne mit gutem Ks werden über Ks verglichen (unabhängige Messung der Sternoberfläche),
    # die übrigen über W1 – jede Gruppe mit EIGENER Statistik.
    gaia_farbe = "bp_rp0" if "bp_rp0" in ergebnis.columns else "bp_rp"
    gleitend = konfig.get("methode", "klassen") == "gleitend"
    for nah_ir, gruppe in (("ks", ks_ok), ("w1", w1_ok & ~ks_ok)):
        for band in ("w3", "w4"):
            maske = gruppe & wise_band_sauber(df, band, erlaubt)
            if maske.sum() < konfig["min_sterne_pro_bin"]:
                if nah_ir == "w1" or konfig.get("basis") == "ks":
                    log.info("Zu wenige saubere %s/%s-Messungen für eine Statistik.", nah_ir.upper(), band.upper())
                continue
            if gleitend:
                sigma = pd.Series(np.nan, index=ergebnis.index[maske])
                ergebnis.loc[maske, f"z_{nah_ir}_{band}"] = z_werte_gleitend(
                    ergebnis.loc[maske, gaia_farbe], ergebnis.loc[maske, f"{nah_ir}_{band}"],
                    np.hypot(farb_fehler(ergebnis.loc[maske], nah_ir, band),
                             roetung_sigma[f"{nah_ir}_{band}"][maske.to_numpy()]), int(konfig.get("fenster_sterne", 401)),
                    int(konfig["min_sterne_pro_bin"]), sigma_aus=sigma)
                ergebnis.loc[maske, f"_sigma_{nah_ir}_{band}"] = sigma
            else:
                ergebnis.loc[maske, f"z_{nah_ir}_{band}"] = z_werte_in_farbklassen(
                    ergebnis.loc[maske, gaia_farbe], ergebnis.loc[maske, f"{nah_ir}_{band}"],
                    konfig["farb_bin_breite"], konfig["min_sterne_pro_bin"],
                )

    schwelle = konfig["sigma_schwelle"]
    z_spalten = ["z_ks_w3", "z_ks_w4", "z_w1_w3", "z_w1_w4"]
    staerke = ergebnis[z_spalten].max(axis=1)
    kandidaten = ergebnis[staerke > schwelle].copy()
    # Besonders interessant: normale Hauptreihensterne (keine Riesen, keine Weißen Zwerge)
    kandidaten["auf_hauptreihe"] = (~kandidaten["ist_weisser_zwerg"]) & (kandidaten["hr_z"].abs() < 3)
    kandidaten["staerke_sigma"] = kandidaten[z_spalten].max(axis=1)
    kandidaten["ir_basis"] = np.where(kandidaten[["z_ks_w3", "z_ks_w4"]].notna().any(axis=1), "Ks", "W1")
    # Sicherheit je Treffer: Wahrscheinlichkeit, dass der WAHRE Überschuss über der Schwelle liegt
    kandidaten["p_infrarot"] = wahrscheinlichkeit_ueber_schwelle(kandidaten["staerke_sigma"], schwelle)
    kandidaten["wise_verschmolzen"] = wise_verschmolzen(kandidaten, konfig)
    # Unabhängige Gegenprobe: Überschuss über die Photosphäre laut Farbtabelle von Pecaut & Mamajek (2013)
    # (nur B9V–K5V – für M-Zwerge hat die Tabelle keine W3-Werte -> NaN)
    from ..sternfarben import ueber_photosphaere
    ueber, bestaetigt = ueber_photosphaere(kandidaten["ks_w3"], kandidaten[gaia_farbe],
                                           farb_fehler(kandidaten, "ks", "w3"), "w3")
    kandidaten["ks_w3_ueber_photosphaere"] = ueber
    kandidaten["photosphaere_bestaetigt"] = bestaetigt
    # Fehlentdeckungsrate je Treffer (Efron 2004): Nullverteilung = gespiegelte Seite (stärkstes DEFIZIT). Verglichen wird in
    # derselben Auswahl, aus der die Treffer stammen: Werden verschmolzene Quellen nicht gemeldet, zählen sie auch hier nicht mit
    # (gemessen 16.12.2026: 276 gespiegelte Sterne mit ihnen, 131 ohne sie).
    z_alle = ergebnis[z_spalten].to_numpy(float)
    if konfig.get("verschmolzene_ausschliessen", False):
        z_alle[wise_verschmolzen(ergebnis, konfig).to_numpy(bool)] = np.nan
    bewertet = np.isfinite(z_alle).any(axis=1)
    hoch = np.where(bewertet, np.nanmax(np.where(np.isfinite(z_alle), z_alle, -np.inf), axis=1), np.nan)
    tief = np.where(bewertet, -np.nanmin(np.where(np.isfinite(z_alle), z_alle, np.inf), axis=1), np.nan)
    fdr = empirische_fdr(hoch, tief, schwelle)
    zeile = pd.Series(np.arange(len(ergebnis)), index=ergebnis.index)
    kandidaten["fdr_infrarot"] = fdr["lfdr"][zeile.loc[kandidaten.index].to_numpy()]
    kandidaten["q_infrarot"] = fdr["q"][zeile.loc[kandidaten.index].to_numpy()]
    kandidaten["p_wert_infrarot"] = fdr["p"][zeile.loc[kandidaten.index].to_numpy()]
    if konfig.get("verschmolzene_ausschliessen", False):
        kandidaten = kandidaten[~kandidaten["wise_verschmolzen"]].copy()
    hintergrund_erwartet = _hintergrund(kandidaten, ergebnis, konfig, schwelle)
    spalten = ["source_id", "distanz_pc", "bp_rp", "abs_g", "w1_w3", "z_w1_w3", "w1_w4", "z_w1_w4",
               "ks_w3", "z_ks_w3", "ks_w4", "z_ks_w4", "ir_basis", *HINTERGRUND_SPALTEN,
               "staerke_sigma", "p_infrarot", "fdr_infrarot", "q_infrarot", "p_wert_infrarot", "ks_w3_ueber_photosphaere", "photosphaere_bestaetigt",
               "wise_verschmolzen", "auf_hauptreihe", "ruwe", "l", "b"]
    ergebnis_tabelle = kandidaten[spalten].sort_values("staerke_sigma", ascending=False)
    # Erwartete Fehlalarme: Summe der lokalen fdr der gemeldeten Treffer (Efron); zum Vergleich die einfache
    # Zählung der gespiegelten Seite (Infrarot-DEFIZITE gibt es physikalisch kaum -> Rauschen)
    ergebnis_tabelle.attrs["fehlalarme"] = {"erwartet": float(round(np.nansum(ergebnis_tabelle["fdr_infrarot"]), 1)),
                                            "gespiegelt": gespiegelte_fehlalarme(z_alle[bewertet], schwelle),
                                            "bewertet": int(bewertet.sum()), "methode": "efron_lfdr", **hintergrund_erwartet}
    return ergebnis_tabelle


# ueberschuss_mag: um so viel heller als erwartet; p_hintergrund: Zufall für diesen einen Stern; hintergrund_faelle /
# hintergrund_treffer: so viele mindestens so starke Treffer sind durch Zufall zu erwarten / gibt es; wise_versatz_rang
HINTERGRUND_SPALTEN = ["ueberschuss_mag", "p_hintergrund", "hintergrund_faelle", "hintergrund_treffer", "wise_versatz_rang"]


def _hintergrund(kandidaten: pd.DataFrame, alle: pd.DataFrame, konfig: dict, schwelle: float) -> dict:
    """Ergänzt die Treffer um HINTERGRUND_SPALTEN (scanner/hintergrund.py). Rückgabe für den Bericht: erwartete Zufallstreffer
    mit 1-σ-Fehler, davon in der Milchstraßenebene (|b| < 10°). Nur für die gleitende Methode (kennt die Streuung in mag).

    Jeder Stern wird in seinem Band mit dem größten z gezählt, wie beim Treffer selbst. Über W4 kommen Galaxien dazu, die W3
    allein nicht über die Schwelle hebt; gezählt wird darum je Stern das Band, in dem die Zufallszahl größer ist."""
    from .. import hintergrund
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
        hier = np.array([paare[i][1] == band for i in bestes], dtype=bool)
        if not hier.any():
            continue
        k = kandidaten[hier]
        x, _ = ueberschuss(k, band)
        kandidaten.loc[k.index, "ueberschuss_mag"] = x
        kandidaten.loc[k.index, "p_hintergrund"] = hintergrund.zufall(band, k[f"{band}mpro"].to_numpy(float) + x, x, k["l"].to_numpy(float), k["b"].to_numpy(float))
        # Verglichen wird innerhalb des Bandes, das den Treffer trägt: erwartet und gefunden ab derselben Stärke
        stufen = np.quantile(x, np.linspace(0, 1, min(len(x), 40)))                # 40 Stützstellen, dazwischen linear in log10
        faelle = hintergrund.erwartete_faelle(band, m, s, lo, br, schwelle, stufen)
        kandidaten.loc[k.index, "hintergrund_faelle"] = 10.0 ** np.interp(x, stufen, np.log10(np.maximum(faelle, 1e-12)))
        kandidaten.loc[k.index, "hintergrund_treffer"] = [float(np.sum(x >= w)) for w in x]
    return {"hintergrund_erwartet": round(summe["alle"], 1), "hintergrund_ebene": round(summe["ebene"], 1),
            # Zufall der Zahl selbst (Poisson) und Unsicherheit der Galaxien-Zählung
            "hintergrund_fehler": round(float(np.sqrt(summe["alle"] + summe["quadrat"])), 1)}


def wise_verschmolzen(df: pd.DataFrame, konfig: dict) -> pd.Series:
    """Liegt im WISE-Bildpunkt (6–12″) mehr als ein Gaia-Stern oder eine ausgedehnte Quelle? Dann kann das
    Infrarot-Licht von einem Nachbarn oder einer Hintergrundgalaxie stammen.
    wise_mates: weitere Gaia-Sterne an derselben WISE-Quelle; wise_abstand: Abstand der Zuordnung (″);
    ext_flag > 0: in 2MASS/WISE ausgedehnt."""
    def spalte(name):
        return pd.to_numeric(df[name], errors="coerce") if name in df.columns else pd.Series(np.nan, index=df.index)
    max_abstand = float(konfig.get("wise_max_abstand_bogensek", 1.0))
    # nächster anderer Stern im Nahinfrarot (2MASS) noch im WISE-Bildpunkt -> sein Licht ist mit drin
    nachbar = spalte("ir_nachbar_abstand") < float(konfig.get("nachbar_min_bogensek", 0.0))
    return (nachbar | (spalte("wise_mates") > 0) | (spalte("wise_abstand") > max_abstand) | (spalte("ext_flag") > 0)).fillna(False).astype(bool)
