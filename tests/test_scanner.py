"""Automatische Tests. Ausführen im Projektordner mit:  python -m pytest -v"""

from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

PROJEKT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJEKT))

from scanner import diagramm, archiv, detektoren, physik, sektoren  # noqa: E402
from scanner.demo_daten import (ANZAHL_IR_ANOMALIEN, ANZAHL_SCHNELLE,  # noqa: E402
                                ANZAHL_VERDUNKELTE, erzeuge_demo_daten)
from scanner.konfiguration import KonfigurationsFehler, lade_konfiguration  # noqa: E402

KONFIG_PFAD = PROJEKT / "config.toml"


@pytest.fixture(scope="module")
def konfig():
    return lade_konfiguration(KONFIG_PFAD)


@pytest.fixture(scope="module")
def demo(konfig):
    roh = archiv.normalisiere(erzeuge_demo_daten(konfig["abfrage"]["max_distanz_pc"]))
    daten = detektoren.bereite_vor(roh, konfig["hr_diagramm"])
    return sektoren.ordne_sektoren_zu(daten, konfig["sektoren"])


# ---------------------------------------------------------------- Physik
def test_distanz():
    assert physik.distanz_pc([100.0])[0] == pytest.approx(10.0)
    assert np.isnan(physik.distanz_pc([0.0])[0])      # keine Division durch 0
    assert np.isnan(physik.distanz_pc([-1.0])[0])     # negative Parallaxe ungültig


def test_absolute_helligkeit_in_10pc_gleich_scheinbar():
    # In 10 pc (Parallaxe 100 mas) sind scheinbare und absolute Helligkeit gleich
    assert physik.absolute_helligkeit([5.0], [100.0])[0] == pytest.approx(5.0)
    # 10x weiter weg -> 5 mag lichtschwächer erscheinend
    assert physik.absolute_helligkeit([10.0], [10.0])[0] == pytest.approx(5.0)


def test_tangentialgeschwindigkeit():
    # 1 Bogensekunde/Jahr in 1 pc Entfernung = 4.74 km/s
    assert physik.tangentialgeschwindigkeit([1000.0], [0.0], [1000.0])[0] == pytest.approx(4.74047)


def test_robuste_statistik_ignoriert_ausreisser():
    werte = np.r_[np.random.default_rng(0).normal(0, 1, 10_000), [1e6] * 10]
    median, sigma = physik.robuste_statistik(werte)
    assert abs(median) < 0.05
    assert sigma == pytest.approx(1.0, abs=0.05)


def test_sektorvolumen_ergibt_kugel():
    r = 50.0
    gesamt = sum(physik.sektor_volumen(45.0, b1, b2, 0, r)
                 for _ in range(8) for b1, b2 in [(-90, -30), (-30, 30), (30, 90)])
    assert gesamt == pytest.approx(4 / 3 * np.pi * r ** 3)


def test_z_werte_findet_eingebauten_ausreisser():
    rng = np.random.default_rng(1)
    farbe = pd.Series(rng.uniform(0, 2, 2000))
    wert = pd.Series(rng.normal(0, 0.1, 2000))
    wert.iloc[5] = 5.0
    z = physik.z_werte_in_farbklassen(farbe, wert, 0.25, 20)
    assert z.iloc[5] > 20
    assert (z.drop(5).abs() < 6).all()


def test_galaktisch_kartesisch_achsen():
    # Galaktisches Zentrum (l=0, b=0) liegt auf der x-Achse
    x, y, z = physik.galaktisch_kartesisch([0.0, 90.0, 0.0], [0.0, 0.0, 90.0], [10.0, 10.0, 10.0])
    assert (x[0], y[0], z[0]) == pytest.approx((10, 0, 0), abs=1e-9)
    assert (x[1], y[1], z[1]) == pytest.approx((0, 10, 0), abs=1e-9)   # l=90° -> y
    assert (x[2], y[2], z[2]) == pytest.approx((0, 0, 10), abs=1e-9)   # Nordpol -> z


def test_drehmatrix_passt_zu_astropy():
    # Die Demo-Daten rechnen l,b -> ra,dec mit astropy um. Unsere Drehmatrix muss
    # die Richtung (ra,dec) wieder exakt auf (l,b) abbilden.
    df = erzeuge_demo_daten(15, seed=8).head(200)
    a, d = np.radians(df["ra"]), np.radians(df["dec"])
    r_icrs = np.array([np.cos(d) * np.cos(a), np.cos(d) * np.sin(a), np.sin(d)])
    gx, gy, gz = physik.ICRS_ZU_GALAKTISCH @ r_icrs
    ex, ey, ez = physik.galaktisch_kartesisch(df["l"], df["b"], 1.0)
    assert np.allclose([gx, gy, gz], [ex, ey, ez], atol=1e-6)


def test_raumgeschwindigkeit():
    # Nur Radialgeschwindigkeit: Betrag bleibt erhalten, Richtung = Sichtlinie
    vx, vy, vz = physik.raumgeschwindigkeit_galaktisch([30.0], [20.0], [0.0], [0.0], [50.0], [100.0])
    assert np.hypot(np.hypot(vx, vy), vz)[0] == pytest.approx(50.0)
    # Nur Eigenbewegung: Betrag = Tangentialgeschwindigkeit
    vx, vy, vz = physik.raumgeschwindigkeit_galaktisch([30.0], [20.0], [300.0], [400.0], [np.nan], [50.0])
    v_tan = physik.tangentialgeschwindigkeit([300.0], [400.0], [50.0])[0]
    assert np.hypot(np.hypot(vx, vy), vz)[0] == pytest.approx(v_tan)


def test_z_werte_ungueltige_binbreite():
    with pytest.raises(ValueError):
        physik.z_werte_in_farbklassen(pd.Series([1.0]), pd.Series([1.0]), 0, 1)


# ---------------------------------------------------------------- Konfiguration
def test_konfiguration_fehlende_datei():
    with pytest.raises(KonfigurationsFehler):
        lade_konfiguration("gibt_es_nicht.toml")


def test_konfiguration_falsche_schalen(tmp_path):
    # Zeile mit den Schalen suchen (egal welche Werte gerade eingestellt sind)
    # und durch eine absichtlich falsch sortierte Liste ersetzen.
    import re
    original = KONFIG_PFAD.read_text(encoding="utf-8")
    text = re.sub(r"^distanz_schalen_pc\s*=.*$", "distanz_schalen_pc = [0, 30, 20]",
                  original, flags=re.MULTILINE)
    assert text != original                     # Ersetzung hat wirklich stattgefunden
    datei = tmp_path / "config.toml"
    datei.write_text(text, encoding="utf-8")
    with pytest.raises(KonfigurationsFehler):
        lade_konfiguration(datei)


# ---------------------------------------------------------------- Archiv
def test_adql_abfrage(konfig):
    abfrage = archiv.baue_adql_abfrage(konfig["abfrage"])
    grenze = 1000.0 / konfig["abfrage"]["max_distanz_pc"]   # z. B. 1000 / 50 pc = 20 mas
    assert f"parallax > {grenze:.6f}" in abfrage
    assert "LEFT OUTER JOIN" in abfrage
    assert "x.allwise_oid = w.allwise_oid" in abfrage


def test_adql_waehlt_alle_erwarteten_spalten(konfig):
    # Jede Spalte, die das Programm später braucht, muss auch abgefragt werden.
    # (Am 02.12.2026 gegen das echte Archiv geprüft: alle Namen existieren.)
    abfrage = archiv.baue_adql_abfrage(konfig["abfrage"])
    select_teil = abfrage.split("FROM")[0]
    for spalte in archiv.ERWARTETE_SPALTEN:
        assert f".{spalte}" in select_teil, spalte


