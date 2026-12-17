"""DR4-Kachel in Schritten laden (scanner/kachel_dr4.py) – mit simuliertem Archiv."""

from pathlib import Path

import numpy as np
import pandas as pd
import pytest

from scanner import infrarot_abgleich, kachel_dr4
from scanner.katalog import KATALOG_SPALTEN, bereite_kachel_auf
from scanner.konfiguration import lade_konfiguration

PROJEKT = Path(__file__).resolve().parent.parent
K = lade_konfiguration(PROJEKT / "konfiguration" / "config.toml")
DR4 = lade_konfiguration(PROJEKT / "konfiguration" / "config.toml")["abfrage"]
NAH = next(s for s in K["galaxis"]["schichten"] if s.get("mit_wise"))
BASIS = 5404333000000000000                     # 19 Stellen: Rundung über Kommazahlen würde auffallen


def sterne(nummern, **werte):
    n = len(nummern)
    return pd.DataFrame({"source_id": np.array(nummern, dtype=np.int64), "ra": 10.0, "dec": 5.0, "l": 100.0, "b": 20.0, "parallax": 10.0,
                         "parallax_error": 0.02, "parallax_over_error": 500.0, "pmra": 1.0, "pmdec": 1.0, "radial_velocity": np.nan,
                         "phot_g_mean_mag": 12.0, "bp_rp": 1.0, "ruwe": 1.0, "astrometry_origin": ["all_source_astrometry"] * n, **werte})


def irsa(adql, hochladen):
    """Infrarotarchiv: Stern Nr. 0 (…1) und Nr. 1 (…2) teilen sich eine WISE-Quelle; Nr. 3 (…9) hat nur 2MASS."""
    assert "TAP_UPLOAD.my_table" in adql
    if "allwise" in adql:
        return pd.DataFrame({"nr": [0, 1, 1], "designation": ["W1", "W1", "fern"], "ra": [10.0, 10.0, 10.0], "dec": [5.0, 5.0, 5.0 + 2.5 / 3600],
                             "w1mpro": [8.0, 8.0, 1.0], "w3mpro": [7.9, 7.9, 1.0], "ph_qual": ["AAAU"] * 3, "ext_flg": [0, 0, 0]}).reindex(columns=["nr", "designation", "ra", "dec", *infrarot_abgleich.WISE_SPALTEN])
    return pd.DataFrame({"nr": [3], "designation": ["T1"], "ra": [10.0], "dec": [5.0], "k_m": [7.0], "ph_qual": ["AAA"], "prox": [20.0],
                         "jdate": [2451545.0]}).reindex(columns=["nr", "designation", "ra", "dec", "jdate", *infrarot_abgleich.TMASS_SPALTEN])


class Archiv:
    """Antwortet je nach abgefragter Tabelle."""
    def __call__(self, adql):
        if "g.parallax IS NULL" in adql:
            if "nss_acceleration_astro" in adql:
                assert "o.parallax > 4.0" in adql and "o.parallax / o.parallax_error > 10" in adql and "o.pmra" in adql
                return sterne([BASIS + 9], ruwe=np.nan, astrometry_origin="nss_acceleration_astro").assign(nss_signifikanz=30.0)
            return sterne([]).assign(nss_signifikanz=1.0)
        if "dr3_neighbourhood" in adql:
            return pd.DataFrame({"source_id": [BASIS + 1, BASIS + 1, BASIS + 2, BASIS + 9], "dr3_source_id": [BASIS + 7, BASIS + 101, BASIS + 102, BASIS + 109],
                                 "dr3_abstand": [5.0, 0.1, 0.1, 0.1]})
        if "nss_masses" in adql:
            return pd.DataFrame({"source_id": [BASIS + 2, BASIS + 2], "m1": [1.0, 1.0], "m2": [0.2, np.nan], "m2_lo": [0.1, 1.5], "m2_hi": [0.3, np.nan],
                                 "begleiter_licht": [0.0, 0.0], "masse_methode": ["ORBITAL_M1", "SB1_M1"]})
        if "nss_two_body_orbit" in adql:
            return pd.DataFrame({"source_id": [BASIS + 2, BASIS + 2], "nss_typ": ["OrbitalPoorlyConstrained", "Orbital"], "nss_periode": [9.0, 400.0],
                                 "nss_signifikanz": [99.0, 20.0], "nss_gof": [1.0, 1.0], "nss_exzentrizitaet": [0.1, 0.3]})
        if "nss_acceleration_astro" in adql:
            return pd.DataFrame({"source_id": [BASIS + 9], "nss_typ": ["Acceleration7"], "acceleration_ra": [3.0], "acceleration_dec": [4.0],
                                 "nss_signifikanz": [30.0], "nss_gof": [1.0]})
        return sterne([BASIS + 1, BASIS + 2, BASIS + 3])


