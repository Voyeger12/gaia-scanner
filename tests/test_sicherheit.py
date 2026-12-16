"""Tests: erwartete Fehlalarme und Sicherheit je Treffer (A1/A2), WISE-Verschmelzung, Gaia-Doppelbild."""

import sys
from pathlib import Path

import numpy as np
import pandas as pd
import pytest
from scipy.special import iv

PROJEKT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJEKT))

from scanner import detektoren, physik  # noqa: E402
from scanner.demo_daten import erzeuge_demo_daten  # noqa: E402
from scanner.konfiguration import lade_konfiguration  # noqa: E402

KONFIG = lade_konfiguration(PROJEKT / "config.toml")


def test_gespiegelte_fehlalarme_schaetzen_den_zufall():
    rng = np.random.default_rng(1)
    z = rng.standard_t(4, size=(200000, 2))                       # schwere Ränder, wie echte Daten
    oben = int(np.sum(np.nanmax(z, axis=1) > 5))
    unten = physik.gespiegelte_fehlalarme(z, 5.0)
    assert unten == pytest.approx(oben, rel=0.25)                  # gespiegelt ≈ tatsächlich (ohne echte Signale)
    z[:, 1] = np.nan                                               # fehlende Spalten zählen nicht
    assert physik.gespiegelte_fehlalarme(z, 5.0) == int(np.sum(z[:, 0] < -5))


def test_wahrscheinlichkeiten():
    assert physik.wahrscheinlichkeit_ueber_schwelle([5.0, 6.0, 4.0], 5.0) == pytest.approx([0.5, 0.8413, 0.1587], abs=1e-4)
    assert physik.poisson_unter([0.0, 2.0], 2) == pytest.approx([1.0, np.exp(-2) * 3])     # P(N<2) = e^-λ (1 + λ)


def test_wise_verschmelzung_und_gaia_doppelbild():
    df = pd.DataFrame({"wise_mates": [0, 1, 0, np.nan], "wise_abstand": [0.2, 0.2, 3.0, np.nan], "ext_flag": [0, 0, 0, np.nan]})
    assert list(detektoren.wise_verschmolzen(df, {"wise_max_abstand_bogensek": 1.5})) == [False, True, True, False]
    d = pd.DataFrame({"ipd_frac_multi_peak": [0, 30, 0, np.nan], "ipd_gof_harmonic_amplitude": [0.01, 0.0, 0.5, np.nan]})
    assert list(detektoren.ruwe_doppelbild(d, KONFIG["ruwe"])) == [False, True, True, False]
    # Wackelweite: RUWE 1 = kein Wackeln; größer bei größerem RUWE und lichtschwächeren Sternen
    w = detektoren.wackel_amplitude_mas([1.0, 2.0, 2.0], [12.0, 12.0, 18.0])
    # ohne eigenen Fehler: Median-Parallaxenfehler (bei G = 12 zwischen 0,018 und 0,015 mas) und N = 378 (Lindegren et al. 2021, Tab. 4)
    assert w[0] == 0 and w[1] == pytest.approx(0.53 * np.sqrt(378) * 0.0165 * np.sqrt(3)) and w[2] > w[1]
    # mit eigenem Parallaxenfehler (Belokurov et al. 2020): σ_AL = 0,53 · √N · σ_ϖ. Gaia gibt σ_ϖ schon um RUWE vergrößert an:
    # Zwei gleiche Sterne (Fehler in Ruhe 0,05), einer wackelt -> der angegebene Fehler 0,10 führt auf dieselbe Einzelgenauigkeit
    w2 = detektoren.wackel_amplitude_mas([2.0], [12.0], [0.10])
    assert w2[0] == pytest.approx(0.53 * np.sqrt(378) * 0.05 * np.sqrt(3))
    ruhig = detektoren.wackel_amplitude_mas([0.9], [12.0], [0.05])          # RUWE unter 1: nichts zu bereinigen, kein Wackeln
    assert ruhig[0] == 0


