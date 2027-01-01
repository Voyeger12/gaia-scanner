"""Detektor 4: Sonderlinge im HR-Diagramm."""

from __future__ import annotations

import numpy as np
import pandas as pd

from ..diagramm import nachbarn_im_diagramm, p_zufaellig_allein
from ..physik import entfernung_posterior, normal_verteilung, wahrscheinlichkeit_ueber_schwelle, z_werte_gleitend, ziehe_entfernungen
from .hr_stichprobe import farbe_verfaelscht, hr_sauber
from .infrarot_messung import tmass_ks_sauber
from .verdunkelungstest import verdunkelung
from .vorbereitung import parallaxenfehler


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


def _farbe_hell(df: pd.DataFrame) -> tuple[pd.Series, pd.Series]:
    """Ort im Diagramm, ohne Staub, wenn diese Werte da sind."""
    return df["bp_rp0"] if "bp_rp0" in df.columns else df["bp_rp"], df["abs_g0"] if "abs_g0" in df.columns else df["abs_g"]


def finde_hr_sonderlinge(df: pd.DataFrame, konfig: dict) -> pd.DataFrame:
    """Sterne, die für ihre Farbe viel zu hell oder viel zu lichtschwach sind.

    Standard (methode "dichte"): Stern steht im Farben-Helligkeits-Diagramm (fast) allein.
    'zu lichtschwach' wäre AUCH das, was eine teilweise Dyson-Sphäre bewirkt
    (sie verdeckt Sternlicht). Natürliche Erklärungen: metallarme Unterzwerge,
    Staub, fehlerhafte Parallaxen. 'zu hell': Riesen, unaufgelöste Doppelsterne.
    """
    # Nur Sterne, die verlässlich im Diagramm stehen – als Kandidaten UND als Vergleich. Verfälschte Farben füllten sonst die Gegend
    # unter der Hauptreihe auf
    verfaelscht = farbe_verfaelscht(df, konfig)
    df = df[~verfaelscht]
    sauber, uebersprungen = hr_sauber(df, konfig)
    auswahl = {"farbe_verfaelscht": int(verfaelscht.sum()), "nicht_sauber": int((~sauber).sum()), "sauber_uebersprungen": uebersprungen}
    df = df[sauber]
    if konfig.get("methode", "sigma") == "dichte" and int(_farbe_hell(df)[0].notna().sum()) >= int(konfig["min_sterne_dichte"]):
        return _einsam_oder_verdunkelt(df, konfig, auswahl)
    return _abstand_vom_normalwert(df, konfig)


def infrarot_farbe(df: pd.DataFrame, konfig: dict) -> tuple[np.ndarray, np.ndarray]:
    """Wie viel roter ist G − Ks als bei normalen Sternen gleicher BP−RP-Farbe? (mag, in Messfehlern; NaN ohne gutes Ks.)

    Ein Weißer und ein roter Zwerg, die als EIN Punkt erscheinen, stehen zwischen Hauptreihe und Weißen Zwergen und wirken dadurch wie ein
    verdunkelter Stern. In Ks verrät sich der rote Zwerg. Ein Stern, dem wirklich Licht fehlt, hätte normale Farben."""
    leer = np.full(len(df), np.nan)
    if not {"ks_m", "tmass_ph_qual", "phot_g_mean_mag"} <= set(df.columns):
        return leer, leer.copy()
    gut = tmass_ks_sauber(df, ["A", "B"], 4.5)
    farbe = (pd.to_numeric(df["phot_g_mean_mag"], errors="coerce") - pd.to_numeric(df["ks_m"], errors="coerce")).where(gut)
    fehler = pd.to_numeric(df["ks_msigcom"], errors="coerce") if "ks_msigcom" in df.columns else None
    sigma = pd.Series(np.nan, index=df.index, dtype=float)
    z = z_werte_gleitend(_farbe_hell(df)[0], farbe, fehler, sigma_aus=sigma)
    return (z * sigma).to_numpy(float), z.to_numpy(float)