def test_kachel_wird_richtig_zusammengesetzt():
    roh = kachel_dr4.lade(NAH, DR4, 1, 2, Archiv(), irsa)
    df = bereite_kachel_auf(roh, NAH, 8178.0).set_index("source_id")
    assert sorted(df.index) == [BASIS + 1, BASIS + 2, BASIS + 3, BASIS + 9]           # 9: nur aus der Doppelstern-Tabelle
    assert df.loc[BASIS + 1, "dr3_source_id"] == BASIS + 101                            # der nächste Partner, exakt
    assert df["w3mpro"].to_dict() == pytest.approx({BASIS + 1: 7.9, BASIS + 2: 7.9, BASIS + 3: np.nan, BASIS + 9: np.nan}, nan_ok=True)
    assert df.loc[[BASIS + 1, BASIS + 2], "wise_mates"].tolist() == [1, 1]              # dieselbe WISE-Quelle -> verschmolzen
    assert df.loc[BASIS + 9, "ks_m"] == 7.0 and df.loc[BASIS + 9, "nss_beschleunigung"] == 5.0
    assert df.loc[BASIS + 2, "nss_typ"] == "Orbital" and df.loc[BASIS + 2, "nss_periode"] == 400.0      # gute Bahn vor schlechter
    assert df.loc[BASIS + 2, "m2_lo"] == 1.5 and df.loc[BASIS + 2, "masse_methode"] == "SB1_M1"          # schwerster Begleiter
    assert df.loc[BASIS + 3, "nss_typ"] is pd.NA and pd.isna(df.loc[BASIS + 3, "dr3_source_id"])
    assert {*kachel_dr4.NSS_SPALTEN, *infrarot_abgleich.ERGEBNIS} <= set(KATALOG_SPALTEN)


def test_alte_nummern_fehlen_kachel_bleibt():
    class OhneBruecke(Archiv):
        def __call__(self, adql):
            if "dr3_neighbourhood" in adql:
                raise RuntimeError("Datenbank überlastet")
            return super().__call__(adql)
    df = bereite_kachel_auf(kachel_dr4.lade(NAH, DR4, 1, 2, OhneBruecke(), irsa), NAH, 8178.0)
    assert len(df) == 4 and df["dr3_source_id"].isna().all() and df["w3mpro"].notna().sum() == 2


def test_ohne_doppelsterne_und_ohne_infrarot():
    class Leer(Archiv):
        def __call__(self, adql):
            antwort = super().__call__(adql)
            return antwort if "FROM gaiadr4.gaia_source AS g\nWHERE" in adql else antwort.iloc[:0]
    df = kachel_dr4.lade(NAH, DR4, 1, 2, Leer(), lambda q, hochladen: irsa(q, hochladen).iloc[:0])
    assert len(df) == 3 and df["nss_typ"].isna().all() and df["w3mpro"].isna().all()
    assert len(bereite_kachel_auf(df, NAH, 8178.0)) == 3


def test_schneller_stern_wird_am_alten_ort_gesucht():
    """Ein Stern mit 1″/Jahr stand 2010 rund 7″ und 2000 rund 17″ woanders – ohne Rückrechnung fände man nichts."""
    s = sterne([1], pmra=0.0, pmdec=1000.0)
    _, dec = infrarot_abgleich.ort_im_jahr(s, infrarot_abgleich.WISE_EPOCHE, 2017.5)
    assert (5.0 - dec[0]) * 3600 == pytest.approx(6.941, abs=0.01)
    quelle = pd.DataFrame({"nr": [0], "designation": ["x"], "ra": [10.0], "dec": [dec[0]], "w3mpro": [5.0]})
    z = infrarot_abgleich.ordne_zu(s, quelle.reindex(columns=[*quelle.columns, *infrarot_abgleich.WISE_SPALTEN]).loc[:, lambda d: ~d.columns.duplicated()],
                                   "wise", 2017.5, 1.5)
    assert z["abstand"].iloc[0] < 0.01
    assert infrarot_abgleich.ordne_zu(s, quelle.assign(dec=5.0).reindex(columns=["nr", "designation", "ra", "dec", *infrarot_abgleich.WISE_SPALTEN]),
                                      "wise", 2017.5, 1.5).empty
    ra, _ = infrarot_abgleich.ort_im_jahr(pd.DataFrame({"ra": [10.0], "dec": [60.0], "pmra": [1000.0], "pmdec": [0.0]}), 2016.5, 2017.5)
    assert (10.0 - ra[0]) * 3600 == pytest.approx(2.0)                                # pmra enthält cos(dec)


