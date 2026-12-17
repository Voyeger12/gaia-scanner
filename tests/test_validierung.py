"""Tests: Farbgüte (Riello 2021) und eingeschleuste Testfälle (scanner/validierung.py) – ohne Internet."""

import sys
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

PROJEKT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJEKT))

from scanner import detektoren, physik, validierung  # noqa: E402
from scanner.demo_daten import erzeuge_demo_daten  # noqa: E402
from scanner.konfiguration import lade_konfiguration  # noqa: E402

KONFIG = lade_konfiguration(PROJEKT / "konfiguration" / "config.toml")


def test_farbguete_nach_riello():
    # Normaler Stern: C liegt auf der Korrekturkurve -> C* = 0
    c_stern, sigma = physik.farbguete_c_stern([1.216844], [1.0], [15.0])
    assert c_stern[0] == pytest.approx(0.0, abs=1e-6)
    assert sigma[0] == pytest.approx(0.0059898 + 8.817481e-12 * 15 ** 7.618399)
    # Die drei Abschnitte der Kurve gehen stetig ineinander über
    for x in (0.5, 4.0):
        links, _ = physik.farbguete_c_stern([1.3], [x - 1e-9], [12.0])
        rechts, _ = physik.farbguete_c_stern([1.3], [x], [12.0])
        assert links[0] == pytest.approx(rechts[0], abs=2e-3)
    # Lichtschwach = größere erlaubte Streuung
    assert physik.farbguete_c_stern([1.3], [1.0], [20.0])[1][0] > 10 * physik.farbguete_c_stern([1.3], [1.0], [12.0])[1][0]


def test_hr_detektor_ignoriert_verfaelschte_farben():
    df = pd.DataFrame({"bp_rp": [1.0, 1.0, 1.0], "phot_g_mean_mag": [15.0, 15.0, 15.0],
                       "phot_bp_rp_excess_factor": [1.2168, 1.5, np.nan]})
    assert list(detektoren.farbe_verfaelscht(df, {"farbguete_sigma": 3.0})) == [False, True, False]
    assert not detektoren.farbe_verfaelscht(df, {"farbguete_sigma": 0}).any()                  # 0 = aus
    assert not detektoren.farbe_verfaelscht(df.drop(columns="phot_bp_rp_excess_factor"), {"farbguete_sigma": 3}).any()


def test_saubere_hr_stichprobe_nach_babusiaux():
    k = {**KONFIG["hr_diagramm"], "saubere_stichprobe": True}
    df = pd.DataFrame({"parallax": [10.0, 10.0, 0.5, 10.0, 10.0, 10.0], "parallax_error": 0.1,
                       "ruwe": [1.0, 1.0, 1.0, 2.0, 1.0, 1.0],
                       "phot_g_mean_flux_over_error": 500.0,
                       "phot_bp_mean_flux_over_error": [100.0, 100.0, 100.0, 100.0, 5.0, np.nan],
                       "phot_rp_mean_flux_over_error": 100.0, "visibility_periods_used": 15})
    ok, uebersprungen = detektoren.hr_sauber(df, k)
    # 0, 1 sauber; 2 Parallaxe zu ungenau (SNR 5), 3 RUWE 2, 4 BP-Fluss verrauscht, 5 Wert fehlt
    assert list(ok) == [True, True, False, False, False, False] and uebersprungen == []
    # Noch nicht nachgetragene Spalte (überall leer): Bedingung übersprungen und gemeldet
    ok2, uebersprungen2 = detektoren.hr_sauber(df.assign(visibility_periods_used=np.nan), k)
    assert list(ok2) == list(ok) and uebersprungen2 == ["visibility_periods_used"]
    assert detektoren.hr_sauber(df, {**k, "saubere_stichprobe": False})[0].all()          # abschaltbar


