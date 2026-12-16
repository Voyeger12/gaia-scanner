"""Infrarot-Messwerte von WISE und 2MASS: Güte, Messfehler, Staub und Verschmelzung mit Nachbarn."""

from __future__ import annotations

from typing import Callable

import numpy as np
import pandas as pd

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
    A_λ/A_V nach Wang & Chen (2019, Tab. 3), W4 nach Xue et al. (2016). Ohne E (keine Karte): 0."""
    e = np.zeros(n) if staub_e is None else np.nan_to_num(pd.to_numeric(pd.Series(staub_e), errors="coerce").to_numpy(float))
    av = e * float(konfig["av_je_e"]) if konfig.get("staub_korrektur", True) else np.zeros(n)
    a = {"ks": float(konfig["a_ks_je_av"]), "w1": float(konfig["a_w1_je_av"]),
         "w3": float(konfig["a_w3_je_av"]), "w4": float(konfig["a_w4_je_av"])}
    return {f"{x}_{y}": av * (a[x] - a[y]) for x in ("w1", "ks") for y in ("w3", "w4")}


def stoerungen(df: pd.DataFrame, konfig: dict) -> tuple[np.ndarray, np.ndarray]:
    """Zwei Gründe, warum das Infrarot-Licht nicht (nur) vom Stern kommen könnte, je Stern:

    nachbar  im WISE-Bildpunkt (6–12″) steht ein zweiter Stern, oder die WISE-Quelle liegt neben dem Stern (wise_mates: weitere Gaia-Sterne
             an derselben WISE-Quelle; wise_abstand: Abstand der Zuordnung in ″; ir_nachbar_abstand: nächste andere 2MASS-Quelle)
    bild     das Bild passt nicht zu einer Punktquelle (ext_flag > 0: in einem Band χ² > 3, oder in 2MASS ausgedehnt). Das KANN eine Galaxie
             sein, kommt aber auch bei hellen, veränderlichen oder von Staub umgebenen Sternen vor"""
    def spalte(name):
        return pd.to_numeric(df[name], errors="coerce") if name in df.columns else pd.Series(np.nan, index=df.index)
    grenze = np.where(spalte("ks_m") >= float(konfig["nachbar_schwach_ks_mag"]), float(konfig["nachbar_schwach_bogensek"]), float(konfig["nachbar_min_bogensek"]))
    nachbar = (spalte("ir_nachbar_abstand") < grenze) | (spalte("wise_mates") > 0) | (spalte("wise_abstand") > float(konfig["wise_max_abstand_bogensek"]))
    return nachbar.to_numpy(dtype=bool, na_value=False), (spalte("ext_flag") > 0).to_numpy(dtype=bool, na_value=False)


def wise_verschmolzen(df: pd.DataFrame, konfig: dict) -> pd.Series:
    """Irgendeine Störung? Solche Sterne sind weder Vergleichssterne noch belegte Treffer."""
    nachbar, bild = stoerungen(df, konfig)
    return pd.Series(nachbar | bild, index=df.index)
