"""Detektoren für auffällige Sterne.

Jeder Detektor ist eine eigenständige Funktion:
    Eingabe:  aufbereitete Sterntabelle + eigener Konfig-Abschnitt
    Ausgabe:  Tabelle der Kandidaten (leere Tabelle, wenn nichts gefunden)
Fällt ein Detektor aus (z. B. weil WISE-Daten fehlen), laufen die anderen weiter.

WICHTIG zur Einordnung: Ein Treffer heißt "ungewöhnlich, genauer ansehen" –
NICHT "unerklärlich". Für fast alle Treffer gibt es natürliche Erklärungen.
"""

from __future__ import annotations

import logging
from typing import Any

import numpy as np
import pandas as pd

from .physik import (absolute_helligkeit, bewegung_aus_ziehungen, distanz_pc, empirische_fdr, entfernung_posterior,
                     erwartete_nachbarn, farbguete_c_stern, galaktisch_kartesisch, geschwindigkeit_lsr, gespiegelte_fehlalarme, hoehe_ueber_hauptreihe, nachbarn_im_diagramm, normal_verteilung,
                     p_scheibenstern, poisson_unter, populations_wahrscheinlichkeit_quer, raumgeschwindigkeit_galaktisch,
                     robuste_schwelle_je_klasse, staub_entlang, tangentialgeschwindigkeit, tempo_gegen_lsr,
                     wahrscheinlichkeit_ueber_schwelle, wirksame_parallaxe, z_werte_gleitend, z_werte_in_farbklassen, ziehe_entfernungen,
                     ziehe_messwerte)

log = logging.getLogger(__name__)

# Position des jeweiligen WISE-Bandes in den 4-Zeichen-Codes ph_qual / cc_flags
WISE_BAND_INDEX = {"w1": 0, "w2": 1, "w3": 2, "w4": 3}


# ------------------------------------------------------------------ Vorbereitung
def ist_unzuverlaessig(df: pd.DataFrame, min_vertrauen: float) -> pd.Series:
    """True für Sterne, deren Messung laut Vertrauenswert (fidelity) nicht glaubwürdig ist.

    Typisch: In übervollen Himmelsgegenden verschwimmen Sterne, die Parallaxe wird falsch und
    ein ferner Stern wirkt nah. Ohne Wert (noch nicht nachgetragen, DR4) gilt: nicht verdächtig.
    """
    if "fidelity" not in df.columns:
        return pd.Series(False, index=df.index)
    return pd.to_numeric(df["fidelity"], errors="coerce").astype(float) < float(min_vertrauen)


def korrigierte_parallaxe(df: pd.DataFrame, nullpunkt_mas: float = 0.0) -> pd.Series:
    """Parallaxe minus Nullpunkt. Steht der Nullpunkt je Stern in der Tabelle (Katalog), gilt der."""
    if "parallaxe_nullpunkt" in df.columns:
        np_wert = pd.to_numeric(df["parallaxe_nullpunkt"], errors="coerce").astype(float).fillna(nullpunkt_mas)
    else:
        np_wert = float(nullpunkt_mas)
    return df["parallax"].astype(float) - np_wert


def parallaxenfehler(df: pd.DataFrame) -> pd.Series:
    """Wahrer Parallaxenfehler je Stern (mas): der angegebene mal dem gemessenen Faktor (bereite_vor), sonst der angegebene."""
    name = "parallax_error_echt" if "parallax_error_echt" in df.columns else "parallax_error"
    return pd.to_numeric(df[name], errors="coerce").astype(float)


def staub_aus_karte(df: pd.DataFrame, konfig_hr: dict) -> tuple[pd.Series, pd.Series] | None:
    """(A_G, E(BP−RP)) aus der 3D-Staubkarte (staubkarte.py) – oder None, wenn keine Karte da ist."""
    from . import staubkarte
    pfad = konfig_hr.get("staubkarte")
    karte = staubkarte.lade(str(pfad)) if pfad and konfig_hr.get("staub_quelle", "gspphot") == "karte" else None
    if karte is None or not {"l", "b", "distanz_pc"} <= set(df.columns):
        return None
    e = staub_entlang(karte, df["l"], df["b"], df["distanz_pc"])
    if konfig_hr.get("karte_umrechnung", "kurve") == "kurve":
        # Farbabhängig aus der Extinktionskurve der Karte (Zhang, Green & Rix 2023, extinktion.py): erst mit
        # einem mittleren Wert entröten, dann mit der so geschätzten staubfreien Farbe nachschlagen
        from .extinktion import koeffizienten
        farbe = pd.to_numeric(df["bp_rp"], errors="coerce").to_numpy(float)
        _, e_je_e = koeffizienten(farbe - 1.2 * np.nan_to_num(e))
        a_je_e, e_je_e = koeffizienten(farbe - e_je_e * np.nan_to_num(e))
        return pd.Series(e * a_je_e, index=df.index), pd.Series(e * e_je_e, index=df.index)
    return (pd.Series(e * float(konfig_hr.get("karte_a_g_je_e", 2.740)), index=df.index),
            pd.Series(e * float(konfig_hr.get("karte_e_bp_rp_je_e", 1.339)), index=df.index))


def staub_e_aus_karte(df: pd.DataFrame, konfig_hr: dict) -> np.ndarray:
    """Staubmenge E (Einheit der Karte) zwischen Sonne und Stern; NaN ohne Karte oder außerhalb."""
    from . import staubkarte
    pfad = konfig_hr.get("staubkarte")
    karte = staubkarte.lade(str(pfad)) if pfad and konfig_hr.get("staub_quelle", "gspphot") == "karte" else None
    if karte is None or not {"l", "b", "distanz_pc"} <= set(df.columns):
        return np.full(len(df), np.nan)
    return staub_entlang(karte, df["l"], df["b"], df["distanz_pc"])


def staub_sigma_aus_karte(df: pd.DataFrame, konfig_hr: dict) -> np.ndarray:
    """Unsicherheit der Staubmenge E (obere Grenze, siehe staubkarte.erstelle_unsicherheit); 0 ohne Unsicherheits-Karte
    – dann bleibt es beim bisherigen Verhalten (Staub als genau bekannt behandelt)."""
    from . import staubkarte
    pfad = konfig_hr.get("staubkarte_unsicherheit")
    karte = staubkarte.lade(str(pfad)) if pfad and konfig_hr.get("staub_quelle", "gspphot") == "karte" else None
    if karte is None or not {"l", "b", "distanz_pc"} <= set(df.columns):
        return np.zeros(len(df))
    return np.nan_to_num(staub_entlang(karte, df["l"], df["b"], df["distanz_pc"]))


def staub_bereinigt(df: pd.DataFrame, aktiv: bool, konfig_hr: dict | None = None) -> tuple[pd.Series, pd.Series]:
    """(BP−RP, M_G) ohne Staub: Farbe − E(BP−RP), Helligkeit − A_G. Ohne Wert: unverändert.
    Quelle: 3D-Staubkarte (wenn eingestellt und vorhanden), sonst Gaias GSP-Phot-Werte je Stern."""
    farbe, hell = df["bp_rp"].astype(float), df["abs_g"].astype(float)
    if aktiv and konfig_hr is not None:
        karte = staub_aus_karte(df, konfig_hr)
        if karte is not None:
            a_g, e = karte
            return farbe - e.fillna(0.0), hell - a_g.fillna(0.0)
    if not aktiv or "a_g" not in df.columns:
        return farbe, hell
    a_g = pd.to_numeric(df["a_g"], errors="coerce").astype(float).fillna(0.0)
    e = pd.to_numeric(df.get("e_bp_rp"), errors="coerce").astype(float).fillna(0.0)
    return farbe - e, hell - a_g


