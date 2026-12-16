"""Detektor 1: Infrarot-Überschuss."""

from __future__ import annotations

import logging

import numpy as np
import pandas as pd

from ..physik import empirische_fdr, gespiegelte_fehlalarme, wahrscheinlichkeit_ueber_schwelle, z_werte_gleitend, z_werte_in_farbklassen
from ..sternfarben import ohne_ueberschuss, ueber_photosphaere
from .infrarot_hintergrund import HINTERGRUND_SPALTEN, ergaenze_hintergrund
from .infrarot_schwach import bewerte_schwache
from .infrarot_umgebung import UNTER_GRENZE_MAG, fremd_wahrscheinlichkeit, fremdes_licht
from .infrarot_messung import farb_fehler, infrarot_roetung, stoerungen, tmass_ks_sauber, wise_band_sauber, wise_verschmolzen

log = logging.getLogger(__name__)

Z_SPALTEN = ["z_ks_w3", "z_ks_w4", "z_w1_w3", "z_w1_w4"]
AUSGABE = ["source_id", "distanz_pc", "bp_rp", "abs_g", "w1_w3", "z_w1_w3", "w1_w4", "z_w1_w4", "ks_w3", "z_ks_w3", "ks_w4", "z_ks_w4", "ir_basis",
           *HINTERGRUND_SPALTEN, "staerke_sigma", "p_infrarot", "p_fremd", "fdr_infrarot", "q_infrarot", "p_wert_infrarot", "ks_w3_ueber_photosphaere",
           "photosphaere_bestaetigt", "ir_vorbehalt", "wise_verschmolzen", "auf_hauptreihe", "ruwe", "l", "b"]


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


def sicher_sichtbar(df: pd.DataFrame, start: pd.Series, nah_ir: str, band: str, roetung: np.ndarray, konfig: dict) -> np.ndarray:
    """Sähe WISE den Stern in diesem Band auch OHNE Überschuss? Nur dann sagt eine Messung etwas über ihn. Sonst hinge es vom Überschuss
    selbst (oder von einer zufälligen Galaxie dahinter) ab, ob der Stern überhaupt bewertet wird.
    Ohne ekliptische Breite gilt die strengste Grenze."""
    grenzen = np.asarray(konfig[f"{band}_sichtbar_mag"], float)
    breite = np.abs(pd.to_numeric(df["ecl_lat"], errors="coerce").to_numpy(float)) if "ecl_lat" in df.columns else np.zeros(len(df))
    klasse = np.digitize(np.nan_to_num(breite), np.asarray(konfig["sichtbar_ekliptik_grad"], float)) - 1
    # erwartete Helligkeit am Himmel: Staub schwächt Ks stärker als W3/W4, die Rötung kommt also wieder dazu
    with np.errstate(invalid="ignore"):
        return ohne_ueberschuss(start, df[gaia_farbe(df)], nah_ir, band) - roetung < grenzen[klasse]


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
            ergebnis[f"_schwach_{band}"] = ergebnis[f"_schwach_{band}_treffer"] = np.nan
            ergebnis[f"_unbelegt_{band}"] = False
    min_sterne = int(konfig["min_sterne_pro_bin"])
    for nah_ir, gruppe in vergleichsgruppen(df, konfig):
        for band in ("w3", "w4"):
            name = f"{nah_ir}_{band}"
            gemessen = wise_band_sauber(df, band, list(konfig["erlaubte_qualitaet"]))
            sichtbar = sicher_sichtbar(df, start[nah_ir], nah_ir, band, roetung[name], konfig)
            maske = gruppe & gemessen & sichtbar
            if maske.sum() < min_sterne:
                log.info("Zu wenige saubere %s/%s-Messungen für eine Statistik.", nah_ir.upper(), band.upper())
                continue
            farbe, wert = ergebnis.loc[maske, gaia_farbe(df)], ergebnis.loc[maske, name]
            if konfig.get("methode", "klassen") == "gleitend":
                fehler = np.hypot(farb_fehler(ergebnis.loc[maske], nah_ir, band), roetung_sigma[name][maske.to_numpy()])
                sigma = pd.Series(np.nan, index=ergebnis.index[maske])
                ergebnis.loc[maske, f"z_{name}"] = z_werte_gleitend(farbe, wert, fehler, int(konfig["fenster_sterne"]), min_sterne, sigma_aus=sigma)
                ergebnis.loc[maske, f"_sigma_{name}"] = sigma
                if nah_ir == "ks" and {"l", "b"} <= set(df.columns):
                    z = ergebnis.loc[maske, f"z_{name}"]
                    vergleich = pd.DataFrame({"farbe": farbe, "erwartung": wert - z * sigma, "streuung": np.sqrt(np.maximum(sigma ** 2 - np.nan_to_num(fehler) ** 2, 0.0))})
                    _ergaenze_schwache(ergebnis, gruppe & ~sichtbar & ~wise_verschmolzen(df, konfig) & ergebnis[gaia_farbe(df)].notna(), gemessen,
                                       vergleich[z.notna()], roetung_sigma[name], band, konfig)
            else:
                ergebnis.loc[maske, f"z_{name}"] = z_werte_in_farbklassen(farbe, wert, konfig["farb_bin_breite"], min_sterne)
    _ein_belegtes_band_genuegt(ergebnis, float(konfig["sigma_schwelle"]))
    return ergebnis


