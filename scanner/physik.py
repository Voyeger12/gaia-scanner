"""Reine Rechenfunktionen (keine Ein-/Ausgabe) – dadurch leicht zu testen.

Einheiten in Gaia:
  parallax       -> Millibogensekunden (mas)
  pmra / pmdec   -> Millibogensekunden pro Jahr (mas/yr)
  Helligkeiten   -> Magnituden (mag); KLEINERE Zahl = HELLER
"""

from __future__ import annotations

import functools
import os
import sys
from pathlib import Path

import numpy as np
import pandas as pd

# Umrechnungen aus den festgelegten Werten (IAU 2012/2015): 1 AE = 149 597 870,7 km, 1 pc = 648 000/π AE, 1 Jahr = 365,25 Tage
KM_PRO_AE = 149_597_870.7
SEKUNDEN_PRO_JAHR = 365.25 * 86_400.0
AE_PRO_PC = 648_000.0 / np.pi
KMS_PRO_AE_PRO_JAHR = KM_PRO_AE / SEKUNDEN_PRO_JAHR                          # 4,740470463…

# Faktor, der die MAD (median absolute deviation) in eine Standardabweichung
# umrechnet, falls die Daten normalverteilt sind.
MAD_ZU_SIGMA = 1.482602218505602          # 1 / Φ⁻¹(0,75)


def distanz_pc(parallaxe_mas):
    """Entfernung in Parsec = 1000 / Parallaxe[mas]."""
    parallaxe_mas = np.asarray(parallaxe_mas, dtype=float)
    with np.errstate(divide="ignore", invalid="ignore"):
        return np.where(parallaxe_mas > 0, 1000.0 / parallaxe_mas, np.nan)


# Skalenlänge des Entfernungs-Vorwissens: Sterndichte fällt exponentiell mit der Entfernung
# (Astraatmadja & Bailer-Jones 2016: L = 1,35 kpc). Für nahe Sterne ist der genaue Wert fast egal.
ENTFERNUNG_SKALENLAENGE_PC = 1350.0


def _entfernungs_verteilung(plx: np.ndarray, fehler: np.ndarray, skala_pc: float,
                            punkte: int = 400) -> tuple[np.ndarray, np.ndarray]:
    """Gitter ln(r) und aufsummierte A-posteriori-Verteilung je Stern (beide Form: Sterne × punkte)."""
    grenze = 30.0 * skala_pc
    nah = np.minimum(1000.0 / np.maximum(plx + 8 * fehler, fehler), 0.01 * skala_pc * np.where(plx > 0, np.inf, 1.0))
    fern = np.where(plx - 8 * fehler > 1000.0 / grenze, 1000.0 / np.maximum(plx - 8 * fehler, 1e-12), grenze)
    fern = np.maximum(fern, nah * 1.0001)
    ln_r = np.log(nah)[:, None] + (np.log(fern) - np.log(nah))[:, None] * np.linspace(0.0, 1.0, punkte)
    r = np.exp(ln_r)
    # Messung (Gauß in der Parallaxe) × Vorwissen r² e^(−r/L) × r (weil das Gitter in ln r läuft)
    ln_p = -0.5 * ((plx[:, None] - 1000.0 / r) / fehler[:, None]) ** 2 + 3.0 * ln_r - r / skala_pc
    p = np.exp(ln_p - ln_p.max(axis=1, keepdims=True))
    summe = np.concatenate([np.zeros((len(plx), 1)), np.cumsum((p[:, 1:] + p[:, :-1]) / 2.0, axis=1)], axis=1)
    return ln_r, summe / summe[:, -1:]


def entfernung_posterior(parallaxe_mas, fehler_mas, anteile=(0.5, 0.16, 0.84),
                         skala_pc: float = ENTFERNUNG_SKALENLAENGE_PC) -> np.ndarray:
    """Entfernung (pc) aus Parallaxe UND Vorwissen statt 1000/Parallaxe (Bailer-Jones 2015; 2021).

    1000/Parallaxe ist ab etwa 10 % Fehler verzerrt: Eine Kugelschale weiter außen enthält mehr Sterne als eine
    weiter innen, also ist ein gemessener Stern eher etwas weiter weg als es die Messung allein sagt.
    Vorwissen: P(r) ∝ r² · exp(−r/L). Bei genauer Messung kommt praktisch 1000/Parallaxe heraus, deshalb gilt
    EIN Verfahren für alle Sterne (keine Schwelle). Die Parallaxe muss schon vom Nullpunkt befreit sein.

    anteile: gewünschte Anteile der Verteilung, Standard Median und 16 %/84 % (wie Bailer-Jones et al. 2021).
    Rückgabe: Form (Sterne, Anteile). Ohne Fehlerangabe: 1000/Parallaxe (NaN, wenn die nicht positiv ist).
    """
    plx = np.atleast_1d(np.asarray(parallaxe_mas, float)).reshape(-1)
    fehler = np.broadcast_to(np.asarray(fehler_mas, float).reshape(-1), plx.shape)
    anteile = np.asarray(anteile, float)
    aus = np.repeat(distanz_pc(plx)[:, None], len(anteile), axis=1)
    # sehr kleine Fehler: Gitter unnötig; jenseits der Gittergrenze (40 kpc) bleibt es bei 1000/Parallaxe
    nutzbar = np.flatnonzero(np.isfinite(plx) & np.isfinite(fehler) & (fehler > 0)
                             & ~(plx - 8 * np.nan_to_num(fehler) > 1e5))
    for start in range(0, len(nutzbar), 20_000):              # in Portionen, sonst reicht der Speicher nicht
        i = nutzbar[start:start + 20_000]
        ln_r, summe = _entfernungs_verteilung(plx[i], fehler[i], skala_pc)
        zeile = np.arange(len(i))
        for k, anteil in enumerate(anteile):
            j = np.clip((summe < anteil).sum(axis=1), 1, summe.shape[1] - 1)
            s0, s1 = summe[zeile, j - 1], summe[zeile, j]
            f = np.clip((anteil - s0) / np.maximum(s1 - s0, 1e-300), 0.0, 1.0)
            aus[i, k] = np.exp(ln_r[zeile, j - 1] + f * (ln_r[zeile, j] - ln_r[zeile, j - 1]))
    return aus


def wirksame_parallaxe(parallaxe_mas, fehler_mas) -> np.ndarray:
    """1000 / (Median der Entfernung): damit rechnen Helligkeit und Tempo mit derselben Entfernung wie die Karte."""
    return 1000.0 / entfernung_posterior(parallaxe_mas, fehler_mas, (0.5,))[:, 0]


def ziehe_entfernungen(parallaxe_mas, fehler_mas, z: np.ndarray,
                       skala_pc: float = ENTFERNUNG_SKALENLAENGE_PC) -> np.ndarray:
    """Mögliche wahre Entfernungen je Stern. z: Standardnormal-Zahlen (Sterne, n); großes z = große Parallaxe,
    also kleine Entfernung. Ohne Fehlerangabe immer 1000/Parallaxe."""
    from scipy.special import ndtr
    plx = np.asarray(parallaxe_mas, float).reshape(-1)
    fehler = np.asarray(fehler_mas, float).reshape(-1)
    z = np.asarray(z, float)
    aus = np.repeat(distanz_pc(plx)[:, None], z.shape[1], axis=1)
    nutzbar = np.flatnonzero(np.isfinite(plx) & np.isfinite(fehler) & (fehler > 0))
    for start in range(0, len(nutzbar), 20_000):
        i = nutzbar[start:start + 20_000]
        ln_r, summe = _entfernungs_verteilung(plx[i], fehler[i], skala_pc)
        for zeile, stern in enumerate(i):
            aus[stern] = np.exp(np.interp(ndtr(-z[stern]), summe[zeile], ln_r[zeile]))
    return aus


def absolute_helligkeit(scheinbare_mag, parallaxe_mas):
    """Absolute Helligkeit M = m + 5*log10(Parallaxe[mas] / 100).

    Das ist die Helligkeit, die der Stern in 10 pc Entfernung hätte.
    Nur so kann man Sterne in unterschiedlicher Entfernung fair vergleichen.
    """
    m = np.asarray(scheinbare_mag, dtype=float)
    p = np.asarray(parallaxe_mas, dtype=float)
    with np.errstate(divide="ignore", invalid="ignore"):
        return np.where(p > 0, m + 5.0 * np.log10(p / 100.0), np.nan)


def tangentialgeschwindigkeit(pmra, pmdec, parallaxe_mas):
    """Geschwindigkeit quer zur Sichtlinie in km/s: v = 4.74 * µ / Parallaxe."""
    pm_gesamt = np.hypot(np.asarray(pmra, float), np.asarray(pmdec, float))
    p = np.asarray(parallaxe_mas, dtype=float)
    with np.errstate(divide="ignore", invalid="ignore"):
        return np.where(p > 0, KMS_PRO_AE_PRO_JAHR * pm_gesamt / p, np.nan)


# Drehmatrix von äquatorialen (ICRS) in galaktische Koordinaten.
# Quelle: Gaia-Dokumentation (Hipparcos-Definition), Abschnitt 4.1.7.
ICRS_ZU_GALAKTISCH = np.array([
    [-0.0548755604162154, -0.8734370902348850, -0.4838350155487132],
    [+0.4941094278755837, -0.4448296299600112, +0.7469822444972189],
    [-0.8676661490190047, -0.1980763734312015, +0.4559837761750669],
])


def galaktisch_kartesisch(l_grad, b_grad, distanz):
    """Himmelsrichtung + Entfernung -> x, y, z (Sonne im Ursprung).

    x zeigt zum Milchstraßenzentrum (l = 0°), y in Drehrichtung der
    Milchstraße (l = 90°), z zum galaktischen Nordpol (b = +90°).
    """
    l = np.radians(np.asarray(l_grad, dtype=float))
    b = np.radians(np.asarray(b_grad, dtype=float))
    d = np.asarray(distanz, dtype=float)
    return d * np.cos(b) * np.cos(l), d * np.cos(b) * np.sin(l), d * np.sin(b)


def raumgeschwindigkeit_galaktisch(ra_grad, dec_grad, pmra, pmdec, radialgeschw, parallaxe_mas):
    """3D-Geschwindigkeit (vx, vy, vz) in km/s, galaktisch, relativ zur Sonne.

    Zusammengesetzt aus drei Teilen:
      - Radialgeschwindigkeit (auf uns zu / von uns weg)  -> Richtung r̂
      - Eigenbewegung in RA (pmra enthält bei Gaia schon cos(dec)) -> Richtung Osten
      - Eigenbewegung in Dec                               -> Richtung Norden
    Fehlt die Radialgeschwindigkeit (NaN), wird 0 angenommen – dann ist nur die
    Querbewegung enthalten. Das muss in der Anzeige erwähnt werden!
    """
    a = np.radians(np.asarray(ra_grad, dtype=float))
    d = np.radians(np.asarray(dec_grad, dtype=float))
    p = np.asarray(parallaxe_mas, dtype=float)
    vr = np.nan_to_num(np.asarray(radialgeschw, dtype=float), nan=0.0)
    with np.errstate(divide="ignore", invalid="ignore"):
        v_ost = KMS_PRO_AE_PRO_JAHR * np.asarray(pmra, dtype=float) / p
        v_nord = KMS_PRO_AE_PRO_JAHR * np.asarray(pmdec, dtype=float) / p

    # Einheitsvektoren im ICRS-System
    r_hat = np.array([np.cos(d) * np.cos(a), np.cos(d) * np.sin(a), np.sin(d)])
    ost = np.array([-np.sin(a), np.cos(a), np.zeros_like(a)])
    nord = np.array([-np.sin(d) * np.cos(a), -np.sin(d) * np.sin(a), np.cos(d)])
    v_icrs = vr * r_hat + v_ost * ost + v_nord * nord
    vx, vy, vz = ICRS_ZU_GALAKTISCH @ v_icrs
    return vx, vy, vz