def _einsam_oder_verdunkelt(df: pd.DataFrame, konfig: dict, auswahl: dict) -> pd.DataFrame:
    """Zwei Kriterien: im Diagramm (fast) allein – dicht besetzte Gruppen wie Riesenast, Doppelstern-Band und Weiße Zwerge fallen dadurch
    NICHT auf – oder tiefer als jede Hauptreihe, die Metallgehalt und Alter erlauben (verdunkelungstest.py)."""
    farbe, hell = _farbe_hell(df)
    fr, hr = float(konfig["dichte_farbe_mag"]), float(konfig["dichte_hell_mag"])
    schwelle_v = float(konfig["verdunkelung_sigma"])
    nachbarn = nachbarn_im_diagramm(farbe, hell, fr, hr, genau_bis=1000)
    bewertet = nachbarn >= 0
    grenze = max(float(konfig["min_nachbarn"]), float(konfig["max_anteil_nachbarn"]) * int(bewertet.sum()))     # relativ zur Stichprobe, mit Untergrenze
    if grenze > 1000:
        nachbarn = nachbarn_im_diagramm(farbe, hell, fr, hr)
    ergebnis = df.assign(nachbarn_im_diagramm=nachbarn).join(
        verdunkelung(df, konfig) if konfig.get("verdunkelung", True) else
        pd.DataFrame(dict.fromkeys(("unter_hauptreihe_mag", "verdunkelt_sigma", "min_metall"), np.nan), index=df.index))
    selten = bewertet & (nachbarn < grenze)
    dunkel = ((ergebnis["unter_hauptreihe_mag"] > 0) & (ergebnis["verdunkelt_sigma"] > schwelle_v)).to_numpy()
    ergebnis["hr_grund"] = np.where(selten & dunkel, "beides", np.where(dunkel, "verdunkelt", "selten"))
    # Wie wahrscheinlich hat jeder Stern bei glatter Verteilung zufällig weniger als 'grenze' Nachbarn? (exakt, siehe diagramm.py)
    ergebnis["p_allein"] = p_zufaellig_allein(farbe, hell, fr, hr, int(np.ceil(grenze)))
    # Auch in der weiteren Umgebung zu wenige Sterne (p = 1): Rand des Diagramms. Das ist ein seltener Sterntyp, aber keine prüfbare Lücke –
    # weder ein Zufallstreffer noch ein Beweis
    rand = (ergebnis["p_allein"] >= 1.0 - 1e-9).to_numpy()
    ergebnis.loc[rand, "p_allein"] = np.nan
    ergebnis.loc[rand & selten & ~dunkel, "hr_grund"] = "rand"
    ergebnis["ks_abweichung_mag"], ks_z = infrarot_farbe(ergebnis, konfig)
    paar = (ks_z > float(konfig["paar_ks_sigma"])) & (ergebnis["ks_abweichung_mag"].to_numpy(float) > float(konfig["paar_ks_min_mag"]))
    ergebnis["hr_erklaerung"] = pd.array(np.where(~dunkel, None, np.where(paar, "zwergenpaar", np.where(np.isfinite(ks_z), "farbe_normal", "ohne_ks"))), dtype="string")  # type: ignore[call-overload]

    kandidaten = ergebnis[selten | dunkel].copy()
    # Richtung: über oder unter dem Normalwert seiner Farbe (hr_z; Weiße Zwerge haben keinen -> "Weißer Zwerg")
    kandidaten["richtung"] = np.select(
        [kandidaten["ist_weisser_zwerg"], kandidaten["hr_grund"].isin(["beides", "verdunkelt"]), kandidaten["hr_z"] > 0],
        ["Weißer-Zwerg-Bereich", "unter jeder Hauptreihe", "zu lichtschwach"], "zu hell")
    nur_dunkel = (kandidaten["hr_grund"] == "verdunkelt").to_numpy()
    # Sicherheit: nur verdunkelt -> wie beim Infrarot Φ(z − Schwelle); sonst Anteil der möglichen Entfernungen, bei denen er allein steht
    kandidaten["p_hr"] = np.where(nur_dunkel, wahrscheinlichkeit_ueber_schwelle(kandidaten["verdunkelt_sigma"], schwelle_v),
                                  hr_wahrscheinlichkeit(kandidaten, farbe, hell, fr, hr, grenze))
    kandidaten["p_wert_hr"] = _p_wert_aus_beiden(kandidaten)
    spalten = ["source_id", "distanz_pc", "bp_rp", "abs_g", "hr_z", "nachbarn_im_diagramm", "richtung", "p_hr",
               "hr_grund", "hr_erklaerung", "ks_abweichung_mag", "unter_hauptreihe_mag", "verdunkelt_sigma", "min_metall", "p_wert_hr", "ruwe", "l", "b"]
    # Das Unerklärte zuerst: zu dunkel bei normaler Farbe, dann ungeprüft, dann echte Lücken, Zwergenpaare und seltene Typen am Rand
    rang = np.select([kandidaten["hr_erklaerung"].eq("farbe_normal").fillna(False), kandidaten["hr_erklaerung"].eq("ohne_ks").fillna(False),
                      kandidaten["hr_grund"].eq("selten"), kandidaten["hr_erklaerung"].eq("zwergenpaar").fillna(False)], [0, 1, 2, 3], 4)
    tabelle = kandidaten.assign(_rang=rang).sort_values(["_rang", "verdunkelt_sigma", "nachbarn_im_diagramm"], ascending=[True, False, True])[spalten]
    verdunkelt_bewertet = int(np.isfinite(ergebnis["verdunkelt_sigma"]).sum())
    tabelle.attrs["fehlalarme"] = {"erwartet": float(round(np.nansum(ergebnis["p_allein"]), 1)), "bewertet": int(ergebnis["p_allein"].notna().sum()), "methode": "bedingt_exakt",
                                   "arten": {"farbe_normal": int((rang == 0).sum()), "ohne_ks": int((rang == 1).sum()), "selten": int((rang == 2).sum()),
                                             "zwergenpaar": int((rang == 3).sum()), "rand": int((rang == 4).sum())},
                                   **auswahl, "verdunkelt_bewertet": verdunkelt_bewertet,
                                   # Verdunkelt: bei reinem Gauß-Rauschen erwartet (Systematik nicht enthalten)
                                   "verdunkelt_erwartet": round(float(verdunkelt_bewertet * normal_verteilung(-schwelle_v)), 3)}
    return tabelle