def test_infrarotquelle_zaehlt_am_aufnahmetag():
    """Stern mit 10″/Jahr: WISE hat ihn 0,4 Jahre vor der mittleren Epoche aufgenommen, 2MASS 2 Jahre vor der Suchmitte. Mit festen
    Zeitpunkten lag die eigene Quelle 4″ daneben (verworfen) bzw. außerhalb des festen Suchradius von 3″ (nie gefunden)."""
    s = sterne([1], pmra=0.0, pmdec=10_000.0)
    for katalog, jahr, spalten in (("wise", 2010.16, infrarot_abgleich.WISE_SPALTEN), ("tmass", 1997.5, infrarot_abgleich.TMASS_SPALTEN)):
        ra, dec = infrarot_abgleich.ort_im_jahr(s, jahr, 2017.5)
        jd = 2451545.0 + (jahr - 2000.0) * 365.25
        quelle = pd.DataFrame({"nr": [0], "designation": ["x"], "ra": ra, "dec": dec, **{x: [1.0] for x in spalten}, "jdate": [jd], "w1mjdmean": [jd - 2400000.5]})
        z = infrarot_abgleich.ordne_zu(s, quelle, katalog, 2017.5, 1.5)
        assert len(z) == 1 and z["abstand"].iloc[0] < 0.01
        suche = infrarot_abgleich.suchliste(s, katalog, 2017.5)
        assert abs(suche["dec_g"][0] - dec[0]) < suche["radius"][0]          # die Suche reicht bis dorthin
        assert katalog == "wise" or abs(suche["dec_g"][0] - dec[0]) * 3600 > 15


def test_alte_dr4_kacheln_werden_ersetzt_und_dr3_bleibt_beim_alten_weg(tmp_path):
    from tests.test_galaxis import konfig_mit_tmp
    from webapp.galaxis import GalaxisDienst
    g = GalaxisDienst(lade_konfiguration(konfig_mit_tmp(tmp_path, kachel_stufe=0)))
    voll = bereite_kachel_auf(sterne([1, 2]), NAH, 8178.0)
    g.kataloge["dr4"].speichere_kachel("nah", 3, voll.drop(columns="nss_typ"))
    g.kataloge["dr4"].speichere_kachel("nah", 4, voll)
    assert g._unvollstaendig("dr4", NAH) == {3} and g._unvollstaendig("dr3", NAH) == set()
    assert g._in_schritten("dr4", NAH) and not g._in_schritten("dr3", NAH) and g._nachtraege("dr4") == []


def test_zu_langsame_schritte_werden_geteilt_andere_fehler_nicht():
    bereiche = []

    class Langsam(Archiv):
        def __call__(self, adql):
            if "nss_masses" in adql:
                von, bis = (int(x) for x in adql.split("BETWEEN ")[1].split(" AND "))
                bereiche.append((von, bis))
                if bis - von > 25:
                    raise RuntimeError("Maximum execution time (60 s) reached. Job aborted.")
                return super().__call__(adql) if von == 0 else super().__call__(adql).iloc[:0]
            return super().__call__(adql)
    df = kachel_dr4.lade(NAH, DR4, 0, 99, Langsam(), irsa).set_index("source_id")
    assert bereiche == [(0, 99), (0, 49), (0, 24), (25, 49), (50, 99), (50, 74), (75, 99)] and df.loc[BASIS + 2, "m2_lo"] == 1.5

    def kaputt(adql):
        raise RuntimeError("Unknown column")
    with pytest.raises(RuntimeError, match="Unknown"):
        kachel_dr4.lade(NAH, DR4, 1, 2, kaputt, irsa)


def test_naher_infrarot_nachbar_gilt_als_verschmolzen():
    from scanner import detektoren
    df = pd.DataFrame({"ir_nachbar_abstand": [3.0, 15.0, np.nan], "wise_mates": [0, 0, np.nan], "wise_abstand": 0.1, "ext_flag": 0})
    assert detektoren.wise_verschmolzen(df, K["infrarot"]).tolist() == [True, False, False]


def test_wackeln_wird_nur_der_richtigen_bahn_zugeordnet():
    """Nachtrag für Kacheln von früher: Ein Stern kann zwei Bahnen haben; die Größe muss zu der Bahn gehören, die in der Kachel steht."""
    def archiv(adql):
        if "nss_two_body_orbit" in adql:
            assert "o.semi_major_axis AS nss_a0_mas" in adql
            return pd.DataFrame({"source_id": [BASIS + 1, BASIS + 1, BASIS + 2], "nss_periode": [9.0, 400.0, 77.0], "nss_a0_mas": [0.1, 2.5, 3.0]})
        assert "g.astrometric_excess_noise" in adql and "(g.parallax > 4.0" in adql
        return pd.DataFrame({"source_id": [BASIS + 3, BASIS + 1], "astrometric_excess_noise": [0.3, 0.8]})
    kachel = pd.DataFrame({"source_id": [BASIS + 1, BASIS + 2, BASIS + 3], "nss_periode": [400.0, 78.0, np.nan]})
    t = kachel_dr4.lade_wackeln(NAH, DR4, 1, 2, kachel, archiv).set_index("source_id")
    assert t["nss_a0_mas"].tolist() == pytest.approx([2.5, np.nan, np.nan], nan_ok=True)
    assert t["astrometric_excess_noise"].tolist() == pytest.approx([0.8, np.nan, 0.3], nan_ok=True)
