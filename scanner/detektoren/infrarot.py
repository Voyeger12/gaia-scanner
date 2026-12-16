"""Detektor 1: Infrarot-Überschuss."""

from __future__ import annotations

import logging

import numpy as np
import pandas as pd

from ..physik import empirische_fdr, gespiegelte_fehlalarme, wahrscheinlichkeit_ueber_schwelle, z_werte_gleitend, z_werte_in_farbklassen
from ..sternfarben import ueber_photosphaere
from .infrarot_hintergrund import HINTERGRUND_SPALTEN, ergaenze_hintergrund
from .infrarot_messung import farb_fehler, infrarot_roetung, tmass_ks_sauber, wise_band_sauber, wise_verschmolzen

log = logging.getLogger(__name__)

Z_SPALTEN = ["z_ks_w3", "z_ks_w4", "z_w1_w3", "z_w1_w4"]
AUSGABE = ["source_id", "distanz_pc", "bp_rp", "abs_g", "w1_w3", "z_w1_w3", "w1_w4", "z_w1_w4", "ks_w3", "z_ks_w3", "ks_w4", "z_ks_w4", "ir_basis",
           *HINTERGRUND_SPALTEN, "staerke_sigma", "p_infrarot", "fdr_infrarot", "q_infrarot", "p_wert_infrarot", "ks_w3_ueber_photosphaere",
           "photosphaere_bestaetigt", "wise_verschmolzen", "auf_hauptreihe", "ruwe", "l", "b"]


def gaia_farbe(df: pd.DataFrame) -> str:
    """Vergleichsgruppe nach der Farbe OHNE Staub (Staub rötet BP−RP, W1−W3 kaum), wenn es sie gibt."""
    return "bp_rp0" if "bp_rp0" in df.columns else "bp_rp"


def vergleichsgruppen(df: pd.DataFrame, konfig: dict) -> list[tuple[str, pd.Series]]:
    """Sterne mit gutem Ks werden über Ks verglichen (unabhängige Messung der Sternoberfläche), die übrigen über W1 – W1 muss dafür
    sauber UND nicht überbelichtet sein. Jede Gruppe bekommt ihre EIGENE Statistik."""
    w1_ok = wise_band_sauber(df, "w1", list(konfig["erlaubte_qualitaet"])) & (df["w1mpro"] > konfig["w1_saettigung_mag"])
    if konfig.get("basis", "w1") != "ks":
        return [("w1", w1_ok)]
    ks_ok = tmass_ks_sauber(df, list(konfig["tmass_erlaubte_qualitaet"]), float(konfig["ks_saettigung_mag"]))
    return [("ks", ks_ok), ("w1", w1_ok & ~ks_ok)]


def bewerte_infrarotfarben(df: pd.DataFrame, konfig: dict) -> pd.DataFrame:
    """Ergänzt je Bezugsband (Ks, W1) und Band (W3, W4): die staubfreie Farbe in mag, ihr z-Wert gegen gleichfarbige Sterne und dessen
    Nenner _sigma_… in mag. Nicht bewertete Sterne: NaN."""
    ergebnis = df.copy()
    start = {"w1": ergebnis["w1mpro"],
             "ks": pd.to_numeric(ergebnis["ks_m"], errors="coerce") if "ks_m" in ergebnis.columns else pd.Series(np.nan, index=ergebnis.index)}
    # Staub im Infrarot: Rötung E(Ks−W3) = A_Ks − A_W3, mit A_V = 2,8 · E aus der Karte (Edenhofer et al. 2024)
    roetung = infrarot_roetung(ergebnis.get("staub_e"), konfig, len(ergebnis))
    roetung_sigma = infrarot_roetung(ergebnis.get("staub_e_sigma"), konfig, len(ergebnis))   # gleiche Faktoren, für σ_E
    for nah_ir in ("w1", "ks"):
        for band in ("w3", "w4"):
            ergebnis[f"{nah_ir}_{band}"] = start[nah_ir] - ergebnis[f"{band}mpro"] - roetung[f"{nah_ir}_{band}"]
            ergebnis[f"z_{nah_ir}_{band}"] = np.nan
            ergebnis[f"_sigma_{nah_ir}_{band}"] = np.nan
    min_sterne = int(konfig["min_sterne_pro_bin"])
    for nah_ir, gruppe in vergleichsgruppen(df, konfig):
        for band in ("w3", "w4"):
            name = f"{nah_ir}_{band}"
            maske = gruppe & wise_band_sauber(df, band, list(konfig["erlaubte_qualitaet"]))
            if maske.sum() < min_sterne:
                log.info("Zu wenige saubere %s/%s-Messungen für eine Statistik.", nah_ir.upper(), band.upper())
                continue
            farbe, wert = ergebnis.loc[maske, gaia_farbe(df)], ergebnis.loc[maske, name]
            if konfig.get("methode", "klassen") == "gleitend":
                fehler = np.hypot(farb_fehler(ergebnis.loc[maske], nah_ir, band), roetung_sigma[name][maske.to_numpy()])
                sigma = pd.Series(np.nan, index=ergebnis.index[maske])
                ergebnis.loc[maske, f"z_{name}"] = z_werte_gleitend(farbe, wert, fehler, int(konfig["fenster_sterne"]), min_sterne, sigma_aus=sigma)
                ergebnis.loc[maske, f"_sigma_{name}"] = sigma
            else:
                ergebnis.loc[maske, f"z_{name}"] = z_werte_in_farbklassen(farbe, wert, konfig["farb_bin_breite"], min_sterne)
    return ergebnis