def test_adql_dr3_ohne_bruecke():
    # In der DR3-Konfiguration ist keine Brückentabelle eingetragen
    abfrage = archiv.baue_adql_abfrage(lade_konfiguration(PROJEKT / "config_dr3.toml")["abfrage"])
    assert "dr3_neighbourhood" not in abfrage
    assert "g.source_id = x.source_id" in abfrage


def test_adql_dr4_mit_bruecke():
    # DR4 hat keine eigene AllWISE-Tabelle -> Umweg über den DR3-Partner
    konfig_dr4 = lade_konfiguration(PROJEKT / "config.toml")
    abfrage = archiv.baue_adql_abfrage(konfig_dr4["abfrage"])
    assert "FROM gaiadr4.gaia_source AS g" in abfrage
    assert "gaiadr4.dr3_neighbourhood AS n" in abfrage
    assert "n.probable_match = 'True'" in abfrage
    assert "n.dr3_source_id = x.source_id" in abfrage
    assert "g.source_id = x.source_id" not in abfrage     # direkter Weg wäre falsch
    # Cache und Ergebnisse dürfen die DR3-Dateien nicht überschreiben (Cache: Dateiname aus der Abfrage selbst)
    konfig_dr3 = lade_konfiguration(PROJEKT / "config_dr3.toml")
    assert archiv.cache_schluessel(abfrage) != archiv.cache_schluessel(archiv.baue_adql_abfrage(konfig_dr3["abfrage"]))
    assert konfig_dr4["ausgabe"]["ordner"].endswith("ergebnisse_dr4")


def test_normalisiere_behaelt_naechsten_dr3_partner():
    # Ein DR4-Stern mit zwei DR3-Partnern: der nähere (kleinerer Abstand) gewinnt
    df = erzeuge_demo_daten(10, seed=4).head(2).copy()
    df["source_id"] = [111, 111]
    df["w1mpro"] = [9.0, 12.0]
    df["dr3_source_id"] = [1, 2]
    df["dr3_abstand"] = [0.8, 0.1]
    norm = archiv.normalisiere(df)
    assert len(norm) == 1
    assert norm.loc[0, "dr3_source_id"] == 2
    assert norm.loc[0, "w1mpro"] == 12.0


def test_archivfehler_429_wird_erklaert():
    # So sah die echte Meldung am DR4-Release-Tag aus
    fehler = Exception("Error 429:\nUser (anonymous) has reached the maximum number "
                       "of jobs allowed per user in the queue (50).")
    meldung = archiv.erklaere_archivfehler(fehler)
    assert "überlastet" in meldung
    assert "--spalten" not in meldung          # falscher Tipp bei Überlastung
    assert "--spalten" in archiv.erklaere_archivfehler(Exception("Table not found"))


def test_normalisiere_dekodiert_bytes_und_prueft_spalten():
    df = erzeuge_demo_daten(10, seed=3).head(3)
    df.columns = [c.upper() for c in df.columns]
    df["PH_QUAL"] = [b"AAAA", b"AAUU", None]
    norm = archiv.normalisiere(df)
    assert norm["ph_qual"].tolist()[:2] == ["AAAA", "AAUU"]
    with pytest.raises(ValueError):
        archiv.normalisiere(norm.drop(columns=["ruwe"]))


# ---------------------------------------------------------------- Sektoren
def test_sektoren_alle_sterne_gezaehlt(demo, konfig):
    tab = sektoren.dichte_tabelle(demo, konfig["sektoren"])
    im_bereich = demo["schale"].notna().sum()
    assert tab["anzahl"].sum() == im_bereich
    assert tab["erwartet"].sum() == pytest.approx(im_bereich)


def test_sternhaufen_wird_als_ueberdichte_erkannt(demo, konfig):
    tab = sektoren.dichte_tabelle(demo, konfig["sektoren"])
    staerkste = tab.loc[tab["poisson_z"].idxmax()]
    # Haufen liegt bei l≈100°, b≈45°, d≈25 pc
    assert staerkste["l_von_grad"] <= 100 < staerkste["l_bis_grad"]
    assert staerkste["b_von_grad"] <= 45 < staerkste["b_bis_grad"]
    assert staerkste["r_von_pc"] <= 25 < staerkste["r_bis_pc"]
    assert staerkste["poisson_z"] > 5


def test_l_genau_360_grad():
    df = pd.DataFrame({"l": [360.0, 0.0], "b": [0.0, 0.0], "distanz_pc": [5.0, 5.0]})
    k = {"anzahl_laengen_sektoren": 8, "breiten_grenzen_grad": [-90, 90],
         "distanz_schalen_pc": [0, 10]}
    assert sektoren.ordne_sektoren_zu(df, k)["l_sektor"].tolist() == [0, 0]


# ---------------------------------------------------------------- Detektoren
def test_detektoren_finden_eingebaute_anomalien(demo, konfig):
    erg = detektoren.fuehre_alle_aus(demo, konfig)
    # Infrarot: 5 Abwärme-Sterne + 3 verdunkelte (deren Optik ist schwächer -> W1-W3 größer)
    assert len(erg["infrarot_ueberschuss"]) >= ANZAHL_IR_ANOMALIEN
    assert erg["infrarot_ueberschuss"]["auf_hauptreihe"].sum() == ANZAHL_IR_ANOMALIEN
    assert len(erg["schnelllaeufer"]) == ANZAHL_SCHNELLE
    assert (erg["schnelllaeufer"]["kategorie"] == "extrem schnell").all()
    # Die eingebauten (verdunkelten) Sterne sind die drei mit der größten Abweichung nach unten – und alle
    # gefunden. Daneben darf die Dichte-Methode einzelne echt seltene Demo-Sterne melden.
    hr = erg["hr_sonderlinge"]
    verdunkelt = demo.nlargest(ANZAHL_VERDUNKELTE, "hr_z")["source_id"]
    assert set(verdunkelt) <= set(hr["source_id"])
    # So viele Sterne stehen bei glatter Verteilung zufällig allein (Vorhersage des Detektors, Poisson): höchstens 3 σ mehr
    erwartet = hr.attrs["fehlalarme"]["erwartet"]
    assert (hr["hr_grund"] != "verdunkelt").sum() <= erwartet + 3 * np.sqrt(erwartet)
    assert (hr["hr_grund"] != "selten").sum() - ANZAHL_VERDUNKELTE <= 0.001 * len(demo)      # zweites Kriterium: echt 0,03 %
    assert (hr[hr["source_id"].isin(verdunkelt)]["richtung"] == "unter jeder Hauptreihe").all()
    assert (erg["schnelllaeufer"]["p_schnell"].isna() | (erg["schnelllaeufer"]["p_schnell"] > 0.99)).all()
    assert (erg["unsichtbare_begleiter"]["ruwe"] > konfig["ruwe"]["schwelle"]).all()

    mehrfach = detektoren.mehrfach_auffaellige(erg, demo)
    assert len(mehrfach) >= ANZAHL_VERDUNKELTE


@pytest.mark.parametrize("seed", [1, 2, 3])
def test_eingebaute_ir_anomalien_haben_saubere_flags(seed):
    # Früher bekam zufällig auch mal ein eingebauter Infrarot-Stern ein
    # Artefakt-Flag ("D000") und wurde dann nicht gefunden. Mehrere Seeds prüfen.
    df = erzeuge_demo_daten(30, seed=seed)
    ir_sterne = df[(df["w1mpro"] - df["w3mpro"]) > 1.0]
    assert len(ir_sterne) >= ANZAHL_IR_ANOMALIEN
    assert (ir_sterne["cc_flags"] == "0000").all()


def test_detektor_ohne_wise_daten_stuerzt_nicht_ab(demo, konfig):
    ohne_wise = demo.copy()
    ohne_wise[["w1mpro", "w2mpro", "w3mpro", "w4mpro"]] = np.nan
    ohne_wise["ph_qual"] = None
    ohne_wise["cc_flags"] = None
    erg = detektoren.fuehre_alle_aus(ohne_wise, konfig)
    assert erg["infrarot_ueberschuss"].empty
    assert not erg["schnelllaeufer"].empty     # andere Detektoren laufen weiter


