"""Gegenrechnungen auf einem anderen Weg (astropy, scipy, veröffentlichte Tabellen).

Diese Tests schließen Lücken, die eine Mutationsprüfung gezeigt hat (tests/mutationspruefung.py): Vorher konnten dort Zahlen oder Rechenzeichen
falsch sein, ohne dass ein Test anschlug – einmal, weil der Test dieselbe Hilfsfunktion benutzte wie der geprüfte Code.
"""

import numpy as np
import pandas as pd
import pytest

from scanner import diagramm, extinktion, physik, vertraege
from webapp import schutz


# ---------------------------------------------------------------- Himmelsrichtungen und Perspektive (astropy)
def _astropy_stern(ort_pc, tempo_kms):
    """(ra, dec, pmra, pmdec, rv) eines Sterns aus Ort und Geschwindigkeit im Raum (ICRS, kartesisch)."""
    import astropy.units as u
    from astropy.coordinates import ICRS, CartesianDifferential, CartesianRepresentation
    c = ICRS(CartesianRepresentation(*ort_pc, unit=u.pc, differentials=CartesianDifferential(*tempo_kms, unit=u.km / u.s)))
    from astropy.coordinates import SphericalCosLatDifferential, SphericalRepresentation
    s = c.represent_as(SphericalRepresentation, SphericalCosLatDifferential)
    d = s.differentials["s"]
    return (s.lon.deg, s.lat.deg, d.d_lon_coslat.to_value(u.mas / u.yr, u.dimensionless_angles()),
            d.d_lat.to_value(u.mas / u.yr, u.dimensionless_angles()), d.d_distance.to_value(u.km / u.s))


def _richtung(ra, dec):
    a, d = np.radians(ra), np.radians(dec)
    return np.array([np.cos(d) * np.cos(a), np.cos(d) * np.sin(a), np.sin(d)])


@pytest.mark.parametrize("ra, dec", [(60.0, 20.0), (200.0, -55.0), (310.0, 70.0), (140.0, -5.0)])
def test_himmelsachsen_wie_astropy(ra, dec):
    """Eine Bewegung nach Osten bzw. Norden muss bei astropy genau als pmra bzw. pmdec ankommen."""
    r, ost, nord = physik.position._icrs_achsen(ra, dec)
    d, v = 50.0, 10.0
    erwartet = v / (physik.KMS_PRO_AE_PRO_JAHR * d / 1000)                # mas/Jahr
    for achse, soll in ((ost, (erwartet, 0.0, 0.0)), (nord, (0.0, erwartet, 0.0)), (r, (0.0, 0.0, v))):
        a = _astropy_stern(d * _richtung(ra, dec), v * achse)
        assert a[0] == pytest.approx(ra) and a[1] == pytest.approx(dec)
        assert a[2:] == pytest.approx(soll, abs=1e-5)


@pytest.mark.parametrize("ra2, dec2", [(61.0, 20.5), (58.5, 18.0), (60.02, 20.0)])
def test_gleiche_raumbewegung_ergibt_keinen_tempo_unterschied(ra2, dec2):
    """Beide Sterne bewegen sich im Raum gleich. Was man dann am Himmel misst, rechnet hier astropy, nicht unser Code."""
    d, tempo = 50.0, np.array([12.0, -31.0, 18.0])
    a = _astropy_stern(d * _richtung(60.0, 20.0), tempo)
    b = _astropy_stern(d * _richtung(ra2, dec2), tempo)
    ref = {"ra": a[0], "dec": a[1], "pmra": a[2], "pmdec": a[3], "radial_velocity": a[4], "distanz_pc": d, "parallax": 20.0, "parallax_error": 0.02}
    nachbar = {k: np.array([v]) for k, v in (("ra", b[0]), ("dec", b[1]), ("pmra", b[2]), ("pmdec", b[3]), ("parallax", 20.0), ("parallax_error", 0.02))}
    assert abs(b[2] - a[2]) + abs(b[3] - a[3]) > 0.01                      # am Himmel sieht es verschieden aus
    e = physik.gebunden_pruefung(ref, nachbar, 1.0, np.array([1.0]))
    assert e["dv_quer_kms"][0] == pytest.approx(0.0, abs=1e-4)
    winkel = np.arccos(_richtung(60.0, 20.0) @ _richtung(ra2, dec2))
    assert e["s_pc"][0] == pytest.approx(winkel * d, rel=1e-6)


