"""Detektor 2: unsichtbare Begleiter."""

from __future__ import annotations

import numpy as np
import pandas as pd

from ..physik import empirische_fdr, hoehe_ueber_hauptreihe, robuste_schwelle_je_klasse
from .begleitermasse import begleiter_art


# Gaia sieht im Spektrum die Linien BEIDER Sterne: Der Begleiter ist sichtbar, der Stern kein Fall für „unsichtbare Begleiter“
BEIDE_SICHTBAR = ("SB2", "SB2ScanAngleK1", "AstroSpectroSB2", "EclipsingSpectroSB2")
# Nur die Linien EINES Sterns, und sie pendeln hin und her: Bahn aus der Radialgeschwindigkeit
NUR_EINER_SICHTBAR = ("SB1", "SB1ScanAngleK1", "EclipsingSpectroSB1")


RANGFOLGE = ("kompakt", "dunkel", "paar", "planet", "brauner_zwerg", "stern")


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
    # Über ALLE Bahnen gerechnet, nicht nur die gemeldeten: Davon hängt ab, wie viele Zufallstreffer zu erwarten sind
    kandidaten = kandidaten.join(begleiter_art(df, hell, konfig)[auswahl])
    kandidaten["hoehe_ueber_hauptreihe"] = hoehe[auswahl]
    kandidaten["wackel_mas"] = wackeln_mas(kandidaten)
    # Bei unauffälligem RUWE (Bahn nur aus dem Spektrum) ist kein Wackeln gemessen
    kandidaten.loc[~wackelt[auswahl], "wackel_mas"] = np.nan
    # Gl. 3 dort: δa [AE] = δθ [mas] · D [kpc]. Bei dunklem Begleiter (l = 0) ist die Bahn a = δa · (1 + q)/q,
    # also IMMER größer als δa (Gl. 4/5) – δa ist eine Untergrenze für den Abstand der beiden Körper.
    kandidaten["wackel_ae"] = kandidaten["wackel_mas"] * kandidaten["distanz_pc"] / 1000.0
    spalten = ["source_id", "distanz_pc", "ruwe", "ruwe_schwelle", "hoehe_ueber_hauptreihe", "wackel_mas", "wackel_ae",
               "gaia_bahn", "begleiter_art", "begleiter_falsch", "fdr_ruwe", "q_ruwe", "p_wert_ruwe", "phot_g_mean_mag", "bp_rp", "abs_g", "l", "b"]
    # Das Seltene zuerst; die Masse der Treffer sind gewöhnliche Doppelsterne
    rang = kandidaten["begleiter_art"].map({a: i for i, a in enumerate(RANGFOLGE)}).astype("Float64").fillna(len(RANGFOLGE)).to_numpy(float)
    tabelle = kandidaten.assign(_rang=rang).sort_values(["_rang", "ruwe"], ascending=[True, False])[spalten]
    tabelle.attrs["fehlalarme"] = {"erwartet": float(round(np.nansum(tabelle["fdr_ruwe"]), 1)),
                                   "gespiegelt": fdr["gespiegelt"],
                                   "bewertet": int(np.sum(np.isfinite(df["ruwe"].to_numpy(float)))), "methode": "efron_lfdr",
                                   "gaia_bahnen": int(np.sum(bahn & ~sichtbar)),
                                   "arten": {a: int((kandidaten["begleiter_art"] == a).sum()) for a in RANGFOLGE},
                                   "doppelbild_ausgeschlossen": int(np.sum(wackelt & ~sichtbar & doppelbild))}
    return tabelle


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


def wackeln_mas(df: pd.DataFrame) -> np.ndarray:
    """Größe des Wackelns (mas, Streuung je Einzelmessung). DR4: gemessen – Gaia gibt an, wie stark die Einzelmessungen über ihren
    Messfehler hinaus um die geradlinige Bewegung streuen (astrometric_excess_noise); Sterne ohne Wert bleiben leer.
    Die Rechnung aus RUWE und Tabellenwerten (wackel_amplitude_mas) gilt nur für Kataloge ganz ohne diese Spalte (DR3). Verglichen an
    2 536 DR4-Sternen mit RUWE > 1,2 (16.12.2026) ergab sie im Median 1,38-mal so große Werte, bei 5 % fast doppelt so große."""
    if "astrometric_excess_noise" in df.columns and df["astrometric_excess_noise"].notna().any():
        return pd.to_numeric(df["astrometric_excess_noise"], errors="coerce").to_numpy(float)
    return wackel_amplitude_mas(df["ruwe"], df["phot_g_mean_mag"], df["parallax_error"] if "parallax_error" in df else None)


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
