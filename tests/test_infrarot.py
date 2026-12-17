"""Tests für den Infrarot-Vergleich mit gleitender Erwartung und Messfehlern (physik.z_werte_gleitend)."""

import sys
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

PROJEKT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJEKT))

from scanner import physik  # noqa: E402
from scanner.detektoren import farb_fehler  # noqa: E402


def sterne(n=20000, seed=1):
    """Infrarotfarbe mit steilem Verlauf (wie bei M-Zwergen), echter Streuung 0,05 mag und Messrauschen:
    die Hälfte gut gemessen (0,03 mag), die Hälfte an der Nachweisgrenze (0,30 mag)."""
    rng = np.random.default_rng(seed)
    farbe = rng.uniform(0.5, 3.5, n)
    erwartet = 0.1 + 0.4 * np.maximum(farbe - 2.0, 0) ** 2            # steiler Anstieg bei roten Sternen
    fehler = np.where(rng.random(n) < 0.5, 0.03, 0.30)
    wert = erwartet + rng.normal(0, 0.05, n) + rng.normal(0, 1, n) * fehler
    return pd.Series(farbe), pd.Series(wert), pd.Series(fehler)


def test_ohne_echten_ueberschuss_bleibt_die_fehlalarmquote_klein_auch_bei_grossem_rauschen():
    farbe, wert, fehler = sterne()
    z = physik.z_werte_gleitend(farbe, wert, fehler)
    rauschig = fehler > 0.1
    # Gauß: P(z > 3) = 0,13 %. Mit Fehlern bleibt das für gute UND verrauschte Sterne so …
    assert (z[rauschig] > 3).mean() < 0.005 and (z[~rauschig] > 3).mean() < 0.005
    # … ohne Fehler (nur Streuung im Fenster) "leuchten" die verrauschten Sterne viel öfter auf
    z_alt = physik.z_werte_gleitend(farbe, wert)
    assert (z_alt[rauschig] > 3).mean() > 10 * (z[rauschig] > 3).mean()


def test_gleitende_erwartung_folgt_einem_steilen_verlauf():
    farbe, wert, fehler = sterne()
    z = physik.z_werte_gleitend(farbe, wert, fehler)
    rot = farbe > 3.2
    z_klassen = physik.z_werte_in_farbklassen(farbe, wert, 0.5, 20)
    assert abs(np.median(z[rot])) < 0.15                              # keine Schieflage am roten Ende …
    assert np.median(z_klassen[rot]) > 0.3                            # … feste Klassen: rote Enden "zu hell"


def test_echter_ueberschuss_wird_gefunden_und_rauschen_braucht_mehr():
    farbe, wert, fehler = sterne()
    wert = wert.copy()
    wert.iloc[:20] += 0.8                                              # 20 echte Überschüsse von 0,8 mag
    z = physik.z_werte_gleitend(farbe, wert, fehler)
    gut = fehler.iloc[:20] < 0.1
    assert (z.iloc[:20][gut] > 5).all()                               # gut gemessen: klar gefunden
    assert (z.iloc[:20][~gut] < 5).all()                              # bei 0,3 mag Fehler ist 0,8 mag nicht beweiskräftig


def test_wenige_sterne_und_fehlende_werte():
    assert physik.z_werte_gleitend(pd.Series([1.0, 2.0]), pd.Series([0.1, 0.2]), min_sterne=50).isna().all()
    farbe, wert, fehler = sterne(500)
    wert.iloc[0] = np.nan
    z = physik.z_werte_gleitend(farbe, wert, fehler, min_sterne=50)
    assert np.isnan(z.iloc[0]) and z.iloc[1:].notna().all()


def test_farbfehler_addiert_beide_baender():
    df = pd.DataFrame({"ks_msigcom": [0.03, np.nan], "w3mpro_error": [0.04, 0.1]})
    f = farb_fehler(df, "ks", "w3")
    assert f.iloc[0] == pytest.approx(0.05) and np.isnan(f.iloc[1])
    assert farb_fehler(pd.DataFrame({"x": [1.0]}), "w1", "w4").isna().all()       # Spalten fehlen ganz


def test_photosphaere_nach_pecaut_mamajek():
    from scanner import sternfarben
    # G2V (BP−RP 0,823): Ks−W1 0,061 + W1−W3 −0,040 = 0,021 (Tabelle Version 2022.04.16)
    assert sternfarben.photosphaere([0.823])[0] == pytest.approx(0.021)
    # M-Zwerg: Tabelle hat dort kein W1−W3 -> Modellfarben (BT-Settl), stetig an K5V angeschlossen, röter = größer
    m = sternfarben.photosphaere([1.43, 1.44, 2.5, 3.5])
    assert m[1] == pytest.approx(m[0], abs=0.01) and 0.3 < m[2] < m[3] < 0.7
    assert np.isnan(sternfarben.photosphaere([4.5])[0])                       # jenseits der Modelle: keine Gegenprobe
    assert np.isnan(sternfarben.photosphaere([2.5], modelle={})[0])           # ohne Modelltabelle wie früher
    ueber, ok = sternfarben.ueber_photosphaere([0.6, 0.06, 0.6], [0.823, 0.823, 4.5], [0.05, 0.05, 0.05])
    assert list(ok) == [True, False, False] and ueber[0] == pytest.approx(0.579)


@pytest.mark.parametrize("fall", ["ohne_wise", "ohne_2mass", "leer", "ein_stern"])
def test_detektoren_ueberstehen_luecken(fall):
    """Zu Beginn eines Downloads fehlen ganze Spalten (z. B. keine einzige WISE-Messung in einer Kachel).
    Dann darf kein Detektor scheitern – früher fiel der Infrarot-Detektor dabei stillschweigend aus."""
    from scanner import archiv, detektoren
    from scanner.demo_daten import erzeuge_demo_daten
    from scanner.konfiguration import lade_konfiguration
    KONFIG = lade_konfiguration(Path(__file__).resolve().parents[1] / "konfiguration" / "config.toml")
    df = archiv.normalisiere(erzeuge_demo_daten(25, seed=3))
    df = {"ohne_wise": df.assign(w1mpro=np.nan, w2mpro=np.nan, w3mpro=np.nan, w4mpro=np.nan, ph_qual=None, cc_flags=None),
          "ohne_2mass": df.assign(ks_m=np.nan, tmass_ph_qual=None), "leer": df.iloc[0:0], "ein_stern": df.iloc[:1]}[fall]
    erg = detektoren.fuehre_alle_aus(detektoren.bereite_vor(df, KONFIG["hr_diagramm"]), KONFIG)
    assert set(erg) == set(detektoren.DETEKTOREN)
    assert all("fehler" not in t.attrs for t in erg.values())