def test_hoehe_ueber_hauptreihe_und_ruwe_nur_fuer_unsichtbare_begleiter():
    rng = np.random.default_rng(0)
    n = 30000                                                      # wie echt: das Fenster überdeckt nur ein kleines Farbstück
    farbe = rng.uniform(0.5, 3.0, n)
    farbe[:12] = np.linspace(1.0, 2.5, 12)                         # Teststerne nicht am Rand der Farbskala
    hell = 2.0 + 3.0 * farbe + rng.normal(0, 0.05, n)            # Hauptreihe
    hell[:5] -= 0.75                                               # 5 Doppelsterne aus zwei gleichen Sternen (doppeltes Licht)
    h = physik.hoehe_ueber_hauptreihe(farbe, hell)
    assert np.allclose(h[:5], -0.75, atol=0.1) and abs(np.median(h[5:])) < 0.01
    df = pd.DataFrame({"source_id": np.arange(n), "ruwe": 1.0, "phot_g_mean_mag": 12.0, "bp_rp": farbe, "abs_g": hell,
                       "distanz_pc": 50.0, "l": 0.0, "b": 0.0, "ist_weisser_zwerg": False})
    df.loc[[0, 1, 10, 11], "ruwe"] = 3.0                           # zwei hell leuchtende, zwei "unsichtbare" Begleiter
    konfig = {**KONFIG["ruwe"], "je_helligkeit": False}
    treffer = detektoren.finde_unsichtbare_begleiter(df, konfig)
    assert sorted(treffer["source_id"]) == [10, 11] and treffer["hoehe_ueber_hauptreihe"].abs().max() < 0.2
    alle = detektoren.finde_unsichtbare_begleiter(df, {**konfig, "heller_begleiter_mag": 0})   # 0 = alte Regel
    assert sorted(alle["source_id"]) == [0, 1, 10, 11]


def roh_daten(n=6000, seed=3):
    """Rohdaten wie aus dem Katalog (Demo-Generator) mit allen Spalten, die die Detektoren brauchen."""
    df = erzeuge_demo_daten(40, seed=seed).head(n).reset_index(drop=True)          # 40 = Radius in pc
    df["distanz_pc"] = 1000.0 / df["parallax"]
    df["fidelity"] = 1.0
    return df


@pytest.mark.parametrize("art,staerke", [("infrarot", 0.5), ("unsichtbare_begleiter", 2.0),
                                         ("schnelllaeufer", 300.0), ("hr_sonderlinge", 2.0)])
def test_einschleusen_veraendert_nur_die_ziele(art, staerke):
    roh = roh_daten(500)
    ziele = np.array([3, 10, 42])
    neu = validierung.schleuse_ein(roh, art, staerke, ziele)
    geaendert = ~(neu.fillna(-999).eq(roh.fillna(-999)).all(axis=1))
    assert set(np.flatnonzero(geaendert)) <= set(ziele) and geaendert.sum() >= 1
    if art == "infrarot":
        assert (roh.loc[ziele, "w3mpro"] - neu.loc[ziele, "w3mpro"]).dropna().eq(0.5).all()
    if art == "schnelllaeufer":
        dv = 4.74047 * np.hypot(neu.loc[ziele, "pmra"] - roh.loc[ziele, "pmra"], neu.loc[ziele, "pmdec"] - roh.loc[ziele, "pmdec"]) \
            / (1000.0 / roh.loc[ziele, "distanz_pc"])
        assert np.allclose(dv, 300.0)
    assert roh.equals(roh_daten(500))                                   # das Original bleibt unverändert


def test_empfindlichkeit_steigt_mit_der_staerke():
    roh = roh_daten()
    e = validierung.vermesse(roh, KONFIG, "unsichtbare_begleiter", staerken=[1.0, 3.0, 10.0], anzahl=100)
    quoten = [s["quote"] for s in e["stufen"]]
    assert quoten[0] < 0.05 and quoten[-1] > 0.95 and quoten == sorted(quoten)
    assert 0 <= e["grundrate"] < 0.5 and len(e["einzeln"]) == 300
    assert validierung.schwelle_50(e["stufen"]) is not None


def test_schwelle_50():
    stufen = [{"staerke": 1.0, "quote": 0.2}, {"staerke": 2.0, "quote": 0.6}, {"staerke": 3.0, "quote": 0.9}]
    assert validierung.schwelle_50(stufen) == pytest.approx(1.75)
    assert validierung.schwelle_50([{"staerke": 1.0, "quote": 0.1}]) is None
    assert validierung.schwelle_50([{"staerke": 1.0, "quote": 0.7}]) == 1.0