def _ein_belegtes_band_genuegt(ergebnis: pd.DataFrame, schwelle: float) -> None:
    """Ist der Überschuss in einem Band belegt (der Stern ist dort auch ohne Überschuss sichtbar), zählt nur dieses. Eine für sich nicht
    beweiskräftige Messung im anderen Band darf den Beweis weder ersetzen noch entkräften."""
    for band, anderes in (("w3", "w4"), ("w4", "w3")):
        belegt = (ergebnis[[f"z_ks_{anderes}", f"z_w1_{anderes}"]].max(axis=1) > schwelle) & ~ergebnis[f"_unbelegt_{anderes}"]
        weg = ergebnis[f"_unbelegt_{band}"] & belegt
        ergebnis.loc[weg, [f"z_ks_{band}", f"_sigma_ks_{band}", f"_schwach_{band}", f"_schwach_{band}_treffer"]] = np.nan
        ergebnis.loc[weg, f"_unbelegt_{band}"] = False


def _ergaenze_schwache(ergebnis: pd.DataFrame, schwach: pd.Series, gemessen: pd.Series, vergleich: pd.DataFrame, roetung_sigma: np.ndarray,
                       band: str, konfig: dict) -> None:
    """Trägt z-Wert und Zufallszahlen der schwachen Sterne mit Überschuss ein. _unbelegt_…: zu viele solcher Fälle können Zufall sein."""
    s = ergebnis[schwach]
    neu = bewerte_schwache(s[gaia_farbe(ergebnis)], s[f"ks_{band}"], np.hypot(farb_fehler(s, "ks", band), roetung_sigma[schwach.to_numpy()]), s[f"{band}mpro"],
                           vergleich, gemessen[schwach].to_numpy(bool), s, band, float(konfig["sigma_schwelle"]))
    if neu is not None:
        ergebnis.loc[neu.index, f"z_ks_{band}"] = neu["z"]
        ergebnis.loc[neu.index, f"_sigma_ks_{band}"] = neu["sigma"]
        ergebnis.loc[neu.index, f"_schwach_{band}"] = neu["erwartet"]
        ergebnis.loc[neu.index, f"_schwach_{band}_treffer"] = neu["gefunden"]
        ergebnis.loc[neu.index, f"_unbelegt_{band}"] = neu["anteil"] > float(konfig["schwach_max_zufall"])