def fehlentdeckung(ergebnis: pd.DataFrame, konfig: dict) -> tuple[dict, dict]:
    """Fehlentdeckungsrate je Stern (Efron 2004). Nullverteilung = gespiegelte Seite: das stärkste DEFIZIT, denn Infrarot-Defizite gibt es
    physikalisch kaum. Verglichen wird in derselben Auswahl, aus der die Treffer stammen: Werden verschmolzene Quellen nicht gemeldet,
    zählen sie auch hier nicht mit (gemessen 16.12.2026: 276 gespiegelte Sterne mit ihnen, 131 ohne sie).
    Rückgabe: (empirische_fdr über alle Sterne, Angaben für den Bericht)."""
    z = ergebnis[Z_SPALTEN].to_numpy(float)
    if konfig.get("verschmolzene_ausschliessen", False):
        z[wise_verschmolzen(ergebnis, konfig).to_numpy(bool)] = np.nan
    bewertet = np.isfinite(z).any(axis=1)
    hoch = np.where(bewertet, np.max(np.where(np.isfinite(z), z, -np.inf), axis=1), np.nan)
    tief = np.where(bewertet, -np.min(np.where(np.isfinite(z), z, np.inf), axis=1), np.nan)
    return empirische_fdr(hoch, tief, konfig["sigma_schwelle"]), {
        "gespiegelt": gespiegelte_fehlalarme(z[bewertet], konfig["sigma_schwelle"]), "bewertet": int(bewertet.sum()), "methode": "efron_lfdr"}


def finde_infrarot_ueberschuss(df: pd.DataFrame, konfig: dict) -> pd.DataFrame:
    """Sterne, die im mittleren Infrarot heller leuchten als erwartet.

    Idee (wie bei Project Hephaistos): Eine Dyson-Sphäre schluckt Sternlicht und
    gibt es als Wärme (~300 K) wieder ab -> zusätzliche Strahlung bei 12 µm (W3)
    und 22 µm (W4). Wir vergleichen die Farben Ks-W3 und Ks-W4 mit Sternen
    gleicher optischer Farbe.

    Natürliche Erklärungen: Staubscheiben junger Sterne, Trümmerscheiben,
    Hintergrundgalaxien im selben Bildpunkt, Messartefakte.
    """
    ergebnis = bewerte_infrarotfarben(df, konfig)
    schwelle = konfig["sigma_schwelle"]
    ergebnis["staerke_sigma"] = ergebnis[Z_SPALTEN].max(axis=1)
    fdr, bericht = fehlentdeckung(ergebnis, konfig)
    treffer = (ergebnis["staerke_sigma"] > schwelle).to_numpy()
    kandidaten = ergebnis[treffer].copy()
    for spalte, wert in (("fdr_infrarot", "lfdr"), ("q_infrarot", "q"), ("p_wert_infrarot", "p")):
        kandidaten[spalte] = fdr[wert][treffer]
    # Besonders interessant: normale Hauptreihensterne (keine Riesen, keine Weißen Zwerge)
    kandidaten["auf_hauptreihe"] = (~kandidaten["ist_weisser_zwerg"]) & (kandidaten["hr_z"].abs() < 3)
    kandidaten["ir_basis"] = np.where(kandidaten[["z_ks_w3", "z_ks_w4"]].notna().any(axis=1), "Ks", "W1")
    # Sicherheit je Treffer: Wahrscheinlichkeit, dass der WAHRE Überschuss über der Schwelle liegt
    kandidaten["p_infrarot"] = wahrscheinlichkeit_ueber_schwelle(kandidaten["staerke_sigma"], schwelle)
    # Unabhängige Gegenprobe: Überschuss über die Photosphäre laut Farbtabelle von Pecaut & Mamajek (2013)
    kandidaten["ks_w3_ueber_photosphaere"], kandidaten["photosphaere_bestaetigt"] = ueber_photosphaere(
        kandidaten["ks_w3"], kandidaten[gaia_farbe(df)], farb_fehler(kandidaten, "ks", "w3"), "w3")
    kandidaten["wise_verschmolzen"] = wise_verschmolzen(kandidaten, konfig)
    if konfig.get("verschmolzene_ausschliessen", False):
        kandidaten = kandidaten[~kandidaten["wise_verschmolzen"]].copy()
    hintergrund_erwartet = ergaenze_hintergrund(kandidaten, ergebnis, konfig, schwelle)
    tabelle = kandidaten[AUSGABE].sort_values("staerke_sigma", ascending=False)
    # Erwartete Fehlalarme: Summe der lokalen fdr der gemeldeten Treffer (Efron); „gespiegelt“ ist die einfache Zählung zum Vergleich
    tabelle.attrs["fehlalarme"] = {"erwartet": float(round(np.nansum(tabelle["fdr_infrarot"]), 1)), **bericht, **hintergrund_erwartet}
    return tabelle
