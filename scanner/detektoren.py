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

import numpy as np
import pandas as pd

from .physik import (absolute_helligkeit, distanz_pc, farbguete_c_stern, hoehe_ueber_hauptreihe, nachbarn_im_diagramm,
                     raumgeschwindigkeit_galaktisch,
                     robuste_schwelle_je_klasse, tangentialgeschwindigkeit, tempo_gegen_lsr,
                     z_werte_gleitend, z_werte_in_farbklassen)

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


def staub_bereinigt(df: pd.DataFrame, aktiv: bool) -> tuple[pd.Series, pd.Series]:
    """(BP−RP, M_G) ohne Staub: Farbe − E(BP−RP), Helligkeit − A_G. Ohne Wert: unverändert."""
    farbe, hell = df["bp_rp"].astype(float), df["abs_g"].astype(float)
    if not aktiv or "a_g" not in df.columns:
        return farbe, hell
    a_g = pd.to_numeric(df["a_g"], errors="coerce").astype(float).fillna(0.0)
    e = pd.to_numeric(df.get("e_bp_rp"), errors="coerce").astype(float).fillna(0.0)
    return farbe - e, hell - a_g


def bereite_vor(df: pd.DataFrame, konfig_hr: dict, nullpunkt_mas: float = 0.0) -> pd.DataFrame:
    """Berechnet abgeleitete Größen, die mehrere Detektoren brauchen.

    nullpunkt_mas: Parallaxen-Nullpunkt (gilt nur, wenn die Tabelle keine eigene Spalte dafür hat).
    Neue Spalten bp_rp0 / abs_g0: Farbe und Helligkeit OHNE Staub (siehe staub_bereinigt).
    """
    df = df.copy()
    p = korrigierte_parallaxe(df, nullpunkt_mas)
    df["distanz_pc"] = distanz_pc(p)
    df["abs_g"] = absolute_helligkeit(df["phot_g_mean_mag"], p)
    df["v_tan_kms"] = tangentialgeschwindigkeit(df["pmra"], df["pmdec"], p)
    # 3D-Bewegung (relativ zur Sonne) aus denselben, korrigierten Werten – für den Schnellläufer-Detektor
    df["vx"], df["vy"], df["vz"] = raumgeschwindigkeit_galaktisch(df["ra"], df["dec"], df["pmra"], df["pmdec"],
                                                                  df["radial_velocity"], p)
    df["bp_rp0"], df["abs_g0"] = staub_bereinigt(df, bool(konfig_hr.get("staub_korrektur", False)))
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

    qualitaet_ok = df["ph_qual"].map(lambda c: zeichen(c, i) in erlaubte_qualitaet)
    flags_ok = df["cc_flags"].map(lambda c: zeichen(c, i) == "0")
    wert_ok = df[f"{band}mpro"].notna()
    return (qualitaet_ok & flags_ok & wert_ok).astype(bool)


# ------------------------------------------------------------------ Detektoren
def tmass_ks_sauber(df: pd.DataFrame, erlaubte_qualitaet: list[str], saettigung_mag: float) -> pd.Series:
    """True, wenn das 2MASS-Ks gemessen, gut (A/B) und nicht überbelichtet ist."""
    if "ks_m" not in df.columns or "tmass_ph_qual" not in df.columns:
        return pd.Series(False, index=df.index)
    qual = df["tmass_ph_qual"].map(lambda c: isinstance(c, str) and len(c) == 3 and c[2] in erlaubte_qualitaet)
    ks = pd.to_numeric(df["ks_m"], errors="coerce")
    return (qual.astype(bool) & ks.notna() & (ks > saettigung_mag)).astype(bool)


FEHLER_SPALTE = {"w1": "w1mpro_error", "w3": "w3mpro_error", "w4": "w4mpro_error", "ks": "ks_msigcom"}