def galaktozentrischer_radius(x_pc, y_pc, r0_pc: float):
    """Abstand eines Sterns von der Drehachse der Milchstraße (in der Ebene), in pc.

    x, y sind sonnenzentriert (x zeigt zum Zentrum). Das Zentrum liegt also bei
    x = r0, y = 0. Die winzige Neigung durch die Höhe der Sonne (~20 pc auf
    8 kpc, < 0,2°) wird hier vernachlässigt – für Filter und Anzeige genau genug.
    """
    x = np.asarray(x_pc, dtype=float)
    y = np.asarray(y_pc, dtype=float)
    return np.hypot(x - r0_pc, y)


def robuste_statistik(werte) -> tuple[float, float]:
    """Median und robuste Standardabweichung (über die MAD).

    Robust heißt: Einzelne extreme Ausreißer verfälschen das Ergebnis kaum –
    wichtig, weil wir ja gerade nach Ausreißern suchen.
    """
    werte = np.asarray(werte, dtype=float)
    werte = werte[np.isfinite(werte)]
    if werte.size == 0:
        return np.nan, np.nan
    median = float(np.median(werte))
    mad = float(np.median(np.abs(werte - median)))
    return median, MAD_ZU_SIGMA * mad


def z_werte_in_farbklassen(
    farbe: pd.Series,
    wert: pd.Series,
    bin_breite: float,
    min_sterne: int,
    min_sigma: float = 0.02,
) -> pd.Series:
    """Berechnet für jeden Stern, wie ungewöhnlich 'wert' für seine Farbe ist.

    Vorgehen:
      1. Sterne nach Farbe (BP-RP) in Klassen der Breite 'bin_breite' sortieren.
      2. Pro Klasse Median und robuste Streuung von 'wert' bestimmen.
      3. z = (wert - median) / streuung  ->  "wie viele Sigma daneben?"

    Klassen mit weniger als 'min_sterne' Sternen bekommen z = NaN, weil dort
    keine verlässliche Statistik möglich ist.
    'min_sigma' verhindert Division durch (fast) null bei sehr engen Verteilungen.
    """
    if bin_breite <= 0:
        raise ValueError("bin_breite muss größer als 0 sein.")

    z = pd.Series(np.nan, index=wert.index, dtype=float)
    gueltig = farbe.notna() & wert.notna() & np.isfinite(farbe) & np.isfinite(wert)
    if not gueltig.any():
        return z

    klassen = np.floor(farbe[gueltig] / bin_breite).astype(int)
    for _, idx in wert[gueltig].groupby(klassen).groups.items():
        werte_klasse = wert.loc[idx]
        if len(werte_klasse) < min_sterne:
            continue
        median, sigma = robuste_statistik(werte_klasse)
        sigma = max(sigma, min_sigma)
        z.loc[idx] = (werte_klasse - median) / sigma
    return z


# ---------------------------------------------------------------- 3D-Staubkarte (Edenhofer et al. 2024)
# Die Karte gibt die Staubdichte je Himmelspixel (HEALPix) und Entfernungsschicht an. Für einen Stern zählt
# der Staub ZWISCHEN uns und ihm: aufsummiert entlang der Sichtlinie bis zu seiner Entfernung. Einheit "E" nach
# Zhang, Green & Rix (2023), etwa E(B−V); in Gaia-Größen mit Casagrande & VandenBerg (2018): A_G ≈ 2,740·E,
# E(BP−RP) ≈ (3,374 − 2,035)·E = 1,339·E (siehe config.toml [hr_diagramm], an unseren Sternen geprüft).

def verkleinere_nest(karte: np.ndarray, stufen: int) -> np.ndarray:
    """HEALPix in NEST-Reihenfolge um 'stufen' Auflösungsstufen vergröbern (je Stufe 4 Pixel -> 1, Mittelwert).
    In NEST liegen die 4 Unterpixel eines Pixels direkt hintereinander – darum genügt reshape."""
    return np.asarray(karte, np.float32).reshape(-1, 4 ** int(stufen)).mean(axis=1) if stufen else np.asarray(karte, np.float32)


def baue_staubkarte(teile, nside_ziel: int) -> dict:
    """Aus archiv.lade_staubkarte_teile: aufsummierte Extinktion E bis zu jeder Schichtgrenze.
    Rückgabe: grenzen (pc, n+1), kumuliert (n+1, Pixel) – Zeile 0 = Staub innerhalb der innersten Grenze."""
    teile = iter(teile)
    kopf = next(teile)
    stufen = int(round(np.log2(kopf["nside"] / nside_ziel)))
    grenzen = np.asarray(kopf["grenzen"], float)
    kumuliert = [verkleinere_nest(kopf["innen"], stufen)]
    for k, dichte in enumerate(teile):
        kumuliert.append(kumuliert[-1] + verkleinere_nest(dichte, stufen) * np.float32(grenzen[k + 1] - grenzen[k]))
    return {"grenzen": grenzen[: len(kumuliert)], "kumuliert": np.stack(kumuliert).astype(np.float32), "nside": int(nside_ziel)}


def staub_entlang(karte: dict, l_grad, b_grad, distanz_pc) -> np.ndarray:
    """Extinktion E zwischen Sonne und Stern (galaktische l, b in Grad, Entfernung in pc).
    Innerhalb der innersten Grenze gleichmäßig verteilt angenommen; jenseits des Kartenrands NaN."""
    import astropy.units as u
    from astropy_healpix import HEALPix

    l, b, d = (np.asarray(x, float) for x in (l_grad, b_grad, distanz_pc))
    ergebnis = np.full(l.shape, np.nan)
    ok = np.isfinite(l) & np.isfinite(b) & np.isfinite(d) & (d > 0)
    if not ok.any():
        return ergebnis
    pix = HEALPix(nside=int(karte["nside"]), order="nested").lonlat_to_healpix(l[ok] * u.deg, b[ok] * u.deg)
    grenzen, kum = np.asarray(karte["grenzen"], float), karte["kumuliert"]
    dd = d[ok]
    i = np.clip(np.searchsorted(grenzen, dd) - 1, 0, len(grenzen) - 2)
    t = np.clip((dd - grenzen[i]) / (grenzen[i + 1] - grenzen[i]), 0.0, 1.0)
    innen = dd < grenzen[0]
    # nur die beiden Nachbar-Grenzen je Stern lesen (nicht alle ~500 Schichten für jeden Stern)
    unten, oben = kum[i, pix].astype(float), kum[i + 1, pix].astype(float)
    wert = unten * (1 - t) + oben * t
    wert = np.where(innen, kum[0, pix].astype(float) * dd / grenzen[0], wert)
    ergebnis[ok] = np.where(dd > grenzen[-1], np.nan, wert)
    return ergebnis


# ---------------------------------------------------------------- Parallaxen-Nullpunkt je Stern
def nullpunkt_je_stern(g_mag, nu_eff, pseudocolour, ecl_lat, params_solved, pauschal_mas: float) -> np.ndarray:
    """Parallaxen-Nullpunkt (mas) je Stern nach Lindegren et al. (2021, A&A 649, A4) – offizielles Paket
    gaiadr3-zeropoint. Hängt von Helligkeit, Farbe (nu_eff bzw. pseudocolour) und ekliptischer Breite ab.
    Außerhalb des Gültigkeitsbereichs (6 < G < 21, Farben in den Grenzen der Kalibrierung) oder ohne Werte:
    der Pauschalwert. Korrigiert wird wie überall: Parallaxe_korrigiert = Parallaxe − Nullpunkt."""
    from zero_point import zpt
    g = np.asarray(g_mag, float)
    ergebnis = np.full(len(g), float(pauschal_mas))
    p = np.asarray(params_solved, float)
    ok = np.isfinite(g) & np.isfinite(np.asarray(ecl_lat, float)) & np.isin(p, [31, 95])
    if ok.any():
        zpt.load_tables()
        werte = zpt.get_zpt(g[ok], np.asarray(nu_eff, float)[ok], np.asarray(pseudocolour, float)[ok],
                            np.asarray(ecl_lat, float)[ok], p[ok].astype(int), _warnings=False)
        ergebnis[ok] = np.where(np.isfinite(werte), werte, float(pauschal_mas))
    return ergebnis


# ---------------------------------------------------------------- Zufall und Sicherheit von Treffern
def normal_verteilung(x) -> np.ndarray:
    """Φ(x): Anteil einer Standard-Normalverteilung unter x."""
    from scipy.special import ndtr
    return ndtr(np.asarray(x, float))


def wahrscheinlichkeit_ueber_schwelle(z, schwelle: float) -> np.ndarray:
    """Wie wahrscheinlich liegt der WAHRE Wert über der Schwelle, wenn der gemessene z-Wert (in Einheiten
    seiner Unsicherheit) z ist? Φ(z − Schwelle): genau an der Schwelle 50 %, eine Einheit darüber 84 %."""
    return normal_verteilung(np.asarray(z, float) - float(schwelle))


def gespiegelte_fehlalarme(z_spalten: np.ndarray, schwelle: float) -> int:
    """Empirische Nullverteilung: Wie viele Sterne lägen durch Zufall über +Schwelle?

    Geschätzt über die GESPIEGELTE Seite: Sterne, die in mindestens einer Spalte UNTER −Schwelle liegen.
    Gilt, wenn Abweichungen nach unten physikalisch nicht vorkommen (ein Stern strahlt im Infrarot nicht
    weniger als seine Oberfläche) – dann ist alles dort Messrauschen oder Fehlzuordnung, und dasselbe
    Rauschen erzeugt gleich viele Ausschläge nach oben. Echte Ränder der Verteilung zählen so mit, auch
    wenn sie nicht normalverteilt sind.
    """
    z = np.atleast_2d(np.asarray(z_spalten, float))
    return int(np.sum(np.nanmin(np.where(np.isfinite(z), z, np.inf), axis=1) < -float(schwelle)))


def _fallende_anteile(f0: np.ndarray, f: np.ndarray) -> np.ndarray:
    """Anteil f0/f je Stufe unter der Bedingung, dass er mit der Stärke nie steigt (isotone Regression, gewichtet mit f).

    Vorher galt einfach der kleinste bisherige Anteil: Eine einzige zufällig niedrige Stufe drückte dann alle folgenden. In
    60 Simulationen mit bekannter Wahrheit (243 Fehlalarme im Mittel) kamen so 3 % zu wenig heraus. Die isotone Regression
    mittelt benachbarte Stufen, die gegen die Reihenfolge verstoßen, und behält die Gesamtzahl bei. Stufen ganz ohne
    gespiegelte Sterne bekommen zusammen einen halben Fehlalarm statt 0 – „unmöglich“ lässt sich aus „keiner gesehen“ nicht
    schließen."""
    from sklearn.isotonic import IsotonicRegression
    f0, f = np.asarray(f0, float), np.asarray(f, float)
    belegt = np.flatnonzero(f > 0)
    if not len(belegt):
        return np.ones(len(f))
    # Gespiegelte Sterne in Stufen ohne Treffer zählen zur nächstschwächeren belegten Stufe (sonst gingen sie verloren)
    ziel = np.maximum(np.searchsorted(belegt, np.arange(len(f)), side="right") - 1, 0)
    n0 = np.bincount(ziel, weights=f0, minlength=len(belegt))
    anteil = IsotonicRegression(increasing=False).fit_transform(np.arange(len(belegt)), n0 / f[belegt], sample_weight=f[belegt])
    leer = anteil <= 0
    if leer.any():
        rest = 0.5 / max(f[belegt][leer].sum(), 0.5)
        anteil = np.where(leer, min(rest, anteil[~leer].min()) if (~leer).any() else rest, anteil)
    return np.minimum(anteil, 1.0)[ziel]