def test_wise_qualitaet_wird_beachtet():
    df = pd.DataFrame({"ph_qual": ["AAAA", "AAUA", "AAAA", None, "AA"],
                       "cc_flags": ["0000", "0000", "00D0", "0000", "00"],
                       "w3mpro": [5.0, 5.0, 5.0, 5.0, 5.0]})
    assert detektoren.wise_band_sauber(df, "w3", ["A", "B"]).tolist() == [True, False, False, False, False]


# ---------------------------------------------------------------- Gesamtlauf
def test_kompletter_demo_lauf(tmp_path):
    text = KONFIG_PFAD.read_text(encoding="utf-8").replace(
        'ordner = "ergebnisse"', f'ordner = "{(tmp_path / "ergebnisse").as_posix()}"')
    datei = tmp_path / "config.toml"
    datei.write_text(text, encoding="utf-8")

    import main
    assert main.main(["--config", str(datei), "--demo"]) == 0
    ausgabe = tmp_path / "ergebnisse_demo"
    for name in ("bericht.md", "hr_diagramm.png", "himmelskarte.png", "infrarot.png",
                 "sektor_dichte.png", "infrarot_ueberschuss.csv", "sektor_dichte.csv"):
        assert (ausgabe / name).is_file(), name


def test_cache_wird_gelesen_ohne_internet(tmp_path, konfig, monkeypatch):
    df = erzeuge_demo_daten(20, seed=5)
    df.loc[:10, "ph_qual"] = None                      # fehlende WISE-Daten simulieren
    monkeypatch.setattr(archiv, "_frage_archiv_ab", lambda k: archiv.normalisiere(df))
    archiv.lade_daten_gecacht(dict(konfig["abfrage"]), tmp_path)                 # schreibt den Cache
    monkeypatch.setattr(archiv, "_frage_archiv_ab", lambda k: pytest.fail("Internet!"))
    geladen, meta = archiv.lade_daten_gecacht(dict(konfig["abfrage"]), tmp_path)
    assert meta["aus_cache"] and len(geladen) == len(df)
    assert geladen["source_id"].dtype == "int64"       # IDs dürfen nicht zu Kommazahlen werden


# ---------------------------------------------------------------- Archiv (Web-App-Erweiterungen)
SESAME_PROXIMA = """# Gaia DR3 5853498713190525696\t#Q1046352
#=Sca=Simbad (CfA, via client/server):    1    94ms
%C.0 PM*
%J 217.42894222 -62.67949019 = 14 29 42.946  -62 40 46.16
%S M5.5Ve C 1991AJ....101..662B =0.00028F00
%I.0 NAME Proxima Centauri
%I NAME Proxima Cen
%I Gaia DR3 5853498713190525696
%I Gaia DR2 5853498713160606720
#====Done===="""


def test_sesame_antwort_wird_zerlegt():
    info = archiv.parse_sesame(SESAME_PROXIMA)
    assert info["hauptname"] == "NAME Proxima Centauri"
    assert info["objekttyp"] == "PM*"
    assert info["spektraltyp"] == "M5.5Ve"
    assert info["dr3_source_id"] == 5853498713190525696      # exakt, ohne Rundung!
    assert info["ra"] == pytest.approx(217.42894222)
    assert archiv.parse_sesame("# xyz\n#! *** Nothing found ***\n") is None


def test_dr3_nummer_aus_text():
    df = pd.DataFrame({"gaia_dr3_id": ["Gaia DR3 4810594479418041856", None, "kaputt"]})
    nummern = archiv.ergaenze_dr3_nummer(df)["dr3_source_id"]
    assert nummern[0] == 4810594479418041856
    assert pd.isna(nummern[1]) and pd.isna(nummern[2])


def test_cache_je_abfrage(tmp_path, konfig, monkeypatch):
    aufrufe = []

    def falsches_archiv(k):                       # ersetzt den echten Internetzugriff
        aufrufe.append(k["max_distanz_pc"])
        return archiv.normalisiere(erzeuge_demo_daten(12, seed=1))

    monkeypatch.setattr(archiv, "_frage_archiv_ab", falsches_archiv)
    k = dict(konfig["abfrage"])
    df1, meta1 = archiv.lade_daten_gecacht(k, tmp_path)
    df2, meta2 = archiv.lade_daten_gecacht(k, tmp_path)          # gleiche Abfrage -> Cache
    assert aufrufe == [k["max_distanz_pc"]]
    assert meta2["aus_cache"] and not meta1["aus_cache"]
    assert meta1["adql"] == archiv.baue_adql_abfrage(k)          # Reproduzierbarkeit
    assert len(df1) == len(df2)
    k["max_distanz_pc"] = 7                                       # andere Abfrage -> neu
    archiv.lade_daten_gecacht(k, tmp_path)
    assert len(aufrufe) == 2


def test_exoplaneten_ausfall_bricht_nicht_ab(tmp_path, konfig, monkeypatch):
    import requests

    def kaputt(*a, **kw):
        raise requests.ConnectionError("kein Netz")

    monkeypatch.setattr(requests, "get", kaputt)
    planeten = archiv.lade_exoplaneten(20, konfig["exoplaneten"], tmp_path)
    assert planeten.empty and "dr3_source_id" in planeten.columns


def test_pipeline_wie_main(konfig):
    from scanner.pipeline import analysiere
    a = analysiere(archiv.normalisiere(erzeuge_demo_daten(20, seed=3)), konfig)
    assert set(a.ergebnisse) == set(detektoren.DETEKTOREN)
    assert "hr_z" in a.daten.columns and not a.dichte.empty


def test_dr3_nummern_mit_luecken_ueberleben_den_cache(tmp_path, konfig, monkeypatch):
    # DR4-Fall: manche Sterne haben keinen DR3-Partner -> Lücken in dr3_source_id.
    grosse_id = 6412595290592307840                      # 19 Stellen
    roh = erzeuge_demo_daten(12, seed=1)
    roh["dr3_source_id"] = pd.array([grosse_id] + [pd.NA] * (len(roh) - 1), dtype="Int64")
    roh["dr3_abstand"] = 0.1
    monkeypatch.setattr(archiv, "_frage_archiv_ab", lambda k: archiv.normalisiere(roh))
    archiv.lade_daten_gecacht(dict(konfig["abfrage"]), tmp_path)        # schreibt CSV
    aus_cache, _ = archiv.lade_daten_gecacht(dict(konfig["abfrage"]), tmp_path)
    assert aus_cache["dr3_source_id"].dropna().tolist() == [grosse_id]  # exakt gleich


def test_als_ganzzahl_lehnt_kommazahlen_ab():
    with pytest.raises(ValueError):
        archiv.als_ganzzahl(pd.Series([1.5e18, np.nan], name="dr3_source_id"))



@pytest.mark.parametrize("radius, dichte", [(60, 0.06), (250, 0.004)])
def test_demo_anomalien_ueberschneiden_sich_nicht(radius, dichte, konfig):
    # Auch bei dünn besetzten Daten (Galaxis-Demo) müssen alle eingebauten
    # Anomalien gefunden werden – keine Gruppe darf eine andere überschreiben.
    df = archiv.normalisiere(erzeuge_demo_daten(radius, dichte_pro_pc3=dichte, seed=21))
    daten = detektoren.bereite_vor(df, konfig["hr_diagramm"])
    erg = detektoren.fuehre_alle_aus(daten, konfig)
    assert erg["infrarot_ueberschuss"]["auf_hauptreihe"].sum() >= ANZAHL_IR_ANOMALIEN
    assert len(erg["schnelllaeufer"]) >= ANZAHL_SCHNELLE
    assert (erg["hr_sonderlinge"]["richtung"] == "unter jeder Hauptreihe").sum() >= ANZAHL_VERDUNKELTE