def fehlentdeckung(ergebnis: pd.DataFrame, konfig: dict) -> tuple[dict, dict]:
    """Fehlentdeckungsrate je Stern (Efron 2004). Nullverteilung = gespiegelte Seite: das stärkste DEFIZIT, denn Infrarot-Defizite gibt es
    physikalisch kaum. Verglichen wird in derselben Auswahl, aus der die Treffer stammen: Werden verschmolzene Quellen nicht gemeldet,
    zählen sie auch hier nicht mit (gemessen 16.12.2026: 276 gespiegelte Sterne mit ihnen, 131 ohne sie).
    Rückgabe: (empirische_fdr über alle Sterne, Angaben für den Bericht)."""
    z = ergebnis[Z_SPALTEN].to_numpy(float)
    z[(ergebnis["_unbelegt_w3"] | ergebnis["_unbelegt_w4"]).to_numpy(bool)] = np.nan      # anders ausgewählt: eigener Vergleich (infrarot_schwach.py)
    if konfig.get("verschmolzene_ausschliessen", False):
        z[wise_verschmolzen(ergebnis, konfig).to_numpy(bool)] = np.nan
    bewertet = np.isfinite(z).any(axis=1)
    hoch = np.where(bewertet, np.max(np.where(np.isfinite(z), z, -np.inf), axis=1), np.nan)
    tief = np.where(bewertet, -np.min(np.where(np.isfinite(z), z, np.inf), axis=1), np.nan)
    return empirische_fdr(hoch, tief, konfig["sigma_schwelle"]), {
        "gespiegelt": gespiegelte_fehlalarme(z[bewertet], konfig["sigma_schwelle"]), "bewertet": int(bewertet.sum()), "methode": "efron_lfdr"}


def ergaenze_fremdes_licht(kandidaten: pd.DataFrame, ergebnis: pd.DataFrame, konfig: dict) -> None:
    """Ergänzt p_fremd: Wahrscheinlichkeit, dass das Licht von einer fremden Quelle stammt. Maßstab für echte Überschüsse sind die Treffer ohne
    Vorbehalt. Ohne Himmelsort oder ruhigen Himmel: NaN."""
    kandidaten["p_fremd"] = np.nan
    if not {"l", "b"} <= set(ergebnis.columns) or "ueberschuss_mag" not in kandidaten or kandidaten["ueberschuss_mag"].isna().all() or "ks_m" not in ergebnis:
        return
    _, ks_ok = next(g for g in vergleichsgruppen(ergebnis, {**konfig, "basis": "ks"}) if g[0] == "ks")
    frei = ks_ok & ~wise_verschmolzen(ergebnis, konfig)
    bestes = kandidaten[Z_SPALTEN].fillna(-np.inf).to_numpy(float).argmax(axis=1)
    for nr, band in enumerate(("w3", "w4")):
        stern = pd.Series(ohne_ueberschuss(pd.to_numeric(ergebnis["ks_m"], errors="coerce"), ergebnis[gaia_farbe(ergebnis)], "ks", band), index=ergebnis.index)
        f = ergebnis[frei & (stern > max(konfig[f"{band}_sichtbar_mag"]) + UNTER_GRENZE_MAG)]
        licht = np.where(wise_band_sauber(f, band, list(konfig["erlaubte_qualitaet"])), fremdes_licht(f[f"{band}mpro"], stern[f.index]), np.inf)
        hier = bestes % 2 == nr                                                   # Z_SPALTEN: W3 und W4 im Wechsel
        if not hier.any():
            continue
        k = kandidaten[hier]
        klar = k[k["ir_vorbehalt"].isna()]
        bewertet = ergebnis[f"z_ks_{band}"].notna() | ergebnis[f"z_w1_{band}"].notna()
        kandidaten.loc[k.index, "p_fremd"] = fremd_wahrscheinlichkeit(
            band, pd.DataFrame({"l": k["l"], "b": k["b"], "ueberschuss": k["ueberschuss_mag"], "fremd": fremdes_licht(k[f"{band}mpro"], k[f"{band}mpro"] + k["ueberschuss_mag"])}),
            pd.DataFrame({"l": f["l"], "b": f["b"], "fremd": licht}), ergebnis.loc[bewertet, "b"],
            massstab=pd.DataFrame({"b": klar["b"], "ueberschuss": klar["ueberschuss_mag"]}))


