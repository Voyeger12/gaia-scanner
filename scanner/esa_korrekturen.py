"""Berichtigungen der ESA zu Gaia DR4, die erst nach der Veröffentlichung bekannt wurden (Liste „DR4 known issues“).

Doppelsterne mit Bedeckung und Spektrum (EclipsingSpectroSB1/SB2 in nss_two_body_orbit):
  tauschen    686 Lösungen, bei denen Haupt- und Nebenstern vertauscht sind
  entfernen   560 Lösungen, die nicht hätten erscheinen sollen

Die ESA nennt nur die Bahntabelle. Dass der Tausch auch in den Massen (nss_masses) steckt, zeigt der eigene Katalog (01.01.2027, bis 250 pc):
In den ausgewerteten SB2-Lösungen der Tauschliste ist der „Begleiter“ immer der schwerere Stern (15 von 15), in den übrigen nie (0 von 58).
  SB2: Beide Sterne sind im Spektrum gemessen, Massen und Grenzen lassen sich zurücktauschen.
  SB1: Nur ein Stern ist gemessen, und zwar der falsch benannte. Die Begleitermasse folgt daraus und ist nicht zu retten: unbekannt.
Massen aus anderen Lösungen desselben Sterns (masse_methode ORBITAL_…, VIMO_…) sind nicht betroffen und bleiben.

Helligkeit G: Bei rund 33 000 Sternen steht in gaia_source ein G-Wert, der „nicht vertrauenswürdig“ ist und durch
all_source_astrometry.raw_g_mean_mag hätte ersetzt werden sollen. Im Katalog sind es 79, alle ohne Farbe BP-RP, falsch um bis zu 5,8 mag. Beleg
aus fremden Daten: G − Ks (2MASS) streut mit den falschen Werten um 1,54 mag, mit den richtigen um 0,78 mag.

Angewandt wird beim Lesen (Katalog._verbinde), nur für DR4. Die Kacheln behalten Gaias Werte.
"""

from __future__ import annotations

import functools
import json
from pathlib import Path

DATEI = Path(__file__).resolve().parent / "tabellen" / "esa_dr4_doppelsterne.json"
HELLIGKEIT = DATEI.with_name("esa_dr4_helligkeit.json")
_BAHN = ("nss_typ", "nss_periode", "nss_exzentrizitaet", "nss_signifikanz", "nss_gof", "nss_a0_mas", "nss_beschleunigung")
_BEGLEITER = ("m2", "m2_lo", "m2_hi", "begleiter_licht")
_MASSEN = ("m1", "m1_lo", "m1_hi", *_BEGLEITER, "masse_methode")


@functools.cache
def tabelle() -> dict:
    return json.loads(DATEI.read_text(encoding="utf-8"))


@functools.cache
def helligkeit() -> dict:
    return json.loads(HELLIGKEIT.read_text(encoding="utf-8"))


def stand() -> dict:
    """Für Metadaten: welche Berichtigung angewandt wurde."""
    t = tabelle()
    return {s: t[s] for s in ("release", "tabelle", "quelle", "veroeffentlicht")} | {s: {"anzahl": t[s]["anzahl"], "sha256": t[s]["sha256"]} for s in ("tauschen", "entfernen")} \
        | {"helligkeit_g": {s: helligkeit()[s] for s in ("anzahl", "bedingung", "abgefragt")}}


def sicht(quelle: str) -> str:
    """SQL: dieselben Spalten wie quelle (muss alle KATALOG_SPALTEN haben), Doppelstern-Werte und Helligkeit G berichtigt."""
    t = tabelle()
    werte = ", ".join(f"({i}, {art})" for art, name in ((1, "tauschen"), (2, "entfernen")) for i in t[name]["source_id"])
    sb2 = "(e.art = 1 AND q.masse_methode = 'ECLIPSINGSPECTROSB2')"
    sb1 = "(e.art = 1 AND q.masse_methode = 'ECLIPSINGSPECTROSB1_M1')"
    ohne_bahn = "(e.art = 2 AND q.nss_typ IN ('EclipsingSpectroSB1', 'EclipsingSpectroSB2'))"
    ohne_massen = "(e.art = 2 AND q.masse_methode LIKE 'ECLIPSINGSPECTRO%')"
    neu = {s: f"CASE WHEN {ohne_bahn} THEN NULL ELSE q.{s} END" for s in _BAHN}
    for s in _MASSEN:
        faelle = f"WHEN {ohne_massen} THEN NULL"
        if s in _BEGLEITER:
            faelle += f" WHEN {sb1} THEN NULL"
        if s == "begleiter_licht":                        # Licht des Begleiters geteilt durch das des Hauptsterns
            faelle += f" WHEN {sb2} THEN 1.0 / nullif(q.begleiter_licht, 0)"
        elif s != "masse_methode":
            faelle += f" WHEN {sb2} THEN q.{('m2' if s.startswith('m1') else 'm1') + s[2:]}"
        neu[s] = f"CASE {faelle} ELSE q.{s} END"
    # Nur, solange der bekannte falsche Wert dasteht: Berichtigt die ESA ihn später selbst, gilt der neue
    falsch = "(h.id IS NOT NULL AND abs(q.phot_g_mean_mag - h.alt) < 0.0005)"
    neu["phot_g_mean_mag"] = f"CASE WHEN {falsch} THEN h.neu ELSE q.phot_g_mean_mag END"
    neu["abs_g"] = f"CASE WHEN {falsch} THEN (q.abs_g + h.neu - h.alt)::FLOAT ELSE q.abs_g END"      # Entfernung und Staub bleiben
    g = ", ".join(f"({i}, {alt!r}, {richtig!r})" for i, alt, richtig in helligkeit()["sterne"])
    ersetze = ", ".join(f"{a} AS {s}" for s, a in neu.items())
    return (f"SELECT q.* REPLACE ({ersetze}) FROM ({quelle}) AS q LEFT JOIN (VALUES {werte}) AS e(id, art) ON e.id = q.source_id "
            f"LEFT JOIN (VALUES {g}) AS h(id, alt, neu) ON h.id = q.source_id")
