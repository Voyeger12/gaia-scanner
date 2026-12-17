"""Falsche Radialgeschwindigkeiten (scanner/rv_pruefung.py): an künstlichen Sternen, bei denen die Wahrheit bekannt ist."""

import numpy as np
import pandas as pd
import pytest

from scanner import detektoren, physik, rv_pruefung
from scanner.katalog import Katalog, bereite_kachel_auf
from scanner.konfiguration import lade_konfiguration
from tests.test_webapp import PROJEKT

KONFIG = lade_konfiguration(PROJEKT / "konfiguration" / "config.toml")
SONNE = KONFIG["geschwindigkeit"]["sonne_pekuliar_kms"]
SCHICHT = {"name": "nah", "entfernung": "parallaxe", "mit_wise": True}


def sterne(n=60_000, anteil_falsch=0.05, seed=1) -> pd.DataFrame:
    """Scheibe und Halo nach Bensby; die schwache Hälfte hat große RV-Fehler, ein Teil davon völlig falsche Werte. Spalte 'falsch' = Wahrheit."""
    rng = np.random.default_rng(seed)
    pop = list(physik.POPULATIONEN.values())
    wahl = rng.choice(len(pop), n, p=np.array([p[0] for p in pop]) / sum(p[0] for p in pop))
    uvw = np.array([[pop[k][4], pop[k][5], 0] for k in wahl]) + rng.standard_normal((n, 3)) * np.array([pop[k][1:4] for k in wahl]) - np.array(SONNE)
    l, b = rng.uniform(0, 360, n), np.degrees(np.arcsin(rng.uniform(-1, 1, n)))
    r = np.column_stack(physik.galaktisch_kartesisch(l, b, np.ones(n)))
    schwach = rng.random(n) < 0.5
    fehler = np.where(schwach, rng.uniform(8, 15, n), rng.uniform(0.1, 2, n))
    falsch = schwach & (rng.random(n) < anteil_falsch)
    rv = np.where(falsch, rng.uniform(-1000, 1000, n), (uvw * r).sum(axis=1) + rng.normal(0, fehler))
    v = uvw + (rv - (uvw * r).sum(axis=1))[:, None] * r
    return pd.DataFrame({"source_id": np.arange(1, n + 1), "l": l, "b": b, "vx": v[:, 0], "vy": v[:, 1], "vz": v[:, 2],
                         "radial_velocity": rv, "radial_velocity_error": fehler, "falsch": falsch, "schwach": schwach})


def test_rate_wird_am_katalog_richtig_gemessen():
    d = sterne(200_000)
    v = np.column_stack(physik.geschwindigkeit_lsr(d["vx"], d["vy"], d["vz"], SONNE))
    r = np.column_stack(physik.galaktisch_kartesisch(d["l"], d["b"], 1.0))
    quer = np.linalg.norm(v - (v * r).sum(axis=1)[:, None] * r, axis=1)
    rate = rv_pruefung.fehlerrate(d["radial_velocity"], d["radial_velocity_error"], quer)
    assert rate[d["schwach"]].mean() == pytest.approx(0.05 * (quer[d["schwach"]] < 100).mean(), rel=0.1)      # nur quer langsame Sterne eichen: eher zu klein
    assert (rate[~d["schwach"]] == 0).all()


def test_wahrscheinlichkeiten_stimmen_mit_der_wahrheit_ueberein():
    """Von den Sternen mit „x % falsch“ müssen auch x % falsch sein – das prüft die ganze Rechnung, nicht nur eine Schwelle."""
    d = sterne(400_000)
    p = rv_pruefung.ausreisser_wahrscheinlichkeit(d, SONNE).to_numpy()
    w = d["falsch"].to_numpy()
    for unten, oben in ((0.02, 0.1), (0.1, 0.3), (0.3, 0.7), (0.7, 0.97)):
        m = (p > unten) & (p <= oben)
        assert m.sum() > 100
        sigma = np.sqrt((p[m] * (1 - p[m])).sum()) / m.sum()
        assert abs(w[m].mean() - p[m].mean()) < 4 * sigma + 0.06, (unten, w[m].mean(), p[m].mean())
    assert w[p > 0.99].mean() > 0.99 and w[p < 0.01].mean() < 0.01


