"""Robuste Statistik, Zufallstreffer und Fehlalarmraten."""

from __future__ import annotations

import numpy as np
import pandas as pd


# Faktor, der die MAD (median absolute deviation) in eine Standardabweichung
# umrechnet, falls die Daten normalverteilt sind.
MAD_ZU_SIGMA = 1.482602218505602          # 1 / Φ⁻¹(0,75)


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
    for idx in wert[gueltig].groupby(klassen).groups.values():
        werte_klasse = wert.loc[idx]
        if len(werte_klasse) < min_sterne:
            continue
        median, sigma = robuste_statistik(werte_klasse)
        sigma = max(sigma, min_sigma)
        z.loc[idx] = (werte_klasse - median) / sigma
    return z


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
        for a, b in zip(grenzen[:-1], grenzen[1:], strict=True):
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