def test_gruppensuche_pruefen_zaehlt_ueberlappende_katalogeintraege_richtig():
    """Zwei bekannte Einträge an fast derselben Stelle (wie oft bei großen HSC-Gruppen): Wird die Gruppe gefunden,
    zählt sie für BEIDE – nicht nur für den Eintrag, der zufällig ein paar pc näher liegt."""
    rng = np.random.default_rng(1)
    mitte = np.array([60.0, 20.0, 10.0])
    feld = mitte + rng.uniform(-40, 40, (4000, 3))
    feld_v = rng.normal([-10, -20, -7], 25, (4000, 3))
    haufen_pos = mitte + rng.normal(0, 2.0, (150, 3))
    haufen_v = np.array([-30.0, -15.0, -5.0]) + rng.normal(0, 0.4, (150, 3))
    pos, vel = np.vstack([haufen_pos, feld]), np.vstack([haufen_v, feld_v])
    sterne = pd.DataFrame({"x": pos[:, 0], "y": pos[:, 1], "z": pos[:, 2], "vx": vel[:, 0], "vy": vel[:, 1], "vz": vel[:, 2],
                           "parallax": 1000.0 / np.linalg.norm(pos, axis=1), "parallax_error": 0.01, "rv_bekannt": True})

    class Katalog:
        def vorhandene_kacheln(self, schicht):
            return set(range(192))

        def umgebung(self, x, y, z, r, ohne_bits=0):
            return sterne[np.linalg.norm(sterne[["x", "y", "z"]].to_numpy() - [x, y, z], axis=1) <= r].reset_index(drop=True)

    def eintrag(name, versatz):
        x, y, z = mitte + versatz
        return {"name": name, "typ": "sternhaufen", "x": x, "y": y, "z": z, "distanz_pc": float(np.linalg.norm([x, y, z])),
                "extra": {"r50pc": 3.0, "N": 150}}
    tabelle = pd.DataFrame([eintrag("A", np.array([0.0, 0.0, 0.0])), eintrag("B", np.array([1.5, 0.0, 0.0]))])
    ergebnis = validierung.gruppensuche_pruefen(KONFIG, Katalog(), tabelle)
    einzeln = {z["name"]: z["gefunden"] for z in ergebnis["einzeln"]}
    assert einzeln == {"A": True, "B": True}


def test_ruwe_ohne_farbe_wird_nicht_als_unsichtbar_gemeldet():
    rng = np.random.default_rng(0)
    n = 5000
    farbe = rng.uniform(0.5, 3.0, n)
    hell = 2.0 + 3.0 * farbe + rng.normal(0, 0.05, n)
    df = pd.DataFrame({"source_id": np.arange(n), "ruwe": 1.0, "phot_g_mean_mag": 12.0, "bp_rp": farbe, "abs_g": hell,
                       "distanz_pc": 50.0, "l": 0.0, "b": 0.0, "ist_weisser_zwerg": False})
    df.loc[[10, 11], "ruwe"] = 3.0
    df.loc[11, ["bp_rp", "abs_g"]] = np.nan                       # ohne Farbe: Lage zur Hauptreihe unbekannt
    treffer = detektoren.finde_unsichtbare_begleiter(df, {**KONFIG["ruwe"], "je_helligkeit": False})
    assert list(treffer["source_id"]) == [10]