# ---------------------------------------------------------------- Massen und Bindung
def test_gezeitenradius_nach_jiang_und_tremaine():
    """1,7 pc für 2 Sonnenmassen; wächst mit der dritten Wurzel der Masse (Jiang & Tremaine 2010)."""
    ref = {"ra": 10.0, "dec": 0.0, "pmra": 0.0, "pmdec": 0.0, "parallax": 20.0, "parallax_error": 0.1, "distanz_pc": 50.0}
    nachbar = {k: np.array([v]) for k, v in {**ref, "ra": 10.01}.items()}
    for m1, m2, soll in ((1.0, 1.0, 1.7), (8.0, 8.0, 3.4), (0.125, 0.125, 0.85)):
        assert physik.gebunden_pruefung(ref, nachbar, m1, np.array([m2]))["gezeitenradius_pc"][0] == pytest.approx(soll, rel=1e-9)
    # Fluchtgeschwindigkeit: die Erde läuft mit 29,78 km/s um 1 Sonnenmasse, die Fluchtgeschwindigkeit ist √2-mal so groß
    winkel = np.degrees(1.0 / physik.grundlagen.AE_PRO_PC / 50.0)
    nah = {**nachbar, "ra": np.array([10.0 + winkel])}
    e = physik.gebunden_pruefung(ref, nah, 0.5, np.array([0.5]))
    assert e["s_pc"][0] * physik.grundlagen.AE_PRO_PC == pytest.approx(1.0, rel=1e-6)          # 0,02″: mit arccos 0,8 % daneben
    assert e["v_flucht_kms"][0] == pytest.approx(29.785 * np.sqrt(2), rel=1e-4)


def test_massentabelle_ist_glatt_und_trifft_die_sonne():
    """Ein Zahlendreher fiele auf: Jeder Wert liegt dicht an der Kurve durch seine Nachbarn (größter echter Knick: 3,7 % bei M_G = 13,5)."""
    m, g = physik.HAUPTREIHE_MASSE, physik.HAUPTREIHE_M_G
    assert len(m) == len(g) and (np.diff(m) < 0).all() and np.allclose(np.diff(g), 0.5)
    assert np.abs(m[1:-1] / np.sqrt(m[:-2] * m[2:]) - 1).max() < 0.04
    assert m[-1] * m[-3] / m[-2] ** 2 == pytest.approx(1, abs=0.03) and m[0] * m[2] / m[1] ** 2 == pytest.approx(1, abs=0.05)
    assert np.interp(4.67, g, m) == pytest.approx(1.0, abs=0.01)          # Sonne: M_G = 4,67 (Casagrande & VandenBerg 2018)


def test_ks_formel_nur_fuer_rote_zwerge():
    """Grenzen M_G ≥ 6,4 und BP−RP ≥ 1,3: knapp darunter gilt die Tabelle, auch wenn ein Ks-Wert da ist."""
    def masse(g, farbe):
        return physik.masse_aus_helligkeit([g], [farbe], 3.0, 9.5, [5.0])[0]
    ks = float(physik.masse_aus_ks(5.0))
    assert masse(6.5, 1.35) == pytest.approx(ks) and masse(6.4, 1.3) == pytest.approx(ks)
    tabelle = float(np.interp(6.3, physik.HAUPTREIHE_M_G, physik.HAUPTREIHE_MASSE))
    assert masse(6.3, 1.35) == pytest.approx(tabelle) and abs(tabelle / ks - 1) > 0.05
    assert masse(6.5, 1.25) == pytest.approx(float(np.interp(6.5, physik.HAUPTREIHE_M_G, physik.HAUPTREIHE_MASSE)))


# ---------------------------------------------------------------- Populationen (scipy + Tabelle der Veröffentlichung)
def test_populationen_mit_scipy_nachgerechnet():
    from scipy.stats import multivariate_normal
    # X, σU, σV, σW, U_asym, V_asym – abgeschrieben aus Bensby et al. (2014), Tab. A.1 (arXiv:1309.2631), nicht aus dem Programm. Anlass: Bis zum
    # 16.12.2026 fehlte beim Hercules-Strom U = −40, und V war −48 statt −50; dieser Test hatte denselben Fehler
    bensby = {"duenne_scheibe": (0.85, 35, 20, 16, 0, -15), "dicke_scheibe": (0.09, 67, 38, 35, 0, -46),
              "halo": (0.0015, 160, 90, 90, 0, -220), "hercules_strom": (0.06, 26, 9, 17, -40, -50)}
    rng = np.random.default_rng(4)
    uvw = rng.normal([-20, -60, 0], [80, 80, 50], (40, 3))
    dichte = {n: x * multivariate_normal([u, v, 0], np.diag([su**2, sv**2, sw**2])).pdf(uvw) for n, (x, su, sv, sw, u, v) in bensby.items()}
    ist = physik.populations_wahrscheinlichkeit(*uvw.T)
    assert set(ist) == set(bensby)
    for n in bensby:
        assert ist[n] == pytest.approx(dichte[n] / sum(dichte.values()), rel=1e-9), n