def bereite_vor(df: pd.DataFrame, konfig_hr: dict, nullpunkt_mas: float = 0.0, fehler_faktor: float = 1.0) -> pd.DataFrame:
    """Berechnet abgeleitete Größen, die mehrere Detektoren brauchen.

    nullpunkt_mas: Parallaxen-Nullpunkt (gilt nur, wenn die Tabelle keine eigene Spalte dafür hat).
    fehler_faktor: um so viel größer als angegeben ist der Parallaxenfehler wirklich (config.toml parallaxe_fehler_faktor).
    Neue Spalten bp_rp0 / abs_g0: Farbe und Helligkeit OHNE Staub (siehe staub_bereinigt).
    """
    df = df.copy()
    p = korrigierte_parallaxe(df, nullpunkt_mas)
    if "parallax_error" in df.columns:      # dieselbe Entfernung wie im Katalog: Parallaxe + Vorwissen
        df["parallax_error_echt"] = pd.to_numeric(df["parallax_error"], errors="coerce").astype(float) * float(fehler_faktor)
        p = pd.Series(wirksame_parallaxe(p, df["parallax_error_echt"]), index=df.index)
    df["distanz_pc"] = distanz_pc(p)
    df["abs_g"] = absolute_helligkeit(df["phot_g_mean_mag"], p)
    df["v_tan_kms"] = tangentialgeschwindigkeit(df["pmra"], df["pmdec"], p)
    if not {"x", "y", "z"} <= set(df.columns) and {"l", "b"} <= set(df.columns):
        # Kommandozeile: Die Tabelle kommt direkt aus dem Archiv. Ohne Ort liefen der Verdunkelungs-Test und die Sicherheit der
        # Schnellläufer dort nie (beide brauchen die Blickrichtung)
        df["x"], df["y"], df["z"] = galaktisch_kartesisch(df["l"], df["b"], df["distanz_pc"])
    # 3D-Bewegung (relativ zur Sonne) aus denselben, korrigierten Werten – für den Schnellläufer-Detektor
    df["vx"], df["vy"], df["vz"] = raumgeschwindigkeit_galaktisch(df["ra"], df["dec"], df["pmra"], df["pmdec"],
                                                                  df["radial_velocity"], p)
    df["bp_rp0"], df["abs_g0"] = staub_bereinigt(df, bool(konfig_hr.get("staub_korrektur", False)), konfig_hr)
    # Staubmenge E der 3D-Karte je Stern (für die Infrarot-Farben); ohne Karte: NaN
    df["staub_e"] = staub_e_aus_karte(df, konfig_hr) if konfig_hr.get("staub_korrektur") else np.nan
    df["staub_e_sigma"] = staub_sigma_aus_karte(df, konfig_hr) if konfig_hr.get("staub_korrektur") else 0.0
    df["ist_weisser_zwerg"] = (
        df["abs_g0"] > konfig_hr["wd_steigung"] * df["bp_rp0"] + konfig_hr["wd_achsenabschnitt"]
    ).fillna(False).astype(bool)

    # Abweichung im HR-Diagramm (nur für Nicht-Weiße-Zwerge sinnvoll), ohne Staub verglichen
    normal = ~df["ist_weisser_zwerg"]
    df["hr_z"] = np.nan
    df.loc[normal, "hr_z"] = z_werte_in_farbklassen(
        df.loc[normal, "bp_rp0"], df.loc[normal, "abs_g0"],
        konfig_hr["farb_bin_breite"], konfig_hr["min_sterne_pro_bin"],
    )
    return df


def wise_band_sauber(df: pd.DataFrame, band: str, erlaubte_qualitaet: list[str]) -> pd.Series:
    """True, wenn die WISE-Messung im Band gültig, gut (A/B) und artefaktfrei ist."""
    i = WISE_BAND_INDEX[band]

    def zeichen(code, position):
        return code[position] if isinstance(code, str) and len(code) == 4 else None

    # Ausdrücklich als Wahrheitswerte (nicht .map): pandas gibt bei einer ganz leeren Textspalte sonst Text zurück,
    # und das & scheitert – der Infrarot-Detektor fiel dann für Kacheln ohne WISE-Werte stillschweigend aus
    qualitaet_ok = np.array([zeichen(c, i) in erlaubte_qualitaet for c in df["ph_qual"]], dtype=bool)
    flags_ok = np.array([zeichen(c, i) == "0" for c in df["cc_flags"]], dtype=bool)
    wert_ok = df[f"{band}mpro"].notna().to_numpy(dtype=bool)
    return pd.Series(qualitaet_ok & flags_ok & wert_ok, index=df.index)


# ------------------------------------------------------------------ Detektoren
def tmass_ks_sauber(df: pd.DataFrame, erlaubte_qualitaet: list[str], saettigung_mag: float) -> pd.Series:
    """True, wenn das 2MASS-Ks gemessen, gut (A/B) und nicht überbelichtet ist."""
    if "ks_m" not in df.columns or "tmass_ph_qual" not in df.columns:
        return pd.Series(False, index=df.index)
    qual = np.array([isinstance(c, str) and len(c) == 3 and c[2] in erlaubte_qualitaet for c in df["tmass_ph_qual"]], dtype=bool)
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
    from .sternfarben import ueber_photosphaere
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
    from . import hintergrund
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


# Gaia sieht im Spektrum die Linien BEIDER Sterne: Der Begleiter ist sichtbar, der Stern kein Fall für „unsichtbare Begleiter“
BEIDE_SICHTBAR = ("SB2", "SB2ScanAngleK1", "AstroSpectroSB2", "EclipsingSpectroSB2")
# Nur die Linien EINES Sterns, und sie pendeln hin und her: Bahn aus der Radialgeschwindigkeit
NUR_EINER_SICHTBAR = ("SB1", "SB1ScanAngleK1", "EclipsingSpectroSB1")


def beide_sichtbar(df: pd.DataFrame) -> np.ndarray:
    return df["nss_typ"].isin(BEIDE_SICHTBAR).to_numpy(bool) if "nss_typ" in df.columns else np.zeros(len(df), bool)


def spektroskopische_bahn(df: pd.DataFrame, konfig: dict) -> np.ndarray:
    """Verlässliche Bahn aus der Radialgeschwindigkeit (nur DR4). RUWE sieht diese engen Paare meist nicht.

    Geprüft an Sternen mit mindestens drei unabhängigen APOGEE-Messungen (16.12.2026): Mit Signifikanz > 10 und Periode
    1–200 Tage schwankt die Geschwindigkeit auch dort bei 132 von 136 Sternen (97 %); unter Signifikanz 8 nur bei 30 %, bei
    Sternen ohne Lösung bei 14 %. Längere Perioden lassen sich mit APOGEE nicht prüfen und zählen darum nicht."""
    if not konfig.get("sb1_min_signifikanz") or not {"nss_typ", "nss_signifikanz", "nss_periode"} <= set(df.columns):
        return np.zeros(len(df), bool)
    signifikanz, periode = (pd.to_numeric(df[s], errors="coerce").to_numpy(float) for s in ("nss_signifikanz", "nss_periode"))
    von, bis = (float(x) for x in konfig["sb1_periode_tage"])
    return (df["nss_typ"].isin(NUR_EINER_SICHTBAR).to_numpy(bool) & (signifikanz > float(konfig["sb1_min_signifikanz"]))
            & (periode >= von) & (periode <= bis))


