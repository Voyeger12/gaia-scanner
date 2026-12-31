"""Was ist der unsichtbare Begleiter? Planet, Brauner Zwerg, Stern – oder etwas Schweres, das nicht leuchtet?

Verfahren: „Triage“ astrometrischer Doppelsterne (Shahaf et al. 2019, MNRAS 487, 5610; 2023, MNRAS 518, 2991). Gaia misst die Bahn des
LICHTSCHWERPUNKTS. Leuchtet der Begleiter mit, zieht sein Licht den Schwerpunkt zurück, und die Bahn wirkt kleiner. Aus der
Bahngröße a0, der Parallaxe ϖ, der Periode P und der Masse M1 des sichtbaren Sterns folgt (Keplers drittes Gesetz)

    A = (a0/ϖ) · (M1/M☉)^(−1/3) · (P/Jahr)^(−2/3)  =  q/(1+q)^(2/3) · [1 − S(1+q) / (q(1+S))]      q = M2/M1,  S = Licht 2 / Licht 1

Für jedes q sagt die Masse-Helligkeits-Beziehung, wie viel Licht S ein normaler Begleiter mindestens hätte. Das größte A, das so
erreichbar ist, ist die Grenze: für EINEN normalen Stern und für ein enges PAAR gleicher Sterne (es leuchtet bei gleicher Gesamtmasse
am wenigsten). Liegt das gemessene A über der Paar-Grenze, kann der Begleiter kein normaler Stern und kein Paar sein.

Anders als dort wird das Licht des Hauptsterns nicht aus seiner Masse geschätzt, sondern gemessen (absolute Helligkeit des Systems); für
den Begleiter gilt die lichtschwächste Möglichkeit aller Metallgehalte und Alter (isochronen.schwaechste_helligkeit). Beides ist die
vorsichtige Richtung: Im Zweifel gilt ein Begleiter als Stern."""

from __future__ import annotations

import numpy as np
import pandas as pd

from ..isochronen import schwaechste_helligkeit
from ..parallel import verteile
from ..physik import bh_q_werte, normal_verteilung
from .vorbereitung import korrigierte_parallaxe, parallaxenfehler

JAHR_TAGE = 365.25
PLANET_MAX = 0.0124                # Sonnenmassen = 13 Jupitermassen: darüber zündet Deuterium
BRAUNER_ZWERG_MAX = 0.08           # darunter kein Wasserstoffbrennen
WEISSER_ZWERG_MAX = 1.4            # größte Masse Weißer Zwerge (Chandrasekhar)
_Q = np.linspace(0.01, 2.0, 400)   # Massenverhältnisse, über die das Maximum gesucht wird; ein Paar kann doppelt so schwer sein


def bahnmass(q, licht) -> np.ndarray:
    """A aus Massenverhältnis q und Lichtverhältnis S (Shahaf et al. 2019)."""
    q, s = np.asarray(q, float), np.asarray(licht, float)
    return np.abs(q / (1.0 + q) ** (2.0 / 3.0) * (1.0 - s * (1.0 + q) / (q * (1.0 + s))))


def bahnmass_gemessen(a0_mas, parallaxe_mas, periode_tage, m1) -> np.ndarray:
    with np.errstate(invalid="ignore", divide="ignore"):
        return (np.asarray(a0_mas, float) / np.asarray(parallaxe_mas, float) * np.asarray(m1, float) ** (-1.0 / 3.0)
                * (np.asarray(periode_tage, float) / JAHR_TAGE) ** (-2.0 / 3.0))


def masse_ohne_licht(a, m1) -> np.ndarray:
    """Masse des Begleiters, wenn er gar nicht leuchtet: Lösung q von q³ = A³ (1 + q)², mal M1."""
    a3 = np.asarray(a, float) ** 3
    q = np.where(a3 > 0, np.maximum(a3, a3 ** (1.0 / 3.0)) * 2.0 + 1.0, np.nan)          # Startwert über der Lösung -> Newton fällt stetig
    for _ in range(100):
        neu = q - (q ** 3 - a3 * (1.0 + q) ** 2) / (3.0 * q ** 2 - 2.0 * a3 * (1.0 + q))
        fertig = np.nanmax(np.abs(neu / q - 1.0), initial=0.0) < 1e-12
        q = neu
        if fertig:
            break
    return q * np.asarray(m1, float)


