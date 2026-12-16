"""Detektor 4: Sonderlinge im HR-Diagramm."""

from __future__ import annotations

import numpy as np
import pandas as pd

from ..diagramm import nachbarn_im_diagramm, p_zufaellig_allein
from ..physik import (
    entfernung_posterior, farbguete_c_stern, geschwindigkeit_lsr, normal_verteilung, populations_wahrscheinlichkeit_quer,
    wahrscheinlichkeit_ueber_schwelle, ziehe_entfernungen)
from .vorbereitung import korrigierte_parallaxe, parallaxenfehler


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
    from .. import isochronen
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
            from ..extinktion import koeffizienten
            a_je_e, e_je_e = koeffizienten(farbe, pd.to_numeric(df["staub_e"], errors="coerce").to_numpy(float) if "staub_e" in df.columns else 0.0)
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
        # Wie wahrscheinlich hat jeder Stern bei glatter Verteilung zufällig weniger als 'grenze' Nachbarn? (exakt, siehe diagramm.py)
        p_allein = p_zufaellig_allein(farbe, hell, fr, hr, int(np.ceil(grenze)))
        # p-Wert je Treffer: selten -> diese Wahrscheinlichkeit; verdunkelt -> Normalverteilung Φ(−z);
        # beide Kriterien -> das kleinere mal 2 (Bonferroni, weil zwei Kriterien geprüft wurden)
        p_allein_s = pd.Series(p_allein, index=ergebnis.index)
        p_selten = np.where(kandidaten["hr_grund"] != "verdunkelt",
                            p_allein_s.loc[kandidaten.index].to_numpy(), np.nan)
        p_dunkel = np.where(kandidaten["hr_grund"] != "selten",
                            normal_verteilung(-kandidaten["verdunkelt_sigma"].to_numpy(float)), np.nan)
        kandidaten["p_wert_hr"] = np.minimum(2.0 * np.fmin(p_selten, p_dunkel), 1.0)
        spalten = ["source_id", "distanz_pc", "bp_rp", "abs_g", "hr_z", "nachbarn_im_diagramm", "richtung", "p_hr",
                   "hr_grund", "unter_hauptreihe_mag", "verdunkelt_sigma", "min_metall", "p_wert_hr", "ruwe", "l", "b"]
        tabelle = kandidaten[spalten].sort_values("nachbarn_im_diagramm")
        tabelle.attrs["fehlalarme"] = {"erwartet": float(round(np.nansum(p_allein), 1)),
                                       "bewertet": int((nachbarn >= 0).sum()), "methode": "bedingt_exakt",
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
