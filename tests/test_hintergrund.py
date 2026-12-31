"""Zufällige Hintergrundgalaxien im WISE-Bildpunkt (scanner/hintergrund.py, scanner/hintergrund_zaehlung.py)."""

from pathlib import Path

import numpy as np
import pandas as pd
import pytest

from scanner import detektoren, hintergrund
from scanner import hintergrund_zaehlung as zaehlung
from scanner.konfiguration import lade_konfiguration

K = lade_konfiguration(Path(__file__).resolve().parent.parent / "konfiguration" / "config.toml")


# ------------------------------------------------------------------ Bausteine der Rechnung
def test_noetige_helligkeit_umkehrung():
    """Stern + Galaxie der berechneten Helligkeit ergeben genau den Überschuss."""
    for m, x in ((10.0, 0.01), (10.0, 0.25), (7.5, 1.0), (11.0, 5.0)):
        g = float(hintergrund.noetige_helligkeit(m, x))
        zusammen = -2.5 * np.log10(10 ** (-0.4 * m) + 10 ** (-0.4 * g))
        assert m - zusammen == pytest.approx(x, rel=1e-9)
    assert np.isnan(hintergrund.noetige_helligkeit(10.0, 0.0)) and np.isnan(hintergrund.noetige_helligkeit(10.0, -0.5))


@pytest.mark.parametrize("band", ["w3", "w4"])
def test_galaxienzahl_trifft_die_gezaehlten_stufen(band):
    t = hintergrund._tabelle()["galaxien"][band]
    assert hintergrund.galaxien_je_quadratgrad(band, t["mag"]) == pytest.approx(t["je_quadratgrad"], rel=1e-9)
    fein = hintergrund.galaxien_je_quadratgrad(band, np.arange(5, 15, 0.05))
    assert (np.diff(fein) > 0).all()                                          # nach schwach immer mehr


def test_lichtverlust_neben_dem_stern():
    """Anteil im Abstand r = Überlapp zweier Gauß-Bilder, hier durch direktes Aufsummieren auf einem Pixelgitter."""
    verlust, flaeche = hintergrund._ringe("w3")
    r = 0.5 * (hintergrund._R[1:] + hintergrund._R[:-1])
    sigma, s = 6.5 / 2.3548, np.arange(-30, 30, 0.1)
    x, y = np.meshgrid(s, s)
    bild = np.exp(-(x ** 2 + y ** 2) / (2 * sigma ** 2))
    for abstand in (0.1, 3.0, 6.0):
        daneben = np.exp(-((x - abstand) ** 2 + y ** 2) / (2 * sigma ** 2))
        anteil = (bild * daneben).sum() / (bild ** 2).sum()                    # Ausgleichsrechnung mit fester Position
        assert 10 ** (-0.4 * np.interp(abstand, r, verlust)) == pytest.approx(anteil, abs=1e-3)
    # Fläche je Ring = Kreisring · gemessener Anteil verschmolzener Quellen
    v = hintergrund._tabelle()["verschmolzen"]
    i = np.array([50, 130, 200])
    ring = np.pi * (hintergrund._R[i + 1] ** 2 - hintergrund._R[i] ** 2) / 3600 ** 2
    assert flaeche[i] == pytest.approx(ring * np.interp(r[i], v["abstand"], v["anteil"]))


def test_ebene_trifft_die_gitterpunkte_und_geht_bei_10_grad_in_die_galaxien_ueber():
    g = hintergrund._tabelle()["ebene"]
    for band in ("w3", "w4"):
        werte, stufen = np.array(g[band]["je_quadratgrad"]), g[band]["mag"]
        assert werte.shape == (len(g["l"]), len(g["b"]), len(stufen)) and (werte > 0).all()
        for i, j, k in ((0, 6, 2), (35, 0, 4), (12, 9, 1)):
            assert hintergrund.ebene_je_quadratgrad(band, stufen[k], g["l"][i], g["b"][j])[0] == pytest.approx(werte[i, j, k])
        for mag in (stufen[1], stufen[-1], stufen[-1] + 1.0):
            gal = float(hintergrund.galaxien_je_quadratgrad(band, mag))
            assert hintergrund.ebene_je_quadratgrad(band, mag, 0.0, [10.0, -9.99999, 45.0]) == pytest.approx([gal] * 3, rel=1e-3)
    genau = hintergrund.ebene_je_quadratgrad("w3", 11.0, 0.0, 0.0)[0]
    assert hintergrund.ebene_je_quadratgrad("w3", 11.0, [359.9999, -0.0001, 360.0], 0.0) == pytest.approx([genau] * 3, rel=1e-3)  # kein Sprung bei l = 0


