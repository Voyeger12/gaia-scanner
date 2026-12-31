"""Tests für die Gruppensuche (scanner/haufen.py) – ohne Internet."""

import sys
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

PROJEKT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJEKT))

from scanner import haufen  # noqa: E402
from scanner.demo_daten import _galaktisch_zu_aequatorial, _geschwindigkeit_zu_messwerten  # noqa: E402

HYADEN_V = np.array([-42.2, -19.1, -1.5])        # Raumbewegung der Hyaden (km/s, Literatur)


def feld(n=3000, radius=60.0, mitte=(30.0, 0, 0), seed=1):
    """Feldsterne: gleichmäßig in einer Kugel, Geschwindigkeiten wie in der Sonnenumgebung, ohne RV
    (gespeichert ist dann nur die Querbewegung – wie im echten Katalog)."""
    rng = np.random.default_rng(seed)
    richtung = rng.normal(size=(n, 3))
    richtung /= np.linalg.norm(richtung, axis=1, keepdims=True)
    pos = richtung * radius * rng.random(n)[:, None] ** (1 / 3) + np.array(mitte)
    return pos, haufen.quer_geschwindigkeit(pos, rng.normal([-10, -20, -7], [30, 20, 18], (n, 3)))


def haufen_sterne(n=60, mitte=(40.0, 15.0, 5.0), v=(-22.0, 4.0, 3.0), streuung=0.4, ausdehnung=1.5, seed=2):
    rng = np.random.default_rng(seed)
    pos = rng.normal(mitte, ausdehnung, (n, 3))
    return pos, haufen.quer_geschwindigkeit(pos, rng.normal(v, streuung, (n, 3)))


def suche(pos, vel, **kw):
    return haufen.finde_gruppen(pos, vel, **kw)


def test_quer_geschwindigkeit_entfernt_den_anteil_entlang_der_sichtlinie():
    pos = np.array([[10.0, 0, 0], [0, 20.0, 0]])
    vel = np.array([[5.0, 3.0, 1.0], [5.0, 3.0, 1.0]])
    q = haufen.quer_geschwindigkeit(pos, vel)
    assert q[0] == pytest.approx([0, 3, 1]) and q[1] == pytest.approx([5, 0, 1])


def test_konvergenzpunkt_bestimmt_die_volle_raumbewegung_ohne_radialgeschwindigkeit():
    """Ein über den Himmel ausgedehnter naher Haufen: aus den Querbewegungen allein folgt die 3D-Bewegung."""
    pos, vel = haufen_sterne(n=200, mitte=(-40.0, 5.0, -15.0), v=HYADEN_V, streuung=0.3, ausdehnung=4.0)
    b = haufen.raumbewegung(pos, vel)
    assert b["bestimmt"] and np.linalg.norm(b["v"] - HYADEN_V) < 1.0
    # perspektivisch richtig: die Mitglieder weichen nur um ihre innere Streuung ab
    assert np.median(haufen.abweichung(pos, vel, np.zeros(len(pos), bool), b["v"])) < 0.5
    # ... während der naive Vergleich der Querbewegungen mehrere km/s Unterschied zeigt
    naiv = np.linalg.norm(vel - np.median(vel, axis=0), axis=1)
    assert np.median(naiv) > 2.0


def test_ferner_kleiner_haufen_legt_die_radialrichtung_nicht_fest():
    pos, vel = haufen_sterne(n=50, mitte=(500.0, 0.0, 0.0), ausdehnung=1.0)
    assert not haufen.raumbewegung(pos, vel)["bestimmt"]
    mit_rv = np.zeros(len(pos), bool); mit_rv[:5] = True       # ein paar Sterne mit Radialgeschwindigkeit genügen
    assert haufen.raumbewegung(pos, vel, mit_rv)["bestimmt"]


def test_kuenstlicher_haufen_wird_gefunden():
    pos_f, vel_f = feld()
    pos_h, vel_h = haufen_sterne()
    e = suche(np.vstack([pos_f, pos_h]), np.vstack([vel_f, vel_h]))
    kompakt = [g for g in e["gruppen"] if g["kompakt"]]
    assert len(kompakt) == 1, e["gruppen"]
    g = kompakt[0]
    im_haufen = e["labels"][len(pos_f):] == g["nr"]
    assert im_haufen.sum() >= 55 and g["anzahl"] <= 70          # fast alle 60, kaum Feldsterne
    assert np.linalg.norm(np.array(g["mitte"]) - [40, 15, 5]) < 1.0
    assert g["streuung_kms"] < 1.0 and g["r50_pc"] < 4 and g["kontrast"] > 20