# ---------------------------------------------------------------- Anmeldung beim Archiv
class ErsatzGaia:
    """Spielt das Gaia-Archiv nach und merkt sich, was aufgerufen wurde."""

    def __init__(self, login_klappt=True, netzwerkfehler=0):
        self.login_klappt = login_klappt
        self.netzwerkfehler = netzwerkfehler      # so oft zuerst "Verbindung abgebrochen"
        self.logins, self.geloescht = [], []

    def login(self, **kw):
        self.logins.append(kw)
        if self.netzwerkfehler:
            self.netzwerkfehler -= 1
            import http.client
            raise http.client.RemoteDisconnected("Remote end closed connection without response")
        if not self.login_klappt:
            raise ValueError("Error logging in TAP server: 401 Unauthorized")

    def launch_job_async(self, adql, **kw):
        import astropy.table
        archiv_df = erzeuge_demo_daten(12, seed=1).head(3)
        job = type("Job", (), {"jobid": "job42", "get_results": lambda s: astropy.table.Table.from_pandas(archiv_df),
                               "get_phase": lambda s, update=False: "COMPLETED"})()
        return job

    def remove_jobs(self, ids):
        self.geloescht += ids


@pytest.fixture
def ersatz_archiv(monkeypatch):
    def einrichten(login_klappt=True):
        g = ErsatzGaia(login_klappt)
        monkeypatch.setattr(archiv, "_gaia_klasse", lambda: g)
        return g
    yield einrichten
    archiv.setze_zugangsdaten(None)          # nachfolgende Tests wieder anonym


def test_ohne_zugangsdaten_anonym(tmp_path, ersatz_archiv):
    g = ersatz_archiv()
    archiv.setze_zugangsdaten(tmp_path / "gibt_es_nicht.txt")
    archiv.lade_kachel("SELECT 1")
    assert g.logins == [] and g.geloescht == []          # anonym: nichts zu löschen
    assert archiv.anmelde_status()["angemeldet"] is False


def test_anmeldung_einmal_und_auftraege_aufraeumen(tmp_path, ersatz_archiv):
    g = ersatz_archiv()
    datei = tmp_path / "zugang.txt"
    datei.write_text("testnutzer\ngeheim\n", encoding="utf-8")
    archiv.setze_zugangsdaten(datei)
    archiv.lade_kachel("SELECT 1")
    archiv.lade_kachel("SELECT 2")
    assert len(g.logins) == 1                             # nur EINMAL anmelden
    assert g.logins[0] == {"credentials_file": str(datei)}
    assert g.geloescht == ["job42", "job42"]              # Aufträge im Nutzer-Speicher gelöscht
    status = archiv.anmelde_status()
    assert status["angemeldet"] and status["benutzer"] == "testnutzer"
    assert "geheim" not in str(status)                    # Passwort taucht nirgends auf


def test_falsche_zugangsdaten_anonym_weiter(tmp_path, ersatz_archiv):
    g = ersatz_archiv(login_klappt=False)
    datei = tmp_path / "zugang.txt"
    datei.write_text("testnutzer\nfalsch\n", encoding="utf-8")
    archiv.setze_zugangsdaten(datei)
    archiv.lade_kachel("SELECT 1")                        # läuft trotzdem (anonym)
    archiv.lade_kachel("SELECT 2")
    assert len(g.logins) == 1                             # kein Dauer-Neuversuch
    status = archiv.anmelde_status()
    assert not status["angemeldet"] and "abgelehnt" in status["fehler"]
    assert "falsch" not in status["fehler"]


def test_anmelden_interaktiv_speichert_nur_bei_erfolg(tmp_path, ersatz_archiv, monkeypatch):
    import builtins
    import getpass
    monkeypatch.setattr(builtins, "input", lambda _: "testnutzer")
    monkeypatch.setattr(getpass, "getpass", lambda _: "geheim")
    datei = tmp_path / "zugang.txt"
    ersatz_archiv(login_klappt=False)
    assert archiv.speichere_zugangsdaten_interaktiv(datei) is False and not datei.exists()
    g = ersatz_archiv(login_klappt=True)
    g.logout = lambda: None
    assert archiv.speichere_zugangsdaten_interaktiv(datei) is True
    assert datei.read_text(encoding="utf-8").splitlines() == ["testnutzer", "geheim"]



def test_netzwerkfehler_ist_kein_falsches_passwort(tmp_path, ersatz_archiv):
    # So geschehen am 02.12.2026: Server überlastet -> "RemoteDisconnected".
    # Das darf NICHT als falsches Passwort gelten; beim nächsten Zugriff erneut anmelden.
    g = ersatz_archiv()
    g.netzwerkfehler = 1
    datei = tmp_path / "zugang.txt"
    datei.write_text("testnutzer\ngeheim\n", encoding="utf-8")
    archiv.setze_zugangsdaten(datei)
    archiv.lade_kachel("SELECT 1")                         # 1. Versuch: Netzwerkfehler -> anonym
    status = archiv.anmelde_status()
    assert status["fehler"] is None and "nicht erreichbar" in status["hinweis"]
    archiv.lade_kachel("SELECT 2")                         # 2. Versuch: klappt
    assert len(g.logins) == 2 and archiv.anmelde_status()["angemeldet"]


def test_dr4_qualitaetsbedingung():
    from scanner.konfiguration import lade_konfiguration
    dr4 = archiv.baue_adql_abfrage(lade_konfiguration(PROJEKT / "config.toml")["abfrage"])
    assert "unreliable_astrometry = 'False'" in dr4 and "winning_source_id_astro = g.source_id" in dr4
    dr3 = archiv.baue_adql_abfrage(lade_konfiguration(PROJEKT / "config_dr3.toml")["abfrage"])
    assert "unreliable_astrometry" not in dr3                 # DR3 hat diese Spalte nicht


def test_zufallswert_schnell_fest_und_gleichverteilt():
    import time
    from scanner.katalog import zufallswert
    ids = np.arange(10**15, 10**15 + 1_000_000, dtype=np.int64) * 7919
    t0 = time.time()
    z = zufallswert(ids)
    assert time.time() - t0 < 2.0                           # 1 Mio. IDs in < 2 s
    assert np.array_equal(z[:100], zufallswert(ids[:100]))   # immer gleich
    assert z.min() >= 0 and z.max() < 1
    assert abs(z.mean() - 0.5) < 0.01                        # gleichmäßig verteilt
    assert np.histogram(z, bins=10)[0].min() > 95_000


# ---------------------------------------------------------------- Bahnmodell (kosmische Zeitachse)
SGRA = (8178.0, -8.0, -6.6)
SONNE_V = (11.1, 248.5, 7.25)
V_KREIS, STEIGUNG, Z_SONNE = 236.3, -0.0017, 20.8      # wie in config.toml


def bahn(x, y, z, vx, vy, vz, steigung=STEIGUNG, z_sonne=Z_SONNE):
    return physik.epizykel_parameter(np.atleast_1d(x), np.atleast_1d(y), np.atleast_1d(z),
                                     np.atleast_1d(vx), np.atleast_1d(vy), np.atleast_1d(vz),
                                     SGRA, SONNE_V, V_KREIS, 0.074, 8178.0, 2600.0,
                                     steigung_kms_pro_pc=steigung, z_sonne_pc=z_sonne)


def test_bahnmodell_werte_passen_zur_konfiguration():
    g = lade_konfiguration("config.toml")["galaxis"]
    assert (g["v_kreis_kms"], tuple(g["sonne_geschw_kms"]), g["z_sonne_pc"]) == (V_KREIS, SONNE_V, Z_SONNE)
    assert g["rotationskurve_steigung_kms_pro_kpc"] / 1000 == pytest.approx(STEIGUNG)
    # Gesamttempo der Sonne = Kreisbahn + Eigenbewegung (Schönrich: 12,24 km/s) – sonst pendelt sie unnötig
    assert SONNE_V[1] - V_KREIS == pytest.approx(12.2, abs=0.1)