def test_ebene_bleibt_ueberall_vernuenftig():
    """Anlass: Die erste Fassung speicherte „gezählt minus Galaxien“. Wo das um null schwankte, explodierte die Verlängerung zu
    hellen Quellen – einzelne Sterne bekamen 100 % Zufallswahrscheinlichkeit, und in der Ebene waren mehr Zufallstreffer
    „zu erwarten“, als es überhaupt Treffer gab."""
    lo, b = (v.ravel() for v in np.meshgrid(np.arange(0, 360, 3.7), np.arange(-9.9, 10, 0.7)))
    mags = np.arange(3.0, 15.0, 0.25)
    reihe = np.array([hintergrund.ebene_je_quadratgrad("w3", m, lo, b) for m in mags])
    assert np.isfinite(reihe).all() and (np.diff(reihe, axis=0) >= -1e-9).all()       # schwächer: nie weniger
    # Obergrenze aus den Zählungen selbst: dichtestes gezähltes Feld · ganze wirksame Fläche (ohne jeden Lichtverlust)
    g = hintergrund._tabelle()["ebene"]["w3"]
    flaeche = hintergrund._ringe("w3")[1].sum()
    for k in (0, 4, 8):
        dichtestes = np.array(g["je_quadratgrad"])[..., k].max()
        assert 0 < hintergrund.zahl_je_stern("w3", g["mag"][k], lo, b).max() <= dichtestes * flaeche


def test_zwischen_gitterpunkten_gilt_der_mittelwert_der_anzahl():
    """Im Logarithmus gemittelt läge die erwartete Zahl zwischen einem dichten und einem leeren Feld viel zu niedrig."""
    g = hintergrund._tabelle()["ebene"]
    w, k = np.array(g["w3"]["je_quadratgrad"]), 6
    i, j = np.unravel_index(np.abs(np.diff(w[..., k], axis=0)).argmax(), (len(g["l"]) - 1, len(g["b"])))      # größter Sprung in l
    mitte = hintergrund.ebene_je_quadratgrad("w3", g["w3"]["mag"][k], g["l"][i] + 5.0, g["b"][j])[0]
    assert mitte == pytest.approx((w[i, j, k] + w[i + 1, j, k]) / 2)


def test_gitterfeld_ordnet_dem_naechsten_punkt_zu():
    g = hintergrund._tabelle()["ebene"]
    nr = hintergrund.gitterfeld([0.0, 4.9, 5.1, 356.0, 10.0], [0.0, 0.4, -0.4, 0.0, 8.0])
    n_b, null = len(g["b"]), g["b"].index(0.0)
    assert nr.tolist() == [null, null, n_b + null, null, n_b + len(g["b"]) - 1]