def test_naher_ausgedehnter_haufen_wie_die_hyaden():
    """Stufe 2 sammelt die perspektivisch verschmierten Mitglieder ein und misst die Raumbewegung."""
    pos_f, vel_f = feld(n=4000, radius=40.0, mitte=(-40.0, 5.0, -15.0), seed=7)
    pos_h, vel_h = haufen_sterne(n=150, mitte=(-40.0, 5.0, -15.0), v=HYADEN_V, streuung=0.3, ausdehnung=4.0, seed=8)
    e = suche(np.vstack([pos_f, pos_h]), np.vstack([vel_f, vel_h]))
    kompakt = [g for g in e["gruppen"] if g["kompakt"]]
    assert len(kompakt) == 1
    g = kompakt[0]
    assert (e["labels"][len(pos_f):] == g["nr"]).sum() >= 135
    assert g["v_raum"] is not None and np.linalg.norm(np.array(g["v_raum"]) - HYADEN_V) < 1.0


@pytest.mark.parametrize("seed", [3, 4, 5, 6])
def test_reiner_zufall_liefert_keine_gruppen(seed):
    pos, vel = feld(seed=seed)
    e = suche(pos, vel)
    assert not any(g["kompakt"] for g in e["gruppen"]) and e["zufall_gruppen"] == 0


@pytest.mark.parametrize("seed", [0, 1, 2, 3, 4])
def test_kontrollprobe_zerstoert_den_echten_haufen(seed):
    """Vertauschte Bewegungen: Die 60 gleichen Geschwindigkeiten des Haufens landen verstreut im ganzen
    Gebiet – eine Häufung nur in der Bewegung, die NICHT als Haufen zählen darf."""
    pos_f, vel_f = feld()
    pos_h, vel_h = haufen_sterne()
    e = suche(np.vstack([pos_f, pos_h]), np.vstack([vel_f, vel_h]), zufall_seed=seed)
    assert sum(g["kompakt"] for g in e["gruppen"]) == 1 and e["zufall_gruppen"] == 0


def test_kontrast_zaehlt_gegen_die_erwartung_aus_dem_feld():
    pos = np.vstack([np.zeros((10, 3)), np.full((90, 3), 50.0)])
    abw = np.r_[np.zeros(10), np.zeros(9), np.full(81, 9.0)]       # draußen passen 9 von 90
    erwartet, faktor = haufen.kontrast(pos, abw, np.r_[np.ones(10, bool), np.zeros(90, bool)], 5.0, 2.0)
    assert erwartet == pytest.approx(10 * 10 / 91) and faktor == pytest.approx(10 / erwartet)


def test_zu_wenige_sterne_ergibt_keine_gruppe():
    e = suche(np.ones((5, 3)), np.zeros((5, 3)))
    assert e["gruppen"] == [] and (e["labels"] == -1).all()


def test_vergleich_mit_bekannten_haufen():
    gruppe = {"nr": 0, "anzahl": 50, "mitte": [40.0, 15.0, 5.0], "r50_pc": 2.0, "v_quer": [-22.0, 4.0, 3.0]}
    # Querbewegung des bekannten Haufens aus seinen Messwerten (wie bei Hunt & Reffert: RA, Dec, Eigenbewegung)
    d = float(np.linalg.norm(gruppe["mitte"]))
    l = np.degrees(np.arctan2(15.0, 40.0)); b = np.degrees(np.arcsin(5.0 / d))
    ra, dec = _galaktisch_zu_aequatorial(l, b)
    pmra, pmdec, _ = _geschwindigkeit_zu_messwerten(ra, dec, d, np.array([-22.0, 4.0, 3.0]))
    objekte = [{"typ": "sternhaufen", "name": "Testhaufen", "x": 41.0, "y": 15.0, "z": 5.0, "distanz_pc": d,
                "extra": {"r50pc": 2.5, "RA_ICRS": float(ra), "DE_ICRS": float(dec), "pmRA": float(pmra), "pmDE": float(pmdec)}},
               {"typ": "pulsar", "name": "kein Haufen", "x": 40.0, "y": 15.0, "z": 5.0, "distanz_pc": d, "extra": {}}]
    bekannte = haufen.bekannte_aus_objekten(objekte)
    assert list(bekannte["name"]) == ["Testhaufen"]
    # gefundene Gruppe: Querbewegung an ihrer Mitte (wie beschreibe() sie liefert)
    gruppe["v_quer"] = list(haufen.quer_geschwindigkeit(np.array([gruppe["mitte"]]), np.array([[-22.0, 4.0, 3.0]]))[0])
    treffer = haufen.vergleiche_mit_bekannten([gruppe], bekannte, faktor=2.0, max_dv_kms=2.5)[0]
    assert treffer["bekannt"] == "Testhaufen" and treffer["bekannt_dv_kms"] < 0.1
    # Gleicher Ort, aber ganz andere Bewegung -> NICHT derselbe Haufen
    anders = {**gruppe, "v_quer": [10.0, -20.0, 0.0]}
    assert haufen.vergleiche_mit_bekannten([anders], bekannte, 2.0, 2.5)[0]["bekannt"] is None
    # Zu weit weg
    weit = {**gruppe, "mitte": [80.0, 15.0, 5.0]}
    assert haufen.vergleiche_mit_bekannten([weit], bekannte, 2.0, 2.5)[0]["bekannt"] is None
    # Ohne Eigenbewegung im Katalog zählt nur der Ort
    ohne_v = haufen.bekannte_aus_objekten([{**objekte[0], "extra": {"r50pc": 2.5}}])
    assert haufen.vergleiche_mit_bekannten([anders], ohne_v, 2.0, 2.5)[0]["bekannt"] == "Testhaufen"


