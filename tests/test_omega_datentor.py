"""Datentor und fester Datenstand von Omega, mit künstlichen Sternen (keine echten Daten nötig)."""

import json
import os
import stat

import numpy as np
import pandas as pd
import pytest

from omega import datenstand, datentor
from omega.datenstand import DatenstandFehler
from omega.datentor import Datentor, Gesperrt

DR3 = 10 ** 9            # künstliche DR3-Nummer = DR4-Nummer + DR3


def _sterne() -> pd.DataFrame:
    """Je Zeile: Nummer, Verwandtschaft (gruppe), Teil von Argus 1.0, Rolle in rollen.parquet (None = nicht darin)."""
    z = []
    for i in range(1000):                                   # 500 Trainings-Verwandtschaften mit je zwei Sternen
        z.append((1000 + i, 1000 + i // 2 * 2, i % 3, "training"))
    z += [(301, 301, 0, "holdout_kern"), (302, 302, 1, "holdout_zusatz"),
          (601, 301, 0, "training"),                       # verwandt mit einem Holdout-Stern, aber falsch als Training geführt
          (401, 401, 5, None), (402, 401, 6, None),        # Schlussstern von Argus 1.0 und sein Verwandter
          (501, 501, 3, "entwicklung"), (502, 502, 3, "eichung"), (503, 503, 4, "vergleich")]
    return pd.DataFrame(z, columns=["source_id", "gruppe", "teil", "rolle"])


def _quellen(tmp_path):
    s = _sterne()
    daten, holdout = tmp_path / "daten", tmp_path / "holdout"
    for o in (daten / "argus1", daten / "katalog_dr4" / "nah", daten / "katalog" / "nah", holdout):
        o.mkdir(parents=True)
    s[["source_id", "gruppe", "teil"]].assign(los=0).to_parquet(daten / "argus1" / "sterne.parquet", index=False)
    np.save(daten / "argus1" / "m_alle.npy", np.arange(len(s) * 2, dtype=np.float32).reshape(len(s), 2))
    for n in ("f_alle", "teil", "gruppe"):
        np.save(daten / "argus1" / f"{n}.npy", np.zeros(len(s)))
    for n in ("plan.json", "aufteilung.json"):
        (daten / "argus1" / n).write_text("{}", encoding="utf-8")
    r = s[s["rolle"].notna()]
    anker = r.groupby("gruppe")["source_id"].transform("min")
    r.assign(verwandtschaft=anker, sterngruppe_argus1=r["teil"])[["source_id", "verwandtschaft", "sterngruppe_argus1", "rolle"]].to_parquet(holdout / "rollen.parquet", index=False)
    r[r["rolle"].str.startswith("holdout")][["source_id"]].to_parquet(holdout / "holdout.parquet", index=False)
    (holdout / "holdout.json").write_text("{}", encoding="utf-8")
    kat = pd.DataFrame({"source_id": s["source_id"], "dr3_source_id": s["source_id"] + DR3, "phot_g_mean_mag": 10.0 + np.arange(len(s)) / 1000,
                        "teff": 5000.0, "nss_typ": None})
    kat.iloc[: len(s) // 2].to_parquet(daten / "katalog_dr4" / "nah" / "kachel_00000.parquet", index=False)
    kat.iloc[len(s) // 2:].to_parquet(daten / "katalog_dr4" / "nah" / "kachel_00001.parquet", index=False)
    dr3 = kat.assign(source_id=kat["dr3_source_id"]).drop(columns="dr3_source_id")
    pd.concat([dr3, pd.DataFrame({"source_id": [777], "phot_g_mean_mag": [12.0]})]).to_parquet(daten / "katalog" / "nah" / "kachel_00000.parquet", index=False)
    return daten, holdout


@pytest.fixture
def stand(tmp_path, monkeypatch):
    daten, holdout = _quellen(tmp_path)
    monkeypatch.setattr(datenstand, "HOLDOUT_SHA256", datenstand.pruefsumme(holdout / "holdout.parquet"))
    monkeypatch.setattr(datenstand, "ROLLEN_SHA256", datenstand.pruefsumme(holdout / "rollen.parquet"))
    ziel = tmp_path / "omega" / "stand_1"
    datenstand.einfrieren(daten, holdout, ziel)
    return ziel


def _beschreibbar(datei):
    os.chmod(datei, stat.S_IREAD | stat.S_IWRITE)


# ---------------------------------------------------------------- Datenstand
def test_einfrieren_schreibgeschuetzt_und_vollstaendig(stand):
    m = datenstand.lies_manifest(stand)
    assert m["anzahl"] == {"argus1": 7, "holdout": 3, "dr4": 2, "dr3": 1}
    assert not os.access(stand / "dr4" / "kachel_00000.parquet", os.W_OK)
    assert datenstand.pruefen(stand) == []


def test_einfrieren_nur_einmal(stand, tmp_path):
    with pytest.raises(DatenstandFehler, match="schon"):
        datenstand.einfrieren(tmp_path / "daten", tmp_path / "holdout", stand)


def test_einfrieren_mit_falschem_holdout(tmp_path):
    daten, holdout = _quellen(tmp_path)        # echte Prüfsummen, künstliche Dateien
    with pytest.raises(DatenstandFehler, match="festgeschriebenen"):
        datenstand.einfrieren(daten, holdout, tmp_path / "x")


def test_ergaenzen(stand, tmp_path):
    vorher = datenstand.lies_manifest(stand)["dateien"]
    liste = {"argus1/extra.npy": ("daten", "argus1/f_alle.npy")}
    m = datenstand.ergaenzen("probe", tmp_path / "daten", tmp_path / "holdout", stand, liste)
    assert {k: v for k, v in m["dateien"].items() if k in vorher} == vorher and "argus1/extra.npy" in m["dateien"]
    assert datenstand.pruefen(stand) == [] and not os.access(stand / "argus1" / "extra.npy", os.W_OK)
    with pytest.raises(DatenstandFehler, match="schon"):
        datenstand.ergaenzen("probe", tmp_path / "daten", tmp_path / "holdout", stand, liste)
    with pytest.raises(DatenstandFehler, match="schon im Stand"):        # bestehende Dateien werden nie ersetzt
        datenstand.ergaenzen("zweite", tmp_path / "daten", tmp_path / "holdout", stand, liste)


def _gruppendateien(stand, tmp_path, zeilen):
    np.save(tmp_path / "daten" / "argus1" / "zeilen_g0.npy", zeilen)
    np.save(tmp_path / "daten" / "argus1" / "p_g0_team_wahrsch.npy", np.arange(len(zeilen), dtype=float))
    liste = {f"argus1/{n}": ("daten", f"argus1/{n}") for n in ("zeilen_g0.npy", "p_g0_team_wahrsch.npy")}
    datenstand.ergaenzen("gruppe0", tmp_path / "daten", tmp_path / "holdout", stand, liste)


def test_gruppenwerte_nur_offene_sterne(stand, tmp_path):
    s = pd.read_parquet(stand / "argus1" / "sterne.parquet")
    zeilen = np.flatnonzero(s["teil"].to_numpy() == 0)                  # enthält den Holdout-Stern 301 und Stern 601
    _gruppendateien(stand, tmp_path, zeilen)
    tor = Datentor(stand)
    pos, z = tor.zeilen_der_gruppe(0, "training")
    assert set(tor.rolle(s["source_id"].to_numpy()[z])) == {"training"} and len(pos) > 0
    werte = tor.lade_gruppenwerte("argus1/p_g0_team_wahrsch.npy", 0, pos)
    assert np.array_equal(werte, pos.astype(float))
    gesperrt = int(np.flatnonzero(s["source_id"].to_numpy()[zeilen] == 301)[0])
    with pytest.raises(Gesperrt):
        tor.lade_gruppenwerte("argus1/p_g0_team_wahrsch.npy", 0, [gesperrt])
    with pytest.raises(Gesperrt):
        tor.lade_gruppenwerte("argus1/p_g0_team_wahrsch.npy", 1, pos)    # falsche Gruppe
    with pytest.raises(Gesperrt):
        tor.datei("argus1/m_alle.npy")
    assert tor.datei("argus1/plan.json").exists()


def test_gruppendatei_mit_fremden_sternen(stand, tmp_path):
    s = pd.read_parquet(stand / "argus1" / "sterne.parquet")
    _gruppendateien(stand, tmp_path, np.flatnonzero(s["teil"].to_numpy() <= 1))
    with pytest.raises(Gesperrt, match="anderer Gruppen"):
        Datentor(stand).zeilen_der_gruppe(0, "training")


def test_pruefen_meldet_veraenderung(stand):
    datei = stand / "dr3" / "kachel_00000.parquet"
    _beschreibbar(datei)
    datei.write_bytes(datei.read_bytes() + b"x")
    assert datenstand.pruefen(stand) == ["dr3/kachel_00000.parquet"]


# ---------------------------------------------------------------- Rollen
def test_rollen_und_explorationsprobe(stand):
    tor = Datentor(stand)
    a = tor.anzahlen()
    assert a["holdout_kern"] == 1 and a["holdout_zusatz"] == 1 and a["argus1_schluss"] == 1 and a["argus1_verwandt"] == 1
    assert a["unbekannt"] == 1 and tor.nachgezogen == 1                 # Stern 601 wird über seinen Verwandten gesperrt
    assert 0.05 < a["exploration"] / (a["training"] + a["exploration"]) < 0.15
    r = tor.rollen.set_index("source_id")["rolle"]
    paare = r[r.index >= 1000].groupby((r[r.index >= 1000].index - 1000) // 2).nunique()
    assert (paare == 1).all()                                           # ganze Verwandtschaften
    assert len(np.intersect1d(tor.nummern("training"), tor.nummern("exploration"))) == 0


def test_offene_rolle_laden_protokoll_wiederholbar(stand):
    tor = Datentor(stand)
    nr = tor.nummern("training")[:5]
    a = tor.lade(nr, ["phot_g_mean_mag"], "eingabe")
    b = tor.lade(nr[::-1], ["phot_g_mean_mag"], "eingabe")
    assert list(a["source_id"]) == sorted(nr) and a.equals(b)
    zeilen = [json.loads(z) for z in (stand.parent / "protokoll" / "protokoll.jsonl").read_text(encoding="utf-8").splitlines()]
    assert len(zeilen) == 2 and zeilen[0]["antwort_sha256"] == zeilen[1]["antwort_sha256"]
    assert {"zeit", "tor", "stand", "anfrage"} <= set(zeilen[0])
    gespeichert = pd.read_parquet(stand.parent / "protokoll" / "antworten" / f"{zeilen[0]['antwort_sha256']}.parquet")
    assert gespeichert.equals(a)


# ---------------------------------------------------------------- Negativtests
@pytest.mark.parametrize("nummer", [301, 302, 401, 402], ids=["kern", "zusatz", "schluss", "schluss_verwandt"])
def test_einzelner_gesperrter_stern(stand, nummer):
    tor = Datentor(stand)
    with pytest.raises(Gesperrt):
        tor.lade([*tor.nummern("training")[:3], nummer], ["phot_g_mean_mag"], "eingabe")


def test_verwandter_eines_holdout_sterns(stand):
    with pytest.raises(Gesperrt):
        Datentor(stand).lade([601], ["phot_g_mean_mag"], "eingabe")


def test_dr3_nummer(stand):
    tor = Datentor(stand)
    with pytest.raises(Gesperrt):
        tor.lade([301 + DR3], ["phot_g_mean_mag"], "eingabe", katalog="dr3")
    with pytest.raises(Gesperrt):                                       # DR3-Nummer als DR4-Nummer ausgegeben
        tor.lade([301 + DR3], ["phot_g_mean_mag"], "eingabe")
    with pytest.raises(Gesperrt):                                       # DR3-Stern ohne bekannten DR4-Partner
        tor.lade([777], ["phot_g_mean_mag"], "eingabe", katalog="dr3")
    ok = tor.lade([1000 + DR3], ["phot_g_mean_mag"], "eingabe", katalog="dr3")
    assert len(ok) == 1


def test_veraenderte_datei(stand):
    tor = Datentor(stand)
    datei = stand / "dr4" / "kachel_00001.parquet"
    _beschreibbar(datei)
    datei.write_bytes(datei.read_bytes() + b"x")
    with pytest.raises(DatenstandFehler, match="verändert"):
        tor.lade(tor.nummern("training")[:2], ["phot_g_mean_mag"], "eingabe")


def test_veraenderter_holdout(stand, monkeypatch):
    monkeypatch.setattr(datenstand, "HOLDOUT_SHA256", "0" * 64)
    with pytest.raises(DatenstandFehler):
        Datentor(stand)


def test_fehlende_datei(stand):
    datei = stand / "argus1" / "sterne.parquet"
    _beschreibbar(datei)
    datei.unlink()
    with pytest.raises(DatenstandFehler, match="fehlt"):
        Datentor(stand)


def test_fehlender_datenstand(tmp_path):
    with pytest.raises(DatenstandFehler):
        Datentor(tmp_path / "gibt_es_nicht")


def test_umgehung_ueber_zeilennummern(stand):
    tor = Datentor(stand)
    z = tor.zeilen("training")
    assert len(tor.lade_zeilen("argus1/m_alle.npy", z[:4])) == 4
    holdout_zeile = int(np.flatnonzero(pd.read_parquet(stand / "argus1" / "sterne.parquet")["source_id"] == 301)[0])
    for zeilen in ([holdout_zeile], [*z[:3], holdout_zeile], [10 ** 6], [-1]):
        with pytest.raises(Gesperrt):
            tor.lade_zeilen("argus1/m_alle.npy", zeilen)


def test_stern_in_einer_nachbarantwort(stand):
    tor = Datentor(stand)
    offen = tor.nummern("training")[:2]
    with pytest.raises(Gesperrt):
        tor.pruefe_antwort(pd.DataFrame({"source_id": [*offen, 301]}))
    with pytest.raises(Gesperrt):
        tor.pruefe_antwort(pd.DataFrame({"source_id": offen, "dr3_source_id": [offen[0] + DR3, 402 + DR3]}))
    with pytest.raises(Gesperrt):
        tor.pruefe_antwort(pd.DataFrame({"ra": [1.0]}))
    assert len(tor.pruefe_antwort(pd.DataFrame({"source_id": offen}))) == 2


def test_gesperrte_rolle_nicht_abrufbar(stand):
    tor = Datentor(stand)
    for r in datentor.GESPERRT:
        with pytest.raises(Gesperrt):
            tor.nummern(r)
        with pytest.raises(Gesperrt):
            tor.zeilen(r)


@pytest.mark.parametrize("spalte,zweck,erlaubt", [("phot_g_mean_mag", "eingabe", True), ("teff", "eingabe", False), ("teff", "zeuge", True),
                                                   ("nss_typ", "eingabe", False), ("nss_typ", "zeuge", False), ("nss_typ", "bewertung", True),
                                                   ("unbekannte_spalte", "bewertung", False)])
def test_klassen(stand, spalte, zweck, erlaubt):
    tor = Datentor(stand)
    nr = tor.nummern("training")[:2]
    if erlaubt:
        assert spalte in tor.lade(nr, [spalte], zweck)
    else:
        with pytest.raises(Gesperrt):
            tor.lade(nr, [spalte], zweck)


def test_jede_spalte_der_kacheln_hat_eine_klasse():
    """Die echten DR4-Kacheln haben diese Spalten (Stand 18.12.2026); kommt eine dazu, muss sie eingeordnet werden."""
    spalten = ("source_id schicht ra dec l b parallax parallax_error parallax_over_error pmra pmdec radial_velocity phot_g_mean_mag bp_rp ruwe "
               "w1mpro w2mpro w3mpro w4mpro ph_qual cc_flags j_m h_m ks_m tmass_ph_qual fidelity a_g e_bp_rp parallaxe_nullpunkt pmra_error "
               "pmdec_error radial_velocity_error pmra_pmdec_corr parallax_pmra_corr parallax_pmdec_corr w1mpro_error w3mpro_error w4mpro_error "
               "ks_msigcom phot_bp_rp_excess_factor astrometric_params_solved nu_eff_used_in_astrometry pseudocolour ecl_lat "
               "ipd_gof_harmonic_amplitude ipd_frac_multi_peak ipd_frac_odd_win phot_g_mean_flux_over_error phot_bp_mean_flux_over_error "
               "phot_rp_mean_flux_over_error visibility_periods_used ir_nachbar_abstand wise_mates wise_abstand ext_flag tentative_parallax_bias "
               "farbguete_c_stern astrometry_origin teff logg mh ap_origin nss_typ nss_periode nss_exzentrizitaet nss_signifikanz nss_gof "
               "nss_beschleunigung m1 m1_lo m1_hi m2 m2_lo m2_hi begleiter_licht masse_methode distanz_pc distanz_lo distanz_hi distanz_quelle "
               "x y z vx vy vz abs_g v_tan_kms r_gc_pc zufall dr3_source_id astrometric_excess_noise nss_a0_mas").split()
    assert [s for s in spalten if s not in datentor.KLASSE] == []
    assert {datentor.KLASSE[s] for s in ("nss_typ", "fidelity", "nss_a0_mas")} == {"C"}
    assert {datentor.KLASSE[s] for s in ("teff", "mh", "m2", "a_g")} == {"B"}
