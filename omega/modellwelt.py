"""Modellwelt für ΩA: künstliche Sterne mit bekannter Wahrheit (.venv: python -m omega.modellwelt [Anzahl]).

Simulation, keine Beobachtung: Zahlen aus der Modellwelt stehen nie in einer Zahl mit echten Sternen (Plan 10.10).

Wahrheit je Stern: Metallgehalt und Alter (Punkt auf einer PARSEC-Isochrone aus scanner/tabellen/isochronen_parsec.json), Entfernung
(gleichmäßig im Volumen bis 250 pc), Staub (A_V wächst mit der Entfernung), Quergeschwindigkeit (dünne und dicke Scheibe),
Ursache einer Auffälligkeit (keine, Staubscheibe, Nachbarlicht, zu klein angegebener Fehler) und ein künstliches „Spektrum“ aus 8
glatten Koeffizienten. Was die Isochronen nicht liefern (Infrarotfarben, Messschärfe, Erkennung schwacher WISE-Quellen), kommt
aus empirischen Kurven von Trainingssternen (Datentor, Rolle training). Aus der Wahrheit entstehen Katalogspalten; Merkmale und
Messfehler rechnen argus/merkmale.py und der Herkunftsgraph, genau wie bei echten Sternen.

Schutz vor Abkürzungen (shortcut_pruefung): Bäume dürfen eine Ursache nicht allein aus Begleitmerkmalen ohne Photometrie sicher
erkennen. Erste Fassung (21.12.2026, verworfen): Nachbarlicht immer mit Nachbarn in 2 bis 6″ und eigener WISE-Gruppe, „Fehler zu
klein“ immer genau 0,4-fach. Ergebnis der kombinierten Prüfung damals: AUC Staubscheibe 0,912, Nachbarlicht 0,988, Fehler zu klein
0,838. Seitdem: Umgebung für alle Sterne aus derselben Verteilung, Fehlerangaben mit eigener Streuung, unaufgelöste Hintergrund-
quellen, nur teilweise Verschiebung des Lichtschwerpunkts. Die Prüfung selbst ist unverändert; zwei Teilprüfungen kamen dazu.

Jeder Stern wird zweimal beobachtet: wie DR4 und wie DR3 (Parallaxenfehler / 0,66, Eigenbewegungsfehler / 0,34 [gemessen, Plan 13]),
mit unabhängigem Rauschen. Das ist das Material für L3 (gleicher Stern, andere Beobachtung).
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

from argus import merkmale as M
from omega import herkunft as H
from omega.schnittstellen import MODELLWELT_EINGABEN

ORDNER = Path("daten/omega/modellwelt")
ISO = Path(__file__).resolve().parents[1] / "scanner" / "tabellen" / "isochronen_parsec.json"
ZUFALL = 20261221_10
BAENDER = {"j_m": "g_j", "h_m": "g_h", "ks_m": "g_ks", "w1mpro": "g_w1", "w2mpro": "g_w2", "w3mpro": "g_w3", "w4mpro": "g_w4"}
A_JE_AV = {"j_m": 0.243, "h_m": 0.131, "ks_m": 0.078, "w1mpro": 0.039, "w2mpro": 0.026, "w3mpro": 0.040, "w4mpro": 0.028}   # argus/pruefaufgaben.py
A_G_JE_AV, E_BPRP_JE_AV = 0.835, 0.415          # Näherung für Gaia bei mittlerer Farbe; in der Modellwelt ist sie per Definition wahr
DR3_FAKTOR = {"parallax": 1 / 0.66, "pm": 1 / 0.34}
URSACHEN = ("keine", "staubscheibe", "nachbarlicht", "fehler_zu_klein")
SPEKTRUM = 8


def eichkurven(tor, anzahl: int = 200_000) -> dict:
    """Empirische Kurven aus Trainingssternen: Farben gegen BP−RP, Messschärfen gegen Helligkeit, Erkennung von W3 und W4."""
    from omega.herkunft import kurve
    nummern = tor.nummern("training")
    nummern = np.sort(np.random.default_rng(ZUFALL).choice(nummern, min(anzahl, len(nummern)), replace=False))
    spalten = [s for s in M.SPALTEN if s != "source_id"] + ["parallax_error", "pmra_error", "pmdec_error"]
    d = tor.lade(nummern, spalten, "eingabe")
    g, f = d["phot_g_mean_mag"].to_numpy(float), d["bp_rp"].to_numpy(float)
    q = d["ph_qual"].fillna("").astype(str).str.ljust(4)
    aus: dict = {"farben": {}, "fehler": {}, "erkennung": {}, "verteilungen": {}}
    for band in BAENDER:
        x, y = kurve(f, g - d[band].to_numpy(float), breite=0.1)
        aus["farben"][band] = [x.tolist(), y.tolist()]
    for name, x, y in (("g", g, d["phot_g_mean_flux_over_error"]), ("parallax", g, d["parallax_error"]), ("pm", g, d["pmra_error"]),
                       ("bp", g, d["phot_bp_mean_flux_over_error"]), ("rp", g, d["phot_rp_mean_flux_over_error"]),
                       ("ks_m", d["ks_m"], d["ks_msigcom"]), ("w1mpro", d["w1mpro"], d["w1mpro_error"]),
                       ("w3mpro", d["w3mpro"], d["w3mpro_error"]), ("w4mpro", d["w4mpro"], d["w4mpro_error"])):
        k = kurve(np.asarray(x, float), np.log10(np.asarray(y, float)), breite=0.25)
        aus["fehler"][name] = [k[0].tolist(), k[1].tolist()]
    for band, i in (("w3mpro", 2), ("w4mpro", 3)):
        x = d[band].to_numpy(float)
        ja = q.str[i].isin(["A", "B", "C"]).to_numpy().astype(float)
        k = kurve(x, ja, breite=0.25)
        aus["erkennung"][band] = [k[0].tolist(), k[1].tolist()]
    for s in ("ruwe", "astrometric_excess_noise", "farbguete_c_stern", "ipd_frac_multi_peak", "ipd_gof_harmonic_amplitude", "ir_nachbar_abstand",
              "wise_abstand"):
        w = d[s].to_numpy(float)
        # Dichtes Gitter mit logarithmisch verfeinertem oberem Rand. Mit nur 101 Punkten verteilte die lineare Interpolation das
        # oberste Prozent gleichmäßig bis zum Maximum (gefunden am 21.12.2026: Farbgüte, 99,5-%-Quantil 43 statt 2,7).
        p = np.unique(np.r_[np.linspace(0, 1, 1001), 1 - np.logspace(-3, np.log10(1 / len(w)), 40)])
        aus["verteilungen"][s] = {"p": p.tolist(), "q": np.nanquantile(w, p).tolist()}
    aus["sterne"] = len(d)
    return aus


def _ziehe(quantile: list[float] | dict, n: int, rng: np.random.Generator) -> np.ndarray:
    """Zieht aus einer Quantiltabelle: {"p": Stufen, "q": Werte} oder (alte Form) Werte auf gleichmäßigen Stufen."""
    if isinstance(quantile, dict):
        return np.interp(rng.random(n), quantile["p"], quantile["q"])
    return np.interp(rng.random(n), np.linspace(0, 1, len(quantile)), quantile)


def _kurve(k: list, x: np.ndarray) -> np.ndarray:
    return np.interp(x, np.asarray(k[0]), np.asarray(k[1]))


def wahrheit(n: int, rng: np.random.Generator, kurven: dict) -> pd.DataFrame:
    """Die Sterne und ihre Umgebung: nichts hiervon ist beobachtet. Umgebung und Störungen gehören zum Stern, nicht zum Release."""
    iso = json.loads(ISO.read_text(encoding="utf-8"))["isochronen"]
    wahl = rng.integers(0, len(iso), n)
    farbe0, mg0 = np.empty(n), np.empty(n)
    for i, k in enumerate(iso):
        hier = np.flatnonzero(wahl == i)
        if len(hier):
            f, m = np.asarray(k["farbe"]), np.asarray(k["m_g"])
            # Punkt entlang der Isochrone, häufiger bei schwachen Sternen (mehr massearme Sterne)
            t = rng.beta(2.0, 1.2, len(hier))
            j = np.clip((t * (len(f) - 1)).astype(int), 0, len(f) - 2)
            a = t * (len(f) - 1) - j
            farbe0[hier], mg0[hier] = f[j] + a * (f[j + 1] - f[j]), m[j] + a * (m[j + 1] - m[j])
    d = 250 * rng.random(n) ** (1 / 3)
    d = np.maximum(d, 5.0)
    av = rng.gamma(2.0, 0.25, n) * d / 1000            # im Mittel 0,5 mag je kpc
    dick = rng.random(n) < np.where(np.asarray([iso[i]["mh"] for i in wahl]) < -0.8, 0.6, 0.08)
    v = np.abs(rng.normal(0, np.where(dick, 70.0, 30.0))) + np.abs(rng.normal(0, 10, n))
    ursache = rng.choice(len(URSACHEN), n, p=[0.85, 0.05, 0.05, 0.05])
    mh = np.asarray([iso[i]["mh"] for i in wahl])
    k = np.arange(1, SPEKTRUM + 1)
    spektrum = np.cos(k[None, :] * np.pi * np.clip((farbe0[:, None] + 0.5) / 4.5, 0, 1)) + 0.15 * mh[:, None] * np.sin(k[None, :] * 0.7)
    # Umgebung für ALLE Sterne aus derselben empirischen Verteilung, damit die Umgebung allein keine Ursache verrät
    abstand = _ziehe(kurven["verteilungen"]["ir_nachbar_abstand"], n, rng)
    # Nachbarlicht, zwei Arten zu gleichen Teilen: (a) ein aufgelöster Nachbar unter 8″, den 2MASS führt; (b) eine unaufgelöste
    # Hintergrundquelle unter 1,5″ im selben Bildpunkt, die 2MASS nicht führt und den Lichtschwerpunkt kaum verschiebt (zufällige
    # Überlagerung, wie in echten Daten). Viele Sterne mit nahem Nachbarn haben keine Verschmelzung.
    # Ursache 3 (Fehler zu klein) gehört zum Beobachtungsprozess und wird je Release gezogen (beobachte), nicht hier.
    unaufgeloest = (ursache == 2) & (rng.random(n) < 0.5)
    ursache = np.where((ursache == 2) & ~unaufgeloest & (abstand >= 8), 0, ursache)
    ursache = np.where(ursache == 3, 0, ursache)
    trennung = np.where(unaufgeloest, rng.uniform(0.2, 1.5, n), abstand)      # Abstand der Licht spendenden Quelle
    # Spalten ohne Vorsilbe: Physik des Sterns. "umgebung_": Ort am Himmel, in jeder Beobachtung gleich.
    w = pd.DataFrame({"farbe0": farbe0, "mg0": mg0, "mh": mh, "log_alter": [iso[i]["log_alter"] for i in wahl], "distanz_pc": d,
                      "a_v": av, "v_tan": v, "dicke_scheibe": dick, "ursache": ursache,
                      "scheibe_w3": (ursache == 1) * rng.uniform(0.3, 1.5, n), "scheibe_w4": (ursache == 1) * rng.uniform(0.5, 2.5, n),
                      "umgebung_nachbar_abstand": abstand, "umgebung_wise_mates": (rng.random(n) < 0.05).astype(float),
                      "umgebung_trennung": trennung, "umgebung_unaufgeloest": unaufgeloest,
                      "umgebung_anteil_nachbar": (ursache == 2) * rng.uniform(0.05, 0.3, n),
                      # WISE trennt nahe Quellen teilweise: der Lichtschwerpunkt wandert nur um einen Teil des vollen Wegs
                      "umgebung_verschiebung": rng.uniform(0, 1, n)})
    for j in range(SPEKTRUM):
        w[f"spektrum_{j}"] = spektrum[:, j]
    return w[np.isfinite(w["mg0"]) & np.isfinite(w["farbe0"])].reset_index(drop=True)


def beobachte(w: pd.DataFrame, kurven: dict, rng: np.random.Generator, release: str = "dr4") -> tuple[pd.DataFrame, dict[str, np.ndarray]]:
    """Katalogspalten wie im echten Katalog, mit Rauschen gemäß den Fehlerkurven. release: dr4 oder dr3.

    Rückgabe: Katalog und Wahrheit dieses Beobachtungsprozesses (Versatz des Lichtschwerpunkts ohne Nachbarlicht, Faktor des
    angegebenen Fehlers, Ursache „Fehler zu klein“). Beide ändern sich von Release zu Release."""
    n = len(w)
    prozess = {"versatz": _ziehe(kurven["verteilungen"]["wise_abstand"], n, rng), "fehler_zu_klein": rng.random(n) < 0.05}
    # angegebene Fehler streuen um die Kurve (0,25 dex); bei "fehler_zu_klein" zusätzlich 0,5- bis 0,9-fach zu klein (Gruppen überlappen)
    prozess["faktor_angabe"] = 10 ** rng.normal(0, 0.25, n) * np.where(prozess["fehler_zu_klein"], rng.uniform(0.5, 0.9, n), 1.0)
    d, av = w["distanz_pc"].to_numpy(), w["a_v"].to_numpy()
    g_wahr = w["mg0"].to_numpy() + 5 * np.log10(d) - 5 + A_G_JE_AV * av
    farbe_wahr = w["farbe0"].to_numpy() + E_BPRP_JE_AV * av
    df = pd.DataFrame({"source_id": np.arange(n, dtype=np.int64)})
    foe_g = 10 ** _kurve(kurven["fehler"]["g"], g_wahr)
    df["phot_g_mean_flux_over_error"] = foe_g
    prozess["rauschen_g"] = rng.normal(0, 1.0857 / foe_g)
    df["phot_g_mean_mag"] = g_wahr + prozess["rauschen_g"]
    bp, rp = 10 ** _kurve(kurven["fehler"]["bp"], g_wahr), 10 ** _kurve(kurven["fehler"]["rp"], g_wahr)
    df["phot_bp_mean_flux_over_error"], df["phot_rp_mean_flux_over_error"] = bp, rp
    prozess["rauschen_bp_rp"] = rng.normal(0, 1.0857 * np.hypot(1 / bp, 1 / rp))
    df["bp_rp"] = farbe_wahr + prozess["rauschen_bp_rp"]
    plx = 1000 / d
    fp = 1.0 if release == "dr4" else DR3_FAKTOR["parallax"]
    fpm = 1.0 if release == "dr4" else DR3_FAKTOR["pm"]
    plx_fehler = fp * 10 ** _kurve(kurven["fehler"]["parallax"], g_wahr)
    df["parallax_error"] = plx_fehler
    prozess["rauschen_parallax"] = rng.normal(0, plx_fehler)
    df["parallax"] = plx + prozess["rauschen_parallax"]
    df["parallaxe_nullpunkt"] = 0.0
    winkel = rng.uniform(0, 2 * np.pi, n)
    pm = w["v_tan"].to_numpy() / (4.740470463533348 * d / 1000)
    pm_fehler = fpm * 10 ** _kurve(kurven["fehler"]["pm"], g_wahr)
    prozess["rauschen_pmra"], prozess["rauschen_pmdec"] = rng.normal(0, pm_fehler), rng.normal(0, pm_fehler)
    prozess["erwartet_pmra"], prozess["erwartet_pmdec"] = pm * np.cos(winkel), pm * np.sin(winkel)
    df["pmra"], df["pmdec"] = prozess["erwartet_pmra"] + prozess["rauschen_pmra"], prozess["erwartet_pmdec"] + prozess["rauschen_pmdec"]
    prozess["erwartet_g"], prozess["erwartet_bp_rp"], prozess["erwartet_parallax"] = g_wahr, farbe_wahr, plx
    bander = {}
    for band, merkmal in BAENDER.items():
        farbe_x = _kurve(kurven["farben"][band], w["farbe0"].to_numpy())
        bander[band] = w["mg0"].to_numpy() + 5 * np.log10(d) - 5 - farbe_x + A_JE_AV[band] * av
    # Störungen (Wahrheit): Staubscheibe macht W3 und W4 heller (kleinere Magnitude, G − W3 größer); Nachbarlicht macht alle
    # WISE-Bänder heller und verschiebt den Lichtschwerpunkt um anteil × Abstand. Getrennt gespeichert: rauschfreier Wert ohne
    # Störung (band_*), systematische Störung je Ursache (stoerung_*), gezogenes Rauschen (rauschen_*).
    anteil, abstand = w["umgebung_anteil_nachbar"].to_numpy(), w["umgebung_nachbar_abstand"].to_numpy()
    for b in BAENDER:
        prozess[f"band_{b}"] = bander[b].copy()
        prozess[f"stoerung_scheibe_{b}"] = -w["scheibe_w3"].to_numpy() if b == "w3mpro" else -w["scheibe_w4"].to_numpy() if b == "w4mpro" else np.zeros(n)
        prozess[f"stoerung_nachbar_{b}"] = -2.5 * np.log10(1 + anteil) if b.startswith("w") else np.zeros(n)
        bander[b] = bander[b] + prozess[f"stoerung_scheibe_{b}"] + prozess[f"stoerung_nachbar_{b}"]
        prozess[f"erwartet_{b}"] = bander[b].copy()
    df["ext_flag"], df["wise_mates"] = 0.0, w["umgebung_wise_mates"].to_numpy()
    df["ir_nachbar_abstand"] = abstand
    df["wise_abstand"] = np.hypot(prozess["versatz"], w["umgebung_verschiebung"].to_numpy() * anteil / (1 + anteil) * w["umgebung_trennung"].to_numpy())
    faktor_angabe = prozess["faktor_angabe"]
    qual = np.full((n, 4), "A")
    for band, fkurve in (("j_m", "ks_m"), ("h_m", "ks_m"), ("ks_m", "ks_m"), ("w1mpro", "w1mpro"), ("w2mpro", "w1mpro"), ("w3mpro", "w3mpro"),
                         ("w4mpro", "w4mpro")):
        sig = 10 ** _kurve(kurven["fehler"][fkurve], bander[band])
        prozess[f"rauschen_{band}"] = rng.normal(0, sig)
        df[band] = bander[band] + prozess[f"rauschen_{band}"]
        if band in ("ks_m", "w1mpro", "w3mpro", "w4mpro"):
            angegeben = faktor_angabe * sig
            df["ks_msigcom" if band == "ks_m" else f"{band}_error"] = angegeben
    for band, i in (("w3mpro", 2), ("w4mpro", 3)):
        erkannt = rng.random(n) < np.clip(_kurve(kurven["erkennung"][band], df[band].to_numpy()), 0, 1)
        qual[~erkannt, i] = "U"
        # Wie in AllWISE: bei einer Obergrenze gibt es keinen Fehler. Sonst verriete der Fehler die Helligkeit eines nicht
        # gemessenen Bandes (gefunden am 21.12.2026: Staubscheiben-AUC 0,71 allein aus W4-Fehlern nicht gemessener Sterne)
        df.loc[~erkannt, f"{band}_error"] = np.nan
    df["ph_qual"] = ["".join(z) for z in qual]
    df["tmass_ph_qual"] = "AAA"
    for s in ("ruwe", "astrometric_excess_noise", "farbguete_c_stern", "ipd_frac_multi_peak", "ipd_gof_harmonic_amplitude"):
        df[s] = _ziehe(kurven["verteilungen"][s], n, rng)
    df, _, _ = H.neu_berechnen(df, H.roh())                               # parallax_over_error, Entfernung, abs_g, v_tan
    return df, prozess


def erzeuge(kurven: dict, n: int, samen: int = ZUFALL) -> dict[str, np.ndarray]:
    """Wahrheit, zwei Beobachtungen und das Spektrum als Felder für Omega-XS."""
    rng = np.random.default_rng(samen)
    w = wahrheit(n, rng, kurven)
    aus: dict[str, np.ndarray] = {}
    for release in ("dr4", "dr3"):
        df, prozess = beobachte(w, kurven, rng, release)
        aus[f"m_{release}"] = M.berechne(df)[:, :len(H.EINGABE)]
        aus[f"f_{release}"] = M.messfehler(df)
        for k, v in prozess.items():
            if k.startswith(("band_", "stoerung_")):
                if release == "dr4":                       # Physik und Umgebung: in beiden Beobachtungen gleich, einmal gespeichert
                    vorsilbe = "umgebung_" if k.startswith("stoerung_nachbar") else "wahr_"
                    aus[vorsilbe + k] = np.asarray(v)
            else:
                aus[f"prozess_{release}_{k}"] = np.asarray(v)
        # Ursache dieser Beobachtung: Physik und Umgebung (1, 2) gehen vor; sonst 3, wenn der Prozess die Fehler zu klein angibt
        aus[f"ursache_{release}"] = np.where(w["ursache"].to_numpy() > 0, w["ursache"].to_numpy(), np.where(prozess["fehler_zu_klein"], 3, 0))
    spektrum = w[[f"spektrum_{j}" for j in range(SPEKTRUM)]].to_numpy()
    aus["spektrum"] = (spektrum + rng.normal(0, 0.02, spektrum.shape)).astype(np.float32)
    aus["spektrum_wahr"] = spektrum.astype(np.float32)
    for s in ("distanz_pc", "a_v", "mh", "log_alter", "ursache", "v_tan", "farbe0", "mg0", "scheibe_w3", "scheibe_w4"):
        aus[f"wahr_{s}"] = w[s].to_numpy()
    for s in ("nachbar_abstand", "wise_mates", "anteil_nachbar", "verschiebung", "trennung", "unaufgeloest"):
        aus[f"umgebung_{s}"] = w[f"umgebung_{s}"].to_numpy()
    aus["wahr_entfernungsmodul"] = 5 * np.log10(w["distanz_pc"].to_numpy()) - 5
    return aus


# Was Omega als Eingabe sehen darf. Alles andere in der Welt (wahr_, umgebung_, prozess_, ursache_, spektrum_wahr) ist Wahrheit:
# nur für Sonden, Ziele und Bewertung.
EINGABEN = MODELLWELT_EINGABEN


def eingaben(welt: dict[str, np.ndarray]) -> dict[str, np.ndarray]:
    """Die einzigen Felder der Modellwelt, die als Eingabe in ein Netz dürfen."""
    return {k: welt[k] for k in EINGABEN}


def shortcut_pruefung(welt: dict[str, np.ndarray]) -> dict:
    """Schutz vor Abkürzungen in der Modellwelt. Bäume (Cross-Fitting über 3 Teile) sagen jede Ursache gegen „keine“ voraus, mit
    zwei Gruppen von Begleitmerkmalen ohne Photometrie:
      umgebung: Nachbar, Versatz, WISE-Gruppe, Astrometrie-Güte, Bildform. Soll nahe 0,5 liegen; Nachbarlicht darf einen Hinweis geben
                (die Verschiebung des Lichtschwerpunkts ist echte Evidenz), aber keine sichere Erkennung.
      fehler:   die angegebenen Fehler. Sie hängen über das Fehlermodell von der Helligkeit ab und sind bei „Fehler zu klein“ die
                eigentliche Evidenz; allein sollen sie trotzdem keine sichere Erkennung erlauben.
    Ziel der Gestaltung: Ursachen lassen sich nur durch das Zusammenspiel mehrerer Belege trennen (Aufgabe F2, Kombination K1)."""
    from sklearn.ensemble import HistGradientBoostingClassifier
    from sklearn.metrics import roc_auc_score
    from sklearn.model_selection import cross_val_predict
    umgebung = [H.EINGABE.index(m) for m in ("lg_ruwe", "lg_rauschen", "lg_schaerfe_g", "lg_schaerfe_parallaxe", "nachbar", "wise_versatz",
                                               "ausgedehnt", "wise_gruppe", "doppelbild", "schiefes_bild")]
    fehler = welt["f_dr4"][:, [M.BEWERTET.index(m) for m in ("bp_rp", "g_ks", "g_w1", "g_w3", "g_w4")]]
    lg_fehler = np.log10(np.where(fehler > 0, fehler, np.nan))
    # "kombiniert" ist die ursprüngliche Prüfung (Umgebung und Fehler zusammen) und bleibt der Maßstab; die zwei Teile zeigen, woher
    # ein Hinweis kommt
    gruppen = {"kombiniert": np.c_[welt["m_dr4"][:, umgebung], lg_fehler], "umgebung": welt["m_dr4"][:, umgebung], "fehler": lg_fehler}
    u = welt["ursache_dr4"].astype(int)
    aus: dict = {}
    for name, x in gruppen.items():
        x = x[:, [j for j in range(x.shape[1]) if np.isfinite(x[:, j]).any() and np.nanstd(x[:, j]) > 0]]   # leere und feste Spalten weg
        aus[name] = {}
        paare = [(0, k) for k in range(1, len(URSACHEN))] + [(1, 2), (1, 3), (2, 3)]   # gegen „keine“ und Ursache gegen Ursache
        for a, k in paare:
            w = (u == a) | (u == k)
            p = cross_val_predict(HistGradientBoostingClassifier(random_state=ZUFALL), x[w], (u[w] == k).astype(int), cv=3, method="predict_proba")[:, 1]
            aus[name][URSACHEN[k] if a == 0 else f"{URSACHEN[a]}_gegen_{URSACHEN[k]}"] = float(roc_auc_score((u[w] == k).astype(int), p))
    return aus


def main(n: int) -> None:
    from omega.datentor import Datentor
    ORDNER.mkdir(parents=True, exist_ok=True)
    datei = ORDNER / "eichkurven.json"
    if not datei.exists():
        datei.write_text(json.dumps(eichkurven(Datentor())), encoding="utf-8")
    kurven = json.loads(datei.read_text(encoding="utf-8"))
    welt = erzeuge(kurven, n)
    np.savez_compressed(ORDNER / f"welt_{n}.npz", **welt)  # type: ignore[arg-type]
    print(json.dumps({"sterne": int(len(welt["m_dr4"])), "ursachen_dr4": np.bincount(welt["ursache_dr4"].astype(int)).tolist(), "fehler_zu_klein_in_beiden_releases": int((welt["prozess_dr4_fehler_zu_klein"] & welt["prozess_dr3_fehler_zu_klein"]).sum()),
                      "w3_gemessen": float(np.isfinite(welt["m_dr4"][:, H.EINGABE.index("g_w3")]).mean()),
                      "abs_g_median": float(np.nanmedian(welt["m_dr4"][:, 0])),
                      "shortcut_auc_nur_begleitmerkmale": shortcut_pruefung(welt)}, indent=1))


if __name__ == "__main__":
    main(int(sys.argv[1]) if len(sys.argv) > 1 else 200_000)