def test_fuehrungsradius_loest_drehimpuls():
    for steigung in (0.0, STEIGUNG, 0.002):
        rg = physik.fuehrungsradius(np.array([8000 * 240.0, 3000 * 200.0]), V_KREIS, 8178.0, steigung)
        v = physik.kreisgeschwindigkeit(rg, V_KREIS, 8178.0, steigung)
        assert np.allclose(rg * v, [8000 * 240.0, 3000 * 200.0], rtol=1e-9)


def test_flache_kurve_wie_frueher():
    # Ohne Steigung gilt die alte Formel: kappa = sqrt(2) * Omega, gamma = sqrt(2)
    p = bahn(100.0, 50.0, 0.0, 10.0, 5.0, 0.0, steigung=0.0)
    assert p["kappa"][0] == pytest.approx(np.sqrt(2) * abs(p["s_omega"][0]))
    assert p["gamma"][0] == pytest.approx(np.sqrt(2))


def test_fallende_kurve_aendert_epizykelfrequenz():
    # kappa² = 2 Omega² (1 + dlnv/dlnR): bei fallender Kurve etwas kleiner als sqrt(2) Omega
    p = bahn(0.0, 0.0, 0.0, 0.0, 0.0, 0.0)
    beta = STEIGUNG * p["rg"][0] / physik.kreisgeschwindigkeit(p["rg"][0], V_KREIS, 8178.0, STEIGUNG)
    assert p["kappa"][0] == pytest.approx(abs(p["s_omega"][0]) * np.sqrt(2 * (1 + beta)))
    assert p["gamma"][0] > np.sqrt(2)


def test_sonne_steht_ueber_der_mittelebene():
    # Die Sonne liegt z_sonne über der Mittelebene -> schwingt bis knapp darunter durch die Ebene
    p = bahn(0.0, 0.0, 0.0, 0.0, 0.0, 0.0)
    assert p["z0"][0] == pytest.approx(Z_SONNE)
    assert physik.mittelebene_z(SGRA[0], SGRA, Z_SONNE) == pytest.approx(SGRA[2])   # Ebene geht durch Sgr A*


def test_bahn_heute_exakt():
    # Bei t = 0 muss das Modell genau die gemessenen Positionen liefern
    rng = np.random.default_rng(0)
    x, y, z = rng.normal(0, 300, (3, 500))
    v = rng.normal(0, 40, (3, 500))
    p = bahn(x, y, z, *v)
    px, py, pz = physik.epizykel_position(p, 0.0, SGRA)
    assert np.allclose([px, py, pz], [x, y, z], atol=1e-6)


def test_bahn_kreisbahn_bleibt_kreis():
    # Stern genau auf der Kreisbahn (v = v_kreis, tangential) -> Radius bleibt konstant
    X, Y = -6000.0, 0.0                                   # 6 kpc vom Zentrum, auf der Linie zur Sonne
    x, y = X + SGRA[0], Y + SGRA[1]
    # v_gc = (0, v_kreis(6 kpc)) km/s  (gleicher Drehsinn wie die Sonne) -> relativ zur Sonne:
    v = float(physik.kreisgeschwindigkeit(6000.0, V_KREIS, 8178.0, STEIGUNG))
    z = float(physik.mittelebene_z(x, SGRA, Z_SONNE))
    p = bahn(x, y, z, 0 - SONNE_V[0], v - SONNE_V[1], 0 - SONNE_V[2])
    for t in (10, 100, 500, 1000):
        px, py, _ = physik.epizykel_position(p, t, SGRA)
        assert np.hypot(px - SGRA[0], py - SGRA[1])[0] == pytest.approx(6000, rel=1e-6)


def test_bahn_sonne_umlauf():
    # Die Sonne (Position 0, Geschwindigkeit 0 relativ zu sich selbst) braucht ~2*pi*R/v
    p = bahn(0, 0, 0, 0, 0, 0)
    umlauf = 2 * np.pi / abs(p["s_omega"][0])
    assert 200 < umlauf < 240                              # bekannt: ~220–230 Mio. Jahre
    # Die Sonne ist etwas schneller als die Kreisgeschwindigkeit -> sie pendelt radial
    # (Epizykel) zwischen Rg - A und Rg + A. Die Pendelperiode ist um den Faktor sqrt(2)
    # kürzer als der Umlauf, darum steht sie nach einem Umlauf NICHT genau am Start.
    A = np.hypot(p["a"][0], p["b"][0])
    radien = []
    for t in np.linspace(0, umlauf, 400):
        x1, y1, _ = physik.epizykel_position(p, t, SGRA)
        radien.append(np.hypot(x1[0] - SGRA[0], y1[0] - SGRA[1]))
    assert min(radien) >= p["rg"][0] - A - 1 and max(radien) <= p["rg"][0] + A + 1
    assert min(radien) == pytest.approx(p["rg"][0] - A, abs=5)     # Umkehrpunkte werden erreicht
    # Exzentrizität der Sonnenbahn: in der Literatur ~0,06 (A ≈ 0,5 kpc). Mit den alten, nicht
    # zueinander passenden Werten (230 / 245 km/s) waren es ~0,07.
    assert 0.05 < A / p["rg"][0] < 0.066


def test_bahn_kurzzeit_wie_geradeaus():
    # Über kurze Zeit muss das Bahnmodell zur Geschwindigkeit passen (Bewegung im Ruhesystem der Galaxis)
    p = bahn(20.0, -15.0, 5.0, 30.0, -20.0, 10.0)
    dt = 0.01                                              # 10 000 Jahre
    x1, y1, z1 = physik.epizykel_position(p, dt, SGRA)
    erwartet = (np.array([30.0, -20.0, 10.0]) + SONNE_V) * physik.PC_PRO_MYR_PRO_KMS * dt
    gemessen = np.array([x1[0] - 20.0, y1[0] + 15.0, z1[0] - 5.0])
    assert np.allclose(gemessen, erwartet, rtol=0.02, atol=0.002)


def test_bahn_vertikale_schwingung():
    p = bahn(0, 0, 50.0, 0, 0, -SONNE_V[2])                # 50 pc über b = 0, vertikal in Ruhe
    periode = 2 * np.pi / p["nu"][0]
    assert 70 < periode < 100                              # ~85 Mio. Jahre in Sonnennähe
    x_halb, _, z_halb = physik.epizykel_position(p, periode / 2, SGRA)
    mitte = physik.mittelebene_z(x_halb[0], SGRA, Z_SONNE)
    # 70,8 pc über der Mittelebene -> eine halbe Periode später 70,8 pc darunter
    assert (z_halb[0] - mitte) == pytest.approx(-(50.0 + Z_SONNE), rel=0.01)



def test_laufender_auftrag_wird_sofort_abgebrochen(monkeypatch):
    # Früher: "Anhalten" wirkte erst nach dem Ende der Kachel (bis zu 30 min).
    gesendet = []

    class Verbindung:
        def execute_tappost(self, subcontext, data):
            gesendet.append((subcontext, data))

    class LangerAuftrag:
        jobid = "job7"
        connHandler = Verbindung()

        def get_phase(self, update=False):
            return "EXECUTING"                       # läuft und läuft …

    class Archiv:
        def launch_job_async(self, adql, **kw):
            assert kw.get("background") is True      # im Hintergrund starten, nicht blockieren
            return LangerAuftrag()

    monkeypatch.setattr(archiv, "_gaia_klasse", lambda: Archiv())
    archiv.setze_zugangsdaten(None)
    abfragen = {"n": 0}

    def abbrechen():
        abfragen["n"] += 1
        return abfragen["n"] >= 3                    # beim 3. Nachfragen: Nutzer klickt "Anhalten"

    import time
    t0 = time.time()
    with pytest.raises(archiv.DownloadAbgebrochen):
        archiv.lade_kachel("SELECT 1", abbrechen=abbrechen, pruef_intervall_s=0.01)
    assert time.time() - t0 < 1.0
    assert gesendet == [("async/job7/phase", "PHASE=ABORT")]   # Abbruch wirklich ans Archiv geschickt