def test_gitter_wird_nur_so_stark_geglaettet_wie_der_zaehlzufall_verlangt():
    """Gleichmäßiger Himmel: Das Ergebnis streut viel weniger als die rohen Zählungen. Echte Unterschiede bleiben stehen."""
    rng = np.random.default_rng(9)
    orte = zaehlung.felder("ebene")
    f = pd.DataFrame([{"feld": i, "l": o[0], "b": o[1], "flaeche": 0.2} for i, o in enumerate(orte)])

    def tabelle(dichte):                                                      # dichte: heller als 12 je Quadratgrad und Feld
        teile = [pd.DataFrame({"feld": i, "w3mpro": 12 + np.log10(rng.random(rng.poisson(d * 0.2)) + 1e-12) / 0.6}) for i, d in enumerate(dichte)]
        q = pd.concat(teile, ignore_index=True).assign(w3snr=1e6, cc_flags="0000")
        return np.array(zaehlung.ebene_tabelle((q, f), "w3")["je_quadratgrad"])
    gleich = tabelle(np.full(len(f), 500.0))
    assert gleich[..., -1].mean() == pytest.approx(500, rel=0.02) and gleich[..., -1].std() < 0.5 * np.sqrt(500 / 0.2)
    fleck = np.where((f["l"] == 80) & (f["b"] == 1.0), 5000.0, 500.0)
    mit = tabelle(fleck)
    assert mit[8, 7, -1] == pytest.approx(5000, rel=0.1) and np.median(mit[..., -1]) == pytest.approx(500, rel=0.05)


# ------------------------------------------------------------------ die ganze Rechnung gegen eine Simulation
def _licht_dahinter(rng, n: int, band: str = "w3", schwach: float = 14.0) -> np.ndarray:
    """Licht zufälliger Galaxien bei n Sternen: jede einzeln mit Ort und Helligkeit gewürfelt, je nach Abstand abgeschwächt,
    getrennte weggelassen. Benutzt NICHT zahl_je_stern/zufall/erwartete_faelle."""
    rand = 18.0                                                               # weiter außen trennt AllWISE jede Quelle
    stufen = np.linspace(4, schwach, 1001)
    n_kum = hintergrund.galaxien_je_quadratgrad(band, stufen)
    stern = np.repeat(np.arange(n), rng.poisson(n_kum[-1] * np.pi * (rand / 3600) ** 2, n))
    m = np.interp(rng.random(len(stern)) * n_kum[-1], n_kum, stufen)
    r = rand * np.sqrt(rng.random(len(stern)))
    v = hintergrund._tabelle()["verschmolzen"]
    drin = rng.random(len(stern)) < np.interp(r, v["abstand"], v["anteil"])
    s = hintergrund.BILDPUNKT_FWHM[band] / 2.3548
    licht = np.zeros(n)
    np.add.at(licht, stern[drin], 10 ** (-0.4 * m[drin]) * np.exp(-r[drin] ** 2 / (4 * s ** 2)))
    return licht


@pytest.mark.parametrize("mag,sigma", [(9.5, 0.06), (10.5, 0.10)])
def test_erwartete_faelle_gegen_gewuerfelte_galaxien(mag, sigma):
    rng = np.random.default_rng(11)
    n, schwelle = 4_000_000, 5.0
    x = mag + 2.5 * np.log10(10 ** (-0.4 * mag) + _licht_dahinter(rng, n)) + rng.normal(0, sigma, n)      # gemessener Überschuss
    for grenze in (schwelle * sigma, 1.5 * schwelle * sigma):                 # zweite Grenze wie beim Vergleich „mindestens so stark“
        gefunden = int((x >= grenze).sum())
        erwartet = hintergrund.erwartete_faelle("w3", [mag], [sigma], [100.0], [60.0], schwelle, [grenze])[0] * n
        # erlaubt: 3 σ des Zählens + 2 % (mehrere Galaxien zugleich: in der Simulation addiert, in der Formel nur die hellste)
        assert erwartet > 200 and abs(gefunden - erwartet) < 3 * np.sqrt(erwartet) + 0.02 * erwartet, (grenze, gefunden, erwartet)