def test_verdunkelung_gegen_isochronen_und_population():
    from scanner import isochronen
    farbe = np.array([1.5, 1.5, 1.5, 1.5])
    sonne = isochronen.tiefste_hauptreihe(farbe, 0.0)          # tiefste Hauptreihe bei Sonnen-Metallgehalt
    hell = sonne + np.array([0.0, 3.0, 2.0, 3.0])
    # Bewegung (relativ zur Sonne, Stern in x-Richtung): Scheibe ~ Sonne; Halo: 230 km/s Nachlauf (quer zur Sicht)
    vy = np.array([0.0, 0.0, -230.0, 0.0])
    df = pd.DataFrame({"bp_rp0": farbe, "abs_g0": hell, "parallax": 20.0, "parallax_error": [0.02, 0.02, 0.02, 6.0],
                       "vx": 0.0, "vy": vy, "vz": 0.0, "x": 50.0, "y": 0.0, "z": 0.0, "radial_velocity": np.nan,
                       "ist_weisser_zwerg": False})
    vd = detektoren.verdunkelung(df, {**KONFIG["hr_diagramm"], "sonne_pekuliar_kms": KONFIG["geschwindigkeit"]["sonne_pekuliar_kms"]})
    z = vd["verdunkelt_sigma"].to_numpy()
    # Vorsichtig: schon 1 % Wahrscheinlichkeit für die dicke Scheibe (9 % der Sterne hier) reicht für deren Grenze
    assert vd["min_metall"].tolist()[:3] == [-1.4, -1.4, -2.0]          # Halo-Bewegung -> metallärmste Grenze
    strenger = detektoren.verdunkelung(df, {**KONFIG["hr_diagramm"], "population_schwelle": 0.5,
                                            "sonne_pekuliar_kms": KONFIG["geschwindigkeit"]["sonne_pekuliar_kms"]})
    assert strenger["min_metall"].tolist()[:2] == [-0.8, -0.8]
    assert z[0] < 0                                                     # auf der Hauptreihe: nicht darunter
    assert z[1] > 5                                                     # Scheibenstern 3 mag zu tief: auffällig
    assert z[2] < 5                                                     # Halo-Stern 2 mag tief: Unterzwerg erklärt es
    assert z[3] < 5                                                     # zu ungenaue Parallaxe: nicht signifikant


def test_kuenstlicher_haufen_hat_das_richtige_profil():
    rng = np.random.default_rng(0)
    pos, vel = validierung.kuenstlicher_haufen([100.0, 0.0, 0.0], 2000, rng, r50_pc=3.0, fehler_rel=0.0, fehler_kms=0.0)
    r = np.linalg.norm(pos - [100.0, 0.0, 0.0], axis=1)
    a = 3.0 / 1.305                                           # Plummer-Radius aus r50
    erwartet = a / np.sqrt(0.475 ** (-2 / 3) - 1)             # Median der gezogenen Massenanteile (0 … 0,95) = 0,475
    assert np.median(r) == pytest.approx(erwartet, rel=0.05)
    assert np.abs(vel @ np.array([1.0, 0.0, 0.0])).max() < 0.2 * np.linalg.norm(vel, axis=1).max()   # nur Querbewegung


def test_staub_unsicherheit_macht_verdunkelung_vorsichtiger():
    from scanner import isochronen
    hell = isochronen.tiefste_hauptreihe([1.5], -1.4)[0] + 1.0          # 1 mag unter der tiefsten erlaubten Hauptreihe
    basis = pd.DataFrame({"bp_rp0": [1.5], "abs_g0": [hell], "parallax": [20.0], "parallax_error": [0.02],
                          "vx": [0.0], "vy": [0.0], "vz": [0.0], "x": [50.0], "y": [0.0], "z": [0.0],
                          "radial_velocity": [np.nan], "ist_weisser_zwerg": [False]})
    k = {**KONFIG["hr_diagramm"], "sonne_pekuliar_kms": KONFIG["geschwindigkeit"]["sonne_pekuliar_kms"]}
    ohne = detektoren.verdunkelung(basis.assign(staub_e_sigma=0.0), k)["verdunkelt_sigma"].iloc[0]
    mit = detektoren.verdunkelung(basis.assign(staub_e_sigma=0.3), k)["verdunkelt_sigma"].iloc[0]
    assert ohne > 5 and mit < ohne / 2                                  # unsicherer Staub -> weniger signifikant
    assert detektoren.verdunkelung(basis, k)["verdunkelt_sigma"].iloc[0] == pytest.approx(ohne)   # Spalte fehlt = 0


