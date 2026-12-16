"""Seltenheit im Farben-Helligkeits-Diagramm (scanner/diagramm.py)."""

import numpy as np
import pytest

from scanner import detektoren, diagramm
from scanner.demo_daten import erzeuge_demo_daten
from scanner.konfiguration import lade_konfiguration


def _gezogen(zahl: int, kappa: float, versuche: int, rng) -> np.ndarray:
    """u mit Dichte ∝ exp(kappa·u) auf 0…1 (Umkehrmethode), Form (versuche, zahl)."""
    q = rng.random((versuche, zahl))
    return q if abs(kappa) < 1e-9 else np.log1p(q * np.expm1(kappa)) / kappa


@pytest.mark.parametrize("zahl, kappa, k", [(6, 0.0, 2), (12, 3.0, 2), (60, 2.0, 3), (90, 4.0, 2), (150, 6.0, 3)])
def test_bedingte_wahrscheinlichkeit_ohne_kenntnis_des_gefaelles(zahl, kappa, k):
    """Die Rechnung kennt kappa nicht. Trotzdem muss ihr Mittel über viele Ziehungen genau die Häufigkeit treffen, mit der weniger
    als k Punkte innen liegen – für jedes kappa. Geprüft auf 4 Standardfehler der Differenz (paarweise, also scharf)."""
    u = _gezogen(zahl, kappa, 40_000, np.random.default_rng(zahl))
    wirklich = (u < 0.25).sum(axis=1) < k
    p = diagramm.weniger_als_k_innen(np.full(len(u), zahl), u.sum(axis=1), 0.25, k)
    differenz = p - wirklich
    assert 0.005 < wirklich.mean() < 0.995                                   # der Fall ist weder sicher noch unmöglich
    assert abs(differenz.mean()) < 4 * differenz.std() / np.sqrt(len(u))
    assert differenz.std() / np.sqrt(len(u)) < 0.002                         # und der Test merkt Abweichungen ab 0,8 Prozentpunkten


def test_zwei_rechenwege_stimmen_ueberein():
    zahl, summe = np.full(7, 40.0), np.array([8.0, 12.0, 18.0, 20.0, 22.0, 26.0, 33.0])
    for k in (1, 2, 5):
        assert diagramm._durch_umkehrung(zahl, summe, 0.25, k) == pytest.approx(diagramm._durch_faltung(zahl, summe, 0.25, k), abs=2e-4)


def test_grenzfaelle():
    # weniger Nachbarn als k: sicher „allein“; ein einziger Punkt: innen oder außen steht mit der Summe fest
    assert diagramm.weniger_als_k_innen([0, 1], [0.0, 0.9], 0.25, 2) == pytest.approx([1.0, 1.0])
    assert diagramm.weniger_als_k_innen([1, 1], [0.1, 0.9], 0.25, 1) == pytest.approx([0.0, 1.0])
    p = diagramm.p_zufaellig_allein([1.0, np.nan, 1.0], [2.0, 2.0, np.nan], 0.1, 0.3, 2)
    assert p[0] == 1.0 and np.isnan(p[1:]).all()


def test_vorhersage_trifft_die_zahl_einsamer_sterne():
    """Am echten Verlauf der Demo-Hauptreihe (gekrümmt, mit Rändern, Weißen Zwergen): Summe der Wahrscheinlichkeiten gegen die Zahl
    der Sterne, die wirklich weniger als 4 Nachbarn haben. Gemessener Restfehler 3 %, erlaubt sind 10 % plus Zählfehler. Die früheren
    Verfahren lagen um −58 % und +24 % daneben und fielen hier durch."""
    hr = {**lade_konfiguration("config.toml")["hr_diagramm"], "staub_korrektur": False}
    differenz, gefunden = [], []
    for seed in range(200, 208):
        d = detektoren.bereite_vor(erzeuge_demo_daten(60, seed=seed), hr)
        ok, _ = detektoren.hr_sauber(d, hr)
        f, h = d.loc[ok, "bp_rp"], d.loc[ok, "abs_g"]
        gefunden.append(int((diagramm.nachbarn_im_diagramm(f, h, 0.08, 0.30) < 4).sum()))
        differenz.append(diagramm.p_zufaellig_allein(f, h, 0.08, 0.30, 4).sum() - gefunden[-1])
    fehler = np.std(differenz, ddof=1) / np.sqrt(8)
    erlaubt = 0.10 * np.mean(gefunden) + 2 * fehler
    assert abs(np.mean(differenz)) < erlaubt < 0.20 * np.mean(gefunden)       # rechts: Der Test ist scharf genug für die alten Fehler


def test_abgekuerztes_zaehlen_aendert_keine_kleine_zahl():
    """Mit genau_bis dürfen nur Sterne eine Untergrenze bekommen, die wirklich mehr Nachbarn haben; p_zufaellig_allein bleibt gleich."""
    from scanner import diagramm
    rng = np.random.default_rng(1)
    f = np.r_[rng.normal(1, 0.1, 20_000), rng.uniform(-1, 4, 2_000), np.nan]
    h = np.r_[rng.normal(5, 0.4, 20_000), rng.uniform(-5, 15, 2_000), 1.0]
    genau = diagramm.nachbarn_im_diagramm(f, h, 0.08, 0.3)
    kurz = diagramm.nachbarn_im_diagramm(f, h, 0.08, 0.3, genau_bis=300)
    anders = kurz != genau
    assert anders.sum() > 2_000 and (kurz[anders] > 300).all() and (kurz <= genau).all() and genau[-1] == kurz[-1] == -1
    p = diagramm.p_zufaellig_allein(f, h, 0.08, 0.3, 4)
    viele = diagramm.p_zufaellig_allein(f, h, 0.08, 0.3, 4, max_zahl=10 ** 9)       # ohne jede Abkürzung
    assert np.nanmax(np.abs(p - viele)) < 1e-12