@pytest.mark.parametrize("band", ["w3", "w4"])
def test_schnelle_summe_gleich_der_rechnung_je_stern(band):
    """Die schnelle Fassung fasst ähnliche Sterne zusammen und liest in der Ebene aus einem Raster ab. Gegen die ausführliche
    Rechnung (jeder Stern, jeder Rauschwert einzeln) darf das höchstens 0,5 % ausmachen."""
    rng = np.random.default_rng(12)
    n = 3000
    m, s = rng.uniform(6.0, 12.0, n), np.exp(rng.uniform(np.log(0.02), np.log(0.3), n))
    lo = rng.uniform(0, 360, n)
    for b in (np.full(n, 45.0), rng.uniform(-9.5, 9.5, n)):
        for x in (0.0, 0.8, 2.5):
            grenze = np.maximum(5.0 * s, x)
            genau = sum(g * np.nansum(hintergrund.zufall(band, m, grenze - k * s, lo, b)) for k, g in zip(hintergrund._KNOTEN, hintergrund._GEWICHTE, strict=True))
            assert hintergrund.erwartete_faelle(band, m, s, lo, b, 5.0, [x])[0] == pytest.approx(genau, rel=5e-3)


def test_rauschen_und_bezug_auf_den_stern_ohne_galaxie_zaehlen():
    """Zwei Fehler der ersten Fassung (15.12.2026): gemessene statt erwartete Helligkeit, und kein Messrauschen."""
    m, s = 10.0, 0.1
    richtig = hintergrund.erwartete_faelle("w3", [m], [s], [100.0], [60.0], 5.0, [0.0])[0]
    ohne_rauschen = float(hintergrund.zufall("w3", m, 5 * s, 100.0, 60.0)[0])
    falscher_bezug = float(hintergrund.zufall("w3", m + 5 * s, 5 * s, 100.0, 60.0)[0])
    assert richtig > 1.03 * ohne_rauschen and falscher_bezug > 1.5 * ohne_rauschen


def test_versatz_rang_vergleicht_nur_gleich_helle():
    a = np.r_[np.linspace(0.01, 0.1, 200), np.linspace(0.3, 1.0, 200), 0.5]
    w1 = np.r_[np.full(200, 9.1), np.full(200, 13.1), 9.1]
    r = hintergrund.versatz_rang(a, w1)
    assert r[400] == 0.0 and r[0] == pytest.approx(200 / 201)                 # 0,5″ ist für einen hellen Stern weit daneben …
    assert r[257] == pytest.approx((200 - 58) / 200)                          # … für einen schwachen normal (58. von 200, 0,5005″)
    assert np.isnan(hintergrund.versatz_rang([0.1] * 5, [9.0] * 5)).all()     # zu wenige zum Vergleichen


# ------------------------------------------------------------------ im Detektor
def _sterne(n=6000, seed=2):
    rng = np.random.default_rng(seed)
    farbe = rng.uniform(0.8, 2.0, n)
    ks = rng.uniform(7.0, 11.0, n)
    return pd.DataFrame({"source_id": np.arange(n), "distanz_pc": 100.0, "bp_rp": farbe, "abs_g": 5.0, "ruwe": 1.0, "l": 100.0,
                         "b": rng.choice([-50.0, 40.0], n), "ks_m": ks, "tmass_ph_qual": "AAA", "ks_msigcom": 0.02, "w1mpro": ks - 0.05, "w1mpro_error": 0.02,
                         "w3mpro": ks - 0.1 + rng.normal(0, 0.03, n), "w3mpro_error": 0.02, "w4mpro": np.nan, "w4mpro_error": np.nan,
                         "ph_qual": "AAAU", "cc_flags": "0000", "wise_mates": 0, "wise_abstand": rng.rayleigh(0.05, n), "ext_flag": 0,
                         "ir_nachbar_abstand": 20.0, "ist_weisser_zwerg": False, "hr_z": 0.0})