def finde_unsichtbare_begleiter(df: pd.DataFrame, konfig: dict) -> pd.DataFrame:
    """Sterne mit hohem RUWE: Die Bahn 'wackelt' -> vermutlich ein unsichtbarer Begleiter.

    RUWE = Renormalised Unit Weight Error. ~1.0 = Einzelstern, > 1.4 = auffällig.
    Natürliche Erklärungen: Doppelsterne, Braune Zwerge, Riesenplaneten,
    selten: Schwarze Löcher (Gaia BH1–BH3 wurden so gefunden!).
    """
    schwelle = (robuste_schwelle_je_klasse(df["phot_g_mean_mag"], df["ruwe"], float(konfig["helligkeit_bin_mag"]),
                                           float(konfig["sigma"]), float(konfig["schwelle"]), int(konfig["min_sterne_pro_bin"]))
                if konfig.get("je_helligkeit") else np.full(len(df), float(konfig["schwelle"])))
    wackelt = df["ruwe"].to_numpy(float) > schwelle
    # Steht der Stern deutlich ÜBER der Hauptreihe, leuchtet der Begleiter selbst mit (gewöhnlicher Doppelstern).
    # "Unsichtbar" ist er nur, wenn der Stern so hell ist wie ein Einzelstern seiner Farbe.
    farbe = df["bp_rp0"] if "bp_rp0" in df.columns else df["bp_rp"]
    hell = df["abs_g0"] if "abs_g0" in df.columns else df["abs_g"]
    wz = df["ist_weisser_zwerg"] if "ist_weisser_zwerg" in df.columns else None
    hoehe = hoehe_ueber_hauptreihe(farbe, hell, wz)
    grenze = konfig.get("heller_begleiter_mag")
    # Ohne Farbe ist die Lage zur Hauptreihe unbekannt -> „unsichtbar“ lässt sich nicht zeigen, also nicht melden
    sichtbar = ((hoehe < -float(grenze)) | ~np.isfinite(hoehe)) if grenze else np.zeros(len(df), bool)
    # Bildanalyse: Sieht Gaia im Bild zwei Lichtflecken (ipd_frac_multi_peak) oder ein unrundes Bild
    # (ipd_gof_harmonic_amplitude)? Dann "wackelt" die Messung wegen eines AUFGELÖSTEN Nachbarn – kein Begleiter auf
    # einer Bahn (Lindegren et al. 2021; Fabricius et al. 2021).
    doppelbild = ruwe_doppelbild(df, konfig)
    # DR4: Passt eine Doppelstern-Lösung, übernimmt Gaia deren Astrometrie und lässt RUWE leer. Das ist ein stärkerer
    # Hinweis als RUWE selbst – ohne diese Zeile fiele in der Testkachel gut ein Drittel der DR3-Wackler still weg.
    bahn = (df["astrometry_origin"].astype("string").str.startswith("nss_").fillna(False).to_numpy(bool)
            if "astrometry_origin" in df.columns else np.zeros(len(df), bool))
    sichtbar = sichtbar | beide_sichtbar(df)
    bahn = bahn | spektroskopische_bahn(df, konfig)
    auswahl = ((wackelt & ~doppelbild) | bahn) & ~sichtbar
    # Fehlentdeckungsrate je Treffer (Efron 2004): Prüfgröße = Überschuss über den Median der Helligkeitsklasse
    # in Einheiten des Abstands Schwelle–Median; Nullverteilung = derselbe Abstand nach UNTEN (Einzelsterne
    # streuen symmetrisch um den Median, ein RUWE unter dem Median hat keine physikalische Ursache).
    g = pd.to_numeric(df["phot_g_mean_mag"], errors="coerce")
    klasse = np.floor(g / float(konfig["helligkeit_bin_mag"]))
    median = df["ruwe"].groupby(klasse).transform("median").to_numpy(float)
    gleiche_auswahl = ~sichtbar & ~doppelbild
    mass = np.where(gleiche_auswahl, (df["ruwe"].to_numpy(float) - median) / np.maximum(schwelle - median, 1e-6), np.nan)
    fdr = empirische_fdr(mass, -mass, 1.0, bin_breite=0.25)
    kandidaten = df[auswahl].copy()
    kandidaten["fdr_ruwe"] = fdr["lfdr"][auswahl]
    kandidaten["q_ruwe"] = fdr["q"][auswahl]
    kandidaten["p_wert_ruwe"] = fdr["p"][auswahl]
    kandidaten["ruwe_schwelle"] = schwelle[auswahl]
    kandidaten["gaia_bahn"] = bahn[auswahl]
    kandidaten["begleiter_art"] = pd.array([a or None for a in begleiter_art(df, hoehe, konfig)[auswahl]], dtype="string")
    kandidaten["hoehe_ueber_hauptreihe"] = hoehe[auswahl]
    kandidaten["wackel_mas"] = wackel_amplitude_mas(kandidaten["ruwe"], kandidaten["phot_g_mean_mag"],
                                                    kandidaten["parallax_error"] if "parallax_error" in kandidaten else None,
                                                    float(konfig.get("einzelmessungen_faktor", 1.0)))
    # Bei unauffälligem RUWE (Bahn nur aus dem Spektrum) ist kein Wackeln gemessen
    kandidaten.loc[~wackelt[auswahl], "wackel_mas"] = np.nan
    # Gl. 3 dort: δa [AE] = δθ [mas] · D [kpc]. Bei dunklem Begleiter (l = 0) ist die Bahn a = δa · (1 + q)/q,
    # also IMMER größer als δa (Gl. 4/5) – δa ist eine Untergrenze für den Abstand der beiden Körper.
    kandidaten["wackel_ae"] = kandidaten["wackel_mas"] * kandidaten["distanz_pc"] / 1000.0
    spalten = ["source_id", "distanz_pc", "ruwe", "ruwe_schwelle", "hoehe_ueber_hauptreihe", "wackel_mas", "wackel_ae",
               "gaia_bahn", "begleiter_art", "fdr_ruwe", "q_ruwe", "p_wert_ruwe", "phot_g_mean_mag", "bp_rp", "abs_g", "l", "b"]
    tabelle = kandidaten[spalten].sort_values("ruwe", ascending=False)
    tabelle.attrs["fehlalarme"] = {"erwartet": float(round(np.nansum(tabelle["fdr_ruwe"]), 1)),
                                   "gespiegelt": fdr["gespiegelt"],
                                   "bewertet": int(np.sum(np.isfinite(df["ruwe"].to_numpy(float)))), "methode": "efron_lfdr",
                                   "gaia_bahnen": int(np.sum(bahn & ~sichtbar)),
                                   "doppelbild_ausgeschlossen": int(np.sum(wackelt & ~sichtbar & doppelbild))}
    return tabelle


def begleiter_art(df: pd.DataFrame, hoehe: np.ndarray, konfig: dict) -> np.ndarray:
    """Was ist der Begleiter? Aus Gaias Massen (nss_masses, nur DR4), vorsichtig: gezählt wird die UNTERGRENZE (16 %).

    "planet"        Obergrenze unter 13 Jupitermassen (0,0124 Sonnenmassen; darüber zündet Deuterium)
    "brauner_zwerg" Obergrenze unter 0,08 Sonnenmassen (darunter kein Wasserstoffbrennen)
    "kompakt"       Untergrenze über 1,4 Sonnenmassen (größte Masse Weißer Zwerge) und kein Licht zu sehen: nur
                    Neutronenstern oder Schwarzes Loch – WENN die Bahn stimmt
    "dunkel"        so schwer, dass ein normaler Stern sichtbar mitleuchten müsste, aber er tut es nicht: meist Weißer Zwerg
    "stern"         übrige mit bekannter Masse
    Mitleuchten: Ein Hauptreihenstern der Masse m2 ist rund (m2/m1)^4-mal so hell wie der andere; zusammen stünden beide um
    2,5 · log10(1 + (m2/m1)^4) mag über der Hauptreihe. Verglichen wird mit der gemessenen Höhe (negativ = darüber)."""
    def spalte(name):
        return pd.to_numeric(df[name], errors="coerce").to_numpy(float) if name in df.columns else np.full(len(df), np.nan)
    m1, lo, hi = spalte("m1"), spalte("m2_lo"), spalte("m2_hi")
    gut = np.isfinite(lo) & np.isfinite(m1) & (m1 > 0)
    with np.errstate(invalid="ignore", over="ignore"):
        erwartet = 2.5 * np.log10(1.0 + (lo / m1) ** 4)
        dunkel = gut & np.isfinite(hoehe) & (erwartet > float(konfig.get("dunkel_min_mag", 0.3))) & (-hoehe < 0.5 * erwartet)
        art = np.full(len(df), "", dtype=object)
        art[gut] = "stern"
        art[gut & (hi < 0.08)] = "brauner_zwerg"
        art[gut & (hi < 0.0124)] = "planet"
        art[dunkel] = "dunkel"
        art[dunkel & (lo > 1.4)] = "kompakt"
    return art


def ruwe_doppelbild(df: pd.DataFrame, konfig: dict) -> np.ndarray:
    """Gaia-Bildanalyse deutet auf zwei aufgelöste Quellen (Grenzen aus config.toml [ruwe]; Unrundheit siehe ipd_harmonisch_grenze)."""
    def spalte(name):
        return pd.to_numeric(df[name], errors="coerce").to_numpy(float) if name in df.columns else np.full(len(df), np.nan)
    mehrgipflig = spalte("ipd_frac_multi_peak") > float(konfig.get("max_ipd_mehrgipflig_prozent", 101))
    unrund = spalte("ipd_gof_harmonic_amplitude") > ipd_harmonisch_grenze(df, konfig)
    return np.nan_to_num(mehrgipflig | unrund, nan=0).astype(bool)