def test_haufen_in_nicht_geladenen_gegenden_zaehlen_nicht_als_verfehlt():
    from scanner import validierung
    from scanner.kacheln import kachel_von
    ra, dec = 56.75, 24.12                                                 # Plejaden
    import astropy.units as u
    from astropy.coordinates import SkyCoord
    g = SkyCoord(ra * u.deg, dec * u.deg, distance=135 * u.pc).galactic.cartesian
    mitte = [float(w.to_value(u.pc)) for w in (g.x, g.y, g.z)]
    plejaden_stern = 65271996684817280                                      # Gaia-Nummer aus den Plejaden -> dieselbe Kachel

    class Kat:
        def __init__(self, nr): self.nr = nr
        def vorhandene_kacheln(self, _): return self.nr
    alle = set(range(192))
    assert validierung.geladener_anteil(Kat(alle), 2, mitte, 5.0) == 1.0
    assert validierung.geladener_anteil(Kat({kachel_von(plejaden_stern, 2)}), 2, mitte, 1.0) > 0.9
    assert validierung.geladener_anteil(Kat(alle - {kachel_von(plejaden_stern, 2)}), 2, mitte, 1.0) < 0.1
    df = pd.DataFrame({"name": ["a", "b", "c"], "distanz_pc": [90.0, 120.0, 130.0], "n_katalog": [30, 30, 400],
                       "gefunden": [True, False, False], "geladen": [1.0, 0.95, 0.2]})
    e = validierung.fasse_gruppensuche(df)
    assert (e["haufen"], e["gefunden"], e["alle"], e["alle_gefunden"]) == (2, 1, 3, 1)


def test_app_zeigt_die_neueste_gruppensuche(tmp_path):
    """Anlass: Die App las die Gruppensuche nur aus validierung_gold.json – die neue Messung blieb unsichtbar."""
    import json

    from scanner.konfiguration import lade_konfiguration
    from tests.test_galaxis import konfig_mit_tmp
    from webapp.galaxis import GalaxisDienst
    k = lade_konfiguration(konfig_mit_tmp(tmp_path, kachel_stufe=0))
    ordner = Path(k["galaxis"]["katalog_ordner"]).parent
    ordner.mkdir(parents=True, exist_ok=True)
    dr4 = {"herkunft": {"daten": {"release": "dr4"}}}
    (ordner / "validierung_gold.json").write_text(json.dumps({**dr4, "goldstandard": {}, "gruppensuche": {"haufen": 234, "gefunden": 10}}))
    (ordner / "validierung_gruppen.json").write_text(json.dumps({**dr4, "gruppensuche": {"haufen": 39, "gefunden": 17, "einzeln": []}}))
    assert GalaxisDienst(k).validierung()["gruppensuche"] == {"haufen": 39, "gefunden": 17}


def test_app_zeigt_keine_an_dr3_gemessene_guete(tmp_path):
    """Die Oberfläche zeigt DR4-Sterne. Eine an DR3 gemessene Trefferquote daneben wäre schlicht falsch."""
    import json

    from scanner.konfiguration import lade_konfiguration
    from tests.test_galaxis import konfig_mit_tmp
    from webapp.galaxis import GalaxisDienst
    k = lade_konfiguration(konfig_mit_tmp(tmp_path, kachel_stufe=0))
    ordner = Path(k["galaxis"]["katalog_ordner"]).parent
    ordner.mkdir(parents=True, exist_ok=True)
    g = GalaxisDienst(k)
    for herkunft in ({}, {"herkunft": {}}, {"herkunft": {"daten": {"katalog": "daten/katalog"}}}, {"herkunft": {"daten": {"release": "dr3"}}}):
        (ordner / "validierung.json").write_text(json.dumps({**herkunft, "sterne": 1}))
        assert g.validierung() == {}, herkunft
    (ordner / "validierung.json").write_text(json.dumps({"herkunft": {"daten": {"release": "dr4"}}, "sterne": 2}))
    assert g.validierung()["empfindlichkeit"]["sterne"] == 2