def test_detektor_nennt_zufall_und_erwartete_faelle():
    df = _sterne()
    vorher = df["w3mpro"].copy()
    df.loc[[10, 11], "w3mpro"] -= [1.0, 2.0]
    df.loc[10, "wise_abstand"] = 1.2                                          # WISE-Quelle deutlich neben dem Stern
    df.loc[12, "w3mpro"] -= 1.0; df.loc[12, "ir_nachbar_abstand"] = 2.0        # verschmolzen: zählt weder als Treffer noch in der Summe
    t = detektoren.finde_infrarot_ueberschuss(df, K["infrarot"])
    f = t.attrs["fehlalarme"]
    z = t.set_index("source_id")
    assert {10, 11} <= set(z.index) and 12 not in z.index
    for i, x in ((10, 1.0), (11, 2.0)):
        rauschen = df.loc[i, "ks_m"] - 0.1 - vorher[i]                          # das eigene Rauschen des Sterns zählt mit
        assert z.loc[i, "ueberschuss_mag"] == pytest.approx(x + rauschen, abs=0.015)
        assert z.loc[i, "p_hintergrund"] == pytest.approx(float(hintergrund.zufall(
            "w3", df.loc[i, "w3mpro"] + z.loc[i, "ueberschuss_mag"], z.loc[i, "ueberschuss_mag"], 100.0, df.loc[i, "b"])[0]))
    assert z.loc[11, "hintergrund_faelle"] < z.loc[10, "hintergrund_faelle"] <= f["hintergrund_erwartet"] + 0.05
    assert z.loc[11, "hintergrund_treffer"] == 1 and z.loc[10, "hintergrund_treffer"] == 2
    assert z.loc[10, "wise_versatz_rang"] < 0.01 < z.loc[11, "wise_versatz_rang"]
    assert f["hintergrund_ebene"] == 0 and f["hintergrund_fehler"] >= np.sqrt(f["hintergrund_erwartet"]) - 0.1


def test_treffer_bekommen_dieselbe_zahl_wie_die_direkte_summe():
    """Der Detektor rechnet die Summe nur an 40 Stärken und liest dazwischen ab – der Fehler dabei muss unter 1 % bleiben.
    Beide Seiten rechnen mit denselben Sternen, darum zählt hier nur der Ablesefehler."""
    df = _sterne(8000, 7)
    rng = np.random.default_rng(1)
    ziele = rng.choice(8000, 300, replace=False)
    df.loc[ziele, "w3mpro"] -= rng.uniform(0.3, 3.0, 300)
    merk = {}
    echt = hintergrund.erwartete_faelle

    def mithoeren(band, m, s, lo, b, schwelle, x):
        merk[band] = (m, s, lo, b)
        return echt(band, m, s, lo, b, schwelle, x)
    with pytest.MonkeyPatch.context() as mp:
        mp.setattr(hintergrund, "erwartete_faelle", mithoeren)
        t = detektoren.finde_infrarot_ueberschuss(df, K["infrarot"])
    probe = t.iloc[::17]
    direkt = echt("w3", *merk["w3"], 5.0, probe["ueberschuss_mag"])
    assert len(probe) > 15 and probe["hintergrund_faelle"].to_numpy() == pytest.approx(direkt, rel=0.01)
    assert len(merk["w3"][0]) == 8000                                          # alle geprüften Sterne gehen ein


def test_abfrage_aller_z_werte_rechnet_keinen_hintergrund():
    """literatur.infrarot_bewertung ruft den Detektor mit einer Schwelle weit im Minus auf, um jeden Stern zu bewerten."""
    t = detektoren.finde_infrarot_ueberschuss(_sterne(), {**K["infrarot"], "sigma_schwelle": -1e6})
    assert len(t) == 6000 and t["p_hintergrund"].isna().all() and "hintergrund_erwartet" not in t.attrs["fehlalarme"]


def test_detektor_meldet_so_viele_gewuerfelte_galaxien_wie_vorhergesagt():
    """Der ganze Weg mit der wirklich gezählten Dichte: 400 000 Sterne, dahinter gewürfelte Galaxien. Anlass: Eine frühere
    Fassung dieses Tests vervielfachte die Dichte – das verschob den Vergleichswert des Detektors und verdeckte einen Formelfehler."""
    rng = np.random.default_rng(5)
    df = _sterne(400_000, 4)
    alles = {**K["infrarot"], "fremd_max": 1.0}                                # die Vorhersage gilt vor dem Aussortieren fremden Lichts
    ohne = detektoren.finde_infrarot_ueberschuss(df, alles)
    mit = df.assign(w3mpro=-2.5 * np.log10(10 ** (-0.4 * df["w3mpro"]) + _licht_dahinter(rng, len(df))))
    gemeldet = len(detektoren.finde_infrarot_ueberschuss(mit, alles)) - len(ohne)
    vorhersage = ohne.attrs["fehlalarme"]["hintergrund_erwartet"]
    assert vorhersage > 100 and abs(gemeldet - vorhersage) < 3 * np.sqrt(vorhersage) + 0.02 * vorhersage, (gemeldet, vorhersage)
    # Es gibt hier keinen einzigen echten Überschuss: Danach darf fast nichts übrig bleiben
    uebrig = len(detektoren.finde_infrarot_ueberschuss(mit, K["infrarot"]))
    assert uebrig < 0.25 * gemeldet, (uebrig, gemeldet)


