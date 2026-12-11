"""Tests: erwartete Fehlalarme und Sicherheit je Treffer (A1/A2), WISE-Verschmelzung, Gaia-Doppelbild."""

import sys
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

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
    # mit eigenem Parallaxenfehler (Belokurov et al. 2020): σ_AL = 0,53 · √N · σ_ϖ
    w2 = detektoren.wackel_amplitude_mas([2.0], [12.0], [0.05])
    assert w2[0] == pytest.approx(0.53 * np.sqrt(378) * 0.05 * np.sqrt(3))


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
    assert np.median(echt) < 0.05 and np.nanmax(e2["q"][-300:]) < 0.5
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
    p = physik.p_scheibenstern([50.0, 400.0, 400.0], [True, True, False])
    assert p[0] > 0.3 and p[1] < 1e-4 and p[2] < 1e-4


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
