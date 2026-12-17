"""Belege: die gemeinsame Sprache aller Daten (Forschungsplan 2.1).

Jede Messung eines Sterns wird ein Beleg mit denselben Feldern:
  Kanal       welche Größe aus welchem Instrument
  Wert        wie Argus 1.0 sie sieht (argus/merkmale.py)
  Messfehler  Zahl oder NaN = unbekannt. Argus 1.0 setzt Unbekanntes auf 0; das ist hier nur noch eine Schalterstellung.
  Zustand     gemessen, verdeckt, nicht abgefragt, gibt es nicht, Grund unbekannt
  Epoche      Referenzepoche des Katalogs (Gaia); NaN, wo der Katalog keine je Stern nennt (2MASS, WISE)
  Güte        Gütezeichen des Kanals (WISE: ph_qual), sonst leer

Warum der Zustand: Eine Lücke verrät sonst etwas. In DR4 fehlt der RUWE fast nur bei Sternen mit Doppelsternlösung, einem
fremden Urteil (Klasse C). Darum heißt diese Lücke "Grund unbekannt" und nicht "gibt es nicht": Das Tor kennt den Grund,
die Belege geben ihn absichtlich nicht weiter.
"""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np
import pandas as pd

from argus import merkmale as M
from omega import schalter
from omega.herkunft import EINGABE

ZUSTAENDE = ("gemessen", "verdeckt", "nicht_abgefragt", "gibt_es_nicht", "grund_unbekannt")
GEMESSEN, VERDECKT, NICHT_ABGEFRAGT, GIBT_ES_NICHT, GRUND_UNBEKANNT = range(5)
EPOCHE = {"DR4": 2017.5, "DR3": 2016.0}      # Referenzepochen (konfiguration/config.toml und config_dr3.toml)


@dataclass(frozen=True)
class Kanal:
    name: str
    instrument: str           # Gaia, 2MASS, WISE oder berechnet
    fehler: tuple[str, ...]   # Katalogspalten, aus denen argus/merkmale.py den Messfehler rechnet; leer = unbekannt


_INSTRUMENT = {"g_j": "2MASS", "g_h": "2MASS", "g_ks": "2MASS", "g_w1": "WISE", "g_w2": "WISE", "g_w3": "WISE", "g_w4": "WISE",
               "nachbar": "2MASS", "wise_versatz": "WISE", "ausgedehnt": "WISE", "wise_gruppe": "WISE"}
_FEHLER = {"bp_rp": ("phot_bp_mean_flux_over_error", "phot_rp_mean_flux_over_error"), "g_ks": ("ks_msigcom",),
           "g_w1": ("w1mpro_error",), "g_w3": ("w3mpro_error",), "g_w4": ("w4mpro_error",)}
KANAELE = tuple(Kanal(n, _INSTRUMENT.get(n, "Gaia"), _FEHLER.get(n, ())) for n in EINGABE)
WISE_BAND = {"g_w1": 0, "g_w2": 1, "g_w3": 2, "g_w4": 3}
ZWEIMASS = {"g_j": "j_m", "g_h": "h_m", "g_ks": "ks_m"}
ZWEIMASS_BAND = {"g_j": 0, "g_h": 1, "g_ks": 2}      # Zeichen in tmass_ph_qual


@dataclass
class Belege:
    """Belege vieler Sterne: jedes Feld ist eine Tabelle (Sterne x Kanäle) in der Reihenfolge von KANAELE."""
    source_id: np.ndarray
    katalog: str
    wert: np.ndarray          # float32
    fehler: np.ndarray        # float32, NaN = unbekannt
    zustand: np.ndarray       # int8, Index in ZUSTAENDE
    epoche: np.ndarray        # float32
    guete: np.ndarray         # str (U1)

    @property
    def kanaele(self) -> list[str]:
        return [k.name for k in KANAELE]


