"""Herkunftsgraph: von den Rohmessungen bis zu den Merkmalen von Argus 1.0 (Forschungsplan 2.7).

Drei Arten von Kanten:
  rechnung      fest berechnet (Formel des Katalogs oder von argus/merkmale.py)
  fehlermodell  die Messschärfe hängt statistisch von einer anderen Größe ab (ein schwächerer Stern ist ungenauer gemessen)
  auswahl       eine Gütezeichen-Spalte entscheidet, ob ein Wert als gemessen gilt (WISE nur bei ph_qual A, B, C)

Daraus folgen:
  Masken        was ein verdecktes Merkmal über gemeinsame Vorfahren verraten kann (leck)
  Eingriffe     Änderung an einer Rohgröße, alle Folgen samt Messfehler neu berechnet (eingriff)
  Leckmeldung   jede sichtbare Eingabe, die einen Vorfahren mit einer verdeckten teilt (masken_argus1)

Ohne Eingriff bleiben alle gespeicherten Katalogwerte unangetastet; die Merkmale sind dann bitgleich mit argus/merkmale.py.
Der Graph kennt nur eingetragene Abhängigkeiten. Statistische Umwege prüfen die Leckproben (Plan 2.7).
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Callable

import numpy as np
import pandas as pd

from argus import merkmale as M

EINGABE = M.MERKMALE[:len(M.MERKMALE) - len(M.FREMDLICHT)]     # wie argus/aufteilung.py: Fremdlicht ist keine Eingabe

FEHLER_FAKTOR = 1.09          # wahrer / angegebener Parallaxenfehler in DR4 (konfiguration/config.toml, parallaxe_fehler_faktor)


@dataclass(frozen=True)
class Kante:
    von: str
    nach: str
    art: str                  # rechnung, fehlermodell, auswahl


# ------------------------------------------------------------------ Katalog: abgeleitete Spalten aus Rohmessungen
def _distanz(df: pd.DataFrame) -> np.ndarray:
    from scanner.physik import entfernung_posterior
    p = df["parallax"].to_numpy(float) - df["parallaxe_nullpunkt"].to_numpy(float)
    return entfernung_posterior(p, df["parallax_error"].to_numpy(float) * FEHLER_FAKTOR, (0.5,))[:, 0]


def _abs_g(df: pd.DataFrame) -> np.ndarray:
    from scanner.physik import absolute_helligkeit
    return absolute_helligkeit(df["phot_g_mean_mag"], 1000.0 / df["distanz_pc"].to_numpy(float))


def _v_tan(df: pd.DataFrame) -> np.ndarray:
    from scanner.physik import tangentialgeschwindigkeit
    return tangentialgeschwindigkeit(df["pmra"], df["pmdec"], 1000.0 / df["distanz_pc"].to_numpy(float))


def farbguete_dr3(df: pd.DataFrame) -> np.ndarray:
    """C* für DR3 aus dem Überschussfaktor (Riello et al. 2021). In DR4 gibt es den Faktor nicht; dort rechnet das Archiv C* selbst."""
    from scanner.physik import farbguete_c_stern
    return farbguete_c_stern(df["phot_bp_rp_excess_factor"], df["bp_rp"], df["phot_g_mean_mag"])[0]


# Spalte -> (Eingaben, Rechnung, Datentyp im Katalog) für DR4. Reihenfolge = Rechenreihenfolge.
# Rechnung None: Das Gaia-Archiv rechnet die Spalte aus Größen, die lokal fehlen; ein Eingriff kann sie nicht nachführen.
KATALOG: dict[str, tuple[tuple[str, ...], Callable[[pd.DataFrame], np.ndarray] | None, str]] = {
    "parallax_over_error": (("parallax", "parallax_error"), lambda d: d["parallax"].to_numpy(float) / d["parallax_error"].to_numpy(float), "float64"),
    "distanz_pc": (("parallax", "parallaxe_nullpunkt", "parallax_error"), _distanz, "float64"),
    "abs_g": (("phot_g_mean_mag", "distanz_pc"), _abs_g, "float32"),
    "v_tan_kms": (("pmra", "pmdec", "distanz_pc"), _v_tan, "float32"),
    # gaia_phot_bp_rp_excess_factor_corr(G-, BP-, RP-Fluss, bp_rp, 'DR4') im Archiv (konfiguration/config.toml)
    "farbguete_c_stern": (("phot_g_mean_mag", "bp_rp", "archiv:bp_plus_rp_fluss"), None, "float64"),
}

# Merkmal von Argus 1.0 -> Katalogspalten, aus denen argus/merkmale.py es berechnet
# Gütezeichen: ph_qual hat ein Zeichen je WISE-Band, jedes Merkmal liest nur seines
_WISE_GUETE = {b: f"ph_qual:{b[:2]}" for b in ("w1mpro", "w2mpro", "w3mpro", "w4mpro")}
MERKMAL: dict[str, tuple[str, ...]] = {
    "abs_g": ("abs_g",), "bp_rp": ("bp_rp",), "lg_ruwe": ("ruwe",), "lg_rauschen": ("astrometric_excess_noise",), "lg_tempo": ("v_tan_kms",),
    "farbguete": ("farbguete_c_stern",), "g_mag": ("phot_g_mean_mag",), "lg_schaerfe_g": ("phot_g_mean_flux_over_error",),
    "lg_schaerfe_parallaxe": ("parallax_over_error",),
    **{n: ("phot_g_mean_mag", b, *([_WISE_GUETE[b]] if b in _WISE_GUETE else [])) for n, b in M.INFRAROT.items()},
    **{n: (s,) for n, s in M.UMGEBUNG.items()},
    "fremdlicht_mag": ("wise_abstand", "ir_nachbar_abstand"), "lg_fremdlicht": ("wise_abstand", "ir_nachbar_abstand"),
    "ueberlapp_w4": ("ir_nachbar_abstand",),
}
# Messfehler der bewerteten Merkmale (argus/merkmale.py, messfehler)
MESSFEHLER: dict[str, tuple[str, ...]] = {"fehler_bp_rp": ("phot_bp_mean_flux_over_error", "phot_rp_mean_flux_over_error"),
                                          "fehler_g_ks": ("ks_msigcom",), "fehler_g_w1": ("w1mpro_error",),
                                          "fehler_g_w3": ("w3mpro_error",), "fehler_g_w4": ("w4mpro_error",)}


@dataclass(frozen=True)
class Fehlermodell:
    """Messschärfe (nach) hängt von Helligkeit (von) ab; je Stern bleibt der Abstand zum Üblichen erhalten.

    log: Die Kurve beschreibt log10(nach); kehrwert: nach ist Signal/Rausch (größer = genauer) statt Fehler.
    klassen: optional eine Spalte, in deren Bereichen eigene Kurven gelten (rote Sterne sind in BP viel schwächer als in G)."""
    von: str
    nach: str
    kehrwert: bool = False
    klassen: tuple[str, tuple[float, ...]] | None = None
    wirkt_auf: tuple[str, ...] = field(default=())     # gemessene Größen, die mit diesem Fehler streuen
    faktor: float = 1.0                                 # wahrer / angegebener Fehler


FARBKLASSEN = ("bp_rp", (-9.0, 1.0, 1.8, 2.8, 99.0))
FEHLERMODELLE = (
    Fehlermodell("phot_g_mean_mag", "phot_g_mean_flux_over_error", kehrwert=True),
    Fehlermodell("phot_g_mean_mag", "parallax_error", wirkt_auf=("parallax",), faktor=FEHLER_FAKTOR),
    Fehlermodell("phot_g_mean_mag", "phot_bp_mean_flux_over_error", kehrwert=True, klassen=FARBKLASSEN, wirkt_auf=("bp_rp",)),
    Fehlermodell("phot_g_mean_mag", "phot_rp_mean_flux_over_error", kehrwert=True, klassen=FARBKLASSEN, wirkt_auf=("bp_rp",)),
    Fehlermodell("ks_m", "ks_msigcom", wirkt_auf=("ks_m",)),
    Fehlermodell("w1mpro", "w1mpro_error", wirkt_auf=("w1mpro",)),
    Fehlermodell("w3mpro", "w3mpro_error", wirkt_auf=("w3mpro",)),
    Fehlermodell("w4mpro", "w4mpro_error", wirkt_auf=("w4mpro",)),
)


def spalte(name: str) -> str | None:
    """Katalogspalte eines Rohknotens: ph_qual:w3 liegt in ph_qual; archiv:... gibt es nur im Gaia-Archiv (None)."""
    return None if name.startswith("archiv:") else name.split(":")[0]


def knoten(merkmal: str) -> str:
    """Knotenname eines Merkmals (m.) oder Messfehlers (f.) von Argus 1.0; Katalogspalten heißen wie im Katalog."""
    return ("f." if merkmal in MESSFEHLER else "m.") + merkmal


def kanten() -> list[Kante]:
    aus = [Kante(e, z, "rechnung") for z, (eingaben, _, _) in KATALOG.items() for e in eingaben]
    for z, eingaben in (MERKMAL | MESSFEHLER).items():
        aus += [Kante(e, knoten(z), "auswahl" if e.startswith("ph_qual") else "rechnung") for e in eingaben]
    aus += [Kante(f.von, f.nach, "fehlermodell") for f in FEHLERMODELLE]
    return aus


def vorfahren(ziel: str, arten: tuple[str, ...] = ("rechnung", "fehlermodell", "auswahl")) -> dict[str, str]:
    """Alle Vorfahren eines Knotens -> Art der schwächsten Verbindung auf dem Weg (rechnung < auswahl < fehlermodell)."""
    rang = {"rechnung": 0, "auswahl": 1, "fehlermodell": 2}
    eingang: dict[str, list[Kante]] = {}
    for k in kanten():
        if k.art in arten:
            eingang.setdefault(k.nach, []).append(k)
    aus: dict[str, str] = {}
    offen = [(ziel, "rechnung")]
    while offen:
        n, art = offen.pop()
        for k in eingang.get(n, []):
            neu = max(art, k.art, key=rang.__getitem__)
            if k.von not in aus or rang[neu] < rang[aus[k.von]]:
                aus[k.von] = neu
                offen.append((k.von, neu))
    return aus


def nachfahren(knoten: str) -> set[str]:
    kinder: dict[str, set[str]] = {}
    for k in kanten():
        kinder.setdefault(k.von, set()).add(k.nach)
    aus, offen = set(), [knoten]
    while offen:
        for c in kinder.get(offen.pop(), ()):
            if c not in aus:
                aus.add(c)
                offen.append(c)
    return aus


def roh() -> set[str]:
    """Knoten ohne Eingang: Rohmessungen."""
    alle = {k.von for k in kanten()} | {k.nach for k in kanten()}
    return alle - {k.nach for k in kanten() if k.art != "fehlermodell"}


# ------------------------------------------------------------------ Masken und Leckmeldungen
@dataclass(frozen=True)
class Leck:
    sichtbar: str
    verdeckt: str
    gemeinsam: tuple[str, ...]
    art: str                  # rechnung: fest berechnet aus derselben Messung; fehlermodell: nur über die Messschärfe; auswahl: Gütezeichen


def leck(verdeckt: list[str], sichtbar: list[str]) -> list[Leck]:
    """Jedes sichtbare Merkmal, das mit einem verdeckten einen Vorfahren teilt. Namen wie in argus/merkmale.py."""
    rang = {"rechnung": 0, "auswahl": 1, "fehlermodell": 2}
    aus = []
    for v in verdeckt:
        vv = vorfahren(knoten(v))
        for s in sichtbar:
            vs = vorfahren(knoten(s))
            gemeinsam = sorted(set(vv) & set(vs))
            if gemeinsam:
                art = min((max(vv[g], vs[g], key=rang.__getitem__) for g in gemeinsam), key=rang.__getitem__)
                aus.append(Leck(s, v, tuple(gemeinsam), art))
    return aus


def deckung(verdeckt: list[str], sichtbar: list[str]) -> dict[str, dict[str, str]]:
    """Für jede Rohmessung, aus der ein verdecktes Merkmal entsteht: welche sichtbaren Merkmale sie erreichen, und wie.

    Ein gemeinsamer Vorfahre allein ist noch kein Leck (aus G lässt sich W3 nicht erschließen). Erreichen die sichtbaren Merkmale
    aber JEDE Rohmessung des verdeckten, kann ein Netz es nachrechnen."""
    rang = {"rechnung": 0, "auswahl": 1, "fehlermodell": 2}
    quellen = {r for v in verdeckt for r, art in vorfahren(knoten(v)).items() if r in roh() and art != "fehlermodell"}
    aus: dict[str, dict[str, str]] = {r: {} for r in sorted(quellen)}
    for s in sichtbar:
        for r, art in vorfahren(knoten(s)).items():
            if r in aus and (s not in aus[r] or rang[art] < rang[aus[r][s]]):
                aus[r][s] = art
    return aus


@dataclass(frozen=True)
class Maske:
    verdeckt: tuple[str, ...]
    deckung: dict[str, dict[str, str]]
    lecks: list[Leck]

    @property
    def unberuehrt(self) -> list[str]:
        """Rohmessungen des verdeckten Merkmals, die kein sichtbares Merkmal erreicht. Ob die übrigen sich zurückrechnen lassen
        (zum Beispiel Parallaxe aus Parallaxenschärfe und Helligkeit), weiß der Graph nicht: das messen die Leckproben."""
        return [r for r, w in self.deckung.items() if not w]


def masken_argus1() -> dict[str, Maske]:
    """Für jede Maskengruppe von Argus 1.0: was die übrigen Eingaben über die verdeckten Merkmale verraten können."""
    aus = {}
    for g in M.GRUPPEN:
        sichtbar = [m for m in EINGABE if m not in g]
        aus["+".join(g)] = Maske(tuple(g), deckung(g, sichtbar), leck(g, sichtbar))
    return aus


# ------------------------------------------------------------------ Rechnen
def merkmale(df: pd.DataFrame) -> tuple[np.ndarray, np.ndarray]:
    """Merkmale und Messfehler wie Argus 1.0 sie sieht (gleiche Funktion, gleiche Spalten)."""
    return M.berechne(df), M.messfehler(df)


def neu_berechnen(df: pd.DataFrame, geaendert: set[str]) -> tuple[pd.DataFrame, set[str], list[str]]:
    """Katalogspalten neu berechnen, deren Eingaben sich geändert haben. Unberührte Spalten bleiben bitgleich.
    Rückgabe: Sterne, geänderte Spalten, Spalten die sich hätten ändern müssen, aber lokal nicht nachrechenbar sind."""
    aus, geaendert, offen = df.copy(), set(geaendert), []
    for spalte, (eingaben, rechnung, typ) in KATALOG.items():
        if geaendert & set(eingaben):
            if rechnung is None:
                offen.append(spalte)
                continue
            aus[spalte] = np.asarray(rechnung(aus), dtype=float).astype(typ)
            geaendert.add(spalte)
    return aus, geaendert, offen


def kurve(x: np.ndarray, y: np.ndarray, breite: float = 0.25, mindestens: int = 50) -> tuple[np.ndarray, np.ndarray]:
    """Median von y in Streifen von x (nur Streifen mit genug Sternen).

    Anders als argus/nachpruefung.py steht jeder Punkt beim Median von x im Streifen, nicht in der Streifenmitte: Bei einem
    monotonen Zusammenhang gehören die beiden Mediane zusammen, die Kurve ist dann ohne Versatz durch die Streifenbreite."""
    ok = np.isfinite(x) & np.isfinite(y)
    xo, yo = x[ok], y[ok]
    k = np.floor(xo / breite).astype(int)
    paare = [(float(np.median(xo[k == i])), float(np.median(yo[k == i]))) for i in np.unique(k) if (k == i).sum() >= mindestens]
    if len(paare) < 2:
        raise ValueError("Zu wenige Bezugssterne für ein Fehlermodell")
    return np.array([a for a, _ in paare]), np.array([b for _, b in paare])


def _fehler_nachfuehren(alt: pd.DataFrame, neu: pd.DataFrame, f: Fehlermodell, bezug: pd.DataFrame) -> np.ndarray:
    """Neuer Wert von f.nach: um so viel verschoben, wie sich der übliche Wert bei der neuen Helligkeit unterscheidet."""
    x_alt, x_neu = alt[f.von].to_numpy(float), neu[f.von].to_numpy(float)
    verschiebung = np.zeros(len(alt))
    if f.klassen is None:
        bereiche = [(np.ones(len(alt), bool), np.ones(len(bezug), bool))]
    else:
        spalte, grenzen = f.klassen
        a, b = alt[spalte].to_numpy(float), bezug[spalte].to_numpy(float)
        bereiche = [((a >= u) & (a < o), (b >= u) & (b < o)) for u, o in zip(grenzen[:-1], grenzen[1:])]
    for hier, da in bereiche:
        if hier.any():
            k = kurve(bezug[f.von].to_numpy(float)[da], np.log10(bezug[f.nach].to_numpy(float)[da]))
            verschiebung[hier] = np.interp(x_neu[hier], *k) - np.interp(x_alt[hier], *k)
    return alt[f.nach].to_numpy(float) * 10 ** verschiebung


def _sigma(df: pd.DataFrame, f: Fehlermodell) -> np.ndarray:
    """Messfehler in den Einheiten der gemessenen Größe (mas oder mag)."""
    w = df[f.nach].to_numpy(float)
    return f.faktor * (2.5 / np.log(10) / w if f.kehrwert else w)


@dataclass
class Eingriff:
    sterne: pd.DataFrame
    geaendert: set[str]
    festgehalten: list[str]   # Messschärfen, die sich hätten ändern müssen, aber absichtlich gleich blieben
    nicht_nachrechenbar: list[str]   # Archivspalten, die sich ändern müssten, lokal aber nicht berechenbar sind


def eingriff(df: pd.DataFrame, aenderung: dict[str, float | Callable[[pd.Series], pd.Series]], bezug: pd.DataFrame | None = None,
             fehler: str = "nachfuehren", rng: np.random.Generator | None = None) -> Eingriff:
    """Ändert Rohgrößen und rechnet alle Folgen neu.

    aenderung: Spalte -> Zahl (wird addiert) oder Funktion (alte Werte -> neue).
    fehler: "nachfuehren" passt jede Messschärfe über ihr Fehlermodell an (bezug: Sterne, an denen es bestimmt wird; nur offene
            Rollen, Datentor); "festhalten" lässt sie wie in Argus 1.0 gleich und meldet das.
    rng: wird die Messung ungenauer, streut der Wert zusätzlich um Wurzel(neu² − alt²). Ohne rng: keine zusätzliche Streuung.
    """
    if fehler not in ("nachfuehren", "festhalten"):
        raise ValueError(fehler)
    erlaubt = {spalte(n) for n in roh()} - {None}
    if not set(aenderung) <= erlaubt:
        raise ValueError(f"Eingriff nur an Rohgrößen: {sorted(set(aenderung) - erlaubt)}")
    neu = df.copy()
    for name, a in aenderung.items():
        neu[name] = a(df[name]) if callable(a) else df[name] + a
    geaendert, festgehalten = set(aenderung), []
    betroffen = [f for f in FEHLERMODELLE if f.von in geaendert and f.nach in df]
    if betroffen and fehler == "nachfuehren" and bezug is None:
        raise ValueError("Fehlermodell braucht Bezugssterne (bezug) oder fehler='festhalten'")
    streuung: dict[str, np.ndarray] = {}
    for f in betroffen:
        if fehler == "festhalten":
            festgehalten.append(f.nach)
            continue
        assert bezug is not None
        sigma_alt = _sigma(neu, f)
        neu[f.nach] = _fehler_nachfuehren(df, neu, f, bezug)
        geaendert.add(f.nach)
        zusatz = np.maximum(_sigma(neu, f) ** 2 - sigma_alt ** 2, 0)
        for ziel in f.wirkt_auf:
            streuung[ziel] = streuung.get(ziel, 0) + zusatz
    if rng is not None:
        for ziel, varianz in streuung.items():
            neu[ziel] = neu[ziel].to_numpy(float) + np.sqrt(varianz) * rng.normal(size=len(neu))
            geaendert.add(ziel)
    neu, geaendert, offen = neu_berechnen(neu, geaendert)
    return Eingriff(neu, geaendert, festgehalten, offen)