def test_vergleich_ohne_bekannte():
    gruppe = {"nr": 0, "anzahl": 20, "mitte": [1.0, 2.0, 3.0], "r50_pc": 1.0, "v_quer": [0.0, 0.0, 0.0]}
    assert haufen.vergleiche_mit_bekannten([gruppe], pd.DataFrame(), 2.0, 2.5)[0]["bekannt"] is None


def test_signifikanztest_nach_hunt_und_reffert():
    from scipy.spatial import cKDTree
    rng = np.random.default_rng(3)
    feld = rng.uniform(-50, 50, (3000, 6))                          # gleichmäßiges Feld im Merkmalsraum
    haufen_ = rng.normal(0, 1.5, (60, 6))                           # dichte Gruppe in der Mitte
    werte = np.vstack([haufen_, feld])
    nachbarn = cKDTree(werte).query(werte, k=10)[1][:, 1:]
    echt = np.zeros(len(werte), bool); echt[:60] = True
    assert haufen.signifikanz_cst(werte, echt, nachbarn) > 10          # weit über der 3σ-Schwelle
    # Eine "Gruppe" aus beliebigen Feldsternen ist nicht dichter als ihr Feld -> ~0σ
    zufall = np.zeros(len(werte), bool); zufall[rng.choice(np.arange(60, len(werte)), 60, replace=False)] = True
    assert haufen.signifikanz_cst(werte, zufall, nachbarn) < 3
    # Zu kleine Gruppe (nicht mehr als k Mitglieder): Test nicht durchführbar
    klein = np.zeros(len(werte), bool); klein[:9] = True
    assert np.isnan(haufen.signifikanz_cst(werte, klein, nachbarn))


def test_suchraum_wie_hunt_und_reffert():
    """5D-Astrometrie (Ort am Himmel, Eigenbewegung, Parallaxe; RobustScaler) – findet denselben künstlichen Haufen,
    und reiner Zufall ergibt auch dort keine Gruppe."""
    pos_f, vel_f = feld()
    pos_h, vel_h = haufen_sterne()
    e = suche(np.vstack([pos_f, pos_h]), np.vstack([vel_f, vel_h]), einstellung={"merkmalsraum": "hunt_reffert"})
    kompakt = [g for g in e["gruppen"] if g["kompakt"]]
    assert len(kompakt) == 1 and (e["labels"][len(pos_f):] == kompakt[0]["nr"]).sum() >= 55
    for seed in (3, 4):
        pos, vel = feld(seed=seed)
        z = suche(pos, vel, einstellung={"merkmalsraum": "hunt_reffert"})
        assert not any(g["kompakt"] for g in z["gruppen"]) and z["zufall_gruppen"] == 0
    # Merkmale selbst: 5 Spalten, jede mit Median 0 und Interquartilsabstand 1
    m = haufen.merkmale_astrometrie(pos_f, vel_f)
    q25, q50, q75 = np.percentile(m, [25, 50, 75], axis=0)
    assert m.shape == (len(pos_f), 5) and np.allclose(q50, 0, atol=1e-9) and np.allclose(q75 - q25, 1, atol=1e-9)