def groesstes_bahnmass(m1, abs_g, sterne: int) -> np.ndarray:
    """Größtes A, das ein leuchtender Begleiter aus 'sterne' (1 oder 2) gleichen Hauptreihensternen erreicht.
    abs_g: gemessene absolute Helligkeit BEIDER zusammen; kein Einzelstern des Begleiters ist heller als der Hauptstern."""
    m1, gesamt = np.asarray(m1, float), 10.0 ** (-0.4 * np.asarray(abs_g, float))
    ergebnis = np.full(len(m1), np.nan)
    ok = np.flatnonzero(np.isfinite(m1) & np.isfinite(gesamt))

    def rechne(teil: np.ndarray) -> np.ndarray:
        licht = sterne * 10.0 ** (-0.4 * schwaechste_helligkeit(m1[teil, None] * _Q / sterne))
        rest = gesamt[teil, None] - licht
        s = np.where(rest > 0, licht / np.where(rest > 0, rest, 1.0), np.inf)
        moeglich = s <= sterne
        return np.max(np.where(moeglich, bahnmass(_Q, np.where(moeglich, s, 0.0)), 0.0), axis=1)
    teile = np.array_split(ok, max(1, len(ok) // 5000))
    for teil, werte in zip(teile, verteile(rechne, teile), strict=True):
        ergebnis[teil] = werte
    return ergebnis


def abstand_zur_grenze(df: pd.DataFrame, abs_g, sterne: int) -> np.ndarray:
    """Um wie viele Messfehler liegt A über der Grenze? NaN, wo Bahngröße, Massen oder Fehler fehlen.
    Fehler: Bahngröße (Gaias Signifikanz ist genau a0/σ, geprüft an 7 828 Bahnen), Parallaxe und M1 (84-%- gegen 16-%-Wert, wirkt auf A UND auf die Grenze)."""
    def spalte(name):
        return pd.to_numeric(df[name], errors="coerce").to_numpy(float) if name in df.columns else np.full(len(df), np.nan)
    plx = korrigierte_parallaxe(df).to_numpy(float)

    def ueber(m1):
        return np.log(bahnmass_gemessen(spalte("nss_a0_mas"), plx, spalte("nss_periode"), m1)) - np.log(groesstes_bahnmass(m1, abs_g, sterne))
    with np.errstate(invalid="ignore", divide="ignore"):
        fehler_m1 = np.abs(ueber(spalte("m1_hi")) - ueber(spalte("m1_lo"))) / 2.0
        fehler = np.sqrt(1.0 / spalte("nss_signifikanz") ** 2 + (parallaxenfehler(df).to_numpy(float) / plx) ** 2 + fehler_m1 ** 2)
        z = ueber(spalte("m1")) / fehler
    return np.where(np.isfinite(z), z, np.nan)


def begleiter_art(df: pd.DataFrame, abs_g, konfig: dict) -> pd.DataFrame:
    """Je Stern begleiter_art und begleiter_falsch (Fehlentdeckungsrate der Aussage, nur für die drei letzten Arten):

    "planet"        Obergrenze der Masse (84 %) unter 13 Jupitermassen
    "brauner_zwerg" Obergrenze unter 0,08 Sonnenmassen
    "stern"         übrige mit bekannter Masse: Ein normaler Stern erklärt die Bahn
    "paar"          zu schwer und zu dunkel für EINEN normalen Stern: ein enges Paar oder etwas Dunkles
    "dunkel"        auch kein enges Paar: leuchtet nicht, meist ein Weißer Zwerg
    "kompakt"       dunkel und selbst zwei Messfehler tiefer schwerer als jeder Weiße Zwerg: Neutronenstern oder Schwarzes Loch – WENN
                    die Bahn stimmt
    Ein zweiter heller Stern gleicher Masse hielte den Lichtschwerpunkt fest und sähe wie ein Planet aus; er stünde 0,75 mag über der
    Hauptreihe und wird darum schon vom Detektor aussortiert. Geprüft werden viele Tausend Bahnen: „dunkel“ und „paar“ gelten erst,
    wenn die Fehlentdeckungsrate nach Benjamini & Hochberg unter dunkel_max_falsch liegt."""
    def spalte(name):
        return pd.to_numeric(df[name], errors="coerce").to_numpy(float) if name in df.columns else np.full(len(df), np.nan)
    art = np.full(len(df), None, dtype=object)
    falsch = np.full(len(df), np.nan)
    m1, hi = spalte("m1"), spalte("m2_hi")
    bekannt = np.isfinite(m1) & (np.isfinite(spalte("m2_lo")) | np.isfinite(spalte("m2")))
    art[bekannt] = "stern"
    art[bekannt & (hi < BRAUNER_ZWERG_MAX)] = "brauner_zwerg"
    art[bekannt & (hi < PLANET_MAX)] = "planet"
    # Nur Sterne mit gemessener, gut bestimmter und gut passender Bahn (ohne Gütewert: erlaubt; bei „VIM…“ wandert der Lichtschwerpunkt, weil ein Stern seine Helligkeit ändert).
    # Weiße Zwerge haben eine andere Masse-Helligkeits-Beziehung
    typ = df["nss_typ"].astype("string").fillna("") if "nss_typ" in df.columns else pd.Series("", index=df.index, dtype="string")
    gut = ~typ.str.contains("PoorlyConstrained|^VIM", regex=True).to_numpy(bool) & ~(spalte("nss_gof") > float(konfig["dunkel_max_gof"]))
    wz = df["ist_weisser_zwerg"].to_numpy(bool) if "ist_weisser_zwerg" in df.columns else np.zeros(len(df), bool)
    bahn = np.flatnonzero(np.isfinite(spalte("nss_a0_mas")) & np.isfinite(m1) & ~wz & gut)
    if not len(bahn):
        return pd.DataFrame({"begleiter_art": pd.array(art, dtype="string"), "begleiter_falsch": falsch}, index=df.index)
    teil, hell = df.iloc[bahn], np.asarray(abs_g, float)[bahn]
    grenze = float(konfig["dunkel_max_falsch"])
    for sterne, name in ((1, "paar"), (2, "dunkel")):
        z = abstand_zur_grenze(teil, hell, sterne)
        q = bh_q_werte(normal_verteilung(-z), int(np.isfinite(z).sum()))
        sicher = np.nan_to_num(q, nan=1.0) < grenze
        art[bahn[sicher]] = name
        falsch[bahn[sicher]] = q[sicher]
    a = bahnmass_gemessen(spalte("nss_a0_mas"), korrigierte_parallaxe(df).to_numpy(float), spalte("nss_periode"), spalte("m1_lo"))
    with np.errstate(invalid="ignore", divide="ignore"):
        mindestens = masse_ohne_licht(a * np.maximum(1.0 - 2.0 / spalte("nss_signifikanz"), 0.0), spalte("m1_lo"))
    art[(art == "dunkel") & (mindestens > WEISSER_ZWERG_MAX)] = "kompakt"
    return pd.DataFrame({"begleiter_art": pd.array(art, dtype="string"), "begleiter_falsch": falsch}, index=df.index)