def empirische_fdr(stat, spiegel, schwelle: float, bin_breite: float = 0.5) -> dict:
    """Fehlentdeckungsrate je Treffer mit EMPIRISCHER Nullverteilung (Efron 2004, JASA 99, 96; Efron 2010,
    „Large-Scale Inference“) und q-Werte im Sinne von Benjamini & Hochberg (1995).

    stat: Prüfgröße je Stern (Treffer: stat > schwelle); spiegel: dieselbe Größe gespiegelt (z. B. −z), deren
    Verteilung bei reinem Rauschen gleich wäre – eine Abweichung NACH UNTEN hat physikalisch keine Ursache
    (Infrarot-Defizit, RUWE unter dem Median). Die gespiegelte Seite ist so die gemessene Nullverteilung f0;
    die theoretische Normalverteilung wird nicht gebraucht (Efron: „empirical null“).
    - lfdr (lokal): f0(s) / f(s) in Stufen der Breite bin_breite, mit zunehmender Stärke nie steigend (_fallende_anteile),
      höchstens 1 – die Wahrscheinlichkeit, dass DIESER Treffer Rauschen ist.
    - q-Wert: kleinste Fehlentdeckungsrate N_spiegel(≥ t) / N(≥ t) über alle Schwellen t ≤ s, die den Treffer
      noch einschließen (Benjamini-Hochberg-Logik mit empirischer Null).
    Rückgabe: {"treffer": Maske, "lfdr", "q" (nur für Treffer, sonst NaN), "erwartet" (Summe lfdr der Treffer),
    "gespiegelt" (Zahl gespiegelter Sterne über der Schwelle)}.
    """
    s = np.asarray(stat, float)
    m = np.asarray(spiegel, float)
    treffer = np.isfinite(s) & (s > schwelle)
    lfdr, q = np.full(len(s), np.nan), np.full(len(s), np.nan)
    obs_sortiert = np.sort(s[np.isfinite(s)])
    sp_sortiert = np.sort(m[np.isfinite(m)])
    gespiegelt = int(len(sp_sortiert) - np.searchsorted(sp_sortiert, schwelle, side="right"))
    if not treffer.any():
        return {"treffer": treffer, "lfdr": lfdr, "q": q, "p": np.full(len(s), np.nan), "erwartet": 0.0,
                "gespiegelt": gespiegelt}
    werte = s[treffer]
    # q-Werte: Fdr(t) an jeder Trefferstelle, dann kleinster Wert über alle Schwellen unterhalb
    n_obs = len(obs_sortiert) - np.searchsorted(obs_sortiert, werte, side="left")
    n_sp = len(sp_sortiert) - np.searchsorted(sp_sortiert, werte, side="left")
    fdr = np.minimum(n_sp / np.maximum(n_obs, 1), 1.0)
    reihenfolge = np.argsort(werte, kind="stable")
    q_sortiert = np.minimum.accumulate(fdr[reihenfolge])
    q_treffer = np.empty_like(fdr); q_treffer[reihenfolge] = q_sortiert
    # lokale fdr in Stufen ab der Schwelle
    stufe = np.floor((werte - schwelle) / bin_breite).astype(int)
    stufen = np.arange(stufe.max() + 1)
    oben_obs = schwelle + stufen * bin_breite
    def zaehle(sortiert):
        return (np.searchsorted(sortiert, oben_obs + bin_breite, side="left")
                - np.searchsorted(sortiert, oben_obs, side="right"))
    f = zaehle(obs_sortiert).astype(float)
    f0 = zaehle(sp_sortiert).astype(float)
    lfdr[treffer] = _fallende_anteile(f0, f)[stufe]
    q[treffer] = q_treffer
    # Empirischer p-Wert je Treffer: Anteil der gespiegelten (Rausch-)Werte, die mindestens so stark sind
    p = np.full(len(s), np.nan)
    p[treffer] = (n_sp + 1.0) / (len(sp_sortiert) + 1.0)
    return {"treffer": treffer, "lfdr": lfdr, "q": q, "p": p, "erwartet": float(np.nansum(lfdr[treffer])),
            "gespiegelt": gespiegelt}


def _gauss_ueber(x: np.ndarray) -> np.ndarray:
    """Anteil einer Standard-Normalverteilung über x (genau auch weit draußen)."""
    from scipy.special import ndtr
    return ndtr(-x)


def _scheiben_anteile() -> list[tuple[float, float, float, float, float]]:
    """(Anteil, σU, σV, σW, Nachlauf) der Scheiben-Populationen, Anteile auf 1 gebracht. Ohne Halo – er ist ja die Alternative."""
    p = [POPULATIONEN[n] for n in POPULATIONEN if n != "halo"]
    summe = sum(x[0] for x in p)
    return [(x[0] / summe, *x[1:]) for x in p]  # type: ignore[misc]