# Klassen für ipd_harmonisch_grenze: G (Fenster- und Belichtungsstufen von Gaia wechseln bei G ~ 11–13) und Beobachtungsperioden
_IPD_G = np.array([6, 9, 10, 11, 11.5, 12, 12.5, 13, 13.5, 14, 15, 16, 17, 18, 19], float)
_IPD_PERIODEN = np.array([25, 30, 35, 42], float)
_IPD_MIN_STERNE = 500                          # 99-%-Grenze: mindestens 5 Sterne liegen darüber


def ipd_harmonisch_grenze(df: pd.DataFrame, konfig: dict) -> np.ndarray:
    """Ab welcher Unrundheit (ipd_gof_harmonic_amplitude) gilt ein Bild als auffällig? Je Stern.

    In DR4 hängt der Wert stark davon ab, wie hell ein Stern ist und wie oft und aus wie vielen Richtungen Gaia ihn gesehen hat.
    Gemessen an 283 734 ruhigen Sternen (RUWE < 1,1, nie zwei Gipfel; 15.12.2026): Über der früheren festen Grenze 0,3 lagen bei
    G = 11,5–12 34 %, bei G > 19 1 %. Darum gilt je Klasse (G, Beobachtungsperioden) das Quantil 'ipd_harmonisch_quantil' der
    ruhigen Sterne – überall werden gleich viele normale Sterne falsch verdächtigt. Zu kleine Klassen: nur nach G, sonst
    'max_ipd_harmonisch'. Quantil 0 oder nicht gesetzt: feste Grenze (DR3)."""
    fest = np.full(len(df), float(konfig.get("max_ipd_harmonisch", 1e9)))
    quantil = float(konfig.get("ipd_harmonisch_quantil", 0.0))
    noetig = ("ipd_gof_harmonic_amplitude", "ipd_frac_multi_peak", "ruwe", "phot_g_mean_mag", "visibility_periods_used")
    if not 0 < quantil < 1 or not set(noetig) <= set(df.columns):
        return fest
    h, gipfel, ruwe, g, perioden = (pd.to_numeric(df[s], errors="coerce").to_numpy(float) for s in noetig)
    ruhig = (ruwe < 1.1) & (gipfel == 0) & np.isfinite(h) & np.isfinite(g)
    klasse_g = np.digitize(g, _IPD_G)
    grenze = fest
    for klasse in (klasse_g, klasse_g * 100 + np.digitize(perioden, _IPD_PERIODEN)):      # erst grob, dann fein überschreiben
        gruppen = pd.Series(h[ruhig]).groupby(klasse[ruhig])
        je_klasse = gruppen.quantile(quantil).where(gruppen.size() >= _IPD_MIN_STERNE)
        wert = pd.Series(klasse).map(je_klasse).to_numpy(float)
        grenze = np.where(np.isfinite(wert), wert, grenze)
    return grenze


# Mittlere Zahl guter Einzelmessungen (CCD, entlang der Abtastrichtung) je Stern nach Helligkeit:
# Lindegren et al. (2021, A&A 649, A2), Tabelle 4 (5-Parameter-Lösungen, Spalten G = 9–12, 13, …, 21)
_N_AL_G = np.array([11.0, 13.0, 14.0, 15.0, 16.0, 17.0, 18.0, 19.0, 20.0, 21.0])
_N_AL = np.array([378.0, 378.0, 377.0, 376.0, 374.0, 374.0, 376.0, 368.0, 334.0, 175.0])


def wackel_amplitude_mas(ruwe, g_mag, parallax_error=None, einzelmessungen_faktor: float = 1.0) -> np.ndarray:
    """Größe des Wackelns des Lichtschwerpunkts (mas) nach Belokurov et al. (2020, MNRAS 496, 1922, Gl. 2):
    δθ ≈ σ_AL · √(RUWE² − 1).

    σ_AL, die Genauigkeit EINER Gaia-Einzelmessung, je Stern aus seinem eigenen Parallaxenfehler OHNE das Wackeln:
    Gaia vergrößert den angegebenen Fehler mit, wenn die Messungen streuen. Gemessen an 1,2 Mio. DR4-Sternen (16.12.2026)
    wächst er bei gleicher Helligkeit fast genau mit RUWE (RUWE 2–3: 2,4–2,9-mal; 5–10: 7–8-mal). Darum σ_ϖ / RUWE – sonst
    zählte das Wackeln doppelt und käme um den Faktor RUWE zu groß heraus.
    σ_AL ≈ 0,53 · √N · σ_ϖ (Belokurov et al. 2020, Abschn. 2.1), mit N = typische Zahl der Einzelmessungen bei
    seiner Helligkeit (Lindegren et al. 2021, Tab. 4). Ohne Parallaxenfehler: der Median-Parallaxenfehler aus
    derselben Tabelle. Bahnform, Blickwinkel und Abtastmuster gehen nicht ein – eine Abschätzung, keine Bahn."""
    g = np.asarray(g_mag, float)
    n = np.interp(g, _N_AL_G, _N_AL) * float(einzelmessungen_faktor)      # Tabelle gilt für DR3
    if parallax_error is None:
        fehler = np.full(g.shape, np.nan)
    else:
        fehler = np.asarray(parallax_error, float) / np.maximum(np.asarray(ruwe, float), 1.0)
    # Median-Parallaxenfehler je Helligkeit, Lindegren et al. (2021), Tab. 4 – Ersatz, wo der eigene fehlt
    median = np.interp(g, _N_AL_G, [0.018, 0.015, 0.019, 0.027, 0.042, 0.069, 0.120, 0.221, 0.459, 1.320])
    sigma_al = 0.53 * np.sqrt(n) * np.where(np.isfinite(fehler) & (fehler > 0), fehler, median)
    return sigma_al * np.sqrt(np.maximum(np.asarray(ruwe, float) ** 2 - 1.0, 0.0))


def finde_schnelllaeufer(df: pd.DataFrame, konfig: dict) -> pd.DataFrame:
    """Sterne mit ungewöhnlich hoher Geschwindigkeit quer zur Sichtlinie.

    Natürliche Erklärungen: alte Halo-Sterne, aus Doppelsternen geschleuderte
    Sterne (Supernova), Begegnungen mit dem Schwarzen Loch im Zentrum.
    Gemessen gegen den lokalen Ruhestandard (LSR) – die Eigenbewegung der Sonne ist herausgerechnet.
    Mit Radialgeschwindigkeit die volle 3D-Geschwindigkeit, sonst nur quer (Untergrenze).
    """
    rv_bekannt = pd.to_numeric(df["radial_velocity"], errors="coerce").notna().to_numpy()
    tempo, voll = tempo_gegen_lsr(df["l"], df["b"], df["vx"], df["vy"], df["vz"], rv_bekannt, konfig["sonne_pekuliar_kms"])
    ergebnis = df.assign(v_lsr_kms=tempo, v_lsr_3d=voll)
    kandidaten = ergebnis[ergebnis["v_lsr_kms"] > konfig["halo_schwelle_kms"]].copy()
    kandidaten["kategorie"] = np.where(
        kandidaten["v_lsr_kms"] > konfig["extrem_schwelle_kms"], "extrem schnell", "Halo-Stern")
    # Sicherheit je Treffer: Anteil der Monte-Carlo-Ziehungen (Parallaxe, Eigenbewegung, RV mit Fehlern und
    # Korrelationen), in denen der Stern über der Schwelle bleibt
    kandidaten["p_schnell"] = schnell_wahrscheinlichkeit(kandidaten, konfig)
    # p-Wert: so schnell wäre ein Scheibenstern (Bensby et al. 2014) nur mit dieser Wahrscheinlichkeit
    kandidaten["p_wert_schnell"] = p_scheibenstern(kandidaten["v_lsr_kms"], kandidaten["v_lsr_3d"].astype(bool),
                                                   np.column_stack(galaktisch_kartesisch(kandidaten["l"], kandidaten["b"], 1.0)))
    spalten = ["source_id", "distanz_pc", "v_tan_kms", "v_lsr_kms", "v_lsr_3d", "radial_velocity", "kategorie",
               "p_schnell", "p_wert_schnell", "phot_g_mean_mag", "bp_rp", "l", "b"]
    tabelle = kandidaten[spalten].sort_values("v_lsr_kms", ascending=False)
    p = tabelle["p_schnell"].to_numpy(float)
    # Erwartete Fehlalarme durch Messfehler: Summe der Wahrscheinlichkeiten, NICHT über der Schwelle zu sein
    tabelle.attrs["fehlalarme"] = {"erwartet": float(round(np.nansum(1.0 - p), 1)) if np.isfinite(p).any() else None,
                                   "bewertet": int(len(df)), "methode": "messfehler"}
    return tabelle