def test_lokale_fehlalarmrate_ist_im_mittel_richtig():
    """Mit bekannter Wahrheit: Die Summe der lokalen Raten muss die echte Zahl der Fehlalarme treffen. Die frühere Rechnung
    (kleinster bisheriger Anteil) lag im Mittel 3 % zu niedrig – bei 60 Läufen deutlich außerhalb des statistischen Fehlers."""
    abweichung, wahr = [], []
    for seed in range(60):
        rng = np.random.default_rng(seed)
        rauschen = rng.standard_t(6, 200_000)
        stat = np.concatenate([rauschen, rng.exponential(3, 400) + 3])
        # unabhängiges gespiegeltes Rauschen: die Unterseite derselben Verteilung, ohne die echten Signale
        e = physik.empirische_fdr(stat, -rauschen, 5.0)
        wahr.append(int((rauschen > 5).sum()))
        abweichung.append(e["erwartet"] - wahr[-1])
    fehler = np.std(abweichung) / np.sqrt(len(abweichung))
    assert abs(np.mean(abweichung)) < 3 * fehler + 0.5          # 0,5: Mindestzahl für Stufen ganz ohne gespiegelte Sterne
    assert fehler < 0.015 * np.mean(wahr)                         # der Test ist scharf genug, 3 % sicher zu bemerken


def test_lokale_fehlalarmrate_stufen():
    # Reihenfolge verletzt (0,2 dann 0,4): gemittelt statt auf 0,2 gedrückt; leere Stufen am Ende: klein, aber nicht 0
    r = physik._fallende_anteile(np.array([80, 20, 40, 0, 0]), np.array([100, 100, 100, 60, 40]))
    assert r == pytest.approx([0.8, 0.3, 0.3, 0.005, 0.005])
    assert physik._fallende_anteile(np.array([5]), np.array([2])) == pytest.approx([1.0])      # mehr Rauschen als Treffer
    # Stufe ohne Treffer: ihre gespiegelten Sterne gehen nicht verloren
    assert physik._fallende_anteile(np.array([4, 1, 0]), np.array([10, 0, 10]))[0] == pytest.approx(0.5)


def daten(n=4000, seed=2):
    df = erzeuge_demo_daten(40, seed=seed).head(n).reset_index(drop=True)
    df["fidelity"] = 1.0
    for s, wert in (("pmra_error", 0.05), ("pmdec_error", 0.05), ("pmra_pmdec_corr", 0.0), ("parallax_pmra_corr", 0.0),
                    ("parallax_pmdec_corr", 0.0), ("parallaxe_nullpunkt", 0.0)):
        df[s] = wert
    df["parallax_error"] = df["parallax"] / df["parallax_over_error"]
    return detektoren.bereite_vor(df, KONFIG["hr_diagramm"])


def test_detektoren_liefern_sicherheit_und_erwartete_fehlalarme():
    d = daten()
    d["x"], d["y"], d["z"] = physik.galaktisch_kartesisch(d["l"], d["b"], d["distanz_pc"])
    ergebnisse = detektoren.fuehre_alle_aus(d, KONFIG)
    for name in ("infrarot_ueberschuss", "unsichtbare_begleiter", "schnelllaeufer"):
        assert "erwartet" in ergebnisse[name].attrs["fehlalarme"], name
    ir = ergebnisse["infrarot_ueberschuss"]
    if len(ir):
        assert ir["p_infrarot"].between(0.5, 1.0).all()            # Treffer liegen über der Schwelle -> p ≥ 50 %
    s = ergebnisse["schnelllaeufer"]
    if len(s):
        assert s["p_schnell"].between(0, 1).all()
        # weit über der Schwelle bei kleinen Fehlern: sicher
        sicher = s[s["v_lsr_kms"] > KONFIG["geschwindigkeit"]["halo_schwelle_kms"] + 100]
        assert (sicher["p_schnell"] > 0.95).all()