# ---------------------------------------------------------------- Ziehungen
def test_gezogene_orte_liegen_auf_der_blickrichtung():
    """Galaktische Richtung und Entfernung müssen zum gezogenen Ort führen – verglichen mit galaktisch_kartesisch."""
    l, b = np.array([30.0, 250.0]), np.array([10.0, -65.0])
    richtung = np.column_stack(physik.galaktisch_kartesisch(l, b, np.ones(2)))
    d = np.array([[40.0, 55.0, 70.0], [120.0, 150.0, 900.0]])
    null = np.zeros((2, 3))
    pos, _ = physik.bewegung_aus_ziehungen([10.0, 20.0], [5.0, -5.0], richtung, {"d_pc": d, "pmra": null, "pmdec": null, "rv": null})
    for i in range(2):
        for j in range(3):
            assert pos[i, j] == pytest.approx(physik.galaktisch_kartesisch(l[i], b[i], d[i, j]))


def test_ohne_gueltige_ziehung_keine_wahrscheinlichkeit():
    """Fehlt die Entfernung, ist die Antwort „unbekannt“ – nicht „0 %“."""
    def stern(**w):
        return {"ra": 10.0, "dec": 5.0, "parallax": 20.0, "parallax_error": 0.05, "pmra": 30.0, "pmdec": -10.0, "pmra_error": 0.05, "pmdec_error": 0.05,
                "radial_velocity": 5.0, "rv_fehler": 0.2, "distanz_pc": 50.0, "distanz_lo": 49.9, "distanz_hi": 50.1, "distanz_quelle": "parallaxe", **w}
    richtung = np.array(physik.galaktisch_kartesisch(30.0, 10.0, 1.0), float)
    gut, ohne = stern(), stern(distanz_quelle="bailer_jones", distanz_pc=np.nan)
    nachbarn = {k: np.array([gut[k], ohne[k]], dtype=object if isinstance(gut[k], str) else float) for k in gut}
    p = physik.mitbewegung_wahrscheinlichkeit({**gut, "richtung": richtung, "rv_bekannt": True},
                                              {**nachbarn, "richtung": np.vstack([richtung] * 2), "rv_bekannt": np.array([True, True])}, 3.0, 50)
    assert p[0] > 0.95 and np.isnan(p[1])


# ---------------------------------------------------------------- Fehlende Werte
def test_staub_und_diagramm_ohne_vollstaendige_werte():
    karte = {"nside": 1, "grenzen": np.array([50.0, 100.0]), "kumuliert": np.full((2, 12), 0.3)}
    e = physik.staub_entlang(karte, [10.0, np.nan, 10.0, 10.0, 10.0], [5.0, 5.0, np.nan, 5.0, 5.0], [75.0, 75.0, 75.0, np.nan, -1.0])
    assert e[0] == pytest.approx(0.3) and np.isnan(e[1:]).all()
    n = diagramm.nachbarn_im_diagramm([1.0, 1.0, 1.0, np.nan], [5.0, 5.0, np.nan, 5.0], 0.1, 0.3)
    assert n.tolist() == [1, 1, -1, -1]


# ---------------------------------------------------------------- Verträge: welche Werte dürfen fehlen?
NIE_LEER = {"KACHEL_ROH": ["ra", "dec", "l", "b"], "KACHEL": ["schicht", "distanz_pc", "x", "y", "z", "zufall"], "DETEKTOR_EINGANG": [],
            "DETEKTOR_ERGEBNIS": [], "FLAGS": []}


@pytest.mark.parametrize("name, spalte", [(v, s) for v, spalten in NIE_LEER.items() for s in spalten])
def test_pflichtwerte_duerfen_nicht_fehlen(name, spalte):
    vertrag = getattr(vertraege, name)
    werte = {"source_id": np.array([1, 2], "int64"), "schicht": ["nah", "nah"], "distanz_pc": [5.0, 5.0], "x": [3.0, 3.0], "y": [4.0, 4.0], "z": [0.0, 0.0],
             "zufall": [0.1, 0.2], "ra": [1.0, 2.0], "dec": [1.0, 2.0], "l": [1.0, 2.0], "b": [1.0, 2.0], **{s: [np.nan, np.nan] for s in vertraege._GEMESSEN}}
    df = pd.DataFrame(werte)
    vertrag.pruefe(df)                                                     # Gemessenes darf fehlen …
    df.loc[1, spalte] = None
    with pytest.raises(vertraege.VertragsFehler, match=f"{spalte} "):
        vertrag.pruefe(df)                                                 # … Ort und Herkunft nicht