def test_summe_ueber_ein_feld_ist_die_summe_der_sterne():
    rng = np.random.default_rng(3)
    lo, b = rng.uniform(0, 360, 3000), np.degrees(np.arcsin(rng.uniform(-1, 1, 3000)))
    mag = np.array([7.0, 10.3, 12.9])
    for band in ("w3", "w4"):
        soll = [hintergrund.zahl_je_stern(band, np.full(3000, m), lo, b).sum() for m in mag]
        assert hintergrund.zahl_im_feld(band, mag, lo, b) == pytest.approx(soll, rel=1e-12)
    assert hintergrund.zahl_im_feld("w3", mag, [], []).tolist() == [0.0, 0.0, 0.0]


def test_verteilte_rechnung_behaelt_die_reihenfolge_und_meldet_fehler():
    import time

    from scanner.parallel import verteile

    def langsam(i):                                                              # spätere Aufträge sind früher fertig
        time.sleep(0.002 * (20 - i))
        return i * i
    assert verteile(langsam, range(20)) == [i * i for i in range(20)] and verteile(langsam, []) == []
    with pytest.raises(ZeroDivisionError):
        verteile(lambda i: 1 / i, [2, 1, 0])


# ------------------------------------------------------------------ Auswertung der Zählung
def test_zaehlung_je_stufe():
    zeilen = [(0, 9.5, 1e6, "0000"), (0, 10.5, 1e6, "0000"), (1, 10.0, 1e6, "0000"), (1, 10.7, 1e6, "00h0"), (1, 11.5, 5.0, "0000"),
              (1, 11.6, 1.5, "0000"), (1, 12.5, 9.0, "0000")]
    q = pd.DataFrame(zeilen, columns=["feld", "w3mpro", "w3snr", "cc_flags"])
    n = zaehlung.zaehle(q, "w3", np.array([10.0, 11.0, 12.0]), 2)             # Artefakt (h), SNR < 2 und schwächer als 12 zählen nicht
    assert n.tolist() == [[1, 1, 0], [0, 1, 1]]


@pytest.mark.parametrize("steigung", [1.3, 1.5, 1.7])
def test_rauschkorrektur_stellt_die_wahre_zahl_wieder_her(steigung):
    """Gegenprobe: Quellen mit bekannter Verteilung verrauschen, zählen, korrigieren – bis SNR 4 wie in den tiefen Feldern.
    Anlass: Die übliche Näherung 1 + (q+1)(q+2)/2/SNR² ließ bei SNR 6,7 noch 2 % Fehler, bei SNR 4 rund 9 %."""
    rng = np.random.default_rng(8)
    kanten = np.arange(9.0, 13.01, 0.25)
    sigma = 10 ** (-0.4 * 13.0) / 4.0                                         # SNR 4 bei 13 mag
    licht = 10 ** (-0.4 * 16.0) * rng.random(40_000_000) ** (-1 / steigung)    # wahre Quellen bis 16 mag = reicht_weiter 3
    gemessen = licht + rng.normal(0, sigma, len(licht))
    wahr, gezaehlt = (np.diff([(x > 10 ** (-0.4 * k)).sum() for k in kanten], prepend=0) for x in (licht, gemessen))
    korrigiert = gezaehlt / zaehlung.rausch_faktoren(kanten, gezaehlt, sigma)
    assert gezaehlt[-1] > 1.15 * wahr[-1]                                     # ohne Korrektur deutlich zu viele
    # insgesamt heller als 12, 12,5 und 13 mag: 3 σ des Zählens + 1 %; jede einzelne Stufe: 3 σ + 2 %
    for i in (12, 14, 16):
        w = wahr[:i + 1].sum()
        assert abs(korrigiert[:i + 1].sum() - w) < 3 * np.sqrt(w) + 0.01 * w, (i, korrigiert[:i + 1].sum(), w)
    assert (np.abs(korrigiert - wahr) < 3 * np.sqrt(gezaehlt) + 0.02 * wahr).all()