def aus_sterne(df: pd.DataFrame, katalog: str = "DR4", verdeckt: list[str] = (), nicht_abgefragt: list[str] = ()) -> Belege:  # type: ignore[assignment]
    """Belege aus Katalogzeilen (Spalten wie argus/merkmale.py sie liest, über das Datentor geladen)."""
    namen = [k.name for k in KANAELE]
    unbekannt = sorted((set(verdeckt) | set(nicht_abgefragt)) - set(namen))
    if unbekannt:
        raise ValueError(f"Unbekannte Kanäle: {unbekannt}")
    if set(verdeckt) & set(nicht_abgefragt):
        raise ValueError("Ein Kanal kann nicht zugleich verdeckt und nicht abgefragt sein")
    n = len(df)
    wert = M.berechne(df)[:, :len(namen)]
    fehler = np.full((n, len(namen)), np.nan, dtype=np.float32)
    f1 = M.messfehler(df)
    for j, k in enumerate(KANAELE):
        if k.fehler:
            bekannt = np.all([np.isfinite(df[s].to_numpy(float)) for s in k.fehler], axis=0)
            fehler[bekannt, j] = f1[bekannt, M.BEWERTET.index(k.name)]
    qual = df["ph_qual"].fillna("").astype(str).str.ljust(4).to_numpy() if "ph_qual" in df else np.full(n, "    ")
    guete = np.full((n, len(namen)), "", dtype="U1")
    zustand = np.where(np.isfinite(wert), GEMESSEN, GRUND_UNBEKANNT).astype(np.int8)
    for name, b in WISE_BAND.items():
        j = namen.index(name)
        zeichen = np.array([q[b] for q in qual])
        guete[:, j] = np.where(zeichen == " ", "", zeichen)
        # Keine WISE-Quelle oder nur eine Obergrenze (U, X): diese Messung gibt es nicht
        zustand[~np.isfinite(wert[:, j]), j] = GIBT_ES_NICHT
    if "tmass_ph_qual" not in df:
        raise ValueError("Belege brauchen tmass_ph_qual: ohne sie sind 2MASS-Obergrenzen nicht von Messungen zu unterscheiden")
    tq = df["tmass_ph_qual"].fillna("").astype(str).str.ljust(3).to_numpy()
    for name, band in ZWEIMASS.items():
        j = namen.index(name)
        zeichen = np.array([q[ZWEIMASS_BAND[name]] for q in tq])
        guete[:, j] = np.where(zeichen == " ", "", zeichen)
        zustand[~np.isfinite(df[band].to_numpy(float)) & ~np.isfinite(wert[:, j]), j] = GIBT_ES_NICHT
        # Gütezeichen U: keine Messung, nur eine Obergrenze (2MASS). Der Wert bleibt als Obergrenze stehen; Argus 1.0 las ihn als Messung
        zustand[zeichen == "U", j] = GIBT_ES_NICHT
    # Umgebungswerte ohne Quelle: ohne 2MASS-Quelle kein Nachbarabstand, ohne WISE-Quelle kein Versatz
    ohne_2mass = ~np.isfinite(df["j_m"].to_numpy(float)) & ~np.isfinite(df["h_m"].to_numpy(float)) & ~np.isfinite(df["ks_m"].to_numpy(float))
    ohne_wise = np.array([q.strip() == "" for q in qual])
    for name, ohne in (("nachbar", ohne_2mass), ("wise_versatz", ohne_wise), ("ausgedehnt", ohne_wise), ("wise_gruppe", ohne_wise)):
        j = namen.index(name)
        zustand[ohne & ~np.isfinite(wert[:, j]), j] = GIBT_ES_NICHT
    for name in verdeckt:
        zustand[:, namen.index(name)] = VERDECKT            # der Wert bleibt für die Bewertung erhalten, sichtbar ist er nicht
    for name in nicht_abgefragt:
        j = namen.index(name)
        zustand[:, j], wert[:, j], fehler[:, j] = NICHT_ABGEFRAGT, np.nan, np.nan
    epoche = np.full((n, len(namen)), np.nan, dtype=np.float32)
    epoche[:, [j for j, k in enumerate(KANAELE) if k.instrument == "Gaia"]] = EPOCHE[katalog]
    return Belege(df["source_id"].to_numpy(np.int64), katalog, wert, fehler, zustand, epoche, guete)


def fuer_argus1(b: Belege, stellung: dict | None = None) -> tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray]:
    """(Werte, gemessen?, verdeckt?, Messfehler) in der Form, die Argus 1.0 erwartet.

    Schalter "messfehler_unbekannt": "wie_null" (neutral, Argus 1.0) setzt unbekannte Fehler auf 0; "eigener_zustand" lässt NaN
    stehen, damit ein Modell "unbekannt" von "genau gemessen" unterscheiden kann.
    Schalter "obergrenzen_2mass": "als_messung" (neutral, Argus 1.0) gibt 2MASS-Obergrenzen als Messwert weiter; "keine_messung"
    macht sie zu Lücken."""
    zu = b.zustand == VERDECKT
    wert = b.wert.copy()
    obergrenze = np.zeros_like(zu)
    for name in ZWEIMASS:
        j = [k.name for k in KANAELE].index(name)
        obergrenze[:, j] = b.guete[:, j] == "U"
    if schalter.stellung(stellung, "obergrenzen_2mass") == "keine_messung":
        wert[obergrenze] = np.nan
    da = np.isfinite(wert) & (b.zustand != NICHT_ABGEFRAGT)
    f = b.fehler[:, :len(M.BEWERTET)].copy()             # Argus 1.0 kennt Fehler nur für die bewerteten Merkmale
    if schalter.stellung(stellung, "messfehler_unbekannt") == "wie_null":
        f = np.nan_to_num(f, nan=0.0)
    return wert, da, zu, f