def schnell_wahrscheinlichkeit(kandidaten: pd.DataFrame, konfig: dict, n: int = 1000) -> np.ndarray:
    """Monte-Carlo je Kandidat: In welchem Anteil der Ziehungen liegt das Tempo gegen den LSR über der Schwelle?
    Ohne Fehlerspalten (ältere Kacheln): NaN. Zählfehler bei n = 1000 Ziehungen höchstens ±1,6 Prozentpunkte."""
    if len(kandidaten) > 2000:                       # in Portionen, sonst reicht der Speicher nicht
        return np.concatenate([schnell_wahrscheinlichkeit(kandidaten.iloc[i:i + 2000], konfig, n) for i in range(0, len(kandidaten), 2000)])
    if not len(kandidaten) or "pmra_error" not in kandidaten.columns:
        return np.full(len(kandidaten), np.nan)
    w = {s: pd.to_numeric(kandidaten[s], errors="coerce").to_numpy(float) if s in kandidaten.columns
         else np.full(len(kandidaten), np.nan)
         for s in ("parallax", "parallax_error", "parallaxe_nullpunkt", "pmra", "pmdec", "pmra_error", "pmdec_error",
                   "pmra_pmdec_corr", "parallax_pmra_corr", "parallax_pmdec_corr", "radial_velocity", "rv_fehler",
                   "distanz_pc", "distanz_lo", "distanz_hi")}
    w["parallaxe_nullpunkt"] = np.nan_to_num(w["parallaxe_nullpunkt"])
    if "rv_fehler" not in kandidaten.columns and "radial_velocity_error" in kandidaten.columns:
        w["rv_fehler"] = pd.to_numeric(kandidaten["radial_velocity_error"], errors="coerce").to_numpy(float)
    w["distanz_quelle"] = (kandidaten["distanz_quelle"].astype(str).to_numpy() if "distanz_quelle" in kandidaten.columns
                           else np.full(len(kandidaten), "parallaxe"))
    w["parallax_error"] = parallaxenfehler(kandidaten).to_numpy(float) if "parallax_error" in kandidaten.columns else w["parallax_error"]
    z = ziehe_messwerte(w, n, seed=0)
    pos = kandidaten[["x", "y", "z"]].to_numpy(float) if {"x", "y", "z"} <= set(kandidaten.columns) else None
    if pos is None:
        return np.full(len(kandidaten), np.nan)
    richtung = pos / np.maximum(np.linalg.norm(pos, axis=1, keepdims=True), 1e-12)
    _, vel = bewegung_aus_ziehungen(kandidaten["ra"], kandidaten["dec"], richtung, z)
    rv_bekannt = np.isfinite(w["radial_velocity"])
    ueber = np.zeros(len(kandidaten))
    for j in range(n):
        tempo, _ = tempo_gegen_lsr(kandidaten["l"], kandidaten["b"], vel[:, j, 0], vel[:, j, 1], vel[:, j, 2], rv_bekannt,
                                   konfig["sonne_pekuliar_kms"])
        ueber += np.nan_to_num(tempo > float(konfig["halo_schwelle_kms"]), nan=0)
    p = ueber / n
    return np.where(z["fehler_bekannt"], p, np.nan)


def hr_wahrscheinlichkeit(kandidaten: pd.DataFrame, farbe: pd.Series, hell: pd.Series, farb_radius: float,
                          hell_radius: float, grenze: float, n: int = 200) -> np.ndarray:
    """Wie sicher steht ein Kandidat allein? Die absolute Helligkeit hängt an der Parallaxe; die wird n-mal
    auf n gleich wahrscheinliche Werte ihrer Fehlerverteilung gesetzt (kein Würfeln, kein Zufallsfehler), und jedes Mal werden die Nachbarn im Diagramm neu gezählt.
    p = Anteil der Ziehungen mit weniger als 'grenze' Nachbarn. Ohne Parallaxenfehler: NaN."""
    from scipy.spatial import cKDTree
    from scipy.special import ndtri
    if not len(kandidaten) or "parallax_error" not in kandidaten.columns:
        return np.full(len(kandidaten), np.nan)
    f_alle, h_alle = np.asarray(farbe, float), np.asarray(hell, float)
    ok = np.isfinite(f_alle) & np.isfinite(h_alle)
    baum = cKDTree(np.column_stack([f_alle[ok] / farb_radius, h_alle[ok] / hell_radius]))
    nullpunkt = (np.nan_to_num(pd.to_numeric(kandidaten["parallaxe_nullpunkt"], errors="coerce").to_numpy(float))
                 if "parallaxe_nullpunkt" in kandidaten.columns else 0.0)
    plx = pd.to_numeric(kandidaten["parallax"], errors="coerce").to_numpy(float) - nullpunkt
    fehler = parallaxenfehler(kandidaten).to_numpy(float)
    f_k = (kandidaten["bp_rp0"] if "bp_rp0" in kandidaten.columns else kandidaten["bp_rp"]).to_numpy(float)
    h_k = (kandidaten["abs_g0"] if "abs_g0" in kandidaten.columns else kandidaten["abs_g"]).to_numpy(float)
    gezogen = ziehe_entfernungen(plx, fehler, np.tile(ndtri((np.arange(n) + 0.5) / n), (len(plx), 1)))
    mitte = entfernung_posterior(plx, fehler, (0.5,))
    with np.errstate(invalid="ignore", divide="ignore"):
        h_neu = h_k[:, None] - 5.0 * np.log10(gezogen / mitte)                 # weiter weg = in Wahrheit heller
    punkte = np.column_stack([np.repeat(f_k, n) / farb_radius, h_neu.reshape(-1) / hell_radius])
    gueltig = np.isfinite(punkte).all(axis=1)
    anzahl = np.full(len(punkte), np.inf)
    anzahl[gueltig] = baum.query_ball_point(punkte[gueltig], r=1.0, return_length=True)
    # sich selbst (an der ursprünglichen Stelle) nicht mitzählen, falls die Ziehung ihn noch einschließt
    selbst = np.abs(h_neu.reshape(-1) - np.repeat(h_k, n)) <= hell_radius
    anzahl = anzahl - selbst
    p = (anzahl.reshape(len(plx), n) < grenze).mean(axis=1)
    return np.where(np.isfinite(plx) & np.isfinite(fehler) & (plx > 0), p, np.nan)


def farbe_verfaelscht(df: pd.DataFrame, konfig: dict) -> pd.Series:
    """True, wo die BP−RP-Farbe nach Riello et al. (2021) verfälscht ist: |C*| > farbguete_sigma · σ_C*(G).
    Ohne Prüfwert (ältere Kacheln, Spalte leer) oder ohne Einstellung: nie verfälscht."""
    n_sigma = konfig.get("farbguete_sigma")
    def spalte(name):
        return pd.to_numeric(df[name], errors="coerce") if name in df.columns else pd.Series(np.nan, index=df.index)
    if not n_sigma:
        return pd.Series(False, index=df.index)
    c_stern, sigma = farbguete_c_stern(spalte("phot_bp_rp_excess_factor"), df["bp_rp"], df["phot_g_mean_mag"])
    # DR4: BP, RP und G sind neu geeicht, Riellos Formel läge dort 13–15 σ daneben. Das Archiv rechnet C* selbst aus.
    fertig = spalte("farbguete_c_stern").to_numpy(float)
    c_stern = np.where(np.isfinite(fertig), fertig, c_stern)
    return pd.Series(np.nan_to_num(np.abs(c_stern) > float(n_sigma) * sigma, nan=0).astype(bool), index=df.index)