def test_galaxien_tabelle_nimmt_form_vom_pol_und_hoehe_vom_himmel():
    rng = np.random.default_rng(4)

    def feld(n_felder, dichte, grenze):
        teile = []
        for f in range(n_felder):
            m = grenze + np.log10(rng.random(rng.poisson(dichte * 10 ** (0.6 * (grenze - 11)))) + 1e-12) / 0.6
            teile.append(pd.DataFrame({"feld": f, "w3mpro": m, "w3snr": 1e6, "cc_flags": "0000"}))
        return pd.concat(teile, ignore_index=True), pd.DataFrame({"feld": range(n_felder), "flaeche": 1.0})
    tief, himmel = feld(60, 60.0, 13.0), feld(60, 90.0, 11.5)                 # der Pol ist hier zufällig um ein Drittel zu leer
    t = zaehlung.galaxien_tabelle(tief, himmel, "w3", ziehungen=100)
    n, e = dict(zip(t["mag"], t["je_quadratgrad"], strict=True)), dict(zip(t["mag"], t["fehler"], strict=True))
    for m in (11.0, 12.0, 13.0):                                              # 3 σ des angegebenen Fehlers
        assert abs(n[m] - 90 * 10 ** (0.6 * (m - 11))) < 3 * e[m] and e[m] < 0.06 * n[m]
    assert t["hoehe_himmel_zu_pol"] == pytest.approx(1.5, rel=0.1)


def test_trennung_aus_paaren():
    rng = np.random.default_rng(6)
    r = 24 * np.sqrt(rng.random(400_000))
    r = r[(r > 10) | ((r > 5) & (rng.random(len(r)) < (r - 5) / 5))]          # unter 5″ nie getrennt, ab 10″ immer
    v = zaehlung.verschmolzen_tabelle(pd.DataFrame({"r": r}), 1000)
    a = dict(zip(v["abstand"], v["anteil"], strict=True))
    assert a[0.0] == a[2.75] == 1.0 and a[7.5] == pytest.approx(0.5, abs=0.03) and a[11.0] < 0.02 and a[18.0] == 0.0


def test_luecke_in_der_zaehlung_faellt_auf(tmp_path, monkeypatch):
    monkeypatch.setattr(zaehlung, "ORDNER", tmp_path)
    (tmp_path / "himmel").mkdir()
    alle = zaehlung.felder("himmel")
    for lo, b, _ in alle[1:]:
        pd.DataFrame({"w3mpro": [10.0]}).to_parquet(zaehlung.feld_datei("himmel", lo, b))
    with pytest.raises(RuntimeError, match=f"1 von {len(alle)}"):
        zaehlung.lies_felder("himmel")


def test_ausgelieferte_tabelle_ist_vollstaendig():
    t = hintergrund._tabelle()
    assert t["felder"] == {a: len(zaehlung.felder(a)) for a in ("tief", "himmel", "ebene")}
    assert t["galaxien"]["w3"]["mag"][-1] == 13.0 and t["galaxien"]["w4"]["mag"][-1] == 9.5      # so schwach wird es gebraucht
    assert 0 < hintergrund.unsicherheit("w3") < 0.3 and 0 < hintergrund.unsicherheit("w4") < 0.5
    assert hintergrund.unsicherheit("ebene") == max(t["ebene"][b]["fehler"] for b in ("w3", "w4")).__round__(2)