def _p_wert_aus_beiden(kandidaten: pd.DataFrame) -> np.ndarray:
    """p-Wert je Treffer: selten -> p_allein; verdunkelt -> Normalverteilung Φ(−z); am Rand des Diagramms keiner. Geprüft wurden immer beide Kriterien, darum das
    kleinere mal 2 (Bonferroni)."""
    grund = kandidaten["hr_grund"]
    p_selten = np.where(grund.isin(["selten", "beides"]), kandidaten["p_allein"], np.nan)
    p_dunkel = np.where(grund.isin(["verdunkelt", "beides"]), normal_verteilung(-kandidaten["verdunkelt_sigma"].to_numpy(float)), np.nan)
    return np.minimum(2.0 * np.fmin(p_selten, p_dunkel), 1.0)


def _abstand_vom_normalwert(df: pd.DataFrame, konfig: dict) -> pd.DataFrame:
    """Für kleine Stichproben (Kommandozeile): Abstand vom Median der Farbklasse in robusten Streuungen."""
    kandidaten = df[df["hr_z"].abs() > konfig["sigma_schwelle"]].copy()
    kandidaten["richtung"] = np.where(kandidaten["hr_z"] > 0, "zu lichtschwach", "zu hell")
    spalten = ["source_id", "distanz_pc", "bp_rp", "abs_g", "hr_z", "richtung", "ruwe", "l", "b"]
    return kandidaten[spalten].reindex(kandidaten["hr_z"].abs().sort_values(ascending=False).index)