def farb_fehler(df: pd.DataFrame, nah_ir: str, band: str) -> pd.Series:
    """Messfehler einer Farbe wie Ks − W3 (mag): beide Fehler quadratisch addiert. Fehlt einer: NaN."""
    def fehler(b):
        s = FEHLER_SPALTE[b]
        return pd.to_numeric(df[s], errors="coerce") if s in df.columns else pd.Series(np.nan, index=df.index)
    return np.sqrt(fehler(nah_ir) ** 2 + fehler(band) ** 2)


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
    for nah_ir in ("w1", "ks"):
        start = ergebnis["w1mpro"] if nah_ir == "w1" else ks
        for band in ("w3", "w4"):
            ergebnis[f"{nah_ir}_{band}"] = start - ergebnis[f"{band}mpro"]
            ergebnis[f"z_{nah_ir}_{band}"] = np.nan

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
                ergebnis.loc[maske, f"z_{nah_ir}_{band}"] = z_werte_gleitend(
                    ergebnis.loc[maske, gaia_farbe], ergebnis.loc[maske, f"{nah_ir}_{band}"],
                    farb_fehler(ergebnis.loc[maske], nah_ir, band), int(konfig.get("fenster_sterne", 401)),
                    int(konfig["min_sterne_pro_bin"]))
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
    spalten = ["source_id", "distanz_pc", "bp_rp", "abs_g", "w1_w3", "z_w1_w3", "w1_w4", "z_w1_w4",
               "ks_w3", "z_ks_w3", "ks_w4", "z_ks_w4", "ir_basis",
               "staerke_sigma", "auf_hauptreihe", "ruwe", "l", "b"]
    return kandidaten[spalten].sort_values("staerke_sigma", ascending=False)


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
    sichtbar = (hoehe < -float(grenze)) if grenze else np.zeros(len(df), bool)
    auswahl = wackelt & ~sichtbar
    kandidaten = df[auswahl].copy()
    kandidaten["ruwe_schwelle"] = schwelle[auswahl]
    kandidaten["hoehe_ueber_hauptreihe"] = hoehe[auswahl]
    spalten = ["source_id", "distanz_pc", "ruwe", "ruwe_schwelle", "hoehe_ueber_hauptreihe", "phot_g_mean_mag", "bp_rp",
               "abs_g", "l", "b"]
    return kandidaten[spalten].sort_values("ruwe", ascending=False)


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
    spalten = ["source_id", "distanz_pc", "v_tan_kms", "v_lsr_kms", "v_lsr_3d", "radial_velocity", "kategorie",
               "phot_g_mean_mag", "bp_rp", "l", "b"]
    return kandidaten[spalten].sort_values("v_lsr_kms", ascending=False)


def farbe_verfaelscht(df: pd.DataFrame, konfig: dict) -> pd.Series:
    """True, wo die BP−RP-Farbe nach Riello et al. (2021) verfälscht ist: |C*| > farbguete_sigma · σ_C*(G).
    Ohne Prüfwert (ältere Kacheln, Spalte leer) oder ohne Einstellung: nie verfälscht."""
    n_sigma = konfig.get("farbguete_sigma")
    if not n_sigma or "phot_bp_rp_excess_factor" not in df.columns:
        return pd.Series(False, index=df.index)
    c_stern, sigma = farbguete_c_stern(pd.to_numeric(df["phot_bp_rp_excess_factor"], errors="coerce"),
                                       df["bp_rp"], df["phot_g_mean_mag"])
    return pd.Series(np.nan_to_num(np.abs(c_stern) > float(n_sigma) * sigma, nan=0).astype(bool), index=df.index)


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
        kandidaten = ergebnis[(nachbarn >= 0) & (nachbarn < grenze)].copy()
        # Richtung: über oder unter dem Normalwert seiner Farbe (hr_z; Weiße Zwerge haben keinen -> "Weißer Zwerg")
        kandidaten["richtung"] = np.where(kandidaten["ist_weisser_zwerg"], "Weißer-Zwerg-Bereich",
                                          np.where(kandidaten["hr_z"] > 0, "zu lichtschwach", "zu hell"))
        spalten = ["source_id", "distanz_pc", "bp_rp", "abs_g", "hr_z", "nachbarn_im_diagramm", "richtung", "ruwe", "l", "b"]
        return kandidaten[spalten].sort_values("nachbarn_im_diagramm")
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


def fuehre_alle_aus(df: pd.DataFrame, konfig: dict) -> dict[str, pd.DataFrame]:
    """Startet alle Detektoren; ein Fehler in einem stoppt nicht die anderen."""
    ergebnisse: dict[str, pd.DataFrame] = {}
    for name, (funktion, abschnitt) in DETEKTOREN.items():
        try:
            ergebnisse[name] = funktion(df, konfig[abschnitt])
            log.info("Detektor %-22s: %d Treffer", name, len(ergebnisse[name]))
        except Exception:
            log.exception("Detektor %s ist fehlgeschlagen – wird übersprungen.", name)
            ergebnisse[name] = pd.DataFrame()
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