def vorbehalte(kandidaten: pd.DataFrame, konfig: dict) -> np.ndarray:
    """Warum die Herkunft eines klar gemessenen Überschusses offen ist (None = kein Vorbehalt): nachbar | bild | unter_nachweisgrenze."""
    nachbar, bild = stoerungen(kandidaten, konfig)
    if not konfig.get("verschmolzene_ausschliessen", False):
        nachbar, bild = np.zeros(len(kandidaten), bool), np.zeros(len(kandidaten), bool)
    unbelegt = (kandidaten["_unbelegt_w3"] | kandidaten["_unbelegt_w4"]).to_numpy(bool)
    grund = np.full(len(kandidaten), None, dtype=object)
    for maske, name in ((unbelegt, "unter_nachweisgrenze"), (bild, "bild"), (nachbar, "nachbar")):      # der konkreteste Grund gewinnt
        grund[maske] = name
    return grund


def finde_infrarot_ueberschuss(df: pd.DataFrame, konfig: dict, offen_aus: list[pd.DataFrame] | None = None) -> pd.DataFrame:
    """Sterne, die im mittleren Infrarot heller leuchten als erwartet.

    Idee (wie bei Project Hephaistos): Eine Dyson-Sphäre schluckt Sternlicht und
    gibt es als Wärme (~300 K) wieder ab -> zusätzliche Strahlung bei 12 µm (W3)
    und 22 µm (W4). Wir vergleichen die Farben Ks-W3 und Ks-W4 mit Sternen
    gleicher optischer Farbe.

    Natürliche Erklärungen: Staubscheiben junger Sterne, Trümmerscheiben,
    Hintergrundgalaxien im selben Bildpunkt, Messartefakte.

    Zwei Fragen werden getrennt beantwortet, wie in den Katalogen der Fachliteratur (Cotten & Song 2016: „Prime“ und „Reserved“):
      Gibt es einen Überschuss?    mehr als sigma_schwelle Streuungen über gleichfarbigen Sternen
      Kommt er vom Stern?          Rückgabe: nur Sterne ohne Vorbehalt („belegt“). Die übrigen haben einen ebenso klar gemessenen
                                   Überschuss, ihre Herkunft ist aber offen: Sie werden an offen_aus angehängt, mit Grund in ir_vorbehalt.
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
    kandidaten["ir_vorbehalt"] = vorbehalte(kandidaten, konfig)

    # Zufallsgalaxien: belegte und offene getrennt, weil jeweils gefundene mit erwarteten Fällen verglichen werden
    klar = kandidaten["ir_vorbehalt"].isna()
    teile = [kandidaten[klar].copy(), kandidaten[~klar].copy()]
    hintergrund_erwartet = ergaenze_hintergrund(teile[0], ergebnis, konfig, schwelle)
    if len(teile[1]):
        ergaenze_hintergrund(teile[1], ergebnis, konfig, schwelle)
    kandidaten = pd.concat(teile) if len(teile[1]) else teile[0]
    ergaenze_fremdes_licht(kandidaten, ergebnis, konfig)
    fremd = kandidaten["ir_vorbehalt"].isna() & (kandidaten["p_fremd"] > float(konfig["fremd_max"]))
    kandidaten.loc[fremd, "ir_vorbehalt"] = "fremdes_licht"
    kandidaten["ir_vorbehalt"] = kandidaten["ir_vorbehalt"].astype("string")

    kandidaten = kandidaten[AUSGABE].sort_values("staerke_sigma", ascending=False)
    klar = kandidaten["ir_vorbehalt"].isna()
    tabelle, offen = kandidaten[klar].copy(), kandidaten[~klar].copy()
    if offen_aus is not None:
        offen_aus.append(offen)
    # Erwartete Fehlalarme: Summe der lokalen fdr der gemeldeten Treffer (Efron); „gespiegelt“ ist die einfache Zählung zum Vergleich
    tabelle.attrs["fehlalarme"] = {"erwartet": float(round(np.nansum(tabelle["fdr_infrarot"]), 1)), **bericht, **hintergrund_erwartet,
                                   "offen": {str(g): int(n) for g, n in offen["ir_vorbehalt"].value_counts().items()}}
    if tabelle["p_fremd"].notna().any():
        tabelle.attrs["fehlalarme"]["fremd_erwartet"] = float(round(tabelle["p_fremd"].sum(), 1))
    return tabelle