@pytest.mark.parametrize("name, ohne", [("KACHEL_ROH", "source_id"), ("KACHEL", "source_id"), ("DETEKTOR_EINGANG", "source_id"),
                                        ("DETEKTOR_EINGANG", "ist_weisser_zwerg"), ("DETEKTOR_ERGEBNIS", "source_id"), ("FLAGS", "source_id"), ("FLAGS", "flags")])
def test_nummern_und_ja_nein_werte_duerfen_nicht_fehlen(name, ohne):
    """Auch pandas-Typen mit Lücken (Int64, boolean) – dort ist der Typ richtig, der Wert aber leer."""
    vertrag = getattr(vertraege, name)
    spalte = pd.array([1, None], dtype="Int64") if ohne != "ist_weisser_zwerg" else pd.array([True, None], dtype="boolean")
    grund = vertraege._spalte_verletzt(pd.Series(spalte), vertrag.pflicht[ohne])
    assert grund is not None and "leere Werte" in grund


def test_adresse_aus_der_konfiguration_ohne_ruecksicht_auf_gross_und_klein():
    assert "mein-rechner" in schutz.Herkunftsschutz(None, "Mein-Rechner").erlaubt      # type: ignore[arg-type]


# ---------------------------------------------------------------- Farbgüte, Messfehler, Staub
def test_farbguete_mit_den_veroeffentlichten_koeffizienten():
    """Riello et al. 2021 (A&A 649, A3), Tab. 2 und Gl. 18. An den Nahtstellen 0,5 und 4,0 schließen die Stücke fast aneinander an."""
    stuecke = [((-0.8, 0.0, 0.49), [0.032277, 0.033772, 1.154360]), ((0.5, 1.0, 2.5, 3.99), [-0.005879, 0.049255, 0.011464, 1.162004]),
               ((4.0, 5.5), [0.140537, 1.057572])]
    for farben, koeffizienten in stuecke:
        for x in farben:
            c, _ = physik.farbguete_c_stern([np.polyval(koeffizienten, x) + 0.3], [x], [15.0])
            assert c[0] == pytest.approx(0.3, abs=1e-12), x
    sigma = physik.farbguete_c_stern([1.2] * 3, [1.0] * 3, [10.0, 15.0, 19.0])[1]
    assert sigma == pytest.approx([0.0059898 + 8.817481e-12 * g ** 7.618399 for g in (10.0, 15.0, 19.0)], rel=1e-12)
    for naht in (0.5, 4.0):
        links, rechts = (physik.farbguete_c_stern([1.2], [naht + d], [15.0])[0][0] for d in (-1e-9, 1e-9))
        assert abs(links - rechts) < 0.012


def test_fehler_des_verdunkelungs_tests_durch_nachwuerfeln():
    """Wie stark streut der Abstand zur Hauptreihe wirklich, wenn man Parallaxe und BP-/RP-Fluss innerhalb ihrer Fehler würfelt?"""
    from scanner.detektoren.hr_sonderlinge import verdunkelung
    from scanner.konfiguration import lade_konfiguration
    k = {**lade_konfiguration("config.toml")["hr_diagramm"], "sonne_pekuliar_kms": (11.1, 12.24, 7.25),
         "modell_sigma_mag": 0.0}                                                # gewürfelt werden nur die Messfehler
    rng, n = np.random.default_rng(2), 40_000

    def stern(plx, snr_bp, snr_rp, plx_fehler, wuerfeln):
        m = n if wuerfeln else 1
        eins = np.ones(m)
        z = rng.standard_normal((3, m)) if wuerfeln else np.zeros((3, 1))
        p = plx + plx_fehler * z[0]
        farbe = 1.5 - 2.5 * np.log10((1 + z[1] / snr_bp) / (1 + z[2] / snr_rp))
        hell = 12.0 + 5 * np.log10(p / plx)                                 # M_G = G + 5 log10(ϖ) − 10
        return pd.DataFrame({"bp_rp0": farbe, "abs_g0": hell, "parallax": p, "parallax_error": plx_fehler * eins, "vx": 0 * eins, "vy": 0 * eins, "vz": 0 * eins,
                             "x": 50 * eins, "y": 0 * eins, "z": 0 * eins, "radial_velocity": 0 * eins, "ist_weisser_zwerg": False,
                             "phot_bp_mean_flux_over_error": snr_bp * eins, "phot_rp_mean_flux_over_error": snr_rp * eins})
    for werte in ((20.0, 1e6, 1e6, 0.4), (20.0, 40.0, 1e6, 1e-4), (20.0, 1e6, 60.0, 1e-4), (20.0, 40.0, 60.0, 0.4)):
        einzeln = verdunkelung(stern(*werte, False), k).iloc[0]
        gestreut = verdunkelung(stern(*werte, True), k)["unter_hauptreihe_mag"]
        assert einzeln["unter_hauptreihe_mag"] / einzeln["verdunkelt_sigma"] == pytest.approx(gestreut.std(), rel=0.04), werte