def test_schnelle_sterne_fliegen_danach_in_alle_richtungen():
    """Die Probe, die den Fehler in den echten Daten verraten hat."""
    d = sterne(400_000, anteil_falsch=0.1)
    p = rv_pruefung.ausreisser_wahrscheinlichkeit(d, SONNE).to_numpy()
    v = np.column_stack(physik.geschwindigkeit_lsr(d["vx"], d["vy"], d["vz"], SONNE))
    r = np.column_stack(physik.galaktisch_kartesisch(d["l"], d["b"], 1.0))
    schnell = np.linalg.norm(v, axis=1) > 250
    laengs = np.abs((v * r).sum(axis=1)) / np.linalg.norm(v, axis=1) > 0.8
    assert laengs[schnell].mean() > 0.6                                    # vorher: fast alle genau entlang der Blickrichtung
    assert laengs[schnell & (p <= 0.5)].mean() < 0.3
    echt = schnell & ~d["falsch"].to_numpy()
    assert (p[echt] <= 0.5).mean() > 0.95                                  # echte Halo-Sterne bleiben


def test_dichte_ist_auf_eins_normiert_und_kennt_die_querbewegung():
    s = np.linspace(-2500, 2500, 20_001)
    r = np.array([0.6, 0.64, 0.48])
    for quer in (np.zeros(3), np.array([160.0, -120.0, -40.0])):
        quer = quer - (quer @ r) * r
        f = rv_pruefung.dichte_wenn_echt(s, np.tile(quer, (len(s), 1)), np.tile(r, (len(s), 1)), np.full(len(s), 10.0))
        assert np.trapezoid(f, s) == pytest.approx(1.0, abs=1e-6)
    langsam, schnell = (rv_pruefung.dichte_wenn_echt([300.0], [q - (q @ r) * r], [r], [10.0])[0] for q in (np.zeros(3), np.array([300.0, -250.0, 0.0])))
    assert schnell > 100 * langsam                                         # quer schnell -> Halo -> darf auch längs schnell sein


def test_ohne_beweise_wird_nichts_verworfen():
    d = sterne(300)                                                        # zu wenige Sterne, um eine Fehlerrate zu messen
    assert (rv_pruefung.ausreisser_wahrscheinlichkeit(d, SONNE) == 0).all()
    d = sterne(60_000)
    assert (rv_pruefung.ausreisser_wahrscheinlichkeit(d.drop(columns="radial_velocity_error"), SONNE) == 0).all()
    fremd = rv_pruefung.ausreisser_wahrscheinlichkeit(d.assign(rv_quelle="apogee_dr17"), SONNE)
    assert fremd.isna().all()                                              # Werte anderer Durchmusterungen werden nicht beurteilt


@pytest.fixture(scope="module")
def roh():
    """Vollständige Rohdaten: 40 000 Sterne, 8 % der schwachen mit falscher Radialgeschwindigkeit."""
    from astropy import units as u
    from astropy.coordinates import Galactic, ICRS, CartesianDifferential, CartesianRepresentation
    d = sterne(40_000, 0.08, seed=3)
    rng = np.random.default_rng(9)
    dist = rng.uniform(30, 200, len(d))
    ort = np.column_stack(physik.galaktisch_kartesisch(d["l"], d["b"], dist))
    c = Galactic(CartesianRepresentation(*ort.T, unit=u.pc, differentials=CartesianDifferential(*d[["vx", "vy", "vz"]].to_numpy().T, unit=u.km / u.s))).transform_to(ICRS())
    return pd.DataFrame({"source_id": d["source_id"].astype("int64"), "ra": c.ra.deg, "dec": c.dec.deg, "l": d["l"], "b": d["b"], "parallax": 1000 / dist,
                         "parallax_error": 0.02, "parallax_over_error": 50 / dist * 1000, "pmra": c.pm_ra_cosdec.to_value(u.mas / u.yr), "pmdec": c.pm_dec.to_value(u.mas / u.yr),
                         "radial_velocity": d["radial_velocity"], "radial_velocity_error": d["radial_velocity_error"], "phot_g_mean_mag": 14.0, "bp_rp": rng.uniform(0.8, 3, len(d)),
                         "ruwe": 1.0}), d["falsch"].to_numpy()