def test_hr_wahrscheinlichkeit_einsamer_stern():
    rng = np.random.default_rng(0)
    farbe = pd.Series(rng.uniform(0.5, 3.0, 30000))
    hell = pd.Series(2.0 + 3.0 * farbe + rng.normal(0, 0.1, len(farbe)))
    kandidat = pd.DataFrame({"bp_rp": [1.5], "abs_g": [14.0], "parallax": [50.0], "parallax_error": [0.05]})
    farbe = pd.concat([farbe, pd.Series([1.5])], ignore_index=True)
    hell = pd.concat([hell, pd.Series([14.0])], ignore_index=True)
    assert detektoren.hr_wahrscheinlichkeit(kandidat, farbe, hell, 0.08, 0.3, 2)[0] == 1.0      # fern von allen
    normal = kandidat.assign(abs_g=6.5, parallax_error=1.0)                                        # mitten in der Hauptreihe
    assert detektoren.hr_wahrscheinlichkeit(normal, farbe, hell, 0.08, 0.3, 2)[0] == 0.0
    # Bei 40 % Parallaxenfehler kann der Stern überall liegen -> deutlich unsicher, weder 0 noch 1
    unsicher = kandidat.assign(abs_g=6.5, parallax_error=20.0)
    assert 0.05 < detektoren.hr_wahrscheinlichkeit(unsicher, farbe, hell, 0.08, 0.3, 2)[0] < 0.95


def test_empirische_fdr_nach_efron():
    rng = np.random.default_rng(5)
    rauschen = rng.standard_t(4, 200_000)                  # schwere Ränder, wie echte Messungen
    # Reines Rauschen: jeder Treffer ist ein Fehlalarm -> lokale fdr ~ 1, erwartet ~ Zahl der Treffer
    e = physik.empirische_fdr(rauschen, -rauschen, 5.0)
    n = int(e["treffer"].sum())
    assert n > 100 and 0.7 * n < e["erwartet"] <= n and np.nanmedian(e["lfdr"]) > 0.7
    # 300 echte, starke Signale dazu: deren lfdr und q klein, das Rauschen bleibt bei ~1
    stat = np.concatenate([rauschen, rng.normal(14, 1, 300)])
    e2 = physik.empirische_fdr(stat, -np.concatenate([rauschen, np.zeros(300)]), 5.0)
    echt = e2["lfdr"][-300:]
    assert np.median(echt) < 0.12 and np.nanmax(e2["q"][-300:]) < 0.5      # einzelner Lauf: 99 % liegen unter 0,11
    # Genauer Vergleich mit der Wahrheit. Die Verteilungen sind bekannt: Bei Stärke 12–16 stehen im Mittel 18,7 Rauschwerte
    # neben 286 Signalen, also 6,1 %. (Die frühere Grenze „unter 5 %“ lag unter dem wahren Wert; nur die verzerrte Rechnung erfüllte sie.)
    from scipy.stats import norm, t as student
    n_rauschen = 200_000 * (student.sf(12, 4) - student.sf(16, 4))
    wahr = n_rauschen / (n_rauschen + 300 * (norm.cdf(2) - norm.cdf(-2)))
    raten = []
    for seed in range(40):
        g = np.random.default_rng(seed)
        r = g.standard_t(4, 200_000)
        lauf = physik.empirische_fdr(np.concatenate([r, g.normal(14, 1, 300)]), -np.concatenate([r, np.zeros(300)]), 5.0)
        raten.append(np.median(lauf["lfdr"][-300:]))
    assert np.mean(raten) == pytest.approx(wahr, rel=0.15) and wahr == pytest.approx(0.0614, abs=1e-3)
    # lfdr fällt nie mit zunehmender Stärke
    t = e2["treffer"]
    reihen = np.argsort(stat[t])
    assert np.all(np.diff(e2["lfdr"][t][reihen]) <= 1e-12)


def test_detektoren_liefern_keine_gleichnamigen_zusatzspalten():
    """Gleich benannte Zusatzspalten zweier Detektoren würden beim Zusammenführen verloren gehen
    (so fehlte den RUWE-Treffern einmal ihre Fehlalarm-Wahrscheinlichkeit)."""
    from webapp.galaxis import DETEKTOR_WERTE
    df = daten()
    erg = detektoren.fuehre_alle_aus(detektoren.bereite_vor(df, KONFIG["hr_diagramm"]), KONFIG)
    gesehen: dict = {}
    for name, tabelle in erg.items():
        for spalte in set(DETEKTOR_WERTE) & set(tabelle.columns) - {"hr_z"}:
            assert spalte not in gesehen, f"{spalte} kommt von {gesehen.get(spalte)} und {name}"
            gesehen[spalte] = name
    assert gesehen.get("fdr_ruwe") == "unsichtbare_begleiter" and gesehen.get("fdr_infrarot") == "infrarot_ueberschuss"


