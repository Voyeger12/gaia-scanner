"""Eingang aller Detektoren: aus Katalogwerten werden korrigierte Parallaxen, Helligkeiten und Farben."""

from __future__ import annotations

import numpy as np
import pandas as pd

from ..physik import (
    absolute_helligkeit, distanz_pc, galaktisch_kartesisch, raumgeschwindigkeit_galaktisch, staub_entlang, tangentialgeschwindigkeit,
    wirksame_parallaxe, z_werte_in_farbklassen)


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
    from .. import staubkarte
    pfad = konfig_hr.get("staubkarte")
    karte = staubkarte.lade(str(pfad)) if pfad and konfig_hr.get("staub_quelle", "gspphot") == "karte" else None
    if karte is None or not {"l", "b", "distanz_pc"} <= set(df.columns):
        return None
    e = staub_entlang(karte, df["l"], df["b"], df["distanz_pc"])
    if konfig_hr.get("karte_umrechnung", "kurve") == "kurve":
        # Abhängig von Farbe und Staubmenge, aus der Extinktionskurve der Karte und echten Sternspektren (extinktion.py)
        from ..extinktion import entroete
        a_g, e_farbe = entroete(pd.to_numeric(df["bp_rp"], errors="coerce").to_numpy(float), e)
        return pd.Series(a_g, index=df.index), pd.Series(e_farbe, index=df.index)
    return (pd.Series(e * float(konfig_hr.get("karte_a_g_je_e", 2.740)), index=df.index),
            pd.Series(e * float(konfig_hr.get("karte_e_bp_rp_je_e", 1.339)), index=df.index))


def staub_e_aus_karte(df: pd.DataFrame, konfig_hr: dict) -> np.ndarray:
    """Staubmenge E (Einheit der Karte) zwischen Sonne und Stern; NaN ohne Karte oder außerhalb."""
    from .. import staubkarte
    pfad = konfig_hr.get("staubkarte")
    karte = staubkarte.lade(str(pfad)) if pfad and konfig_hr.get("staub_quelle", "gspphot") == "karte" else None
    if karte is None or not {"l", "b", "distanz_pc"} <= set(df.columns):
        return np.full(len(df), np.nan)
    return staub_entlang(karte, df["l"], df["b"], df["distanz_pc"])


def staub_sigma_aus_karte(df: pd.DataFrame, konfig_hr: dict) -> np.ndarray:
    """Unsicherheit der Staubmenge E (obere Grenze, siehe staubkarte.erstelle_unsicherheit); 0 ohne Unsicherheits-Karte
    – dann bleibt es beim bisherigen Verhalten (Staub als genau bekannt behandelt)."""
    from .. import staubkarte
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


def ohne_fehlmessungen(df: pd.DataFrame, konfig_v: dict | None, parallaxe) -> pd.DataFrame:
    """Radialgeschwindigkeiten, die wahrscheinlich Fehlmessungen sind, gelten als unbekannt; die Raumbewegung enthält dann nur die
    Querbewegung. Neue Spalte rv_fehlmessung: die Wahrscheinlichkeit dafür (rv_pruefung.py). Ohne konfig_v ([geschwindigkeit]): keine Prüfung."""
    if konfig_v is None or not {"l", "b"} <= set(df.columns):
        return df
    from ..rv_pruefung import ausreisser_wahrscheinlichkeit
    df["rv_fehlmessung"] = ausreisser_wahrscheinlichkeit(df, konfig_v["sonne_pekuliar_kms"])
    verworfen = df["rv_fehlmessung"] > float(konfig_v["rv_fehlmessung_grenze"])
    if verworfen.any():
        df["radial_velocity"] = pd.to_numeric(df["radial_velocity"], errors="coerce").astype(float).mask(verworfen)
        df["vx"], df["vy"], df["vz"] = raumgeschwindigkeit_galaktisch(df["ra"], df["dec"], df["pmra"], df["pmdec"], df["radial_velocity"], parallaxe)
    return df


def bereite_vor(df: pd.DataFrame, konfig_hr: dict, nullpunkt_mas: float = 0.0, fehler_faktor: float = 1.0,
                konfig_v: dict | None = None) -> pd.DataFrame:
    """Berechnet abgeleitete Größen, die mehrere Detektoren brauchen.

    nullpunkt_mas: Parallaxen-Nullpunkt (gilt nur, wenn die Tabelle keine eigene Spalte dafür hat).
    fehler_faktor: um so viel größer als angegeben ist der Parallaxenfehler wirklich (config.toml parallaxe_fehler_faktor).
    konfig_v: Abschnitt [geschwindigkeit]; damit werden falsche Radialgeschwindigkeiten aussortiert (ohne_fehlmessungen).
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
    df = ohne_fehlmessungen(df, konfig_v, p)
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