def p_scheibenstern(tempo_lsr, voll_3d, richtung) -> np.ndarray:
    """p-Wert: Wie wahrscheinlich ist ein Scheibenstern (Bensby et al. 2014) mindestens so schnell?

    Mit Radialgeschwindigkeit zählt das 3D-Tempo, sonst nur das Tempo quer zur Blickrichtung DIESES Sterns (richtung: galaktischer
    Einheitsvektor). Gerechnet wird das Integral der Gauß-Verteilungen außerhalb einer Kugel bzw. eines Kreises vom Radius s: über
    den Abstand r geschlossen, über die Winkel numerisch (Gauß-Legendre bzw. Trapezregel, auf 10 Stellen genau).
    Früher kam der Wert aus 400 000 gezogenen Sternen mit gemittelter Blickrichtung: nie unter 2,5 · 10⁻⁶, also für jeden Stern über
    ~250 km/s gleich, und für die Querbewegung ohne Rücksicht darauf, dass die Scheibe je nach Richtung anders streut."""
    s = np.atleast_1d(np.asarray(tempo_lsr, float))
    voll = np.broadcast_to(np.asarray(voll_3d, bool), s.shape)
    r = np.atleast_2d(np.asarray(richtung, float))
    p = np.full(s.shape, np.nan)
    wurzel = np.sqrt(2.0 * np.pi)
    # 3D: wegen der Spiegelung in U und W genügt ein Viertel der Kugel; Polachse = V (dort liegt der Nachlauf)
    i3 = np.flatnonzero(voll & np.isfinite(s))
    if len(i3):
        x, gx = np.polynomial.legendre.leggauss(64)                               # cos(Winkel zur V-Achse)
        f, gf = np.polynomial.legendre.leggauss(24)
        f, gf = (f + 1.0) * np.pi / 4.0, gf * np.pi / 4.0                          # 0 … π/2
        sin = np.sqrt(1.0 - x ** 2)
        eu, ev, ew = (sin[:, None] * np.cos(f)).ravel(), np.repeat(x, len(f)), (sin[:, None] * np.sin(f)).ravel()
        gewicht = 4.0 * np.outer(gx, gf).ravel()
        for teil in np.array_split(i3, max(1, len(i3) // 2000)):
            summe = np.zeros(len(teil))
            for anteil, su, sv, sw, v0 in _scheiben_anteile():
                a = (eu / su) ** 2 + (ev / sv) ** 2 + (ew / sw) ** 2
                m, tau = ev * v0 / sv ** 2 / a, 1.0 / np.sqrt(a)
                z = (s[teil][:, None] - m) / tau
                radial = tau * wurzel * (m ** 2 + tau ** 2) * _gauss_ueber(z) + tau ** 2 * (s[teil][:, None] + m) * np.exp(-0.5 * z ** 2)
                summe += anteil * (np.exp(0.5 * (m ** 2 * a - (v0 / sv) ** 2)) * radial) @ gewicht / (wurzel ** 3 * su * sv * sw)
            p[teil] = summe
    # 2D: Verteilung auf die Himmelsebene des Sterns projiziert
    i2 = np.flatnonzero(~voll & np.isfinite(s) & np.isfinite(r).all(axis=1))
    winkel = np.linspace(0.0, 2.0 * np.pi, 128, endpoint=False)
    c, sn = np.cos(winkel), np.sin(winkel)
    for teil in np.array_split(i2, max(1, len(i2) // 5000)) if len(i2) else []:
        e1, e2 = _himmelsebene(r[teil])
        summe = np.zeros(len(teil))
        for anteil, su, sv, sw, v0 in _scheiben_anteile():
            var = np.array([su ** 2, sv ** 2, sw ** 2])
            s11, s22, s12 = (e1 ** 2 @ var), (e2 ** 2 @ var), ((e1 * e2) @ var)
            det = s11 * s22 - s12 ** 2
            m1, m2 = e1[:, 1] * v0, e2[:, 1] * v0
            i11, i22, i12 = s22 / det, s11 / det, -s12 / det                          # inverse Kovarianz
            a = i11[:, None] * c ** 2 + i22[:, None] * sn ** 2 + 2.0 * i12[:, None] * c * sn
            b = (i11 * m1 + i12 * m2)[:, None] * c + (i12 * m1 + i22 * m2)[:, None] * sn
            rest = i11 * m1 ** 2 + i22 * m2 ** 2 + 2.0 * i12 * m1 * m2
            m, tau = b / a, 1.0 / np.sqrt(a)
            z = (s[teil][:, None] - m) / tau
            radial = tau ** 2 * np.exp(-0.5 * z ** 2) + m * tau * wurzel * _gauss_ueber(z)
            summe += anteil * np.sum(np.exp(0.5 * (m ** 2 * a - rest[:, None])) * radial, axis=1) * (2.0 * np.pi / len(winkel)) / (2.0 * np.pi * np.sqrt(det))
        p[teil] = summe
    return p


def bh_q_werte(p, anzahl_tests: int) -> np.ndarray:
    """q-Werte nach Benjamini & Hochberg (1995) für die übergebenen p-Werte, wenn insgesamt anzahl_tests Tests
    gemacht wurden (die übrigen, nicht gemeldeten haben größere p). Vorsichtig: Hat ein nicht gemeldeter Test
    doch ein kleineres p (anderer Detektor), wird q höchstens zu groß, nie zu klein."""
    p = np.asarray(p, float)
    q = np.full(p.shape, np.nan)
    ok = np.isfinite(p)
    if not ok.any():
        return q
    reihen = np.argsort(p[ok], kind="stable")
    sortiert = p[ok][reihen]
    rang = np.arange(1, len(sortiert) + 1)
    roh = sortiert * max(int(anzahl_tests), len(sortiert)) / rang
    q_sortiert = np.minimum(np.minimum.accumulate(roh[::-1])[::-1], 1.0)
    q_ok = np.empty_like(q_sortiert); q_ok[reihen] = q_sortiert
    q[ok] = q_ok
    return q


def fisher_kombiniert(p_werte) -> float:
    """Gemeinsamer p-Wert mehrerer UNABHÄNGIGER Tests nach Fisher (1925): X = −2 Σ ln p ~ χ² mit 2k Freiheitsgraden."""
    from scipy.stats import chi2
    p = np.clip(np.asarray([x for x in p_werte if np.isfinite(x)], float), 1e-300, 1.0)
    if len(p) == 0:
        return float("nan")
    return float(chi2.sf(-2.0 * np.sum(np.log(p)), 2 * len(p)))


def poisson_unter(lam, k: int) -> np.ndarray:
    """P(N < k) für eine Poisson-Verteilung mit Erwartung lam (k klein)."""
    from scipy.stats import poisson
    return poisson.cdf(int(k) - 1, np.maximum(np.asarray(lam, float), 0.0))


def hoehe_ueber_hauptreihe(farbe, hell, ausschliessen=None, fenster: int = 801, min_sterne: int = 50) -> np.ndarray:
    """Abstand zum Kamm der Hauptreihe in mag (negativ = HELLER als normal, also darüber).

    Der Kamm ist der gleitende Median der absoluten Helligkeit über die 'fenster' farbähnlichsten Sterne –
    in der Sonnenumgebung sind das fast nur Hauptreihensterne. Ein Doppelstern aus zwei gleichen Sternen
    steht 0,75 mag darüber (doppeltes Licht); ein dunkler Begleiter verschiebt den Stern gar nicht.
    ausschliessen: Sterne, die den Kamm nicht mitbestimmen (z. B. Weiße Zwerge). Ohne Werte: NaN.
    """
    f, h = np.asarray(farbe, float), np.asarray(hell, float)
    nutzen = np.isfinite(f) & np.isfinite(h)
    if ausschliessen is not None:
        nutzen &= ~np.asarray(ausschliessen, bool)
    ergebnis = np.full(len(f), np.nan)
    if nutzen.sum() < min_sterne:
        return ergebnis
    reihenfolge = np.argsort(f[nutzen], kind="stable")
    ff, hh = f[nutzen][reihenfolge], h[nutzen][reihenfolge]
    kamm = pd.Series(hh).rolling(int(min(fenster, len(hh))), center=True, min_periods=1).median().to_numpy()
    gueltig = np.isfinite(f) & np.isfinite(h)
    ergebnis[gueltig] = h[gueltig] - np.interp(f[gueltig], ff, kamm)
    return ergebnis


def farbguete_c_stern(bp_rp_excess_factor, bp_rp, g_mag) -> tuple[np.ndarray, np.ndarray]:
    """Güte der Gaia-Farbe BP−RP nach Riello et al. (2021, A&A 649, A3, Gl. 6 und 18).

    BP und RP messen in einem 3,5 × 2,1″ großen Fenster; Licht von Nachbarn oder Hintergrund landet mit
    darin. Der "excess factor" C vergleicht die Summe BP+RP mit G; C* ist C ohne seinen normalen
    Farbverlauf. |C*| deutlich über σ_C*(G) heißt: Farbe verfälscht – der Stern sitzt im HR-Diagramm
    an der falschen Stelle (typisch: lichtschwache rote Sterne erscheinen "unter der Hauptreihe").
    Rückgabe: (C*, σ_C*). Fehlende Werte -> NaN.
    """
    c = np.asarray(bp_rp_excess_factor, float)
    x = np.asarray(bp_rp, float)
    g = np.asarray(g_mag, float)
    korrektur = np.where(x < 0.5, 1.154360 + 0.033772 * x + 0.032277 * x ** 2,
                         np.where(x < 4.0, 1.162004 + 0.011464 * x + 0.049255 * x ** 2 - 0.005879 * x ** 3,
                                  1.057572 + 0.140537 * x))
    sigma = 0.0059898 + 8.817481e-12 * g ** 7.618399
    return c - korrektur, sigma


def z_werte_gleitend(farbe, wert, fehler=None, fenster: int = 401, min_sterne: int = 50,
                     min_sigma: float = 0.02, sigma_aus: pd.Series | None = None) -> pd.Series:
    """Wie ungewöhnlich ist 'wert' für die Farbe – mit gleitender Erwartung und Messfehlern.

    Unterschied zu z_werte_in_farbklassen (feste Klassen):
      1. Erwartung = gleitender Median über die 'fenster' Sterne mit der ähnlichsten Farbe. Bei steilen
         Verläufen (M-Zwerge: die Infrarotfarbe ändert sich stark mit der Temperatur) sehen in einer festen
         Klasse sonst die rötesten Sterne "auffällig" aus.
      2. Streuung aufgeteilt in die echte Streuung der Sterne (σ_echt) und den Messfehler e_i jedes Sterns:
         z_i = (wert − Erwartung) / √(σ_echt² + e_i²). σ_echt wird so gewählt, dass diese z-Werte in einem
         Farbbereich die robuste Streuung 1 haben (Bisektion je Bereich, dann über die Farbe interpoliert) –
         richtig auch bei einer MISCHUNG aus gut und schlecht gemessenen Sternen. Ein Stern an der
         Nachweisgrenze (großer Fehler) braucht so einen viel größeren Überschuss als ein sauber gemessener.
    fehler: Messfehler je Stern (NaN/None = unbekannt -> nur die Streuung im Fenster, wie früher).
    Weniger als 'min_sterne' gültige Sterne insgesamt: z = NaN.
    sigma_aus: leere Reihe mit demselben Index; dort steht danach der Nenner (so ist z · sigma die Abweichung in mag).
    """
    farbe, wert = pd.Series(farbe, dtype=float), pd.Series(wert, dtype=float)
    fehler = pd.Series(np.nan, index=wert.index) if fehler is None else pd.Series(fehler, index=wert.index, dtype=float)
    z = pd.Series(np.nan, index=wert.index, dtype=float)
    gueltig = np.isfinite(farbe) & np.isfinite(wert)
    if gueltig.sum() < min_sterne:
        return z
    reihenfolge = farbe[gueltig].sort_values(kind="stable").index
    f = farbe.loc[reihenfolge].to_numpy()
    w = wert.loc[reihenfolge].reset_index(drop=True)
    e = fehler.loc[reihenfolge].reset_index(drop=True)
    fenster = int(min(fenster, len(w) // 2 * 2 - 1)) if len(w) > 2 else len(w)
    mitte = w.rolling(fenster, center=True, min_periods=1).median()
    rest = (w - mitte).to_numpy()
    sigma_fenster = MAD_ZU_SIGMA * pd.Series(np.abs(rest)).rolling(fenster, center=True, min_periods=1).median().to_numpy()
    gesamt = np.maximum(sigma_fenster, min_sigma)               # ohne Fehlerangaben: Streuung im Fenster
    mit_fehler = e.notna().to_numpy()
    if mit_fehler.sum() >= min_sterne:
        ef = e.to_numpy()
        # Farbbereiche mit gleich vielen Sternen (mindestens min_sterne), je Bereich σ_echt bestimmen
        n_bereiche = int(max(1, min(60, mit_fehler.sum() // max(min_sterne, 200))))
        grenzen = np.unique(np.quantile(f[mit_fehler], np.linspace(0, 1, n_bereiche + 1)))
        mitten, werte = [], []
        for a, b in zip(grenzen[:-1], grenzen[1:]):
            teil = mit_fehler & (f >= a) & (f <= b)
            if teil.sum() < min_sterne:
                continue
            mitten.append(float(np.median(f[teil])))
            werte.append(_echte_streuung(rest[teil], ef[teil], min_sigma))
        if mitten:
            sigma_echt = np.interp(f, mitten, werte)
            gesamt = np.where(mit_fehler, np.sqrt(sigma_echt ** 2 + np.nan_to_num(ef) ** 2), gesamt)
    z.loc[reihenfolge] = rest / gesamt
    if sigma_aus is not None:
        sigma_aus.loc[reihenfolge] = gesamt
    return z


def _echte_streuung(rest: np.ndarray, fehler: np.ndarray, min_sigma: float) -> float:
    """σ_echt, bei der die robuste Streuung von rest / √(σ² + fehler²) gleich 1 ist (Bisektion).
    Erklärt der Messfehler allein schon alles, ist das Ergebnis min_sigma."""
    def streuung(s):
        return MAD_ZU_SIGMA * np.median(np.abs(rest / np.sqrt(s * s + fehler * fehler)))
    unten, oben = float(min_sigma), float(max(MAD_ZU_SIGMA * np.median(np.abs(rest)) * 3, min_sigma * 2))
    if streuung(unten) <= 1.0:
        return unten
    for _ in range(40):
        mitte = 0.5 * (unten + oben)
        unten, oben = (mitte, oben) if streuung(mitte) > 1.0 else (unten, mitte)
    return 0.5 * (unten + oben)


def sektor_volumen(l_breite_grad: float, b_unten_grad: float, b_oben_grad: float,
                   r_innen_pc: float, r_aussen_pc: float) -> float:
    """Volumen eines Kugelsektors in pc³.

    V = Δl[rad] * (sin b_oben - sin b_unten) * (r_aussen³ - r_innen³) / 3
    Probe: über die ganze Kugel summiert ergibt das 4/3 * π * r³.
    """
    dl = np.radians(l_breite_grad)
    db = np.sin(np.radians(b_oben_grad)) - np.sin(np.radians(b_unten_grad))
    dr = (r_aussen_pc ** 3 - r_innen_pc ** 3) / 3.0
    return float(dl * db * dr)


# =====================================================================
#  Bahnmodell für die kosmische Zeitachse (Epizykel-Näherung)
# =====================================================================
# Über Millionen Jahre laufen Sterne NICHT geradeaus, sondern um das galaktische
# Zentrum. Standardmodell der Galaxiendynamik für Scheibensterne (Binney & Tremaine,
# "Galactic Dynamics", Kap. 3.2.3): Jeder Stern hat eine Kreisbahn ("Führungszentrum")
# mit Radius Rg und pendelt darum
#   - radial (nach innen/außen) mit der Epizykelfrequenz kappa,
#   - vertikal (durch die Scheibe) mit der Frequenz nu.
# Annahmen: achsensymmetrische Galaxis (KEINE Spiralarme, KEIN Balken), kleine Abweichungen.
# Rotationskurve: leicht fallend, v(R) = v0 + Steigung · (R − R0) (Eilers et al. 2019: −1,7 km/s/kpc).
# Für Halo-Sterne und Sterne im Zentrum ist das ungenau -> dort nur Kreisbahn.
#
# Mittelebene: Die galaktische Ebene b = 0 geht durch die SONNE. Die Sonne steht aber ~21 pc
# ÜBER der wahren Mittelebene, Sgr A* liegt ~7 pc unter b = 0. Die Mittelebene ist darum leicht
# gekippt (~0,1°): sie geht durch Sgr A* und durch den Punkt 21 pc unter der Sonne.

PC_PRO_MYR_PRO_KMS = 1e6 * SEKUNDEN_PRO_JAHR / (KM_PRO_AE * AE_PRO_PC)      # 1 km/s = 1,022712165… pc pro Million Jahre


def kreisgeschwindigkeit(R, v0_kms: float, r0_pc: float, steigung_kms_pro_pc: float = 0.0):
    """Geschwindigkeit einer Kreisbahn im Abstand R vom Zentrum (km/s), nie unter 20 % von v0."""
    return np.maximum(v0_kms + steigung_kms_pro_pc * (np.asarray(R, float) - r0_pc), 0.2 * v0_kms)


def fuehrungsradius(lz_kms_pc, v0_kms: float, r0_pc: float, steigung_kms_pro_pc: float = 0.0):
    """Radius der Kreisbahn mit gleichem Drehimpuls: löst R · v(R) = |Lz| (Lz in km/s · pc).

    Mit v(R) = v0 + s (R − R0) ist das eine quadratische Gleichung s R² + (v0 − s R0) R − |Lz| = 0.
    """
    L = np.abs(np.asarray(lz_kms_pc, float))
    s = float(steigung_kms_pro_pc)
    if s == 0.0:
        return L / v0_kms
    c = v0_kms - s * r0_pc
    diskriminante = c * c + 4.0 * s * L
    with np.errstate(invalid="ignore"):
        rg = (-c + np.sqrt(np.maximum(diskriminante, 0.0))) / (2.0 * s)
    # Jenseits des Gültigkeitsbereichs (riesiger Drehimpuls): mit der Mindestgeschwindigkeit rechnen
    return np.where(diskriminante > 0, rg, L / (0.2 * v0_kms))


def mittelebene_z(x, sgra, z_sonne_pc: float):
    """Höhe der galaktischen Mittelebene (Kartenkoordinaten) an der Stelle x.

    Geht durch Sgr A* (bei x = sgra.x) und liegt bei x = 0 (Sonne) z_sonne_pc unter der Sonne.
    """
    return -z_sonne_pc + np.asarray(x, float) * (sgra[2] + z_sonne_pc) / sgra[0]


def epizykel_parameter(x, y, z, vx, vy, vz, sgra, v_sonne_kms, v_kreis_kms: float,
                       nu_sonne_pro_myr: float, r0_pc: float, skalenlaenge_pc: float,
                       steigung_kms_pro_pc: float = 0.0, z_sonne_pc: float | None = None,
                       max_hoehe_pc: float | None = None) -> dict:
    """Berechnet aus heutiger Position + Geschwindigkeit die Bahnparameter jedes Sterns.

    x, y, z     : sonnenzentriert (pc), wie in der Karte
    vx, vy, vz  : Geschwindigkeit relativ zur Sonne (km/s); NaN -> 0
    sgra        : Position des galaktischen Zentrums (pc), sonnenzentriert
    v_sonne_kms : Geschwindigkeit der Sonne um das Zentrum (km/s, gleiche Achsen)
    v_kreis_kms : Kreisgeschwindigkeit bei der Sonne (Abstand r0_pc)
    steigung_kms_pro_pc : Änderung der Kreisgeschwindigkeit nach außen (0 = flache Kurve)
    z_sonne_pc  : Höhe der Sonne über der Mittelebene (None = Ebene waagrecht durch Sgr A*)
    max_hoehe_pc: größere senkrechte Schwingung -> nicht darstellbar (Ergebnis "darstellbar")

    "darstellbar" = die Näherung gilt (kleine Abweichung von der Kreisbahn UND kleine senkrechte
    Schwingung). Für die übrigen Sterne (Halo, rückläufig) liefert das Modell nur einen Ersatz.
    """
    X = np.asarray(x, float) - sgra[0]
    Y = np.asarray(y, float) - sgra[1]
    z_mitte = sgra[2] if z_sonne_pc is None else mittelebene_z(x, sgra, z_sonne_pc)
    Z = np.asarray(z, float) - z_mitte
    # galaktozentrische Geschwindigkeit in pc/Myr = eigene (relativ zur Sonne) + die der Sonne
    vX = (np.nan_to_num(np.asarray(vx, float)) + v_sonne_kms[0]) * PC_PRO_MYR_PRO_KMS
    vY = (np.nan_to_num(np.asarray(vy, float)) + v_sonne_kms[1]) * PC_PRO_MYR_PRO_KMS
    vZ = (np.nan_to_num(np.asarray(vz, float)) + v_sonne_kms[2]) * PC_PRO_MYR_PRO_KMS

    def frequenzen(radius):
        """Winkelgeschwindigkeit Omega und Epizykelfrequenz kappa (1/Myr) auf einer Kreisbahn.

        kappa² = 2 Omega² (1 + dlnv/dlnR); flache Kurve -> kappa = sqrt(2) Omega.
        """
        v = kreisgeschwindigkeit(radius, v_kreis_kms, r0_pc, steigung_kms_pro_pc)
        omega = v * PC_PRO_MYR_PRO_KMS / radius
        beta = np.clip(steigung_kms_pro_pc * radius / v, -0.5, 1.0)
        return omega, omega * np.sqrt(2.0 * (1.0 + beta))

    R = np.maximum(np.hypot(X, Y), 1e-6)
    phi = np.arctan2(Y, X)
    vR = (X * vX + Y * vY) / R
    Lz = X * vY - Y * vX                        # Drehimpuls (Vorzeichen = Drehsinn), pc²/Myr
    s = np.where(Lz >= 0, 1.0, -1.0)
    Rg = np.maximum(fuehrungsradius(Lz / PC_PRO_MYR_PRO_KMS, v_kreis_kms, r0_pc, steigung_kms_pro_pc), 50.0)
    omega, kappa = frequenzen(Rg)
    a, b = R - Rg, vR / kappa

    # Gültigkeit: kleine Abweichung und nicht im Zentrum -> sonst nur Kreisbahn
    gueltig = (np.abs(a) < 0.5 * Rg) & (Rg > 1000.0) & (np.hypot(a, b) < 0.5 * Rg)
    a = np.where(gueltig, a, 0.0)
    b = np.where(gueltig, b, 0.0)
    Rg = np.where(gueltig, Rg, R)
    omega, kappa = frequenzen(Rg)
    gamma = 2.0 * omega / kappa                 # Verhältnis tangentiale/radiale Auslenkung
    y0 = gamma * b
    phig0 = phi - s * y0 / Rg                   # Winkel des Führungszentrums bei t = 0

    # Vertikale Frequenz: nimmt nach außen ab (Scheibe wird dünner)
    nu = np.clip(nu_sonne_pro_myr * np.exp(-(Rg - r0_pc) / (2 * skalenlaenge_pc)), 0.02, 0.5)
    zv = vZ / nu
    darstellbar = gueltig & (np.hypot(Z, zv) < (np.inf if max_hoehe_pc is None else float(max_hoehe_pc)))
    return {"rg": Rg, "phig0": phig0, "s_omega": s * omega, "kappa": kappa, "gamma": gamma, "a": a, "b": b,
            "z0": Z, "zv": zv, "nu": nu, "gueltig": gueltig, "darstellbar": darstellbar, "z_sonne": z_sonne_pc}


def epizykel_position(p: dict, t_myr: float, sgra) -> tuple:
    """Position (sonnenzentrierte Kartenkoordinaten, pc) zur Zeit t (Millionen Jahre)."""
    kt = p["kappa"] * t_myr
    gamma = p["gamma"] if p.get("gamma") is not None else np.sqrt(2.0)
    xr = p["a"] * np.cos(kt) + p["b"] * np.sin(kt)                  # radiale Abweichung
    yr = -gamma * (p["a"] * np.sin(kt) - p["b"] * np.cos(kt))      # tangentiale Abweichung
    R = p["rg"] + xr
    phi = p["phig0"] + p["s_omega"] * t_myr + np.sign(p["s_omega"]) * yr / p["rg"]
    z = p["z0"] * np.cos(p["nu"] * t_myr) + p["zv"] * np.sin(p["nu"] * t_myr)
    x_neu = R * np.cos(phi) + sgra[0]
    z_mitte = sgra[2] if p.get("z_sonne") is None else mittelebene_z(x_neu, sgra, p["z_sonne"])
    return x_neu, R * np.sin(phi) + sgra[1], z + z_mitte


# ---------------------------------------------------------------- Positionsabgleich
MAS_PRO_GRAD = 3.6e6


def position_zur_epoche(ra_grad, dec_grad, pmra_mas, pmdec_mas, dt_jahre, parallaxe_mas=0.0, radialgeschw_kms=0.0):
    """Himmelsposition dt Jahre später (negativ = früher) bei gleichförmiger Bewegung im Raum.

    Exakt gerechnet (Butkevich & Lindegren 2014, A&A 570, A62; ohne Lichtlaufzeit): Der Stern läuft geradlinig im RAUM, sein Weg am
    Himmel ist darum weder in α noch in δ gleichmäßig. u(t) = [r (1 + ζt) + (p μα* + q μδ) t] / |…| mit ζ = v_r ϖ / 4,74 (er kommt
    näher, also wird die Eigenbewegung größer). Die frühere lineare Formel lag bei Barnards Stern nach 20 Jahren 0,26″ daneben.
    pmra ist bei Gaia schon mit cos(dec) multipliziert (μα*). Fehlende Eigenbewegung: Position bleibt; fehlende Parallaxe oder
    Radialgeschwindigkeit: ohne die Änderung durch die Annäherung."""
    ra, dec = np.asarray(ra_grad, float), np.asarray(dec_grad, float)
    a, d = np.radians(ra), np.radians(dec)
    rad = np.radians(1.0 / MAS_PRO_GRAD)
    dt = np.asarray(dt_jahre, float)
    t_ost, t_nord = (np.nan_to_num(np.asarray(m, float)) * rad * dt for m in (pmra_mas, pmdec_mas))
    naeher = 1.0 + np.nan_to_num(np.asarray(radialgeschw_kms, float) * np.asarray(parallaxe_mas, float)) / KMS_PRO_AE_PRO_JAHR * rad * dt
    x = np.cos(d) * np.cos(a) * naeher - np.sin(a) * t_ost - np.sin(d) * np.cos(a) * t_nord
    y = np.cos(d) * np.sin(a) * naeher + np.cos(a) * t_ost - np.sin(d) * np.sin(a) * t_nord
    z = np.sin(d) * naeher + np.cos(d) * t_nord
    ruht = (t_ost == 0) & (t_nord == 0)                                # ohne Bewegung: genau derselbe Wert, kein Rundungsfehler
    return np.where(ruht, ra, np.degrees(np.arctan2(y, x)) % 360.0)[()], np.where(ruht, dec, np.degrees(np.arctan2(z, np.hypot(x, y))))[()]


def winkelabstand_bogensek(ra1, dec1, ra2, dec2):
    """Winkelabstand zweier Himmelspositionen in Bogensekunden (Haversine, numerisch stabil)."""
    ra1, dec1, ra2, dec2 = (np.radians(np.asarray(v, float)) for v in (ra1, dec1, ra2, dec2))
    s = (np.sin((dec2 - dec1) / 2) ** 2
         + np.cos(dec1) * np.cos(dec2) * np.sin((ra2 - ra1) / 2) ** 2)
    return np.degrees(2 * np.arcsin(np.sqrt(np.clip(s, 0.0, 1.0)))) * 3600.0


def partner_im_umkreis(ra, dec, kat_ra, kat_dec, radius_bogensek: float) -> tuple[np.ndarray, np.ndarray]:
    """Alle Katalogeinträge innerhalb radius um EINE Position – (Indizes, Abstände), nach Abstand sortiert.

    Vorfilter über die Deklination (billig), dann der genaue Abstand nur für die wenigen übrigen.
    """
    kat_ra = np.asarray(kat_ra, float)
    kat_dec = np.asarray(kat_dec, float)
    band = np.abs(kat_dec - dec) <= radius_bogensek / 3600.0
    kandidaten = np.flatnonzero(band)
    if not len(kandidaten):
        return kandidaten, np.array([])
    abstand = winkelabstand_bogensek(ra, dec, kat_ra[kandidaten], kat_dec[kandidaten])
    drin = abstand <= radius_bogensek
    reihenfolge = np.argsort(abstand[drin])
    return kandidaten[drin][reihenfolge], abstand[drin][reihenfolge]


# ---------------------------------------------------------------- Mitbeweger
def _himmelsebene(richtung: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    """Zwei Einheitsvektoren senkrecht zur Blickrichtung: e1 = z × r (normiert; am Pol x × r), e2 = r × e1."""
    r = np.atleast_2d(np.asarray(richtung, float))
    hilfs = np.where(np.abs(r[:, 2:3]) > 0.99, np.array([[1.0, 0.0, 0.0]]), np.array([[0.0, 0.0, 1.0]]))
    e1 = np.cross(hilfs, r)
    e1 /= np.linalg.norm(e1, axis=1, keepdims=True)
    return e1, np.cross(r, e1)


def _querkomponente(v: np.ndarray, richtung: np.ndarray) -> np.ndarray:
    """Anteil der Geschwindigkeit quer zur Blickrichtung (Radialanteil abziehen)."""
    return v - np.sum(v * richtung, axis=-1, keepdims=True) * richtung


def geschwindigkeitsabstand(pos: np.ndarray, vel: np.ndarray, rv_bekannt: np.ndarray,
                            v_ref: np.ndarray, ref_rv_bekannt: bool) -> tuple[np.ndarray, np.ndarray]:
    """Wie stark weicht jeder Stern von der Bewegung eines Bezugssterns ab (km/s)?

    pos, vel : (n, 3) sonnenzentriert; vel enthält ohne Radialgeschwindigkeit nur die Querbewegung
    v_ref    : Geschwindigkeit des Bezugssterns
    Rückgabe : (Abstand, sicher) – sicher = beide Radialgeschwindigkeiten bekannt, voller 3D-Vergleich.

    Fehlt eine Radialgeschwindigkeit, wird nur quer zur Blickrichtung verglichen: Man legt die
    Bezugsbewegung auf die Himmelsebene des anderen Sterns (Perspektive!) und vergleicht dort.
    """
    pos = np.atleast_2d(np.asarray(pos, float))
    vel = np.nan_to_num(np.atleast_2d(np.asarray(vel, float)))
    v_ref = np.nan_to_num(np.asarray(v_ref, float))
    richtung = pos / np.maximum(np.linalg.norm(pos, axis=1, keepdims=True), 1e-12)
    sicher = np.asarray(rv_bekannt, bool) & bool(ref_rv_bekannt)
    voll = np.linalg.norm(vel - v_ref, axis=1)
    quer = np.linalg.norm(_querkomponente(vel, richtung) - _querkomponente(np.broadcast_to(v_ref, vel.shape), richtung), axis=1)
    return np.where(sicher, voll, quer), sicher


def zufalls_mitbeweger(pos, vel, rv_bekannt, v_ref, ref_rv_bekannt: bool, max_dv: float) -> float:
    """Kontrollprobe: Wie viele Sterne träfen eine ERFUNDENE Bewegung zufällig?

    Dieselbe Suche mit einer um 4·max_dv verschobenen Bezugsgeschwindigkeit (sechs Richtungen),
    Mittelwert. Sind die echten Treffer nicht deutlich mehr, ist die "Gruppe" wahrscheinlich Zufall.
    """
    zahlen = []
    for achse in range(3):
        for vorzeichen in (-1.0, 1.0):
            verschoben = np.nan_to_num(np.asarray(v_ref, float)).copy()
            verschoben[achse] += vorzeichen * 4.0 * max_dv
            abstand, _ = geschwindigkeitsabstand(pos, vel, rv_bekannt, verschoben, ref_rv_bekannt)
            zahlen.append(int((abstand <= max_dv).sum()))
    return float(np.mean(zahlen))


# ---------------------------------------------------------------- Bahnen im Milchstraßen-Potential (galpy)
# Genaue Bahn EINES Sterns: numerische Integration in einem veröffentlichten Massenmodell der
# Milchstraße. Dafür nutzen wir das etablierte Paket galpy (Bovy 2015, ApJS 216, 29) – keine eigene
# Physik. Standardmodell: McMillan (2017, MNRAS 465, 76): Scheiben, Bulge, Gas und dunkle Materie.
# McMillan17 bringt eigene Grundwerte mit (R0 = 8,21 kpc, v0 = 233,1 km/s); galpy verlangt, dass die
# Bahn dieselben benutzt. Die Kartenkoordinaten (sonnenzentriert) hängen davon praktisch nicht ab.

@functools.cache
def _galpy_c_vorbereiten() -> bool:
    """Windows: galpys mitgelieferte GSL-Bibliothek leitet ihre 108 Rechenfunktionen (cblas_*) an Intels
    mkl_rt.3.dll weiter, die das galpy-Paket NICHT mitbringt -> Windows-Fehler 126, galpy fällt auf den
    langsamen Python-Integrator zurück. Das Paket „mkl“ (requirements.txt) liefert die Datei nach
    <venv>/Library/bin; galpy lädt aber mit einer alten Suchregel, die diesen Ordner nicht kennt. Deshalb hier
    EINMAL vorab laden – danach findet Windows sie beim Laden von galpy. Muss vor dem ersten galpy-Import laufen.
    Rückgabe: True, wenn vorgeladen wurde."""
    if sys.platform != "win32":
        return False
    import ctypes
    datei = Path(sys.prefix) / "Library" / "bin" / "mkl_rt.3.dll"
    if not datei.is_file():
        return False
    try:
        os.add_dll_directory(str(datei.parent))
        ctypes.CDLL(str(datei))
        return True
    except OSError:
        return False


def galpy_mit_c() -> bool:
    """Ist galpys schneller C-Teil verfügbar? (Ohne ihn rechnet galpy mit odeint – ~30-mal langsamer.)"""
    _galpy_c_vorbereiten()
    try:
        from galpy.util._load_extension_libs import load_libgalpy
        return bool(load_libgalpy()[1])
    except Exception:                       # noqa: BLE001
        return False


def integriere_bahn(ra_grad: float, dec_grad: float, distanz_pc: float, pmra: float, pmdec: float,
                    radialgeschw: float | None, zeitraum_myr: float, schritte: int, potential: str,
                    sonne_pekuliar_kms, z_sonne_pc: float) -> dict:
    """Bahn eines Sterns über ±zeitraum_myr mit galpy integrieren.

    Rückgabe: Zeiten (Myr) und Positionen in KARTENKOORDINATEN (pc, sonnenzentriert, Ruhesystem der
    Milchstraße – wie die kosmische Zeitachse), dazu Perizentrum, Apozentrum, maximale Höhe,
    Exzentrizität und Umlaufzeit. Fehlt die Radialgeschwindigkeit, wird 0 angenommen (Hinweis!).
    """
    import astropy.units as u
    _galpy_c_vorbereiten()
    from galpy.orbit import Orbit
    from galpy.potential import mwpotentials
    from galpy.util.conversion import get_physical

    pot = getattr(mwpotentials, potential)
    einheiten = get_physical(pot)
    U, V, W = (float(v) for v in sonne_pekuliar_kms)
    vlos = 0.0 if radialgeschw is None or not np.isfinite(radialgeschw) else float(radialgeschw)
    start = [float(ra_grad), float(dec_grad), float(distanz_pc) / 1000.0, float(pmra), float(pmdec), vlos]
    methode = "dop853_c" if galpy_mit_c() else "odeint"
    n = max(3, int(schritte) // 2 + 1)
    teile = []
    for richtung in (-1.0, 1.0):                         # erst rückwärts, dann vorwärts in der Zeit
        o = Orbit(start, radec=True, zo=z_sonne_pc / 1000.0, solarmotion=[-U, V, W], **einheiten)
        zeiten = np.linspace(0.0, richtung * zeitraum_myr, n)
        o.integrate(zeiten * u.Myr, pot, method=methode)
        teile.append((zeiten, o))
    (t_r, o_r), (t_v, o_v) = teile
    zeiten = np.concatenate([t_r[::-1], t_v[1:]])
    def spur(o, t):
        return [1000.0 * np.atleast_1d(f(t * u.Myr)) for f in (o.helioX, o.helioY, o.helioZ)]
    xr, yr, zr = spur(o_r, t_r)
    xv, yv, zv = spur(o_v, t_v)
    x = np.concatenate([xr[::-1], xv[1:]])
    y = np.concatenate([yr[::-1], yv[1:]])
    z = np.concatenate([zr[::-1], zv[1:]])
    rperi = min(float(o_r.rperi()), float(o_v.rperi()))
    rapo = max(float(o_r.rap()), float(o_v.rap()))
    zmax = max(float(o_r.zmax()), float(o_v.zmax()))
    # Umlaufzeit aus dem überstrichenen Winkel um das Zentrum
    phi = np.unwrap(np.concatenate([np.atleast_1d(o_r.phi(t_r[::-1] * u.Myr)), np.atleast_1d(o_v.phi(t_v[1:] * u.Myr))]))
    winkel = abs(phi[-1] - phi[0])
    return {
        "t_myr": zeiten, "x": x, "y": y, "z": z,
        "rperi_kpc": rperi, "rapo_kpc": rapo, "zmax_kpc": zmax,
        "exzentrizitaet": (rapo - rperi) / (rapo + rperi) if rapo + rperi > 0 else float("nan"),
        "umlauf_myr": 2 * np.pi * (zeiten[-1] - zeiten[0]) / winkel if winkel > 0 else float("nan"),
        "ohne_radialgeschwindigkeit": radialgeschw is None or not np.isfinite(radialgeschw),
        "methode": methode, "potential": potential, "ro_kpc": einheiten["ro"], "vo_kms": einheiten["vo"],
    }


# ---------------------------------------------------------------- Messfehler: Monte-Carlo
# Jede Gaia-Messung hat einen Fehler, und Parallaxe und Eigenbewegung hängen zusammen (sie werden
# gemeinsam aus denselben Beobachtungen bestimmt – Gaia liefert dazu Korrelationskoeffizienten).
# Statt so zu rechnen, als wären die Werte exakt, ziehen wir viele mögliche "wahre" Werte innerhalb der
# Fehler (mehrdimensionale Normalverteilung) und rechnen jede Ziehung durch. Ergebnis: Wahrscheinlichkeiten
# ("94 % Mitbeweger") und Spannweiten statt einer einzigen Zahl.

def ziehe_messwerte(w: dict, n: int, seed: int = 0) -> dict:
    """n mögliche wahre Werte je Stern.

    w: Arrays je Stern – parallax, parallax_error, parallaxe_nullpunkt, pmra, pmdec, pmra_error, pmdec_error,
       pmra_pmdec_corr, parallax_pmra_corr, parallax_pmdec_corr, radial_velocity, rv_fehler,
       distanz_pc, distanz_lo, distanz_hi, distanz_quelle. Fehlende Fehler (NaN) -> keine Streuung.
    Entfernung: bei "parallaxe" aus der A-posteriori-Verteilung (entfernung_posterior). Die Eigenbewegung wird
    dazu passend gezogen: Bei bekannter wahrer Parallaxe hängt sie nur noch über die Messfehler-Korrelation
    an ihr, das Vorwissen über die Entfernung ändert daran nichts. Bei Bailer-Jones aus einer zweiseitigen
    Normalverteilung: nach oben mit der Breite hi − Median, nach unten mit Median − lo (ohne Korrelation zur Eigenbewegung).
    Rückgabe: d_pc, pmra, pmdec, rv – Form (Sterne, n); rv NaN, wo keine Radialgeschwindigkeit bekannt ist;
    fehler_bekannt (je Stern: Eigenbewegungsfehler vorhanden).
    """
    def spalte(name, standard=np.nan):
        return np.asarray(w.get(name, np.full(len(np.atleast_1d(w["pmra"])), standard)), float).reshape(-1)

    plx = spalte("parallax") - np.nan_to_num(spalte("parallaxe_nullpunkt", 0.0))
    s = np.column_stack([np.nan_to_num(spalte("parallax_error")), np.nan_to_num(spalte("pmra_error")),
                         np.nan_to_num(spalte("pmdec_error"))])
    r_ab, r_ac, r_bc = (np.nan_to_num(spalte(k)) for k in ("parallax_pmra_corr", "parallax_pmdec_corr", "pmra_pmdec_corr"))
    m = len(plx)
    korr = np.tile(np.eye(3), (m, 1, 1))
    korr[:, 0, 1] = korr[:, 1, 0] = r_ab
    korr[:, 0, 2] = korr[:, 2, 0] = r_ac
    korr[:, 1, 2] = korr[:, 2, 1] = r_bc
    kov = korr * s[:, :, None] * s[:, None, :] + 1e-12 * np.eye(3)
    try:
        l_mat = np.linalg.cholesky(kov)
    except np.linalg.LinAlgError:              # widersprüchliche Korrelationen (sehr selten): ohne Korrelation
        l_mat = np.sqrt(np.clip(kov * np.eye(3), 0, None))
    rng = np.random.default_rng(seed)
    z = rng.standard_normal((m, n, 3))
    quelle = np.asarray(w.get("distanz_quelle", np.full(m, "parallaxe")), dtype=object).reshape(-1)
    z_bj = z[:, :, 0].copy()
    d_plx = np.full((m, n), np.nan)
    aus_plx = np.flatnonzero(quelle == "parallaxe")
    if len(aus_plx):
        d_plx[aus_plx] = ziehe_entfernungen(plx[aus_plx], s[aus_plx, 0], z[aus_plx, :, 0])
        # Abweichung der gezogenen von der gemessenen Parallaxe in Fehlerbreiten -> steuert die Eigenbewegung mit
        mit_fehler = aus_plx[s[aus_plx, 0] > 0]
        z[mit_fehler, :, 0] = (1000.0 / d_plx[mit_fehler] - plx[mit_fehler, None]) / s[mit_fehler, 0][:, None]
    zug = np.stack([plx, spalte("pmra"), spalte("pmdec")], axis=1)[:, None, :] + np.einsum("mij,mnj->mni", l_mat, z)
    d0 = spalte("distanz_pc")
    oben, unten = np.nan_to_num(spalte("distanz_hi") - d0), np.nan_to_num(d0 - spalte("distanz_lo"))
    d_bj = np.maximum(d0[:, None] + np.where(z_bj > 0, oben[:, None], unten[:, None]) * z_bj, 1.0)
    d = np.where((quelle == "parallaxe")[:, None], d_plx, d_bj)
    rv0, rv_s = spalte("radial_velocity"), np.nan_to_num(spalte("rv_fehler"))
    rv = rv0[:, None] + rv_s[:, None] * rng.standard_normal((m, n))
    return {"d_pc": d, "pmra": zug[:, :, 1], "pmdec": zug[:, :, 2], "rv": rv,
            "fehler_bekannt": np.isfinite(spalte("pmra_error")) & np.isfinite(spalte("pmdec_error"))}


def bewegung_aus_ziehungen(ra, dec, richtung: np.ndarray, z: dict) -> tuple[np.ndarray, np.ndarray]:
    """Ziehungen -> Ort (Sterne, n, 3) in pc und Bewegung (Sterne, n, 3) in km/s, galaktisch, sonnenzentriert.
    richtung: Einheitsvektor je Stern (galaktisch, aus x, y, z). Ohne Radialgeschwindigkeit nur Querbewegung."""
    m, n = z["d_pc"].shape
    flach = lambda a: np.repeat(np.asarray(a, float).reshape(-1), n)       # noqa: E731
    vx, vy, vz = raumgeschwindigkeit_galaktisch(flach(ra), flach(dec), z["pmra"].reshape(-1), z["pmdec"].reshape(-1),
                                                z["rv"].reshape(-1), 1000.0 / z["d_pc"].reshape(-1))
    vel = np.stack([vx, vy, vz], axis=-1).reshape(m, n, 3)
    pos = np.asarray(richtung, float)[:, None, :] * z["d_pc"][:, :, None]
    return pos, vel


def mitbewegung_wahrscheinlichkeit(ref: dict, nachbarn: dict, max_dv: float, n: int, seed: int = 0) -> np.ndarray:
    """Wie wahrscheinlich bewegt sich jeder Nachbar mit dem Bezugsstern (Unterschied ≤ max_dv), wenn man die
    Messfehler BEIDER Sterne berücksichtigt? Anteil der Ziehungen, in denen geschwindigkeitsabstand passt.

    ref/nachbarn: wie ziehe_messwerte, zusätzlich ra, dec, richtung (Einheitsvektor) und rv_bekannt.
    """
    z_r = ziehe_messwerte({k: np.atleast_1d(v) for k, v in ref.items() if k != "richtung"}, n, seed)
    z_n = ziehe_messwerte(nachbarn, n, seed + 1)
    pos_r, vel_r = bewegung_aus_ziehungen(np.atleast_1d(ref["ra"]), np.atleast_1d(ref["dec"]),
                                          np.atleast_2d(ref["richtung"]), z_r)
    pos_n, vel_n = bewegung_aus_ziehungen(nachbarn["ra"], nachbarn["dec"], nachbarn["richtung"], z_n)
    rv_n = np.asarray(nachbarn["rv_bekannt"], bool)
    treffer = np.zeros(len(rv_n))
    gueltig = np.zeros(len(rv_n))
    for j in range(n):
        ok = np.isfinite(pos_n[:, j]).all(axis=1) & np.isfinite(vel_r[0, j]).all()
        abstand, _ = geschwindigkeitsabstand(pos_n[:, j], vel_n[:, j], rv_n, vel_r[0, j], bool(ref["rv_bekannt"]))
        treffer += ok & (abstand <= max_dv)
        gueltig += ok
    return np.where(gueltig > 0, treffer / np.maximum(gueltig, 1), np.nan)


def bindung_wahrscheinlichkeit(ref: dict, nachbarn: dict, masse_ref: float, masse_nachbarn, n: int, seed: int = 0) -> np.ndarray:
    """Anteil der Ziehungen, in denen gebunden_pruefung "gebunden" ergibt (Eigenbewegungen und Entfernung
    gezogen; die Parallaxen-Gleichheit bleibt ein fester 3σ-Test, er enthält die Fehler schon)."""
    z_r = ziehe_messwerte({k: np.atleast_1d(v) for k, v in ref.items()}, n, seed)
    z_n = ziehe_messwerte(nachbarn, n, seed + 1)
    einzeln = {k: (np.atleast_1d(v)[0] if np.size(v) == 1 else v) for k, v in ref.items()}    # Bezugsstern als Zahlen
    zaehler = np.zeros(len(np.atleast_1d(nachbarn["pmra"])))
    for j in range(n):
        if not np.isfinite(z_r["d_pc"][0, j]):
            continue
        r = {**einzeln, "distanz_pc": z_r["d_pc"][0, j], "pmra": z_r["pmra"][0, j], "pmdec": z_r["pmdec"][0, j]}
        nb = {**nachbarn, "pmra": z_n["pmra"][:, j], "pmdec": z_n["pmdec"][:, j]}
        zaehler += gebunden_pruefung(r, nb, masse_ref, masse_nachbarn)["gebunden"]
    return zaehler / n


# Kinematische Einordnung nach Bensby, Feltzing & Oey (2014, A&A 562, A71, Tabelle A.1):
# Anteil X der Sterne in der Sonnenumgebung, Streuungen σU, σV, σW und Nachlauf V_asym (km/s, gegen LSR)
POPULATIONEN = {
    "duenne_scheibe": (0.85, 35.0, 20.0, 16.0, -15.0),
    "dicke_scheibe": (0.09, 67.0, 38.0, 35.0, -46.0),
    "halo": (0.0015, 160.0, 90.0, 90.0, -220.0),
    "hercules_strom": (0.06, 26.0, 9.0, 17.0, -48.0),
}


def geschwindigkeit_lsr(vx, vy, vz, sonne_pekuliar_kms) -> tuple:
    """Geschwindigkeit relativ zum lokalen Ruhestandard (LSR): relativ zur Sonne + Eigenbewegung der Sonne."""
    U, V, W = (float(v) for v in sonne_pekuliar_kms)
    return np.asarray(vx, float) + U, np.asarray(vy, float) + V, np.asarray(vz, float) + W


def populations_wahrscheinlichkeit(u_lsr, v_lsr, w_lsr) -> dict[str, np.ndarray]:
    """Wahrscheinlichkeit je Population (summiert 1) aus der 3D-Geschwindigkeit gegen den LSR.

    Jede Population ist eine Gauß-Verteilung der Geschwindigkeiten (Bensby et al. 2014); gewichtet
    mit ihrem Anteil in der Sonnenumgebung. Braucht die VOLLE 3D-Geschwindigkeit (mit Radialgeschw.).
    """
    u_, v_, w_ = (np.asarray(a, float) for a in (u_lsr, v_lsr, w_lsr))
    dichte = {}
    for name, (anteil, su, sv, sw, vasym) in POPULATIONEN.items():
        k = 1.0 / ((2 * np.pi) ** 1.5 * su * sv * sw)
        dichte[name] = anteil * k * np.exp(-u_ ** 2 / (2 * su ** 2) - (v_ - vasym) ** 2 / (2 * sv ** 2) - w_ ** 2 / (2 * sw ** 2))
    summe = sum(dichte.values())
    with np.errstate(invalid="ignore", divide="ignore"):
        return {n: d / summe for n, d in dichte.items()}


def populations_wahrscheinlichkeit_quer(v_lsr, richtung, rv_bekannt) -> dict[str, np.ndarray]:
    """Wie populations_wahrscheinlichkeit, aber auch für Sterne OHNE Radialgeschwindigkeit.

    v_lsr: (n, 3) Geschwindigkeit gegen den LSR (bei fehlender RV mit Radialanteil 0 gerechnet);
    richtung: (n, 3) Einheitsvektor zum Stern; rv_bekannt: (n,) bool.
    Ohne RV ist nur die Bewegung QUER zur Sichtlinie gemessen. Statt den fehlenden Anteil zu raten, wird jede
    Population auf dieselbe Himmelsebene projiziert: Mittelwert Eᵀμ und Streuung EᵀΣE mit E = zwei Einheitsvektoren
    senkrecht zur Sichtlinie – und dort mit der gemessenen Querbewegung verglichen (2D-Gauß). Mit RV: volles 3D."""
    v = np.asarray(v_lsr, float)
    r = np.asarray(richtung, float)
    rv = np.asarray(rv_bekannt, bool)
    voll = populations_wahrscheinlichkeit(v[:, 0], v[:, 1], v[:, 2])
    e1, e2 = _himmelsebene(r)
    E = np.stack([e1, e2], axis=2)                                   # (n, 3, 2)
    y = np.einsum("nij,ni->nj", E, v)                                # gemessene Querbewegung (n, 2)
    dichte = {}
    for name, (anteil, su, sv, sw, vasym) in POPULATIONEN.items():
        mu = np.einsum("nij,i->nj", E, np.array([0.0, vasym, 0.0]))
        sigma = np.einsum("nia,ij,njb->nab", E, np.diag([su ** 2, sv ** 2, sw ** 2]), E)   # (n, 2, 2)
        d = y - mu
        inv = np.linalg.inv(sigma)
        q = np.einsum("na,nab,nb->n", d, inv, d)
        dichte[name] = anteil * np.exp(-0.5 * q) / (2 * np.pi * np.sqrt(np.linalg.det(sigma)))
    summe = sum(dichte.values())
    with np.errstate(invalid="ignore", divide="ignore"):
        quer = {n: dk / summe for n, dk in dichte.items()}
    return {n: np.where(rv, voll[n], quer[n]) for n in POPULATIONEN}


# ---------------------------------------------------------------- Gravitativ gebunden? (weite Doppelsterne)
# Gravitationskonstante in pc · (km/s)² / Sonnenmasse, aus GM der Sonne (IAU 2015 B3: 1,3271244 · 10¹¹ km³/s²)
G_PC_KMS2_PRO_MSONNE = 1.3271244e11 / (KM_PRO_AE * AE_PRO_PC)                # 4,30091727… · 10⁻³

# Masse auf der Hauptreihe aus der absoluten Helligkeit M_G: Median von Gaias eigenen Hauptstern-Massen (nss_masses.m1) an 78 000
# Hauptreihensternen in DR4 (gemessen 16.12.2026). Streuung 7 % (M_G = 5 bis 8) bis 15 % (M_G = 11). Die frühere Tabelle nach Pecaut &
# Mamajek (2013) lag bei roten Zwergen (M_G = 10,5 bis 13) 10–17 % zu hoch.
HAUPTREIHE_M_G = np.arange(0.0, 16.1, 0.5)
HAUPTREIHE_MASSE = np.array([2.886, 2.402, 2.075, 1.859, 1.633, 1.453, 1.299, 1.163, 1.069, 1.015, 0.971, 0.906, 0.837, 0.780, 0.724, 0.678, 0.633,
                             0.582, 0.519, 0.449, 0.382, 0.320, 0.273, 0.227, 0.184, 0.154, 0.131, 0.114, 0.107, 0.100, 0.093, 0.088, 0.083])
MASSE_WEISSER_ZWERG = 0.6                  # typische Masse eines Weißen Zwergs
# Mann et al. (2019, ApJ 871, 63, Tab. 6, n = 5; an Massen aus Doppelsternbahnen geeicht): log10 M = Σ aᵢ (M_Ks − 7,5)ⁱ, Fehler 2,1–2,5 %
_MANN = (-0.642, -0.208, -8.43e-4, 7.87e-3, 1.42e-4, -2.13e-4)
MANN_BEREICH = (4.5, 10.5)                 # M_Ks; von den Autoren empfohlen
# Die Formel gilt nur für rote Zwerge. Am hellen Ende (M_Ks = 4,5) sind 99,9 % von ihnen schwächer als M_G = 6,4 (gemessen an 35 069
# Sternen). Ist ein Stern heller oder blauer, gehört die Ks-Messung zu einem anderen Stern oder er ist zu metallarm für die Formel.
ROTER_ZWERG_MIN_M_G, ROTER_ZWERG_MIN_BP_RP = 6.4, 1.3


def masse_aus_ks(abs_ks) -> np.ndarray:
    """Masse eines roten Zwergs (Sonnenmassen) aus der absoluten Ks-Helligkeit; außerhalb von MANN_BEREICH NaN."""
    m = np.asarray(abs_ks, float)
    x = m - 7.5
    return np.where((m >= MANN_BEREICH[0]) & (m <= MANN_BEREICH[1]), 10.0 ** sum(a * x ** i for i, a in enumerate(_MANN)), np.nan)


def masse_aus_helligkeit(abs_g, bp_rp, wd_steigung: float, wd_achsenabschnitt: float, abs_ks=None, gaia_masse=None) -> np.ndarray:
    """Sternmasse (Sonnenmassen), die genaueste verfügbare: Gaias Masse (bei Doppelsternen die des ganzen Systems), rote Zwerge über
    M_Ks (Mann et al. 2019), sonst Hauptreihen-Tabelle über M_G; Weiße Zwerge 0,6. Unbekannt -> 1,0."""
    g = np.asarray(abs_g, float)
    m = np.interp(g, HAUPTREIHE_M_G, HAUPTREIHE_MASSE)
    if abs_ks is not None:
        aus_ks = masse_aus_ks(abs_ks)
        roter_zwerg = (g >= ROTER_ZWERG_MIN_M_G) & (np.asarray(bp_rp, float) >= ROTER_ZWERG_MIN_BP_RP)
        m = np.where(np.isfinite(aus_ks) & roter_zwerg, aus_ks, m)
    weisser_zwerg = g > wd_steigung * np.asarray(bp_rp, float) + wd_achsenabschnitt
    m = np.where(~np.isfinite(g), 1.0, np.where(weisser_zwerg, MASSE_WEISSER_ZWERG, m))
    if gaia_masse is not None:
        gm = np.asarray(gaia_masse, float)
        m = np.where(np.isfinite(gm) & (gm > 0), gm, m)
    return m


def _icrs_achsen(ra_grad, dec_grad):
    """Einheitsvektoren Blickrichtung, Ost, Nord (ICRS) an einer Himmelsposition."""
    a, d = np.radians(np.asarray(ra_grad, float)), np.radians(np.asarray(dec_grad, float))
    r = np.stack([np.cos(d) * np.cos(a), np.cos(d) * np.sin(a), np.sin(d)], axis=-1)
    ost = np.stack([-np.sin(a), np.cos(a), np.zeros_like(a)], axis=-1)
    nord = np.stack([-np.sin(d) * np.cos(a), -np.sin(d) * np.sin(a), np.cos(d)], axis=-1)
    return r, ost, nord


def gebunden_pruefung(ref: dict, nachbarn: dict, masse_ref: float, masse_nachbarn) -> dict:
    """Sind Nachbarn mit dem Bezugsstern gravitativ gebunden? (Verfahren wie El-Badry et al. 2021)

    ref / nachbarn: ra, dec (Grad), pmra, pmdec (mas/Jahr), parallax, parallax_error (mas, korrigiert);
    ref zusätzlich distanz_pc und radial_velocity (darf fehlen). Drei Bedingungen:
      1. Parallaxen gleich (|Δϖ| < 3σ) – beide Sterne gleich weit weg
      2. Tempo-Unterschied quer zur Blickrichtung < Fluchtgeschwindigkeit √(2 G M / s).
         Gerechnet bei GEMEINSAMER Entfernung (sonst vergrößert der Parallaxenfehler den Unterschied
         künstlich) und mit Perspektive: Was müsste der Nachbar zeigen, wenn er sich exakt wie der
         Bezugsstern bewegte? Die Abweichung davon ist die Bahnbewegung.
      3. Projizierter Abstand s < Gezeitenradius ~1,7 pc · (M/2 M☉)^(1/3) (Jiang & Tremaine 2010)
    Ohne Radialgeschwindigkeit des Bezugssterns fehlt ein Teil der Perspektiven-Korrektur (Hinweis).
    """
    d_pc = float(ref["distanz_pc"])
    r1, o1, n1 = _icrs_achsen(ref["ra"], ref["dec"])
    rv = ref.get("radial_velocity")
    rv = 0.0 if rv is None or not np.isfinite(rv) else float(rv)
    k = KMS_PRO_AE_PRO_JAHR * d_pc / 1000.0                          # mas/Jahr -> km/s bei Entfernung d
    v_ref = rv * r1 + k * float(ref["pmra"]) * o1 + k * float(ref["pmdec"]) * n1     # 3D-Bewegung (ICRS)
    r2, o2, n2 = _icrs_achsen(nachbarn["ra"], nachbarn["dec"])
    erwartet_ost, erwartet_nord = o2 @ v_ref, n2 @ v_ref              # so sähe "gleiche Bewegung" dort aus
    dv = np.hypot(k * np.asarray(nachbarn["pmra"], float) - erwartet_ost,
                  k * np.asarray(nachbarn["pmdec"], float) - erwartet_nord)
    winkel = np.arccos(np.clip(r2 @ r1, -1.0, 1.0))
    s = winkel * d_pc                                                # projizierter Abstand (pc)
    m_ges = float(masse_ref) + np.asarray(masse_nachbarn, float)
    with np.errstate(divide="ignore"):
        v_flucht = np.sqrt(2.0 * G_PC_KMS2_PRO_MSONNE * m_ges / np.maximum(s, 1e-9))
    fehler = np.hypot(float(ref["parallax_error"]), np.asarray(nachbarn["parallax_error"], float))
    plx_gleich = np.abs(np.asarray(nachbarn["parallax"], float) - float(ref["parallax"])) < 3.0 * fehler
    gezeiten = 1.7 * (m_ges / 2.0) ** (1.0 / 3.0)
    return {"s_pc": s, "dv_quer_kms": dv, "v_flucht_kms": v_flucht, "parallaxe_gleich": plx_gleich,
            "gezeitenradius_pc": gezeiten,
            "gebunden": plx_gleich & (dv < v_flucht) & (s < gezeiten)}


# ---------------------------------------------------------------- Seltenheit im Farben-Helligkeits-Diagramm
def nachbarn_im_diagramm(farbe, hell, farb_radius: float, hell_radius: float) -> np.ndarray:
    """Wie viele ANDERE Sterne liegen im Diagramm in einer Ellipse um jeden Stern?

    Ellipse: (ΔFarbe/farb_radius)² + (ΔHelligkeit/hell_radius)² ≤ 1. Gezählt mit einem k-d-Baum
    (scipy.spatial.cKDTree) – auch bei Millionen Sternen in Sekunden. Ohne Werte: −1.
    """
    from scipy.spatial import cKDTree
    f, h = np.asarray(farbe, float), np.asarray(hell, float)
    ok = np.isfinite(f) & np.isfinite(h)
    ergebnis = np.full(len(f), -1, dtype=np.int64)
    if ok.sum() == 0:
        return ergebnis
    punkte = np.column_stack([f[ok] / farb_radius, h[ok] / hell_radius])
    baum = cKDTree(punkte)
    ergebnis[ok] = baum.query_ball_point(punkte, r=1.0, return_length=True) - 1     # sich selbst nicht zählen
    return ergebnis


def erwartete_nachbarn(farbe, hell, farb_radius: float, hell_radius: float, weite: float = 3.0, max_zahl: int = 3000) -> np.ndarray:
    """Wie viele Nachbarn (nachbarn_im_diagramm) wären für jeden Stern zu erwarten, wenn die Sterne glatt verteilt sind?

    Gezählt wird in einer 'weite'-mal so großen Ellipse. Am Rand des besetzten Gebiets fällt die Dichte aber steil ab, und die
    große Ellipse reicht weit ins dichte Gebiet. Darum wird das Gefälle mitbestimmt (lokale Likelihood, Loader 1996, Ann. Stat.
    24, 1602): Dichte ∝ exp(g·x). Dann liegt der Schwerpunkt der Nachbarn um R · I₂(gR)/I₁(gR) neben dem Stern, und ihre Zahl
    ist das F(gR)-fache einer gleichmäßigen Verteilung, F(u) = 2 I₁(u)/u (I: modifizierte Besselfunktionen).
    Geprüft an 12 künstlichen Stichproben mit bekannter Verteilung (16.12.2026): Im Mittel stehen 15,5 Sterne zufällig allein. Ohne
    Gefälle kamen 6,6 heraus, mit Gefälle 19,3 – etwas zu viele, also auf der vorsichtigen Seite.
    Sterne mit mehr als max_zahl Nachbarn im großen Gebiet stehen sicher nicht allein; dort bleibt es bei der einfachen Zählung.
    Ohne Werte: NaN."""
    from scipy.spatial import cKDTree
    from scipy.special import ive
    f, h = np.asarray(farbe, float), np.asarray(hell, float)
    ok = np.isfinite(f) & np.isfinite(h)
    ergebnis = np.full(len(f), np.nan)
    if not ok.any():
        return ergebnis
    punkte = np.column_stack([f[ok] / farb_radius, h[ok] / hell_radius])
    baum = cKDTree(punkte)
    zahl = baum.query_ball_point(punkte, r=weite, return_length=True) - 1
    lam = zahl / weite ** 2
    steil = np.linspace(0.0, 60.0, 6001)                                        # gR
    versatz = np.r_[0.0, ive(2, steil[1:]) / ive(1, steil[1:])]

    def ln_f(u):
        return np.log(2.0 * ive(1, np.maximum(u, 1e-6)) / np.maximum(u, 1e-6)) + u
    wenige = np.flatnonzero(zahl <= max_zahl)
    schwerpunkt = np.zeros(len(wenige))
    for start in range(0, len(wenige), 5000):                                   # in Portionen, sonst reicht der Speicher nicht
        teil = wenige[start:start + 5000]
        for n, (i, nachbarn) in enumerate(zip(teil, baum.query_ball_point(punkte[teil], r=weite))):
            if len(nachbarn) > 1:                                               # der Stern selbst ist dabei, Abstand 0
                schwerpunkt[start + n] = np.linalg.norm((punkte[nachbarn] - punkte[i]).sum(axis=0)) / (len(nachbarn) - 1) / weite
    # Auch ohne Gefälle liegt der Schwerpunkt weniger Sterne nicht genau in der Mitte: E[m²] = 1/(2n) abziehen
    m = np.sqrt(np.maximum(schwerpunkt ** 2 - 0.5 / np.maximum(zahl[wenige], 1), 0.0))
    g_r = np.interp(m, versatz, steil)
    lam[wenige] = lam[wenige] * np.exp(ln_f(g_r / weite) - ln_f(g_r))
    ergebnis[ok] = lam
    return ergebnis


def robuste_schwelle_je_klasse(klasse_wert, wert, bin_breite: float, n_sigma: float, untergrenze: float,
                               min_sterne: int) -> np.ndarray:
    """Schwelle je Klasse: max(untergrenze, Median + n_sigma · robuste Streuung). Zu kleine Klassen: untergrenze."""
    k, w = np.asarray(klasse_wert, float), np.asarray(wert, float)
    schwelle = np.full(len(w), float(untergrenze))
    ok = np.isfinite(k) & np.isfinite(w)
    klassen = np.floor(k[ok] / bin_breite).astype(np.int64)
    stellen = np.flatnonzero(ok)
    for kl in np.unique(klassen):
        drin = stellen[klassen == kl]
        if len(drin) < min_sterne:
            continue
        median, sigma = robuste_statistik(w[drin])
        schwelle[drin] = max(float(untergrenze), median + n_sigma * sigma)
    return schwelle


def tempo_gegen_lsr(l_grad, b_grad, vx, vy, vz, rv_bekannt, sonne_pekuliar_kms) -> tuple[np.ndarray, np.ndarray]:
    """Geschwindigkeit gegen den lokalen Ruhestandard (km/s) und ob sie VOLL (3D) ist.

    vx, vy, vz: relativ zur Sonne (galaktisch); ohne Radialgeschwindigkeit nur die Querbewegung.
    Dann wird auch nach Addieren der Sonnenbewegung nur der Teil QUER zur Blickrichtung genommen –
    eine Untergrenze der wahren Geschwindigkeit.
    """
    u_, v_, w_ = geschwindigkeit_lsr(np.nan_to_num(np.asarray(vx, float)), np.nan_to_num(np.asarray(vy, float)),
                                     np.nan_to_num(np.asarray(vz, float)), sonne_pekuliar_kms)
    voll = np.asarray(rv_bekannt, bool)
    v = np.stack([u_, v_, w_], axis=-1)
    lr, br = np.radians(np.asarray(l_grad, float)), np.radians(np.asarray(b_grad, float))
    r = np.stack([np.cos(br) * np.cos(lr), np.cos(br) * np.sin(lr), np.sin(br)], axis=-1)
    quer = v - np.sum(v * r, axis=-1, keepdims=True) * r
    return np.where(voll, np.linalg.norm(v, axis=-1), np.linalg.norm(quer, axis=-1)), voll