def test_benjamini_hochberg_fisher_und_scheibenstern():
    # Lehrbuchbeispiel BH: p = 0,01 / 0,04 / 0,03 / 0,005 bei 4 Tests -> q = 0,02 / 0,04 / 0,04 / 0,02
    q = physik.bh_q_werte([0.01, 0.04, 0.03, 0.005], 4)
    assert q.tolist() == pytest.approx([0.02, 0.04, 0.04, 0.02])
    # Mehr Tests insgesamt (nicht gemeldete mit größerem p) -> größere q
    assert physik.bh_q_werte([0.01], 1000)[0] == pytest.approx(1.0)
    # Fisher: zwei Tests mit p = 0,05 -> X = 11,98 bei 4 Freiheitsgraden -> p ≈ 0,0175
    assert physik.fisher_kombiniert([0.05, 0.05]) == pytest.approx(0.0175, abs=5e-4)
    assert np.isnan(physik.fisher_kombiniert([np.nan]))
    # Scheibenstern: 50 km/s ganz normal, 400 km/s praktisch nie (Halo)
    p = physik.p_scheibenstern([50.0, 400.0, 400.0], [True, True, False], [[1.0, 0.0, 0.0]] * 3)
    assert p[0] > 0.3 and p[1] < 1e-4 and p[2] < 1e-4


def test_p_scheibenstern_ist_exakt():
    """Gegen unabhängig gezogene Sterne (2 Mio.) in drei Blickrichtungen, gegen Grenzfälle mit bekannter Lösung und weit draußen,
    wo jede Ziehung versagt."""
    rng = np.random.default_rng(3)
    anteile = np.array([0.85, 0.09, 0.06]); anteile /= anteile.sum()
    streuung, nachlauf = np.array([[35, 20, 16], [67, 38, 35], [26, 9, 17]], float), np.array([-15.0, -46.0, -48.0])
    n = 2_000_000
    w = rng.choice(3, n, p=anteile)
    v = rng.normal(size=(n, 3)) * streuung[w]; v[:, 1] += nachlauf[w]
    s = np.array([0.0, 40.0, 80.0, 120.0, 180.0])

    def passt(p, tempo):
        q = np.array([(tempo >= x).mean() for x in s])
        assert np.all(np.abs(p - q) <= 4.5 * np.sqrt(np.maximum(q * (1 - q), 1e-12) / n) + 1e-9)
    passt(physik.p_scheibenstern(s, [True] * 5, np.tile([1.0, 0, 0], (5, 1))), np.linalg.norm(v, axis=1))
    for r in ([1.0, 0.0, 0.0], [0.0, 1.0, 0.0], [0.48, -0.6, 0.64]):
        passt(physik.p_scheibenstern(s, [False] * 5, np.tile(r, (5, 1))), np.linalg.norm(v - np.outer(v @ r, r), axis=1))
    weit = physik.p_scheibenstern([300.0, 400.0, 500.0, 600.0], [True] * 4, np.tile([1.0, 0, 0], (4, 1)))
    assert np.all(weit > 0) and np.all(weit[1:] / weit[:-1] < 0.05) and weit[0] < 1e-5      # fällt weiter, statt bei 2,5e-6 stehen zu bleiben
    assert np.isnan(physik.p_scheibenstern([np.nan], [True], [[1.0, 0, 0]])[0])