def test_im_katalog_ueberall_dieselbe_entscheidung(tmp_path, roh):
    """Auswertung verwirft -> Karte, Mitbeweger und Details sehen nur noch die Querbewegung; Gaias Wert bleibt nachlesbar."""
    df, falsch = roh
    k = Katalog(tmp_path, [SCHICHT], 0.5)
    k.speichere_kachel("nah", 0, bereite_kachel_auf(df, SCHICHT, 8178.0))
    daten = detektoren.bereite_vor(k.daten_fuer_detektoren(), KONFIG["hr_diagramm"], konfig_v=KONFIG["geschwindigkeit"])
    raus = daten["radial_velocity"].isna().to_numpy()
    assert raus.sum() > 800 and (daten["rv_fehlmessung"][raus] > 0.5).all()
    k.speichere_flags(pd.DataFrame({"source_id": daten["source_id"], "flags": np.zeros(len(daten), "int64"), "rv_fehlmessung": daten["rv_fehlmessung"]}), {})
    sid = int(daten["source_id"][raus].iloc[0])
    z, roh_z = k.stern(sid), df[df["source_id"] == sid].iloc[0]
    assert np.isnan(z["radial_velocity"]) and z["rv_quelle"] == "gaia_verworfen" and z["rv_gaia"] == pytest.approx(roh_z["radial_velocity"])
    laengs = (z["vx"] * z["x"] + z["vy"] * z["y"] + z["vz"] * z["z"]) / z["distanz_pc"]
    assert laengs == pytest.approx(0.0, abs=0.01)                          # kein Anteil entlang der Blickrichtung mehr
    quer = daten.set_index("source_id").loc[sid, ["vx", "vy", "vz"]].to_numpy(float)
    assert [z["vx"], z["vy"], z["vz"]] == pytest.approx(quer, abs=0.05)                    # Katalog und Detektor sind sich einig
    sterne_, _, _ = k.abfrage({}, 0)
    assert int((sterne_["rv_bekannt"] == 0).sum()) == int(raus.sum())
    # Zweite Auswertung urteilt wieder über ALLE gemessenen Werte, nicht nur über die übrig gebliebenen
    nochmal = detektoren.bereite_vor(k.daten_fuer_detektoren(), KONFIG["hr_diagramm"], konfig_v=KONFIG["geschwindigkeit"])
    assert set(nochmal["source_id"][nochmal["radial_velocity"].isna()]) == set(daten["source_id"][raus])


def test_detektor_meldet_echte_und_verwirft_falsche(roh):
    df, falsch = roh
    d = detektoren.bereite_vor(df, KONFIG["hr_diagramm"], konfig_v=KONFIG["geschwindigkeit"])
    ohne = detektoren.bereite_vor(df, KONFIG["hr_diagramm"])
    neu, alt = (set(detektoren.finde_schnelllaeufer(x, KONFIG["geschwindigkeit"])["source_id"]) for x in (d, ohne))
    luegen = set(df["source_id"][falsch])
    assert len(alt & luegen) > 500 and len(neu & luegen) < 0.05 * len(alt & luegen) + 10
    assert len(neu - luegen) > 0.9 * len(alt - luegen)