def test_2mass_join_in_abfragen():
    """2MASS hängt über die offizielle Zuordnung an – bei DR4 über die DR3-Nummer."""
    k3 = lade_konfiguration(PROJEKT / "config_dr3.toml")
    k4 = lade_konfiguration(PROJEKT / "config.toml")
    scan = archiv.baue_adql_abfrage(k3["abfrage"])
    assert "t.ks_m" in scan and "tmass_ph_qual" in scan
    assert "ON g.source_id = tx.source_id" in scan
    assert "tj.original_psc_source_id = t.designation" in scan
    nah = next(s for s in k3["galaxis"]["schichten"] if s.get("mit_wise"))
    kachel = archiv.baue_kachel_abfrage(nah, k4["abfrage"], k3["galaxis"], 0, 10)
    assert "ON n.dr3_source_id = tx.source_id" in kachel                # DR4 -> Brücke -> 2MASS
    ohne_wise = next(s for s in k3["galaxis"]["schichten"] if not s.get("mit_wise"))
    assert "tmass" not in archiv.baue_kachel_abfrage(ohne_wise, k3["abfrage"], k3["galaxis"], 0, 10)
    aus = {**k3["abfrage"], "tmass_crossmatch": ""}                    # abschaltbar
    assert "tmass" not in archiv.baue_adql_abfrage(aus)


# ---------------------------------------------------------------- Positionsabgleich (TESS)
def test_winkelabstand_und_epoche():
    assert physik.winkelabstand_bogensek(10.0, 20.0, 10.0, 20.0) == pytest.approx(0.0, abs=1e-9)
    assert physik.winkelabstand_bogensek(0.0, 0.0, 0.0, 1.0) == pytest.approx(3600.0)
    # Über den Nullmeridian hinweg (359,9° <-> 0,1° liegen nah beieinander)
    assert physik.winkelabstand_bogensek(359.9, 0.0, 0.1, 0.0) == pytest.approx(720.0, rel=1e-6)
    # 1000 mas/Jahr nach Norden, 16 Jahre zurück -> 16" weiter südlich
    ra, dec = physik.position_zur_epoche(50.0, 10.0, 0.0, 1000.0, -16.0)
    assert physik.winkelabstand_bogensek(50.0, 10.0, ra, dec) == pytest.approx(16.0, rel=1e-6)
    assert dec < 10.0
    # pmra ist μα* (schon mal cos δ): auch bei δ = 60° ergibt 1000 mas/Jahr genau 1"/Jahr
    ra, dec = physik.position_zur_epoche(50.0, 60.0, 1000.0, 0.0, 10.0)
    assert physik.winkelabstand_bogensek(50.0, 60.0, ra, dec) == pytest.approx(10.0, rel=1e-4)
    # fehlende Eigenbewegung -> Position bleibt
    assert physik.position_zur_epoche(1.0, 2.0, np.nan, np.nan, -16.0) == pytest.approx((1.0, 2.0))


def test_partner_im_umkreis_sortiert_nach_abstand():
    idx, abstand = physik.partner_im_umkreis(100.0, -30.0, [100.0, 100.0, 100.0005, 120.0],
                                             [-30.0003, -30.0, -30.0, -30.0], 2.0)
    # Abstände: Index 1 = 0", Index 0 = 1,08", Index 2 = 0,0005° · cos(30°) = 1,56", Index 3 weit weg
    assert list(idx) == [1, 0, 2]
    assert list(abstand) == sorted(abstand) and abstand[-1] <= 2.0


def test_tess_zuordnung_braucht_die_eigenbewegung():
    """Schneller Nachbarstern: Ohne Rückrechnung auf 2000 läge der TOI 16" daneben."""
    from webapp.dienst import TessKatalog
    k = lade_konfiguration(PROJEKT / "config.toml")
    tess = TessKatalog(k, "unbenutzt")
    # TOI-Position (Epoche 2000) = Gaia-Position (2016) minus 16 Jahre Bewegung
    ra0, dec0 = physik.position_zur_epoche(200.0, 15.0, 0.0, -1000.0, -16.0)
    tess.tabelle = pd.DataFrame({"toi": ["700.01"], "tid": [150428135], "tfopwg_disp": ["CP"],
                                 "ra": [float(ra0)], "dec": [float(dec0)], "st_pmra": [0.0], "st_pmdec": [-1000.0],
                                 "st_dist": [31.0], "pl_orbper": [37.4], "pl_rade": [1.1], "pl_eqt": [270.0]})
    stern = {"ra": 200.0, "dec": 15.0, "pmra": 0.0, "pmdec": -1000.0}
    treffer = tess.fuer_stern(stern, referenzepoche=2016.0)
    assert len(treffer) == 1 and treffer[0]["toi"] == "700.01" and treffer[0]["abstand_bogensek"] < 0.01
    assert treffer[0]["status_text"] == "bestätigter Planet"
    # Ohne Eigenbewegung würde der Abgleich scheitern (16" > 2")
    assert tess.fuer_stern({**stern, "pmdec": 0.0}, referenzepoche=2016.0) == []
    # Katalog noch nicht geladen -> None (nicht blockieren)
    leer = TessKatalog(k, "unbenutzt")
    leer.starte_laden = lambda: None
    assert leer.fuer_stern(stern, 2016.0) is None


def test_abgelaufene_sitzung_wird_genau_einmal_erneuert(monkeypatch):
    """401 'Credentials expiration' -> Cookie weg, neu anmelden, EIN neuer Versuch (keine Schleife)."""
    class ErsatzGaia:
        abmeldungen = 0

        def logout(self):
            ErsatzGaia.abmeldungen += 1

    monkeypatch.setattr(archiv, "_gaia_klasse", lambda: ErsatzGaia())
    abgelaufen = RuntimeError("Error 401: HTTP Status 401 – Unauthorized. Message: Credentials expiration")
    versuche = []

    def erst_401_dann_ok(Gaia):
        versuche.append(1)
        if len(versuche) == 1:
            raise abgelaufen
        return "daten"

    assert archiv.mit_sitzungs_erneuerung(erst_401_dann_ok) == "daten"
    assert len(versuche) == 2 and ErsatzGaia.abmeldungen == 1

    def immer_401(Gaia):
        versuche.append(1)
        raise abgelaufen

    versuche.clear()
    with pytest.raises(RuntimeError):
        archiv.mit_sitzungs_erneuerung(immer_401)
    assert len(versuche) == 2                                  # genau ein Wiederholungsversuch

    def anderer_fehler(Gaia):
        versuche.append(1)
        raise RuntimeError("Error 500")

    versuche.clear()
    with pytest.raises(RuntimeError):
        archiv.mit_sitzungs_erneuerung(anderer_fehler)
    assert len(versuche) == 1                                  # andere Fehler: kein neuer Versuch
    assert archiv.ist_sitzung_abgelaufen(abgelaufen) and not archiv.ist_sitzung_abgelaufen(RuntimeError("401 falsches Passwort x"))


def test_unzuverlaessige_messungen_werden_ausgeklammert():
    from scanner.pipeline import analysiere
    k = lade_konfiguration(PROJEKT / "config.toml")
    roh = archiv.normalisiere(erzeuge_demo_daten(30))
    schlecht = detektoren.ist_unzuverlaessig(roh, k["qualitaet"]["min_vertrauen"])
    assert 0 < schlecht.sum() < 0.1 * len(roh)
    a = analysiere(roh, k)
    assert len(a.daten) == len(roh) - schlecht.sum()
    assert not detektoren.ist_unzuverlaessig(roh.drop(columns=["fidelity"]), 0.5).any()
    assert not detektoren.ist_unzuverlaessig(roh.assign(fidelity=np.nan), 0.5).any()   # unbekannt != verdächtig