def test_goldstandard_findet_sterne_ueber_die_alte_nummer(tmp_path, monkeypatch):
    """SIMBAD und der Hipparcos-Vergleich nennen DR3-Nummern, der Katalog hat DR4-Nummern. Vorher verglich das Programm
    nur die alten Nummern; Sterne ohne alte Nummer (rund 5 %) fehlten in beiden Zählungen."""
    import json

    from scanner import archiv, goldstandard
    from scanner.demo_daten import erzeuge_demo_daten
    from scanner.katalog import Katalog, bereite_kachel_auf
    from scanner.konfiguration import lade_konfiguration
    k = lade_konfiguration(PROJEKT / "konfiguration" / "config.toml")
    k["galaxis"]["katalog_ordner"] = str(tmp_path / "katalog")
    kat = Katalog(tmp_path / "katalog_dr4", k["galaxis"]["schichten"])
    roh = erzeuge_demo_daten(60, seed=3).head(400).reset_index(drop=True)
    roh["parallax_error"] = roh["parallax"] / roh["parallax_over_error"]
    ids = np.arange(400, dtype=np.int64) + 4667368899326729856
    roh["source_id"] = ids
    roh["dr3_source_id"] = pd.array([pd.NA if i == 5 else int(v) + 10_000 for i, v in enumerate(ids)], dtype="Int64")
    roh["dr3_abstand"] = 0.1
    roh["nss_typ"] = pd.array(["Orbital" if i < 4 or i == 5 else "SB1" if i == 4 else None for i in range(400)], dtype="string")
    roh["astrometry_origin"] = ["nss_two_body_orbit" if i < 6 and i != 3 else "all_source_astrometry" for i in range(400)]
    nah = next(s for s in k["galaxis"]["schichten"] if s.get("mit_wise"))
    kat.speichere_kachel("nah", 0, bereite_kachel_auf(roh, nah, 8178.0))
    kat.speichere_flags(pd.DataFrame({"source_id": ids[[0, 1, 5]], "flags": [1, 2, 2]}), {})
    monkeypatch.setattr(goldstandard, "lade_liste", lambda _: [
        {"name": "da", "erwartet": ["infrarot_ueberschuss"], "nicht": ["schnelllaeufer"], "quelle": ""},
        {"name": "fremd", "erwartet": ["infrarot_ueberschuss"], "nicht": [], "quelle": ""},
        {"name": "dr4nummer", "erwartet": ["infrarot_ueberschuss"], "nicht": [], "quelle": ""}])
    cache = tmp_path / "namen.json"
    # "dr4nummer": eine alte Nummer, die zufällig einer DR4-Nummer gleicht, aber ein anderer Stern ist
    cache.write_text(json.dumps({"da": int(ids[0]) + 10_000, "fremd": 77, "dr4nummer": int(ids[0])}))
    monkeypatch.setattr(archiv, "lade_nss_bahnen", lambda *_: pytest.fail("DR4-Bahnen stehen im Katalog, keine Abfrage nötig"))
    (tmp_path / "spektren").mkdir()
    pd.DataFrame({"source_id": [int(ids[1]) + 10_000, int(ids[2]) + 10_000, 77], "pma_snr": [9.0, 9.0, 9.0], "pma_dvt_ms": 1.0,
                  "pma_dvt_fehler_ms": 0.1}).to_parquet(tmp_path / "spektren" / "pma_kervella2022.parquet")
    e = validierung.goldstandard_pruefen(k, kat, "egal", cache)
    status = {(o["name"], o["detektor"]): o["status"] for o in e["objekte"]}
    assert status == {("da", "infrarot_ueberschuss"): "gefunden", ("da", "schnelllaeufer"): "richtig still",
                      ("fremd", "infrarot_ueberschuss"): "nicht im Katalog", ("dr4nummer", "infrarot_ueberschuss"): "nicht im Katalog"}
    b = e["bahnloesungen"]                                                    # 0, 1, 2 und 5 (ohne alte Nummer); 4 ist ein SB1 …
    assert b["im_katalog"] == 4 and b["nicht_uebernommen"] == 1 and b["unabhaengig"] is False      # … und Bahn 3 nahm Gaia nicht
    h = e["hipparcos_gaia"]                                                   # Stern 1 (gemeldet) und 2 (nicht); 77 ist nicht geladen
    assert h["bedeutsam_im_katalog"] == 2 and h["geprueft"] + h["ueber_hauptreihe"] == 2 and h["auch_ruwe"] == 1