# Saubere Stichprobe für das HR-Diagramm nach Gaia Collaboration, Babusiaux et al. (2018, A&A 616, A10, Abschn. 2.1):
# Spalte -> (Einstellung, Vergleich). Die Farbgüte (dort phot_bp_rp_excess_factor) prüft schon farbe_verfaelscht
# mit der neueren Form von Riello et al. (2021); statt astrometric_chi2_al gilt RUWE < 1,4 (Lindegren et al. 2018).
HR_SAUBER = {
    "phot_g_mean_flux_over_error": ("sauber_min_g_snr", "min"),
    "phot_bp_mean_flux_over_error": ("sauber_min_bp_rp_snr", "min"),
    "phot_rp_mean_flux_over_error": ("sauber_min_bp_rp_snr", "min"),
    "visibility_periods_used": ("sauber_min_sichtbarkeit", "min"),
    "ruwe": ("sauber_max_ruwe", "max"),
}


def hr_sauber(df: pd.DataFrame, konfig: dict) -> tuple[pd.Series, list[str]]:
    """Welche Sterne stehen verlässlich im HR-Diagramm? (Babusiaux et al. 2018)

    Ohne diese Auswahl füllen lichtschwache rote Sterne die Gegend unter der Hauptreihe: Ihr BP-Fluss ist durch
    Hintergrund überschätzt, die Farbe zu blau – bei G = 19–20 liegt die Hälfte von ihnen scheinbar > 1,5 mag
    unter der Hauptreihe (gemessen). Fehlt ein Wert bei einem Stern, gilt er als nicht sauber. Hat KEIN Stern
    einen Wert (Spalte fehlt oder noch nicht nachgetragen), wird diese Bedingung übersprungen und zurückgemeldet.
    Rückgabe: (Maske, übersprungene Spalten)."""
    ok = pd.Series(True, index=df.index)
    if not konfig.get("saubere_stichprobe"):
        return ok, []
    uebersprungen = []
    fehler = pd.to_numeric(df["parallax_error"], errors="coerce") if "parallax_error" in df.columns else None
    if fehler is None or not fehler.notna().any():
        uebersprungen.append("parallax_error")
    else:
        ok &= (korrigierte_parallaxe(df) / fehler > float(konfig["sauber_min_parallaxe_snr"])).fillna(False)
    for spalte, (einstellung, art) in HR_SAUBER.items():
        werte = pd.to_numeric(df[spalte], errors="coerce") if spalte in df.columns else None
        if werte is None or not werte.notna().any():
            uebersprungen.append(spalte)
            continue
        grenze = float(konfig[einstellung])
        ok &= ((werte > grenze) if art == "min" else (werte < grenze)).fillna(False)
    return ok, uebersprungen


def metall_grenze(df: pd.DataFrame, aus_bewegung: np.ndarray, konfig: dict) -> np.ndarray:
    """Kleinster plausibler Metallgehalt je Stern: gemessen, wo es ein verlässliches Spektrum gibt, sonst aus der Bewegung.

    Verlässlich sind hochaufgelöste Spektren: APOGEE/GALAH (fe_h_spektro) und Gaias RVS (mh mit ap_origin "ap_rvs").
    Gaias Metallgehalt aus den FARBSPEKTREN (ap_xp, 93 % aller Werte) ist es nicht. Verglichen mit APOGEE an 29 381 nahen
    Sternen (15.12.2026) meldet er metallarme Sterne meist als normal (−2,3 -> −0,2). Er darf die Grenze darum nur
    SENKEN (vorsichtiger machen), nie anheben – sonst gälten echte Unterzwerge als verdunkelt."""
    def spalte(name):
        return pd.to_numeric(df[name], errors="coerce").to_numpy(float) if name in df.columns else np.full(len(df), np.nan)
    unten = float(konfig.get("min_metall_halo", -2.0))
    grenze = np.asarray(aus_bewegung, float).copy()
    if not konfig.get("metall_gemessen"):
        return grenze
    mh, spektro = spalte("mh"), spalte("fe_h_spektro")
    rvs = (df["ap_origin"].astype("string") == "ap_rvs").fillna(False).to_numpy(bool) if "ap_origin" in df.columns else np.zeros(len(df), bool)
    vorsichtig = mh - float(konfig["metall_spielraum_rvs"])
    grenze = np.where(np.isfinite(mh) & ~rvs, np.fmin(grenze, vorsichtig), grenze)
    grenze = np.where(np.isfinite(mh) & rvs, vorsichtig, grenze)
    grenze = np.where(np.isfinite(spektro), spektro - float(konfig["metall_spielraum_spektro"]), grenze)
    # In 0,1er-Schritten nach unten runden (je Grenze wird die Hauptreihe einmal gerechnet); nie über 0
    return np.clip(np.floor(grenze * 10 + 1e-9) / 10, unten, 0.0)


def verdunkelung(df: pd.DataFrame, konfig: dict) -> pd.DataFrame:
    """Steht ein Stern tiefer als JEDE Hauptreihe, die für ihn in Frage kommt? (Verdunkelungs-Test)

    1. Population aus der Bewegung (Bensby et al. 2014; ohne Radialgeschwindigkeit über die Querbewegung, siehe
       physik.populations_wahrscheinlichkeit_quer) -> kleinster plausibler Metallgehalt (Einstellungen
       min_metall_*); wo ein verlässliches Spektrum vorliegt, der gemessene Wert (metall_grenze). Ist Halo bzw. dicke Scheibe mit mehr als population_schwelle möglich, gilt deren Grenze.
    2. Tiefste mögliche Hauptreihe bei dieser Farbe (PARSEC-Isochronen, 0,3–10 Mrd. Jahre; isochronen.py).
    3. Abstand darunter in Messfehlern: Parallaxe (2,17 · σϖ/ϖ) und Farbe (aus dem Signal/Rauschen von BP und RP,
       mal Steigung der Hauptreihe).
    Rückgabe je Stern: unter_hauptreihe_mag (> 0 = tiefer), verdunkelt_sigma, min_metall. NaN, wo nicht prüfbar
    (Farbe außerhalb der Modelle – z. B. Braune Zwerge –, Weiße Zwerge, fehlende Parallaxenfehler)."""
    from . import isochronen
    n = len(df)
    leer = pd.DataFrame({"unter_hauptreihe_mag": np.full(n, np.nan), "verdunkelt_sigma": np.full(n, np.nan),
                         "min_metall": np.full(n, np.nan)}, index=df.index)
    if n == 0 or isochronen.lade() is None or not {"parallax", "parallax_error", "vx", "x"} <= set(df.columns):
        return leer
    farbe = (df["bp_rp0"] if "bp_rp0" in df.columns else df["bp_rp"]).to_numpy(float)
    hell = (df["abs_g0"] if "abs_g0" in df.columns else df["abs_g"]).to_numpy(float)
    # 1. Population -> kleinster plausibler Metallgehalt
    sonne = konfig.get("sonne_pekuliar_kms", (11.1, 12.24, 7.25))
    u, v, w = geschwindigkeit_lsr(df["vx"], df["vy"], df["vz"], sonne)
    pos = df[["x", "y", "z"]].to_numpy(float)
    richtung = pos / np.maximum(np.linalg.norm(pos, axis=1, keepdims=True), 1e-9)
    rv = pd.to_numeric(df["radial_velocity"], errors="coerce").notna().to_numpy() if "radial_velocity" in df.columns \
        else np.zeros(n, bool)
    with np.errstate(invalid="ignore", divide="ignore"):
        p = populations_wahrscheinlichkeit_quer(np.column_stack([u, v, w]), richtung, rv)
    schwelle = float(konfig.get("population_schwelle", 0.01))
    min_mh = np.where(np.nan_to_num(p["halo"]) > schwelle, float(konfig.get("min_metall_halo", -2.0)),
                      np.where(np.nan_to_num(p["dicke_scheibe"]) > schwelle, float(konfig.get("min_metall_dicke_scheibe", -1.4)),
                               float(konfig.get("min_metall_duenne_scheibe", -0.8))))
    min_mh = metall_grenze(df, min_mh, konfig)
    # 2. Tiefste Hauptreihe je Stern (je Metall-Grenze einmal rechnen)
    grenze = np.full(n, np.nan)
    steigung = np.full(n, np.nan)
    for mh in np.unique(min_mh):
        m = min_mh == mh
        grenze[m] = isochronen.tiefste_hauptreihe(farbe[m], float(mh))
        steigung[m] = (isochronen.tiefste_hauptreihe(farbe[m] + 0.02, float(mh))
                       - isochronen.tiefste_hauptreihe(farbe[m] - 0.02, float(mh))) / 0.04
    # 3. Messfehler
    plx = korrigierte_parallaxe(df).to_numpy(float)
    with np.errstate(invalid="ignore", divide="ignore"):
        sigma_m = 5.0 / np.log(10.0) * parallaxenfehler(df).to_numpy(float) / plx
        sigma_c = np.zeros(n)
        if {"phot_bp_mean_flux_over_error", "phot_rp_mean_flux_over_error"} <= set(df.columns):
            snr_bp = pd.to_numeric(df["phot_bp_mean_flux_over_error"], errors="coerce").to_numpy(float)
            snr_rp = pd.to_numeric(df["phot_rp_mean_flux_over_error"], errors="coerce").to_numpy(float)
            sigma_c = np.nan_to_num(2.5 / np.log(10.0) * np.sqrt(1.0 / snr_bp ** 2 + 1.0 / snr_rp ** 2), nan=0.0)
        # Staub: verschiebt den Stern entlang der Rötungsrichtung (A_G nach unten, E(BP−RP) nach rechts). Relativ zur
        # Hauptreihe zählt A_G − Steigung · E(BP−RP), mal Unsicherheit von E (extinktion.py, obere Grenze der Karte)
        sigma_e = pd.to_numeric(df["staub_e_sigma"], errors="coerce").to_numpy(float) if "staub_e_sigma" in df.columns \
            else np.zeros(n)
        sigma_staub = np.zeros(n)
        if np.nan_to_num(sigma_e).any():
            from .extinktion import koeffizienten
            a_je_e, e_je_e = koeffizienten(farbe)
            sigma_staub = np.abs(a_je_e - np.nan_to_num(steigung) * e_je_e) * np.nan_to_num(sigma_e)
        sigma = np.sqrt(sigma_m ** 2 + (np.nan_to_num(steigung) * sigma_c) ** 2 + sigma_staub ** 2)
        unter = hell - grenze
        z = unter / sigma
    wz = df["ist_weisser_zwerg"].to_numpy(bool) if "ist_weisser_zwerg" in df.columns else np.zeros(n, bool)
    unter = np.where(wz, np.nan, unter)
    return pd.DataFrame({"unter_hauptreihe_mag": unter, "verdunkelt_sigma": np.where(wz, np.nan, z),
                         "min_metall": min_mh}, index=df.index)