def test_mitglied_wahrscheinlichkeit_nach_sanders():
    """Haufensterne: hohe Wahrscheinlichkeit; Feldsterne mit zufällig ähnlicher Position: niedrige."""
    pos_f, vel_f = feld()
    pos_h, vel_h = haufen_sterne()
    pos, vel = np.vstack([pos_f, pos_h]), np.vstack([vel_f, vel_h])
    mitglieder = np.zeros(len(pos), bool); mitglieder[len(pos_f):] = True
    v = haufen.raumbewegung(pos_h, vel_h)["v"]
    p = haufen.mitglied_wahrscheinlichkeit(pos, vel, mitglieder, v, radius_pc=10.0)
    assert np.median(p[len(pos_f):]) > 0.95
    nah_feld = (np.linalg.norm(pos_f - [40.0, 15.0, 5.0], axis=1) <= 10.0)
    assert nah_feld.sum() > 10 and np.median(p[:len(pos_f)][nah_feld]) < 0.05
    e = suche(pos, vel)
    g = next(x for x in e["gruppen"] if x["kompakt"])
    assert len(g["p_mitglied"]) == g["anzahl"] and g["sichere_mitglieder"] >= 50


def test_radius_mit_hoechster_signifikanz():
    pos_f, vel_f = feld()
    pos_h, vel_h = haufen_sterne()
    e = suche(np.vstack([pos_f, pos_h]), np.vstack([vel_f, vel_h]), einstellung={"radius_faktoren": [1.5, 2.5, 4.0]})
    kompakt = [g for g in e["gruppen"] if g["kompakt"]]
    assert len(kompakt) == 1 and (e["labels"][len(pos_f):] == kompakt[0]["nr"]).sum() >= 55
    assert kompakt[0]["anzahl"] <= 75                       # der größte Radius schwemmt nicht das Feld ein


def test_reicher_haufen_im_kleinen_umkreis_wird_gefunden_vordergrund_nicht():
    """Anlass: Die Praesepe (34 % aller Sterne im Umkreis) wurde nie gefunden, weil eine Gruppe höchstens 25 % stellen
    durfte. Gegenprobe: ein dichter, aber zufällig bewegter Vordergrund bleibt weiterhin draußen."""
    import numpy as np

    from scanner import haufen
    rng = np.random.default_rng(3)
    mitte = np.array([-139.0, -68.0, 98.0])
    feld = mitte + rng.uniform(-20, 20, (1500, 3))
    feld_v = rng.normal([-10, -20, -7], [35, 20, 16], (1500, 3))
    reich = mitte + rng.normal(0, 2.5, (900, 3))
    reich_v = np.array([-43.0, -20.0, -9.0]) + rng.normal(0, 0.5, (900, 3))
    e = haufen.finde_gruppen(np.vstack([reich, feld]), np.vstack([reich_v, feld_v]), kontrolle=False)
    gross = [g for g in e["gruppen"] if g["kompakt"]]
    assert len(gross) == 1 and gross[0]["anzahl"] > 700
    klumpen_v = rng.normal([-10, -20, -7], [35, 20, 16], (900, 3))                 # gleich dicht, aber keine gemeinsame Bewegung
    leer = haufen.finde_gruppen(np.vstack([reich, feld]), np.vstack([klumpen_v, feld_v]), kontrolle=False)
    assert not any(g["anzahl"] > 200 for g in leer["gruppen"] if g["kompakt"])


def test_app_gibt_alle_haufen_einstellungen_weiter(tmp_path, monkeypatch):
    import pandas as pd

    from scanner.konfiguration import lade_konfiguration
    from tests.test_galaxis import als_ausgewertet, bj_kachel, konfig_mit_tmp, schicht
    from scanner.katalog import bereite_kachel_auf
    from webapp.galaxis import GalaxisDienst
    k = lade_konfiguration(konfig_mit_tmp(tmp_path, kachel_stufe=0))
    g = GalaxisDienst(k)
    df = bereite_kachel_auf(bj_kachel(5), schicht(k, "nah"), 8178.0)
    g.kataloge["dr3"].speichere_kachel("nah", 0, df)
    als_ausgewertet(g.kataloge["dr3"])
    auftraege = []
    monkeypatch.setattr(g._haufen_arbeiter, "submit", lambda *a: auftraege.append(a))
    g.haufen("dr3", int(pd.Series(df["source_id"]).iloc[0]), 20.0)
    assert auftraege[0][-2] == k["haufen"] and "radius_faktoren" in auftraege[0][-2]
    assert auftraege[0][-1]["zustand"] == "unvollstaendig"                # eine von zwölf Kacheln: Das Ergebnis trägt es mit