# ---------------------------------------------------------------- Genaue Bahn (galpy) und Population
def test_galpy_bahn_beginnt_an_der_gemessenen_position():
    from astropy import units as u
    from astropy.coordinates import SkyCoord
    b = physik.integriere_bahn(66.37, 17.03, 47.2, 100.0, -28.0, 39.0, 20.0, 41, "McMillan17", (11.1, 12.24, 7.25), 20.8)
    heute = int(np.flatnonzero(b["t_myr"] == 0)[0])
    erwartet = SkyCoord(ra=66.37 * u.deg, dec=17.03 * u.deg, distance=47.2 * u.pc).galactic.cartesian
    assert [b["x"][heute], b["y"][heute], b["z"][heute]] == pytest.approx(
        [erwartet.x.value, erwartet.y.value, erwartet.z.value], abs=1e-6)
    assert b["t_myr"][0] == -20 and b["t_myr"][-1] == 20 and np.all(np.diff(b["t_myr"]) > 0)
    # Kurz nach "heute" passt die Bewegung zur gemessenen Geschwindigkeit (Ruhesystem der Milchstraße)
    assert b["rperi_kpc"] < 8.21 < b["rapo_kpc"] and not b["ohne_radialgeschwindigkeit"]


def test_galpy_sonnenbahn_wie_in_der_literatur():
    b = physik.integriere_bahn(0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 120.0, 121, "McMillan17", (11.1, 12.24, 7.25), 20.8)
    assert 0.04 < b["exzentrizitaet"] < 0.08                # Sonnenbahn: e ≈ 0,06
    assert 200 < b["umlauf_myr"] < 240                      # ~220 Mio. Jahre
    assert 0.05 < b["zmax_kpc"] < 0.15                      # ~100 pc über die Scheibe


def test_population_nach_bensby():
    p = physik.populations_wahrscheinlichkeit(*physik.geschwindigkeit_lsr([-42.0, 0.0, 30.0], [-19.0, -12.0, -260.0],
                                                                          [-1.0, -7.0, 90.0], (11.1, 12.24, 7.25)))
    summe = sum(p.values())
    assert np.allclose(summe, 1.0)
    assert p["duenne_scheibe"][0] > 0.9 and p["duenne_scheibe"][1] > 0.9    # Hyaden, ruhender LSR-Stern
    assert p["halo"][2] > 0.99                                              # 250 km/s Nachlauf -> Halo


# ---------------------------------------------------------------- Gravitativ gebunden?
def _paar(ra2, dec2, v_bahn_kms=(0.0, 0.0), plx2=20.0, rv_ref=25.0):
    """Bezugsstern bei 50 pc; Nachbar mit derselben 3D-Bewegung (+ kleiner Bahnbewegung quer)."""
    d = 50.0
    r1, o1, n1 = physik._icrs_achsen(60.0, 20.0)
    k = physik.KMS_PRO_AE_PRO_JAHR * d / 1000.0
    v = rv_ref * r1 + k * 120.0 * o1 + k * (-40.0) * n1
    _, o2, n2 = physik._icrs_achsen(ra2, dec2)
    pmra2 = (o2 @ v + v_bahn_kms[0]) / k
    pmdec2 = (n2 @ v + v_bahn_kms[1]) / k
    ref = {"ra": 60.0, "dec": 20.0, "pmra": 120.0, "pmdec": -40.0, "parallax": 20.0, "parallax_error": 0.02,
           "distanz_pc": d, "radial_velocity": rv_ref}
    nachbar = {"ra": np.array([ra2]), "dec": np.array([dec2]), "pmra": np.array([pmra2]), "pmdec": np.array([pmdec2]),
               "parallax": np.array([plx2]), "parallax_error": np.array([0.02])}
    return physik.gebunden_pruefung(ref, nachbar, 1.0, np.array([0.8]))


def test_weiter_doppelstern_ist_gebunden():
    # 40" Abstand bei 50 pc = 2000 AE ≈ 0,0097 pc; Fluchtgeschwindigkeit dort ~1,3 km/s
    b = _paar(60.0 + 40 / 3600 / np.cos(np.radians(20)), 20.0, v_bahn_kms=(0.3, 0.2))
    assert b["s_pc"][0] == pytest.approx(0.0097, rel=0.02)
    assert 1.0 < b["v_flucht_kms"][0] < 1.6 and b["gebunden"][0]
    assert not _paar(60.0 + 40 / 3600, 20.0, v_bahn_kms=(3.0, 0.0))["gebunden"][0]      # zu schnell
    assert not _paar(60.0 + 40 / 3600, 20.0, plx2=19.5)["gebunden"][0]                  # andere Entfernung
    weit = _paar(65.0, 20.0)                               # ~4 pc: weit jenseits des Gezeitenradius (~1,6 pc)
    assert weit["s_pc"][0] > 2 * weit["gezeitenradius_pc"][0] and not weit["gebunden"][0]


def test_perspektive_wird_herausgerechnet():
    # Gleiche 3D-Bewegung, 1° auseinander: die Eigenbewegungen unterscheiden sich sichtbar,
    # trotzdem darf KEIN Tempo-Unterschied herauskommen
    b = _paar(61.0, 20.5)
    assert b["dv_quer_kms"][0] == pytest.approx(0.0, abs=1e-9)
    # Gegenprobe: Einfach die Eigenbewegungen abziehen (ohne Perspektive) ergäbe einen falschen Unterschied,
    # viel größer als die Fluchtgeschwindigkeit dort – das Paar würde fälschlich als "nicht gebunden" gelten
    r1, o1, n1 = physik._icrs_achsen(60.0, 20.0)
    k = physik.KMS_PRO_AE_PRO_JAHR * 50.0 / 1000.0
    v = 25.0 * r1 + k * 120.0 * o1 - k * 40.0 * n1
    _, o2, n2 = physik._icrs_achsen(61.0, 20.5)
    naiv = np.hypot(o2 @ v - k * 120.0, n2 @ v + k * 40.0)
    assert naiv > 4 * b["v_flucht_kms"][0]                  # ~0,6 km/s gegen 0,13 km/s Fluchtgeschwindigkeit


def test_masse_aus_helligkeit():
    m = physik.masse_aus_helligkeit([4.6, 9.5, 13.0, np.nan], [0.8, 2.0, 0.2, 1.0], 3.0, 9.5)
    assert m[0] == pytest.approx(1.0, abs=0.02) and m[1] == pytest.approx(0.449)
    assert m[2] == pytest.approx(physik.MASSE_WEISSER_ZWERG) and m[3] == 1.0
    # Rangfolge: Gaias Masse vor Ks-Formel vor Tabelle; außerhalb ihres Bereichs gilt die Ks-Formel nicht
    m = physik.masse_aus_helligkeit([11.0] * 4, [2.8] * 4, 3.0, 9.5, [8.0, 8.0, 3.0, np.nan], [0.5, np.nan, np.nan, np.nan])
    assert m == pytest.approx(np.array([0.5, float(physik.masse_aus_ks(8.0)), 0.273, 0.273]))
    # Sonnenähnlicher Stern mit der Ks-Messung eines schwachen Nachbarn: Die Ks-Formel (0,18) darf nicht greifen
    assert physik.masse_aus_helligkeit([4.5], [0.8], 3.0, 9.5, [8.0])[0] == pytest.approx(1.015)