def test_planck_und_staubkurve():
    lam = np.linspace(200.0, 3000.0, 280_001)
    for t in (3000.0, 5772.0, 9000.0):
        assert lam[extinktion.planck(lam, t).argmax()] == pytest.approx(2.897771955e6 / t, rel=1e-4)          # Wiensches Verschiebungsgesetz
        fluss = np.trapezoid(extinktion.planck(np.geomspace(20, 2e6, 400_001), t), np.geomspace(20, 2e6, 400_001))
        assert fluss / t ** 4 == pytest.approx(np.trapezoid(extinktion.planck(np.geomspace(20, 2e6, 400_001), 5000.0), np.geomspace(20, 2e6, 400_001)) / 5000.0 ** 4, rel=1e-5)
    # Kurve k = 1 + 500/λ: unterhalb ihres Anfangs in 1/λ genau fortgesetzt
    stuetzen = np.array([400.0, 420.0, 700.0, 1100.0])
    kurve = np.column_stack([stuetzen, 1 + 500 / stuetzen])
    assert extinktion.kurve_bei(np.array([330.0, 400.0, 1100.0]), kurve) == pytest.approx([1 + 500 / 330, 2.25, 1 + 500 / 1100])
    # Grauer Staub (überall gleich): A/E ist dieser Wert, egal welcher Filter, welches Spektrum, wie viel Staub
    band = np.linspace(400.0, 900.0, 501)
    grau = np.array([[300.0, 2.2], [1200.0, 2.2]])
    for e in (0.01, 0.5, 2.0):
        assert extinktion.band_koeffizient(band, np.exp(-((band - 600) / 80) ** 2), grau, extinktion.planck(band, 4000.0), e) == pytest.approx(2.2, rel=1e-9)
    # Zwei schmale Filter: Farbe = Verhältnis der Photonenzahlen (F_λ · λ)
    schmal = {b: (np.array([m - 1.0, m, m + 1.0]), np.array([0.0, 1.0, 0.0])) for b, m in (("BP", 500.0), ("RP", 800.0))}
    assert extinktion.synthetische_farbe(schmal, lambda nm: nm ** 2) == pytest.approx(-2.5 * np.log10(500.0 ** 3 / 800.0 ** 3), rel=1e-9)


def test_erwartete_fehlalarme_der_schnelllaeufer_sind_die_summe_der_zweifel():
    from scanner import detektoren
    from scanner.demo_daten import erzeuge_demo_daten
    from scanner.konfiguration import lade_konfiguration
    k = lade_konfiguration("config.toml")
    df = erzeuge_demo_daten(60.0, dichte_pro_pc3=0.004, seed=5)
    rng = np.random.default_rng(3)
    df = df.assign(parallax_error=df["parallax"] / df["parallax_over_error"], pmra_error=0.3, pmdec_error=0.3)
    wahl = rng.choice(len(df), 300, replace=False)                          # 300 Sterne dicht an der Schwelle: dort gibt es echte Zweifel
    d = detektoren.bereite_vor(df, k["hr_diagramm"], konfig_v=k["geschwindigkeit"])
    faktor = np.ones(len(d)); faktor[wahl] = rng.uniform(195, 215, 300) / d["v_tan_kms"].to_numpy()[wahl]
    df["pmra"], df["pmdec"] = df["pmra"] * faktor, df["pmdec"] * faktor
    df["parallax_error"] = df["parallax"] * 0.03
    t = detektoren.finde_schnelllaeufer(detektoren.bereite_vor(df, k["hr_diagramm"], konfig_v=k["geschwindigkeit"]), k["geschwindigkeit"])
    zweifel = (1 - t["p_schnell"]).sum()
    assert len(t) > 100 and zweifel > 5 and t.attrs["fehlalarme"]["erwartet"] == pytest.approx(zweifel, abs=0.06)