def finde_hr_sonderlinge(df: pd.DataFrame, konfig: dict) -> pd.DataFrame:
    """Sterne, die für ihre Farbe viel zu hell oder viel zu lichtschwach sind.

    Standard (methode "dichte"): Stern steht im Farben-Helligkeits-Diagramm (fast) allein.
    'zu lichtschwach' wäre AUCH das, was eine teilweise Dyson-Sphäre bewirkt
    (sie verdeckt Sternlicht). Natürliche Erklärungen: metallarme Unterzwerge,
    Staub, fehlerhafte Parallaxen. 'zu hell': Riesen, unaufgelöste Doppelsterne.
    """
    verfaelscht = farbe_verfaelscht(df, konfig)
    if verfaelscht.any():
        # Sterne mit verfälschter BP−RP-Farbe stehen an der falschen Stelle im Diagramm: weder Kandidaten
        # noch Vergleichssterne (sie füllten sonst die Gegend unter der Hauptreihe auf)
        df = df[~verfaelscht]
    # Nur Sterne, die verlässlich im Diagramm stehen – als Kandidaten UND als Vergleich
    sauber, uebersprungen = hr_sauber(df, konfig)
    nicht_sauber = int((~sauber).sum())
    df = df[sauber]
    farbe_ok = (df["bp_rp0"] if "bp_rp0" in df.columns else df["bp_rp"]).notna()
    if konfig.get("methode", "sigma") == "dichte" and int(farbe_ok.sum()) >= int(konfig["min_sterne_dichte"]):
        # Auffällig ist, wer im Diagramm (fast) allein steht. Bekannte, dicht besetzte Gruppen – Riesenast,
        # Doppelstern-Band über der Hauptreihe, Weiße Zwerge – fallen dadurch NICHT auf.
        farbe = df["bp_rp0"] if "bp_rp0" in df.columns else df["bp_rp"]
        hell = df["abs_g0"] if "abs_g0" in df.columns else df["abs_g"]
        nachbarn = nachbarn_im_diagramm(farbe, hell, float(konfig["dichte_farbe_mag"]), float(konfig["dichte_hell_mag"]))
        ergebnis = df.assign(nachbarn_im_diagramm=nachbarn)
        grenze = max(float(konfig["min_nachbarn"]),                                     # relativ zur Stichprobe,
                     float(konfig["max_anteil_nachbarn"]) * int((nachbarn >= 0).sum()))  # aber nie strenger als das
        # Zweites, physikalisches Kriterium: tiefer als jede Hauptreihe, die Metallgehalt und Alter erlauben
        vd = verdunkelung(df, konfig) if konfig.get("verdunkelung", True) else \
            pd.DataFrame({s: np.nan for s in ("unter_hauptreihe_mag", "verdunkelt_sigma", "min_metall")}, index=df.index)
        ergebnis = ergebnis.join(vd)
        schwelle_v = float(konfig.get("verdunkelung_sigma", 5.0))
        selten = ((nachbarn >= 0) & (nachbarn < grenze))
        dunkel = ((ergebnis["unter_hauptreihe_mag"] > 0) & (ergebnis["verdunkelt_sigma"] > schwelle_v)).to_numpy()
        ergebnis["hr_grund"] = np.where(selten & dunkel, "beides", np.where(dunkel, "verdunkelt", "selten"))
        kandidaten = ergebnis[selten | dunkel].copy()
        # Richtung: über oder unter dem Normalwert seiner Farbe (hr_z; Weiße Zwerge haben keinen -> "Weißer Zwerg")
        kandidaten["richtung"] = np.where(kandidaten["ist_weisser_zwerg"], "Weißer-Zwerg-Bereich",
                                          np.where(kandidaten["hr_grund"] != "selten", "unter jeder Hauptreihe",
                                                   np.where(kandidaten["hr_z"] > 0, "zu lichtschwach", "zu hell")))
        fr, hr = float(konfig["dichte_farbe_mag"]), float(konfig["dichte_hell_mag"])
        kandidaten["p_hr"] = hr_wahrscheinlichkeit(kandidaten, farbe, hell, fr, hr, grenze)
        nur_dunkel = (kandidaten["hr_grund"] == "verdunkelt").to_numpy()
        if nur_dunkel.any():                     # Sicherheit wie beim Infrarot: Φ(z − Schwelle)
            kandidaten.loc[nur_dunkel, "p_hr"] = wahrscheinlichkeit_ueber_schwelle(
                kandidaten.loc[nur_dunkel, "verdunkelt_sigma"], schwelle_v)
        # Erwartete Fehlalarme bei GLATTER Dichte: Erwartung je Stern aus seiner weiteren Umgebung samt Dichtegefälle
        # (physik.erwartete_nachbarn), dann Poisson: Wie wahrscheinlich hat er trotzdem < grenze Nachbarn?
        lam = erwartete_nachbarn(farbe, hell, fr, hr)
        # p-Wert je Treffer: selten -> Poisson mit derselben Erwartung; verdunkelt -> Normalverteilung Φ(−z);
        # beide Kriterien -> das kleinere mal 2 (Bonferroni, weil zwei Kriterien geprüft wurden)
        lam_s = pd.Series(lam, index=ergebnis.index)
        p_selten = np.where(kandidaten["hr_grund"] != "verdunkelt",
                            poisson_unter(lam_s.loc[kandidaten.index].to_numpy(), int(np.ceil(grenze))), np.nan)
        p_dunkel = np.where(kandidaten["hr_grund"] != "selten",
                            normal_verteilung(-kandidaten["verdunkelt_sigma"].to_numpy(float)), np.nan)
        kandidaten["p_wert_hr"] = np.minimum(2.0 * np.fmin(p_selten, p_dunkel), 1.0)
        spalten = ["source_id", "distanz_pc", "bp_rp", "abs_g", "hr_z", "nachbarn_im_diagramm", "richtung", "p_hr",
                   "hr_grund", "unter_hauptreihe_mag", "verdunkelt_sigma", "min_metall", "p_wert_hr", "ruwe", "l", "b"]
        tabelle = kandidaten[spalten].sort_values("nachbarn_im_diagramm")
        tabelle.attrs["fehlalarme"] = {"erwartet": float(round(np.nansum(poisson_unter(lam, int(np.ceil(grenze)))), 1)),
                                       "bewertet": int((nachbarn >= 0).sum()), "methode": "poisson",
                                       "farbe_verfaelscht": int(verfaelscht.sum()), "nicht_sauber": nicht_sauber,
                                       "sauber_uebersprungen": uebersprungen,
                                       # Verdunkelt: bei reinem Gauß-Rauschen erwartet (Systematik nicht enthalten)
                                       "verdunkelt_bewertet": int(np.isfinite(ergebnis["verdunkelt_sigma"]).sum()),
                                       "verdunkelt_erwartet": float(round(np.isfinite(ergebnis["verdunkelt_sigma"]).sum()
                                                                          * normal_verteilung(-schwelle_v), 3))}
        return tabelle
    schwelle = konfig["sigma_schwelle"]
    kandidaten = df[df["hr_z"].abs() > schwelle].copy()
    kandidaten["richtung"] = np.where(kandidaten["hr_z"] > 0, "zu lichtschwach", "zu hell")
    spalten = ["source_id", "distanz_pc", "bp_rp", "abs_g", "hr_z", "richtung", "ruwe", "l", "b"]
    return kandidaten[spalten].reindex(
        kandidaten["hr_z"].abs().sort_values(ascending=False).index)