def test_masse_aus_ks_an_bekannten_sternen():
    """Die zwei Beispiele, die die Autoren mit ihrem eigenen Programm nennen (github.com/awmann/M_-M_K-), samt ihren Fehlern."""
    def m(ks, distanz_pc):
        return float(physik.masse_aus_ks(ks - 5 * np.log10(distanz_pc / 10)))
    assert m(8.782, 14.55) == pytest.approx(0.1803, abs=0.0047)                    # GJ 1214
    assert m(10.296, 1000 / 80.4512) == pytest.approx(0.0898, abs=0.0023)          # TRAPPIST-1
    assert np.isnan(physik.masse_aus_ks([4.0, 11.5])).all()


def test_position_zur_epoche_gegen_astropy():
    """Barnards Stern, ein Stern nahe am Himmelspol und ein gewöhnlicher Stern über 20,5 Jahre (die längste Spanne im Programm:
    Gaia 2017,5 -> 2MASS 1997): gleich mit astropys apply_space_motion auf 0,1 Millibogensekunden. Der Rest ist die Lichtlaufzeit,
    die astropy mitrechnet. Die lineare Formel liegt bei beiden schnellen Sternen um ein Vielfaches davon daneben."""
    import astropy.units as u
    from astropy.coordinates import SkyCoord
    from astropy.time import Time
    sterne = [(269.448, 4.739, -801.551, 10362.394, 546.976, -110.5), (40.0, 89.9, 900.0, -500.0, 50.0, 30.0), (200.0, -35.0, 80.0, 20.0, 10.0, 5.0)]
    dt = -20.5
    for ra, dec, pmra, pmdec, plx, rv in sterne:
        c = SkyCoord(ra * u.deg, dec * u.deg, pm_ra_cosdec=pmra * u.mas / u.yr, pm_dec=pmdec * u.mas / u.yr, distance=(1000 / plx) * u.pc,
                     radial_velocity=rv * u.km / u.s, obstime=Time(2017.5, format="jyear", scale="tcb")).apply_space_motion(dt=dt * u.yr)
        r, d = physik.position_zur_epoche(ra, dec, pmra, pmdec, dt, plx, rv)
        assert physik.winkelabstand_bogensek(r, d, c.ra.deg, c.dec.deg) < 1e-4
        linear = (ra + pmra * dt / 3.6e6 / np.cos(np.radians(dec)), dec + pmdec * dt / 3.6e6)
        assert pmdec == 20.0 or physik.winkelabstand_bogensek(*linear, c.ra.deg, c.dec.deg) > 0.1


def test_umrechnungen_aus_definierten_werten():
    import astropy.constants as k
    import astropy.units as u
    assert physik.KMS_PRO_AE_PRO_JAHR == pytest.approx((1 * u.AU / u.yr).to_value(u.km / u.s), rel=1e-12)
    assert physik.PC_PRO_MYR_PRO_KMS == pytest.approx((1 * u.km / u.s).to_value(u.pc / u.Myr), rel=1e-12)
    assert physik.G_PC_KMS2_PRO_MSONNE == pytest.approx(k.GM_sun.to_value(u.pc * (u.km / u.s) ** 2), rel=1e-7)


# ---------------------------------------------------------------- Paket B: bessere Detektoren
def test_nachbarn_im_diagramm():
    rng = np.random.default_rng(1)
    farbe = np.concatenate([rng.normal(1.0, 0.02, 500), [3.0, np.nan]])      # dichte Gruppe + Einzelgänger + ohne Wert
    hell = np.concatenate([rng.normal(6.0, 0.05, 500), [2.0, 5.0]])
    n = diagramm.nachbarn_im_diagramm(farbe, hell, 0.08, 0.3)
    assert (n[:500] > 100).all() and n[500] == 0 and n[501] == -1


def test_ruwe_schwelle_je_helligkeit():
    rng = np.random.default_rng(2)
    g = np.concatenate([rng.uniform(6, 7, 400), rng.uniform(14, 15, 400)])
    ruwe = np.concatenate([rng.normal(1.3, 0.1, 400), rng.normal(1.0, 0.03, 400)])   # helle Sterne streuen mehr
    s = physik.robuste_schwelle_je_klasse(g, ruwe, 0.5, 5.0, 1.4, 50)
    assert (s[:400] > 1.7).all()                         # hell: höhere Schwelle
    assert (s[400:] == 1.4).all()                        # lichtschwach: Untergrenze 1,4 gilt


def test_tempo_gegen_den_lokalen_ruhestandard():
    sonne = (11.1, 12.24, 7.25)
    # Ein Stern, der im LSR ruht, bewegt sich relativ zur Sonne genau entgegengesetzt zu ihr
    v, voll = physik.tempo_gegen_lsr([30.0], [10.0], [-11.1], [-12.24], [-7.25], [True], sonne)
    assert v[0] == pytest.approx(0.0, abs=1e-9) and voll[0]
    # Ohne Radialgeschwindigkeit zählt nur der Teil quer zur Blickrichtung (Blick entlang x)
    v, voll = physik.tempo_gegen_lsr([0.0], [0.0], [0.0], [200.0], [0.0], [False], sonne)
    assert v[0] == pytest.approx(np.hypot(200.0 + 12.24, 7.25)) and not voll[0]


def test_infrarot_vergleicht_ueber_ks(konfig):
    roh = archiv.normalisiere(erzeuge_demo_daten(60, seed=4))
    d = detektoren.bereite_vor(roh, konfig["hr_diagramm"])
    erg = detektoren.finde_infrarot_ueberschuss(d, konfig["infrarot"])
    assert set(erg["ir_basis"]) <= {"Ks", "W1"} and len(erg) >= ANZAHL_IR_ANOMALIEN
    ohne_ks = detektoren.finde_infrarot_ueberschuss(d, dict(konfig["infrarot"], basis="w1"))
    assert (ohne_ks["ir_basis"] == "W1").all()
    sauber = detektoren.tmass_ks_sauber(pd.DataFrame({"ks_m": [9.0, 3.0, 9.0, np.nan], "tmass_ph_qual": ["AAA", "AAA", "AAC", "AAA"]}),
                                        ["A", "B"], 4.5)
    assert sauber.tolist() == [True, False, False, False]          # gut | überbelichtet | schlechte Qualität | fehlt


def test_grenzen_der_bahn_naeherung():
    # gleiche Fälle wie in bahn.test.ts: Python und Oberfläche müssen übereinstimmen
    p = physik.epizykel_parameter(np.array([0, 120, 50, 50.0]), np.array([0, -80, 20, 20.0]), np.array([0, 35, 10, 10.0]),
                                  np.array([0, 25, -40, 20.0]), np.array([0, -12, -480, -30.0]), np.array([0, 8, 30, 150.0]),
                                  SGRA, SONNE_V, V_KREIS, 0.074, 8178.0, 2600.0, STEIGUNG, Z_SONNE, max_hoehe_pc=1000.0)
    assert p["darstellbar"].tolist() == [True, True, True, False]      # rückläufig + fast kreisförmig: darstellbar
    assert p["gueltig"][3]                         # radial in Ordnung – nur die senkrechte Schwingung ist zu groß

def test_demo_hauptreihe_wie_bei_echten_sternen(konfig):
    """Die künstlichen Sterne müssen so liegen wie echte: höchstens vereinzelt „unter jeder Hauptreihe“ (echt: 2 von 10 000) –
    abgesehen von den Sternen, die absichtlich verdunkelt eingebaut sind."""
    from scanner.demo_daten import ANZAHL_VERDUNKELTE
    roh = erzeuge_demo_daten(100.0, dichte_pro_pc3=0.01, seed=3)
    d = detektoren.bereite_vor(roh, konfig["hr_diagramm"])
    t = detektoren.finde_hr_sonderlinge(d, detektoren.einstellungen_fuer("hr_sonderlinge", konfig))
    dunkel = t[t["hr_grund"] != "selten"]
    assert int(t.attrs["fehlalarme"]["verdunkelt_bewertet"]) > 0.8 * len(roh)         # der Test lief wirklich
    assert len(dunkel) <= ANZAHL_VERDUNKELTE + 0.001 * len(roh)