def test_gesamt_bewertung_ueber_alle_detektoren():
    ir = pd.DataFrame({"source_id": [1, 2], "p_wert_infrarot": [1e-6, 0.01]})
    ir.attrs["fehlalarme"] = {"bewertet": 1000}
    hr = pd.DataFrame({"source_id": [2], "p_wert_hr": [0.02]})
    hr.attrs["fehlalarme"] = {"bewertet": 1000}
    tabelle, info = detektoren.gesamt_bewertung({"infrarot_ueberschuss": ir, "hr_sonderlinge": hr})
    zeile = tabelle.set_index("source_id")
    assert info["_tests"] == 2000 and zeile.loc[1, "anzahl_detektoren"] == 1 and zeile.loc[2, "anzahl_detektoren"] == 2
    assert zeile.loc[1, "q_gesamt"] == pytest.approx(1e-6 * 2000)             # bester p, Rang 1
    assert np.isnan(zeile.loc[1, "p_kombiniert"]) and zeile.loc[2, "p_kombiniert"] < 0.01
    assert info["infrarot_ueberschuss"] == {"treffer": 2, "q_unter_5_prozent": 1}


def test_erwartete_nachbarn_bei_dichtegefaelle():
    """Bekannte Dichte exp(g·x): Am dünnen Ende überschätzt die einfache Zählung die Nachbarn um ein Mehrfaches."""
    rng = np.random.default_rng(8)
    g, n = 1.5, 60_000
    x = rng.exponential(1 / g, n) * -1.0                           # Dichte ∝ exp(g·x) für x < 0
    y = rng.uniform(0, 40, n)
    wahr = n * g * np.exp(g * x) / 40 * np.pi * 2 * iv(1, g) / g      # erwartete Zahl im Umkreis 1
    innen = (x < -3.2) & (x > -5.5) & (y > 3) & (y < 37)             # weit genug vom Rand, dünn besetzt
    neu = physik.erwartete_nachbarn(x, y, 1.0, 1.0, max_zahl=10 ** 6)
    alt = (physik.nachbarn_im_diagramm(x, y, 3.0, 3.0)) / 9.0
    assert innen.sum() > 100
    assert np.mean(neu[innen] / wahr[innen]) == pytest.approx(1.0, abs=0.12)
    assert np.mean(alt[innen] / wahr[innen]) > 2.5
    # gleichmäßig verteilt: dasselbe wie die einfache Zählung; ohne Werte NaN
    u, v = rng.uniform(0, 50, 40_000), rng.uniform(0, 50, 40_000)
    mitte = (np.abs(u - 25) < 20) & (np.abs(v - 25) < 20)
    assert np.mean(physik.erwartete_nachbarn(u, v, 1.0, 1.0)[mitte]) == pytest.approx(16 * np.pi, rel=0.03)
    assert np.isnan(physik.erwartete_nachbarn([1.0, np.nan], [1.0, 2.0], 1.0, 1.0)[1])


def test_zufallsvorhersage_der_hr_sonderlinge_gegen_die_wahrheit():
    """Künstliche Sterne kennen ihre wahre Verteilung: 20 weitere Stichproben sagen, wie viele Sterne wirklich zufällig allein
    stehen. Die Vorhersage des Detektors muss dazu passen und darf nicht zu niedrig sein (vorher weniger als die Hälfte)."""
    from scipy.spatial import cKDTree

    def lage(seed):
        x = detektoren.bereite_vor(erzeuge_demo_daten(60, seed=seed), {**KONFIG["hr_diagramm"], "staub_korrektur": False})
        ok, _ = detektoren.hr_sauber(x, KONFIG["hr_diagramm"])
        return x.loc[ok, ["bp_rp", "abs_g"]].to_numpy(float) / [0.08, 0.30]
    vorrat = cKDTree(np.vstack([lage(s) for s in range(100, 120)]))
    wahr, gesagt = [], []
    for seed in (1, 2, 3, 4):
        p = lage(seed)
        wahr.append(physik.poisson_unter(vorrat.query_ball_point(p, 1.0, return_length=True) / 20, 2).sum())
        gesagt.append(physik.poisson_unter(physik.erwartete_nachbarn(p[:, 0], p[:, 1], 1.0, 1.0), 2).sum())
    assert 0.9 < np.mean(gesagt) / np.mean(wahr) < 1.5