# Registrierung aller Detektoren: Name -> (Funktion, Konfig-Abschnitt)
DETEKTOREN = {
    "infrarot_ueberschuss": (finde_infrarot_ueberschuss, "infrarot"),
    "unsichtbare_begleiter": (finde_unsichtbare_begleiter, "ruwe"),
    "schnelllaeufer": (finde_schnelllaeufer, "geschwindigkeit"),
    "hr_sonderlinge": (finde_hr_sonderlinge, "hr_diagramm"),
}


P_SPALTE = {"infrarot_ueberschuss": "p_wert_infrarot", "unsichtbare_begleiter": "p_wert_ruwe",
            "schnelllaeufer": "p_wert_schnell", "hr_sonderlinge": "p_wert_hr"}


def gesamt_bewertung(ergebnisse: dict[str, pd.DataFrame]) -> tuple[pd.DataFrame, dict]:
    """Über ALLE Detektoren zusammen (Punkt „look-elsewhere“: je mehr man prüft, desto mehr findet man zufällig).

    - q_gesamt: Benjamini-Hochberg über alle Tests aller Detektoren (Zahl der Tests = Summe der bewerteten Sterne
      je Detektor); je Stern der kleinste q-Wert seiner Treffer.
    - p_kombiniert: für Sterne mit mehreren Treffern Fishers Methode über deren p-Werte. Setzt UNABHÄNGIGE Tests
      voraus – Infrarot und HR teilen sich z. B. die Entfernung; der Wert ist darum eher zu klein (zu optimistisch).
    Rückgabe: (Tabelle source_id, q_gesamt, p_kombiniert, anzahl_detektoren; Zusammenfassung je Detektor)."""
    from .physik import bh_q_werte, fisher_kombiniert
    teile, tests = [], 0
    for name, t in ergebnisse.items():
        spalte = P_SPALTE.get(name)
        tests += int((t.attrs.get("fehlalarme") or {}).get("bewertet", len(t)))
        if t.empty or spalte not in t.columns:
            continue
        teile.append(pd.DataFrame({"source_id": t["source_id"].astype("int64"), "detektor": name,
                                   "p": pd.to_numeric(t[spalte], errors="coerce").to_numpy(float)}))
    if not teile:
        return pd.DataFrame(columns=["source_id", "q_gesamt", "p_kombiniert", "anzahl_detektoren"]), {}
    alle = pd.concat(teile, ignore_index=True)
    alle["q"] = bh_q_werte(alle["p"].to_numpy(), tests)
    je_stern = alle.groupby("source_id").agg(q_gesamt=("q", "min"), anzahl_detektoren=("detektor", "nunique"))
    kombiniert = alle.groupby("source_id")["p"].apply(lambda s: fisher_kombiniert(s.to_numpy()) if s.notna().sum() >= 2 else np.nan)
    je_stern["p_kombiniert"] = kombiniert
    zusammen: dict[str, Any] = {n: {"treffer": int((alle["detektor"] == n).sum()),
                    "q_unter_5_prozent": int(((alle["detektor"] == n) & (alle["q"] < 0.05)).sum())}
                for n in alle["detektor"].unique()}
    zusammen["_tests"] = tests
    return je_stern.reset_index(), zusammen


def einstellungen_fuer(name: str, konfig: dict) -> dict:
    """Konfig-Abschnitt eines Detektors, ergänzt um gemeinsame Werte, die er braucht (HR: Sonnenbewegung für die
    Einordnung in Populationen beim Verdunkelungs-Test)."""
    abschnitt = DETEKTOREN[name][1]
    e = dict(konfig[abschnitt])
    if name == "hr_sonderlinge" and "geschwindigkeit" in konfig:
        e.setdefault("sonne_pekuliar_kms", konfig["geschwindigkeit"]["sonne_pekuliar_kms"])
    return e


def fuehre_alle_aus(df: pd.DataFrame, konfig: dict) -> dict[str, pd.DataFrame]:
    """Startet alle Detektoren; ein Fehler in einem stoppt nicht die anderen."""
    ergebnisse: dict[str, pd.DataFrame] = {}
    for name, (funktion, _abschnitt) in DETEKTOREN.items():
        try:
            ergebnisse[name] = funktion(df, einstellungen_fuer(name, konfig))
            log.info("Detektor %-22s: %d Treffer", name, len(ergebnisse[name]))
        except Exception as fehler:
            log.exception("Detektor %s ist fehlgeschlagen – wird übersprungen.", name)
            # Leere Tabelle, aber als FEHLGESCHLAGEN markiert – sonst sähe ein Ausfall aus wie „0 Treffer“
            ergebnisse[name] = pd.DataFrame()
            ergebnisse[name].attrs["fehler"] = f"{type(fehler).__name__}: {fehler}"[:300]
    return ergebnisse


def mehrfach_auffaellige(ergebnisse: dict[str, pd.DataFrame], df: pd.DataFrame) -> pd.DataFrame:
    """Sterne, die von mindestens zwei Detektoren gemeldet wurden – die spannendsten."""
    treffer: dict[int, list[str]] = {}
    for name, tabelle in ergebnisse.items():
        if tabelle.empty:
            continue
        for sid in tabelle["source_id"]:
            treffer.setdefault(int(sid), []).append(name)

    zeilen = [{"source_id": sid, "anzahl": len(n), "detektoren": ", ".join(n)}
              for sid, n in treffer.items() if len(n) >= 2]
    if not zeilen:
        return pd.DataFrame(columns=["source_id", "anzahl", "detektoren", "distanz_pc", "bp_rp", "abs_g"])
    mehrfach = pd.DataFrame(zeilen)
    info = df[["source_id", "distanz_pc", "bp_rp", "abs_g"]].astype({"source_id": "int64"})
    mehrfach = mehrfach.merge(info, on="source_id", how="left")
    return mehrfach.sort_values(["anzahl", "distanz_pc"], ascending=[False, True])
