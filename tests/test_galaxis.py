"""Tests für die Galaxis-Karte: Kacheln, Katalog, Objekte, Binärformat, Download, API.

Alles ohne Internet: Archiv und VizieR werden durch Ersatzfunktionen ersetzt.
"""

from __future__ import annotations

import io
import json
import sys
import time
import zipfile
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

PROJEKT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJEKT))

from scanner import archiv, detektoren, kacheln, objekte  # noqa: E402
from scanner.demo_daten import erzeuge_demo_daten  # noqa: E402
from scanner.physik import entfernung_posterior  # noqa: E402
from scanner.katalog import Katalog, bereite_kachel_auf, werte_je_id, zufallswert  # noqa: E402
from scanner.konfiguration import lade_konfiguration  # noqa: E402
from webapp import binaer  # noqa: E402


def konfig_mit_tmp(tmp_path: Path, kachel_stufe: int | None = None) -> Path:
    """config.toml kopieren, aber Katalog und Cache in den Test-Ordner umleiten."""
    text = (PROJEKT / "konfiguration" / "config.toml").read_text(encoding="utf-8")
    text = text.replace('grundordner = ".."', 'grundordner = "."')
    text = text.replace('katalog_ordner     = "daten/katalog"', f'katalog_ordner = "{(tmp_path / "katalog").as_posix()}"')
    text = text.replace('cache_ordner           = "daten/cache"', f'cache_ordner = "{(tmp_path / "cache").as_posix()}"')
    text = text.replace('releases               = { dr4 = "config.toml", dr3 = "config_dr3.toml" }',
                        f'releases = {{ dr4 = "{(PROJEKT / "konfiguration" / "config.toml").as_posix()}", '
                        f'dr3 = "{(PROJEKT / "konfiguration" / "config_dr3.toml").as_posix()}" }}')
    # Tests laufen ohne Internet: kein Laden der Spektroskopie-Kataloge beim Start
    text = text.replace("aktiv              = true", "aktiv              = false")
    if kachel_stufe is not None:
        text = text.replace("kachel_stufe       = 2", f"kachel_stufe = {kachel_stufe}")
    datei = tmp_path / "config.toml"
    datei.write_text(text, encoding="utf-8")
    return datei


@pytest.fixture(scope="module")
def konfig():
    return lade_konfiguration(PROJEKT / "konfiguration" / "config.toml")


def schicht(konfig, name):
    return next(s for s in konfig["galaxis"]["schichten"] if s["name"] == name)


def bj_kachel(n=300, seed=0):
    """Rohdaten wie eine Archiv-Kachel einer Bailer-Jones-Schicht."""
    df = erzeuge_demo_daten(40, seed=seed).head(n).copy()
    df["parallax_error"] = df["parallax"] / df["parallax_over_error"]
    d = 1000.0 / df["parallax"]
    df["r_med_geo"], df["r_lo_geo"], df["r_hi_geo"] = d, d * 0.9, d * 1.1
    return df


# ---------------------------------------------------------------- Kacheln
def test_kacheln_decken_alles_lueckenlos_ab():
    assert kacheln.anzahl_kacheln(0) == 12
    assert kacheln.anzahl_kacheln(2) == 192
    for stufe in (0, 2):
        bisher = -1
        for k in range(kacheln.anzahl_kacheln(stufe)):
            von, bis = kacheln.kachel_bereich(stufe, k)
            assert von == bisher + 1               # keine Lücke, keine Überlappung
            assert kacheln.kachel_von(von, stufe) == k == kacheln.kachel_von(bis, stufe)
            bisher = bis
        assert bisher == 12 * 4 ** 12 * 2 ** 35 - 1   # Ende des Stufe-12-Bereichs
    with pytest.raises(ValueError):
        kacheln.kachel_bereich(0, 12)


def test_kachel_abfrage(konfig):
    g, a = konfig["galaxis"], konfig["abfrage"]
    nah = archiv.baue_kachel_abfrage(schicht(konfig, "nah"), a, g, 10, 20)
    assert "BETWEEN 10 AND 20" in nah and "allwise" in nah and "r_med_geo" not in nah
    fern = archiv.baue_kachel_abfrage(schicht(konfig, "fern"), a, g, 10, 20)
    assert "JOIN external.gaiaedr3_distance AS d" in fern and "random_index" in fern
    assert "allwise" not in fern


# ---------------------------------------------------------------- VizieR & Objekte
VIZIER_ANTWORT = """#
#   VizieR Astronomical Server
_Glon\t_Glat\tName\tRsun\t[Fe/H]
deg\tdeg\t\tkpc\t
------\t------\t----\t----\t----
305.895740\t-44.889686\tNGC 104\t4.3\t-0.76
152.298230\t-89.382852\tNGC 288\t8.1\t-1.24
10.0\t5.0\tohne Entfernung\t\t
"""


def test_vizier_und_vereinheitlichung():
    roh = archiv.parse_vizier_tsv(VIZIER_ANTWORT)
    assert list(roh.columns) == ["_Glon", "_Glat", "Name", "Rsun", "[Fe/H]"] and len(roh) == 3
    o = {"typ": "kugelsternhaufen", "name": "Name", "entfernung": "Rsun", "einheit": "kpc", "extra": ["[Fe/H]"]}
    df = objekte.vereinheitliche(roh, o)
    assert len(df) == 2                                   # Zeile ohne Entfernung fällt weg
    assert df.loc[0, "distanz_pc"] == pytest.approx(4300)  # kpc -> pc
    assert np.hypot(np.hypot(df.loc[0, "x"], df.loc[0, "y"]), df.loc[0, "z"]) == pytest.approx(4300)
    assert df.loc[0, "extra"] == {"[Fe/H]": -0.76}


def test_entfernung_einheiten():
    w = pd.Series(["2", "0.5", "", "-1"])
    assert objekte.entfernung_in_pc(w, "mas").tolist()[:2] == [500.0, 2000.0]
    assert objekte.entfernung_in_pc(w, "mas")[3:].isna().all()     # negative Parallaxe ungültig
    with pytest.raises(ValueError):
        objekte.entfernung_in_pc(w, "lichtjahre")


def test_planetensysteme_gruppiert():
    p = pd.DataFrame({"pl_name": ["A b", "A c", "B b"], "hostname": ["A", "A", "B"],
                      "ra": [10.0, 10.0, 200.0], "dec": [5.0, 5.0, -30.0], "sy_dist": [12.0, 12.0, 40.0],
                      "gaia_dr3_id": ["Gaia DR3 1", "Gaia DR3 1", None]})
    df = objekte.planetensysteme(p)
    assert len(df) == 2
    a = df[df["name"] == "A"].iloc[0]
    assert a["extra"]["anzahl"] == 2 and a["extra"]["planeten"] == ["A b", "A c"]


# ---------------------------------------------------------------- Katalog
def test_kachel_aufbereitung(konfig):
    r0 = konfig["galaxis"]["r0_pc"]
    nah = bereite_kachel_auf(bj_kachel(), schicht(konfig, "nah"), r0)
    assert (nah["distanz_quelle"] == "parallaxe").all()
    assert np.allclose(nah["distanz_pc"], entfernung_posterior(nah["parallax"], nah["parallax_error"], (0.5,))[:, 0])
    assert np.allclose(nah["distanz_pc"], 1000 / nah["parallax"], rtol=0.06)      # genau gemessen: nahe am Kehrwert
    assert np.allclose(np.sqrt(nah.x**2 + nah.y**2 + nah.z**2), nah["distanz_pc"], rtol=1e-4)
    fern = bereite_kachel_auf(bj_kachel(), schicht(konfig, "fern"), r0)
    assert (fern["distanz_quelle"] == "bailer_jones").all()
    # Zufallswert: fest (gleiche ID -> gleicher Wert) und zwischen 0 und 1
    assert np.array_equal(zufallswert([123, 456]), zufallswert([123, 456]))
    assert ((nah["zufall"] >= 0) & (nah["zufall"] < 1)).all()


@pytest.fixture
def katalog(tmp_path, konfig):
    k = Katalog(tmp_path / "kat", konfig["galaxis"]["schichten"])
    r0 = konfig["galaxis"]["r0_pc"]
    roh = bj_kachel(600)
    k.speichere_kachel("nah", 0, bereite_kachel_auf(roh.iloc[:300], schicht(konfig, "nah"), r0))
    k.speichere_kachel("nah", 1, bereite_kachel_auf(roh.iloc[300:], schicht(konfig, "nah"), r0))
    # Dieselben ersten 50 Sterne auch in "fern" -> dürfen nur EINMAL vorkommen
    k.speichere_kachel("fern", 0, bereite_kachel_auf(roh.iloc[:50], schicht(konfig, "fern"), r0))
    return k


def test_katalog_doppelte_nur_einmal(katalog):
    df, gesamt, _ = katalog.abfrage({}, 10_000)
    assert gesamt == 600 and len(df) == 600 and df["source_id"].is_unique
    s = katalog.statistik()
    assert s["sterne"] == 600 and s["schichten"]["nah"]["kacheln"] == 2


def test_katalog_filter(katalog):
    df, gesamt, _ = katalog.abfrage({"bereiche": {"distanz_pc": [None, 20]}}, 10_000)
    assert gesamt == len(df) > 0 and (df["distanz_pc"] <= 20).all()
    box, _, _ = katalog.abfrage({"box": {"x": 0, "y": 0, "z": 0, "halb": 10}}, 10_000)
    assert (box[["x", "y", "z"]].abs() <= 10.0001).all().all()
    with pytest.raises(ValueError):                                   # Schutz vor SQL-Tricks
        katalog.abfrage({"bereiche": {"x; DROP TABLE sterne": [0, 1]}}, 10)


def test_stichprobe_und_nachladen_ohne_doppelte(katalog):
    # Übersicht: von "nah" nur ~10 % (anteil_uebersicht), auf 30 Sterne begrenzt
    erst, gesamt, grenze = katalog.abfrage({}, 30, uebersicht=True)
    assert len(erst) == 30 and grenze is not None
    assert len(erst) < 0.2 * gesamt
    # Nachladen: genau der Rest, keine Doppelten
    rest, _, _ = katalog.abfrage({"ab_zufall": grenze}, 10_000)
    assert set(erst["source_id"]).isdisjoint(rest["source_id"])
    assert len(erst) + len(rest) == gesamt
    # Ganze Übersicht geliefert (Grenze 1.0): Nachladen bringt nur Sterne außerhalb des Anteils
    alle_ueb, _, keine_grenze = katalog.abfrage({}, 10_000, uebersicht=True)
    assert keine_grenze is None and len(alle_ueb) == gesamt          # passt alles rein -> alles


def test_enger_filter_liefert_alle_treffer(katalog):
    # Wenige Treffer (< Limit) kommen vollständig, nicht nur als 10-%-Anteil
    df, gesamt, grenze = katalog.abfrage({"bereiche": {"distanz_pc": [None, 15]}}, 10_000, uebersicht=True)
    assert len(df) == gesamt and grenze is None


# ---------------------------------------------------------------- Binärformat
def test_binaer_hin_und_zurueck():
    ids = np.array([5853498713190525696, 1, 6412595290592307840], dtype=np.int64)
    daten = binaer.kodiere({"anzahl": 3, "text": "äöü"}, {
        "id": ("i8", ids), "x": ("f4", [1.5, -2, 3]), "flags": ("u1", [0, 1, 255])})
    kopf, spalten = binaer.dekodiere(daten)
    assert kopf["anzahl"] == 3 and kopf["text"] == "äöü"
    assert spalten["id"].tolist() == ids.tolist()                     # 19 Stellen exakt
    assert spalten["x"].tolist() == [1.5, -2.0, 3.0]
    assert spalten["flags"].tolist() == [0, 1, 255]


# ---------------------------------------------------------------- Download
def warte(bedingung, max_s=60):
    ende = time.time() + max_s
    while time.time() < ende:
        if bedingung():
            return
        time.sleep(0.05)
    raise TimeoutError


class SimuliertesArchiv:
    """Archiv für beide Ladewege. DR3: EINE Abfrage je Kachel. DR4: viele kleine Schritte (scanner/kachel_dr4.py) – die
    Gaia-Werte ohne Infrarot, WISE/2MASS kommen aus dem zweiten Archiv (IRSA), dazu Brücke und leere Doppelstern-Tabellen.
    neue_kachel(nr): Rohdaten der nr-ten abgefragten Kachel (1, 2, …) oder eine Ausnahme."""
    IR_WISE = ["w1mpro", "w2mpro", "w3mpro", "w4mpro", "ph_qual", "cc_flags"]
    IR_TMASS = ["j_m", "h_m", "ks_m", "tmass_ph_qual"]

    def __init__(self, neue_kachel):
        self.neue_kachel, self.kacheln, self.ir_anfragen, self.sterne = neue_kachel, 0, 0, None

    def einbauen(self, monkeypatch):
        monkeypatch.setattr(archiv, "lade_kachel", self.lade_kachel)
        monkeypatch.setattr(archiv, "frage_irsa", self.frage_irsa)
        return self

    def lade_kachel(self, adql, **kw):
        if "nss_masses" in adql:
            return pd.DataFrame({s: pd.Series(dtype=t) for s, t in {"source_id": "int64", "m1": float, "m2": float, "m2_lo": float}.items()})
        if "g.parallax IS NULL" in adql:                                  # Doppelsterne ohne Parallaxe: hier keine
            return pd.DataFrame({"source_id": pd.Series(dtype="int64"), "nss_signifikanz": pd.Series(dtype=float)})
        if "FROM gaiadr4.nss_" in adql:
            return pd.DataFrame({"source_id": pd.Series(dtype="int64"), "nss_typ": pd.Series(dtype=object), "nss_signifikanz": pd.Series(dtype=float),
                                 "acceleration_ra": pd.Series(dtype=float), "acceleration_dec": pd.Series(dtype=float)})
        if "SELECT n.source_id, n.dr3_source_id" in adql:
            return pd.DataFrame({"source_id": self.sterne["source_id"], "dr3_source_id": self.sterne["source_id"] + 1, "dr3_abstand": 0.1})
        self.kacheln += 1
        df = self.neue_kachel(self.kacheln)
        if "FROM gaiadr4.gaia_source AS g\nWHERE" not in adql:            # alter Weg: alles in einer Antwort
            return df
        self.sterne = df.reset_index(drop=True)
        return self.sterne.drop(columns=[*self.IR_WISE, *self.IR_TMASS], errors="ignore")

    def frage_irsa(self, adql, hochladen, **kw):
        from scanner.infrarot_abgleich import TMASS_SPALTEN, WISE_SPALTEN
        self.ir_anfragen += 1
        namen = WISE_SPALTEN if "allwise" in adql else TMASS_SPALTEN
        s = self.sterne.iloc[hochladen["nr"].to_numpy()].reset_index(drop=True)
        return pd.DataFrame({"nr": hochladen["nr"], "designation": [f"Q{i}" for i in hochladen["nr"]], "ra": hochladen["ra_g"],
                             "dec": hochladen["dec_g"], "jdate": 2451361.75,          # 1999,5 = Suchepoche
                             **{fern: s[unser] if unser in s else np.nan for fern, unser in namen.items()}})


BEIDE_WEGE = pytest.mark.parametrize("release", ["dr4", "dr3"])


@BEIDE_WEGE
def test_download_pausiert_bei_429_und_setzt_fort(tmp_path, monkeypatch, release):
    from webapp.galaxis import GalaxisDienst
    k = lade_konfiguration(konfig_mit_tmp(tmp_path, kachel_stufe=0))   # 12 Kacheln je Schicht
    k["galaxis"]["schichten"] = k["galaxis"]["schichten"][:1]          # nur "nah"

    def kachel(nr):
        if nr == 6:
            raise archiv.ArchivUeberlastet("Archiv überlastet (Test)")
        df = bj_kachel(20, seed=nr)
        df["source_id"] += nr * 10**9                                  # verschiedene IDs je Kachel
        return df

    simuliert = SimuliertesArchiv(kachel).einbauen(monkeypatch)
    g = GalaxisDienst(k)
    g.starte_download(release)
    d = g.downloads[release]
    warte(lambda: d.status not in ("laeuft", "wartet"))
    assert d.status == "pausiert" and "überlastet" in d.meldung["de"]
    assert len(g.kataloge[release].vorhandene_kacheln("nah")) == 5       # 5 geschafft, dann Pause
    # Auch beim Pausieren werden die geladenen Sterne schon ausgewertet (Highlighting!)
    zwischen = g.kataloge[release].auswertung()
    assert zwischen is not None and zwischen["vollstaendig"] is False and zwischen["sterne"] > 0
    assert g.kataloge[release].statistik()["auswertung"]["vollstaendig"] is False

    g.starte_download(release)                                                # später fortsetzen
    warte(lambda: d.status not in ("laeuft", "wartet"))
    assert d.status == "fertig"
    assert len(g.kataloge[release].vorhandene_kacheln("nah")) == 12
    assert g.kataloge[release].auswertung()["vollstaendig"] is True       # Endauswertung
    anderes = "dr3" if release == "dr4" else "dr4"
    assert g.ist_vollstaendig(release) and not g.ist_vollstaendig(anderes)
    assert g.kataloge[anderes].vorhandene_kacheln("nah") == set()      # das andere Release bleibt unberührt
    sterne = g.kataloge[release]._df("SELECT * FROM sterne")
    assert sterne["w3mpro"].notna().any() and sterne["ks_m"].notna().any()      # Infrarot kam in beiden Wegen an
    assert (simuliert.ir_anfragen > 0) == (release == "dr4")
    assert simuliert.kacheln == 6 + 7                                       # keine Kachel doppelt geladen


def _dienst(tmp_path, monkeypatch, **g_werte):
    """Galaxis-Dienst mit 12 Kacheln, einer Schicht und ohne echte Wartezeiten."""
    from webapp.galaxis import GalaxisDienst
    k = lade_konfiguration(konfig_mit_tmp(tmp_path, kachel_stufe=0))
    k["galaxis"]["schichten"] = k["galaxis"]["schichten"][:1]
    k["galaxis"].update(g_werte)
    monkeypatch.setattr(GalaxisDienst, "WIEDERHOLUNG_PAUSEN_S", (0.0, 0.0))
    return GalaxisDienst(k)


def _eigene_sterne(nr, n=10):
    df = bj_kachel(n, seed=nr)
    df["source_id"] += nr * 10**9
    return df


STOERUNG = "Error 500: Could not open JPA EntityManager for transaction"


def test_welche_archivfehler_voruebergehen():
    ja = [STOERUNG, "HTTP 503", "Verbindung: [WinError 10054] Eine vorhandene Verbindung wurde geschlossen", "RemoteDisconnected"]
    nein = ["Unknown column g.phot", "HTTP Error 429: Too Many Requests, 503", "ERROR: Out of memory (500 MB)", "Maximum execution time (500 s) reached",
            "source_id BETWEEN 4071254063150392838 AND 5: Syntax error"]                      # „503“ nur mitten in einer Gaia-Nummer
    assert all(archiv.ist_voruebergehend(x) for x in ja) and not any(archiv.ist_voruebergehend(x) for x in nein)


@BEIDE_WEGE
def test_kurze_stoerung_kostet_keine_kachel(tmp_path, monkeypatch, release):
    g = _dienst(tmp_path, monkeypatch)
    sim = SimuliertesArchiv(_eigene_sterne).einbauen(monkeypatch)
    echt, aufrufe = sim.lade_kachel, {"n": 0}

    def jede_dritte_stoert(adql, **kw):
        aufrufe["n"] += 1
        if aufrufe["n"] % 3 == 0:
            raise RuntimeError(STOERUNG)
        return echt(adql, **kw)
    monkeypatch.setattr(archiv, "lade_kachel", jede_dritte_stoert)
    g.starte_download(release)
    warte(lambda: g.downloads[release].status not in ("laeuft", "wartet"))
    assert g.downloads[release].status == "fertig" and sim.kacheln == 12            # keine Kachel doppelt, keine fehlt


@BEIDE_WEGE
def test_fehlgeschlagene_kachel_wird_nachgeholt_und_nie_verschwiegen(tmp_path, monkeypatch, release):
    """Anlass: Kachel 164 schlug fehl und wurde übersprungen; am Ende hätte trotzdem „Katalog vollständig“ dagestanden."""
    g = _dienst(tmp_path, monkeypatch)
    versuche = {"kaputt": 0}

    def kachel(nr):
        if nr == 3:
            versuche["kaputt"] += 1
            raise RuntimeError("Antwort unlesbar")
        return _eigene_sterne(nr)
    SimuliertesArchiv(kachel).einbauen(monkeypatch)
    g.starte_download(release)
    warte(lambda: g.downloads[release].status not in ("laeuft", "wartet"))
    assert g.downloads[release].status == "fertig" and g.ist_vollstaendig(release) and versuche["kaputt"] == 1

    # Eine Kachel, die immer scheitert: deutlich sagen statt „vollständig“
    (tmp_path / "zwei").mkdir()
    g2 = _dienst(tmp_path / "zwei", monkeypatch)
    sim = SimuliertesArchiv(_eigene_sterne).einbauen(monkeypatch)
    echt = sim.lade_kachel
    von = kacheln.kachel_bereich(0, 7)[0]

    def sieben_geht_nie(adql, **kw):
        if f"BETWEEN {von} AND" in adql:
            raise RuntimeError("Antwort unlesbar")
        return echt(adql, **kw)
    monkeypatch.setattr(archiv, "lade_kachel", sieben_geht_nie)
    g2.starte_download(release)
    warte(lambda: g2.downloads[release].status not in ("laeuft", "wartet"))
    d = g2.downloads[release]
    assert d.status == "fehler" and "1 Kacheln" in d.meldung["de"] and len(g2.kataloge[release].vorhandene_kacheln("nah")) == 11
    assert g2.kataloge[release].auswertung()["vollstaendig"] is False


def test_ausgefallene_alte_nummern_werden_nachgetragen(tmp_path, monkeypatch):
    """Anlass: Bei Kachel 4 fiel am 15.12.2026 nur der Schritt „alte Nummer“ aus. Sie galt als fertig, aber 20 013 Sterne
    hatten keine Verbindung zu SIMBAD, Planeten und APOGEE/GALAH – und niemand hätte es gemerkt."""
    g = _dienst(tmp_path, monkeypatch)
    g.WIEDERHOLUNG_PAUSEN_S = ()
    sim = SimuliertesArchiv(lambda nr: _eigene_sterne(nr).assign(source_id=lambda d: d["source_id"] + 4667368899326720000)).einbauen(monkeypatch)
    echt, ausfall, je_bereich = sim.lade_kachel, {"an": True}, {}

    def archiv_ersatz(adql, **kw):
        bereich = adql.split("BETWEEN ")[1].split(" AND")[0] if "BETWEEN" in adql else ""
        if "SELECT n.source_id, n.dr3_source_id" in adql:
            if ausfall["an"] and bereich == str(kacheln.kachel_bereich(0, 4)[0]):
                raise RuntimeError(STOERUNG)
            ids = je_bereich[bereich]
            return pd.DataFrame({"source_id": ids, "dr3_source_id": ids + 1, "dr3_abstand": 0.1}).iloc[:-1]      # letzter Stern ohne Partner
        df = echt(adql, **kw)
        if "FROM gaiadr4.gaia_source AS g\nWHERE" in adql:
            je_bereich[bereich] = sim.sterne["source_id"]
        return df
    monkeypatch.setattr(archiv, "lade_kachel", archiv_ersatz)
    original = g._trage_alte_nummern_nach
    stand = []

    def mit_protokoll(release, schicht):
        stand.append(g.kataloge["dr4"].kacheln_ohne_werte("nah", "dr3_source_id"))
        ausfall["an"] = len(stand) < 2                                        # beim zweiten Durchgang ist das Archiv wieder da
        original(release, schicht)
    monkeypatch.setattr(g, "_trage_alte_nummern_nach", mit_protokoll)
    g.starte_download("dr4")
    warte(lambda: g.downloads["dr4"].status not in ("laeuft", "wartet"))
    assert g.downloads["dr4"].status == "fertig" and stand[0] == [] and stand[1] == [4]
    k4 = pd.read_parquet(g.kataloge["dr4"].kachel_datei("nah", 4))
    assert k4["dr3_source_id"].dtype == "Int64" and k4["dr3_source_id"].isna().sum() == 1
    da = k4[k4["dr3_source_id"].notna()]
    assert (da["dr3_source_id"].astype("int64") == da["source_id"] + 1).all()      # alle 19 Stellen exakt
    assert g.kataloge["dr4"].kacheln_ohne_werte("nah", "dr3_source_id") == []


def test_fertige_sternantwort_gilt_nur_solange_sich_nichts_aendert(tmp_path, monkeypatch):
    """Die Karte bekommt die letzte Antwort sofort – aber nie eine veraltete: neue Kachel, neue Markierungen, anderer Filter, andere Planeten."""
    g = _dienst(tmp_path, monkeypatch)
    kat = g.kataloge["dr4"]
    monkeypatch.setattr(g, "_planeten_je_stern", lambda q: planeten)
    planeten, gebaut = {}, []
    echt = g._baue_sterne
    monkeypatch.setattr(g, "_baue_sterne", lambda q, f: gebaut.append(1) or echt(q, f))
    nah = next(s for s in g.g["schichten"] if s["name"] == "nah")
    kat.speichere_kachel("nah", 0, bereite_kachel_auf(_eigene_sterne(1), nah, 8178.0))
    erste = g.sterne_binaer("dr4", {})
    assert g.sterne_binaer("dr4", {}) is erste and len(gebaut) == 1
    anzahl = binaer.dekodiere(erste)[0]["anzahl"]
    kat.speichere_kachel("nah", 1, bereite_kachel_auf(_eigene_sterne(2), nah, 8178.0))
    zweite = g.sterne_binaer("dr4", {})
    assert len(gebaut) == 2 and binaer.dekodiere(zweite)[0]["anzahl"] > anzahl
    ids = binaer.dekodiere(zweite)[1]["id"]
    kat.speichere_flags(pd.DataFrame({"source_id": ids[:1], "flags": [4]}), {})
    assert binaer.dekodiere(g.sterne_binaer("dr4", {}))[1]["flags"].sum() == 4 and len(gebaut) == 3
    planeten = {int(ids[0]): 2}
    g.sterne_binaer("dr4", {})
    g.sterne_binaer("dr4", {"nur_mit_rv": True})
    assert len(gebaut) == 5
    for _ in range(2):                                                           # Ausschnitte beim Hineinzoomen werden nicht aufgehoben
        g.sterne_binaer("dr4", {"box": {"x": 0, "y": 0, "z": 0, "halb": 5}})
    assert len(gebaut) == 7


def test_gemessenes_wackeln_wird_in_alte_kacheln_nachgetragen(tmp_path, monkeypatch):
    """Kacheln von vor dem 16.12.2026 haben weder das gemessene Wackeln noch die Bahngröße. Beim Fortsetzen kommen beide dazu, ohne dass
    eine Kachel neu geladen wird; stört das Archiv, bleibt die Kachel, wie sie ist."""
    g = _dienst(tmp_path, monkeypatch)
    g.WIEDERHOLUNG_PAUSEN_S = ()
    sim = SimuliertesArchiv(lambda nr: _eigene_sterne(nr)).einbauen(monkeypatch)
    g.starte_download("dr4")
    warte(lambda: g.downloads["dr4"].status not in ("laeuft", "wartet"))
    kat, geladen = g.kataloge["dr4"], sim.kacheln
    neu = ["astrometric_excess_noise", "nss_a0_mas"]
    ids = {}
    for nr in (2, 5):
        k = pd.read_parquet(kat.kachel_datei("nah", nr)).drop(columns=neu)
        k.loc[0, "nss_periode"] = 400.0
        ids[nr] = k["source_id"].to_numpy()
        k.to_parquet(kat.kachel_datei("nah", nr))
    echt, gestoert = sim.lade_kachel, {"an": True}

    def mit_wackeln(adql, **kw):
        if "SELECT g.source_id, g.astrometric_excess_noise" in adql:
            if gestoert["an"]:
                raise RuntimeError(STOERUNG)
            nr = next(n for n in ids if str(kacheln.kachel_bereich(0, n)[0]) in adql)
            return pd.DataFrame({"source_id": ids[nr], "astrometric_excess_noise": np.arange(len(ids[nr])) / 10})
        if "nss_two_body_orbit" in adql and "o.semi_major_axis" in adql:
            return pd.DataFrame({"source_id": [ids[n][0] for n in ids], "nss_periode": 400.0, "nss_a0_mas": 1.5})
        return echt(adql, **kw)
    monkeypatch.setattr(archiv, "lade_kachel", mit_wackeln)
    for an, offen in ((True, {2, 5}), (False, set())):
        gestoert["an"] = an
        g.starte_download("dr4")
        warte(lambda: g.downloads["dr4"].status not in ("laeuft", "wartet"))
        assert set(kat.kacheln_ohne_spalte("nah", neu[0])) == offen
    assert sim.kacheln == geladen
    for nr in (2, 5):
        k = pd.read_parquet(kat.kachel_datei("nah", nr)).set_index("source_id").loc[ids[nr]]
        assert k[neu[0]].to_numpy() == pytest.approx(np.arange(len(k)) / 10)
        assert k[neu[1]].iloc[0] == 1.5 and k[neu[1]].iloc[1:].isna().all()


def test_nach_einer_archivstoerung_geht_es_von_selbst_weiter(tmp_path, monkeypatch):
    g = _dienst(tmp_path, monkeypatch, pause_weiter_nach_min=0.01)               # 0,6 s statt 45 min
    sim = SimuliertesArchiv(_eigene_sterne).einbauen(monkeypatch)
    echt, kaputt = sim.lade_kachel, {"an": True}

    def ersatz(adql, **kw):
        if kaputt["an"]:
            raise RuntimeError(STOERUNG)
        return echt(adql, **kw)
    monkeypatch.setattr(archiv, "lade_kachel", ersatz)
    d = g.downloads["dr4"]
    g.starte_download("dr4")
    warte(lambda: d.status == "pausiert")
    assert "von selbst weiter" in d.meldung["de"] and g.soll_laufen("dr4")
    kaputt["an"] = False
    warte(lambda: d.status == "fertig")                                       # ohne Klick
    # Hat jemand angehalten, bleibt es dabei
    kaputt["an"] = True
    g.kataloge["dr4"].kachel_datei("nah", 0).unlink()
    g.starte_download("dr4")
    warte(lambda: d.status == "pausiert")
    g._merke_wunsch("dr4", False)
    kaputt["an"] = False
    time.sleep(1.2)
    assert d.status == "pausiert"


def test_echter_abfragefehler_haelt_weiter_an(tmp_path, monkeypatch):
    g = _dienst(tmp_path, monkeypatch, pause_weiter_nach_min=0.001)
    versuche = []

    def kaputt(adql, **kw):
        versuche.append(adql)
        raise RuntimeError("Unknown column g.gibt_es_nicht")
    monkeypatch.setattr(archiv, "lade_kachel", kaputt)
    g.starte_download("dr3")
    warte(lambda: g.downloads["dr3"].status not in ("laeuft", "wartet"))
    time.sleep(0.3)
    assert g.downloads["dr3"].status == "fehler" and len(versuche) == 3 and not g.soll_laufen("dr3")


# ---------------------------------------------------------------- API mit Demo-Galaxis
@pytest.fixture(scope="module")
def api(tmp_path_factory):
    from fastapi.testclient import TestClient
    from webapp.server import erstelle_app
    tmp = tmp_path_factory.mktemp("galaxis_api")
    app = erstelle_app(str(konfig_mit_tmp(tmp)))
    client = TestClient(app, base_url="http://localhost")
    assert client.post("/api/galaxis/demo").status_code == 200
    warte(lambda: client.get("/api/galaxis/status").json()["demo_status"] != "laeuft", 180)
    assert client.get("/api/galaxis/status").json()["demo_status"] == "fertig"
    client.tmp = tmp                                     # für Tests, die Dateien im Katalog brauchen
    return client


def hole_sterne(client, filter_=None):
    antwort = client.post("/api/galaxis/sterne?quelle=demo", json=filter_ or {})
    assert antwort.status_code == 200, antwort.text
    return binaer.dekodiere(antwort.content)


def test_api_demo_sterne(api):
    kopf, s = hole_sterne(api)
    assert kopf["anzahl"] == len(s["id"]) > 1000
    assert kopf["gesamt"] >= kopf["anzahl"]
    assert np.isfinite(s["x"]).all()
    entfernung = np.sqrt(s["x"] ** 2 + s["y"] ** 2 + s["z"] ** 2)
    assert entfernung.max() > 3000                     # die Demo reicht weit in die Galaxis
    assert (s["flags"] > 0).sum() > 0                  # Detektoren haben etwas markiert


def test_api_filter_und_detail(api):
    _, s = hole_sterne(api, {"bereiche": {"distanz_pc": [None, 100]}})
    assert (s["distanz_pc"] <= 100.01).all()
    kopf, d = hole_sterne(api, {"box": {"x": 0, "y": 0, "z": 0, "halb": 50}})
    assert kopf["detail"] and (np.abs(d["x"]) <= 50.01).all()
    assert api.post("/api/galaxis/sterne?quelle=demo", json={"bereiche": {"geheim": [0, 1]}}).status_code == 422
    assert api.post("/api/galaxis/sterne?quelle=falsch", json={}).status_code == 422


def test_api_stern_details_und_suche(api):
    _, s = hole_sterne(api, {"flags_maske": 1})          # Infrarot-Treffer
    sid = str(int(s["id"][0]))
    d = api.get(f"/api/galaxis/stern/{sid}?quelle=demo").json()
    assert d["werte"]["source_id"] == sid and d["demo"] is True
    ir = next(t for t in d["treffer"] if t["detektor"] == "infrarot_ueberschuss")
    assert ir["natuerlich"]
    assert ir["werte"]["staerke_sigma"] > 5          # Detektor-Werte kommen in der Infotafel an
    assert api.get(f"/api/galaxis/suche?quelle=demo&q={sid}").json()["source_id"] == sid
    assert "hinweis" in api.get(f"/api/galaxis/stern/{sid}/live?quelle=demo").json()
    assert api.get("/api/galaxis/stern/1?quelle=demo").status_code == 404


def test_api_export(api):
    antwort = api.post("/api/galaxis/export?quelle=demo", json={"bereiche": {"distanz_pc": [None, 30]}})
    with zipfile.ZipFile(io.BytesIO(antwort.content)) as z:
        meta = json.loads(z.read("metadaten.json"))
        csv = pd.read_csv(z.open("sterne.csv"))
    assert meta["demo"] is True and "Bailer-Jones" in meta["zitierhinweis"]
    assert len(csv) > 0 and (csv["distanz_pc"] <= 30).all()


def test_api_objekte_offline(api, monkeypatch):
    galaxis = api.app.state.galaxis
    galaxis._objekte = None
    monkeypatch.setattr(archiv, "lade_vizier_katalog", lambda o, s, timeout_s=120: archiv.parse_vizier_tsv(VIZIER_ANTWORT).rename(
        columns={"Name": o["name"], "Rsun": o["entfernung"]}))
    galaxis._planeten = pd.DataFrame(columns=archiv.PLANETEN_SPALTEN + ["dr3_source_id"])
    o = api.get("/api/galaxis/objekte").json()
    assert not o["fehler"]
    assert {x["typ"] for x in o["objekte"]} >= {"sternhaufen", "pulsar"}


def test_namen_normierung():
    from webapp.galaxis import GalaxisDienst
    n = GalaxisDienst._normiere
    assert n("Cl Melotte  25") == n("Melotte_25".replace("_", " ")) == n("Melotte 25") == "melotte25"
    assert n("NAME Hyades") == "hyades"
    assert n("PSR J0437-4715") == n("J0437-4715")



# ---------------------------------------------------------------- DR4 in der Galaxis
@pytest.fixture(scope="module")
def konfig_dr3():
    """Alte DR3-Kacheln: config_dr3.toml nennt nur die Abweichungen von config.toml."""
    return lade_konfiguration(PROJEKT / "konfiguration" / "config_dr3.toml")


def test_dr4_kachel_abfrage_ueber_bruecke(konfig, konfig_dr3):
    g = konfig["galaxis"]
    nah = archiv.baue_kachel_abfrage(schicht(konfig, "nah"), konfig["abfrage"], g, 1, 2)
    assert "FROM gaiadr4.gaia_source AS g" in nah
    assert "LEFT OUTER JOIN gaiadr4.dr3_neighbourhood AS n" in nah and "n.probable_match = 'True'" in nah
    assert "ON n.dr3_source_id = x.source_id" in nah                  # WISE über den DR3-Partner
    assert "unreliable_astrometry = 'False'" in nah                    # Qualitätsbedingung
    fern = archiv.baue_kachel_abfrage(schicht(konfig, "fern"), konfig["abfrage"], g, 1, 2)
    assert "\nJOIN gaiadr4.dr3_neighbourhood AS n" in fern               # ohne Partner keine Entfernung
    assert "ON n.dr3_source_id = d.source_id" in fern
    dr3 = archiv.baue_kachel_abfrage(schicht(konfig, "nah"), konfig_dr3["abfrage"], g, 1, 2)
    assert "dr3_neighbourhood" not in dr3 and "ON g.source_id = x.source_id" in dr3


def test_dr4_kachel_naechster_dr3_partner(konfig):
    roh = bj_kachel(3)
    roh = pd.concat([roh, roh.iloc[[0]]], ignore_index=True)           # Stern 0 doppelt (zwei Partner)
    roh["dr3_source_id"] = pd.array([111, 222, 333, 444], dtype="Int64")
    roh["dr3_abstand"] = [0.9, 0.1, 0.1, 0.05]
    df = bereite_kachel_auf(roh, schicht(konfig, "nah"), konfig["galaxis"]["r0_pc"])
    assert len(df) == 3 and df["source_id"].is_unique
    erster = df[df["source_id"] == roh.loc[0, "source_id"]].iloc[0]
    assert erster["dr3_source_id"] == 444                              # der nähere Partner
    # DR3-Kachel ohne Brücke: dr3_source_id = eigene Nummer
    df3 = bereite_kachel_auf(bj_kachel(3), schicht(konfig, "nah"), konfig["galaxis"]["r0_pc"])
    assert (df3["dr3_source_id"].astype("int64") == df3["source_id"]).all()


def test_dr4_planeten_ueber_dr3_nummer(tmp_path, konfig):
    from webapp.galaxis import GalaxisDienst
    k = lade_konfiguration(konfig_mit_tmp(tmp_path))
    g = GalaxisDienst(k)
    roh = bj_kachel(5)
    roh["dr3_source_id"] = pd.array(roh["source_id"] + 10**12, dtype="Int64")   # DR4-ID != DR3-ID
    roh["dr3_abstand"] = 0.1
    g.kataloge["dr4"].speichere_kachel("nah", 0, bereite_kachel_auf(roh, schicht(k, "nah"), 8178.0))
    wirt_dr4 = int(roh.loc[2, "source_id"])
    wirt_dr3 = int(roh.loc[2, "dr3_source_id"])
    g._planeten = archiv.ergaenze_dr3_nummer(pd.DataFrame({
        "pl_name": ["Test b"], "hostname": ["Test"], "gaia_dr3_id": [f"Gaia DR3 {wirt_dr3}"], "sy_dist": [20.0],
        "ra": [1.0], "dec": [2.0], "pl_orbsmax": [1.0], "pl_orbper": [365.0], "pl_orbeccen": [0.0],
        "pl_rade": [1.0], "pl_bmasse": [1.0], "pl_eqt": [255.0], "discoverymethod": ["Test"], "disc_year": [2026]}))
    planeten = g.planeten_im_katalog("dr4")
    assert [p["stern_id"] for p in planeten] == [str(wirt_dr4)]        # am DR4-Stern, nicht an der DR3-Nummer
    details = g.stern_json("dr4", wirt_dr4)
    assert details["release"] == "dr4" and details["werte"]["dr3_source_id"] == str(wirt_dr3)
    assert f"Gaia+DR3+{wirt_dr3}" in details["links"]["SIMBAD"]
    assert g.suche("dr4", str(wirt_dr3))["source_id"] == str(wirt_dr4)  # Suche mit DR3-Nummer findet DR4-Stern


def test_stern_ohne_dr3_partner_bekommt_keine_falsche_nummer(tmp_path):
    """Anlass (15.12.2026): Rund 5 % der DR4-Sterne haben keinen DR3-Partner. Sie bekamen ihre eigene DR4-Nummer als
    DR3-Nummer – und damit in SIMBAD womöglich einen fremden Stern."""
    from webapp.galaxis import GalaxisDienst
    k = lade_konfiguration(konfig_mit_tmp(tmp_path, kachel_stufe=0))
    g = GalaxisDienst(k)
    roh = bj_kachel(3)
    ids = [4667368899326729856, 4667368899326729857, 4667368899326729858]       # 19 Stellen: Rundung fiele auf
    roh["source_id"] = ids
    roh["dr3_source_id"] = pd.array([ids[0] + 10, pd.NA, ids[2]], dtype="Int64")
    roh["dr3_abstand"] = 0.1
    g.kataloge["dr4"].speichere_kachel("nah", 0, bereite_kachel_auf(roh, schicht(k, "nah"), 8178.0))
    g._planeten = pd.DataFrame(columns=archiv.PLANETEN_SPALTEN + ["dr3_source_id"])
    mit, ohne = (g.stern_json("dr4", i) for i in ids[:2])
    assert mit["werte"]["dr3_source_id"] == str(ids[0] + 10) and "SIMBAD" in mit["links"]
    assert ohne["werte"]["dr3_source_id"] is None and "SIMBAD" not in ohne["links"]
    kat = g.kataloge["dr4"]
    assert kat.zuordnung_dr3([ids[0] + 10, ids[1], 0]) == {ids[0] + 10: ids[0]}
    csv = pd.read_csv(io.StringIO(kat.export_csv({}, 10)), dtype=str).set_index("source_id")["dr3_source_id"]
    assert csv[str(ids[0])] == str(ids[0] + 10) and pd.isna(csv[str(ids[1])])


def test_status_zeigt_nur_dr4_und_demo(api):
    s = api.get("/api/galaxis/status").json()
    assert set(s["downloads"]) == {"dr4"} and set(s["kataloge"]) == {"dr4", "demo"} == set(s["spektren"]["kataloge"])
    assert "DR3" not in json.dumps(s["downloads"]) + json.dumps(s["kataloge"])
    assert s["downloads"]["dr4"]["tabelle"] == "gaiadr4.gaia_source"
    # kosmische Zeitachse und „Bahn berechnen“ müssen mit derselben Sonne rechnen
    from tests.bahnreferenz import sonnenlage
    hoehe, pekuliar = sonnenlage()
    assert s["sonnenlage"] == {"hoehe_pc": hoehe, "pekuliar_kms": pekuliar}
    assert api.post("/api/galaxis/download", json={"aktion": "start", "release": "dr9"}).status_code == 422


def test_alte_kacheln_ohne_dr3_spalte(tmp_path, konfig):
    # So lagen die ersten echten DR3-Kacheln vor (gespeichert vor der DR4-Erweiterung)
    k = Katalog(tmp_path / "kat", konfig["galaxis"]["schichten"])
    alt = bereite_kachel_auf(bj_kachel(20), schicht(konfig, "nah"), 8178.0).drop(columns="dr3_source_id")
    k.speichere_kachel("nah", 0, alt)
    df, gesamt, _ = k.abfrage({}, 100)
    assert gesamt == 20 and (df["dr3_source_id"] == df["source_id"]).all()
    # Gemischt: eine alte und eine neue Kachel
    neu = bereite_kachel_auf(bj_kachel(20, seed=9), schicht(konfig, "nah"), 8178.0)
    neu["source_id"] += 10**9
    neu["dr3_source_id"] = pd.array(neu["source_id"], dtype="Int64")
    k.speichere_kachel("nah", 1, neu)
    df, gesamt, _ = k.abfrage({}, 100)
    assert gesamt == 40 and df["dr3_source_id"].notna().all()
    assert k.zuordnung_dr3([int(alt["source_id"].iloc[0])]) == {int(alt["source_id"].iloc[0]): int(alt["source_id"].iloc[0])}



@BEIDE_WEGE
def test_anhalten_mitten_in_einer_kachel(tmp_path, monkeypatch, release):
    """Der Anhalten-Knopf muss auch während einer langen Kachel sofort wirken."""
    from webapp.galaxis import GalaxisDienst
    k = lade_konfiguration(konfig_mit_tmp(tmp_path, kachel_stufe=0))
    import threading
    gestartet = {"ja": False}
    weiter = threading.Event()          # hält die simulierte Abfrage an, bis der Test geprüft hat

    def lange_kachel(adql, abbrechen=None, **kw):
        gestartet["ja"] = True
        while not abbrechen():                         # simuliert eine 30-Minuten-Abfrage
            time.sleep(0.01)
        weiter.wait(10)
        raise archiv.DownloadAbgebrochen("abgebrochen")

    monkeypatch.setattr(archiv, "lade_kachel", lange_kachel)
    g = GalaxisDienst(k)
    g.starte_download(release)
    warte(lambda: gestartet["ja"])
    g.stoppe_download(release)
    assert g._download_status(release)["stopp_angefordert"] is True    # sofort sichtbar
    weiter.set()
    warte(lambda: g.downloads[release].status == "angehalten", max_s=3)
    assert g.kataloge[release].vorhandene_kacheln("nah") == set()           # halbe Kachel nicht gespeichert
    assert g._download_status(release)["stopp_angefordert"] is False
    # Fortsetzen nach dem Anhalten funktioniert
    SimuliertesArchiv(lambda nr: bj_kachel(5)).einbauen(monkeypatch)
    g.starte_download(release)
    warte(lambda: g.downloads[release].status not in ("laeuft", "wartet"), max_s=180)      # nur Schutz gegen Hängenbleiben, auch auf ausgelasteten Rechnern
    assert g.downloads[release].status == "fertig"


@BEIDE_WEGE
def test_auswertung_alle_n_kacheln_waehrend_des_downloads(tmp_path, monkeypatch, release):
    """Echte Sterne sollen schon während des Downloads markiert werden – nicht erst am Ende."""
    from webapp.galaxis import GalaxisDienst
    k = lade_konfiguration(konfig_mit_tmp(tmp_path, kachel_stufe=0))
    k["galaxis"]["schichten"] = k["galaxis"]["schichten"][:1]
    k["galaxis"]["auswerten_alle_kacheln"] = 4
    g = GalaxisDienst(k)
    aufrufe = []
    original = g.werte_detektoren_aus
    monkeypatch.setattr(g, "werte_detektoren_aus",
                        lambda q, vollstaendig=True: (aufrufe.append(vollstaendig), original(q, vollstaendig))[1])

    def kachel(nr):
        df = bj_kachel(20, seed=nr)
        df["source_id"] += nr * 10**9
        return df

    SimuliertesArchiv(kachel).einbauen(monkeypatch)
    g.starte_download(release)
    warte(lambda: g.downloads[release].status not in ("laeuft", "wartet"))
    assert g.downloads[release].status == "fertig"
    # 12 Kacheln, alle 4 ein Zwischenstand (nach 4, 8, 12) + Endauswertung
    assert aufrufe == [False, False, False, True]


@BEIDE_WEGE
def test_auswertung_fehler_stoppt_download_nicht(tmp_path, monkeypatch, release):
    from webapp.galaxis import GalaxisDienst
    k = lade_konfiguration(konfig_mit_tmp(tmp_path, kachel_stufe=0))
    k["galaxis"]["schichten"] = k["galaxis"]["schichten"][:1]
    k["galaxis"]["auswerten_alle_kacheln"] = 1
    g = GalaxisDienst(k)

    def kaputt(*a, **kw):
        raise RuntimeError("Detektor kaputt (Test)")

    monkeypatch.setattr(g, "_werte_aus", kaputt)
    SimuliertesArchiv(lambda nr: bj_kachel(5)).einbauen(monkeypatch)
    g.starte_download(release)
    warte(lambda: g.downloads[release].status not in ("laeuft", "wartet"))
    assert g.downloads[release].status == "fertig"


def test_api_auswerten(tmp_path):
    from fastapi.testclient import TestClient
    from webapp.server import erstelle_app
    client = TestClient(erstelle_app(str(konfig_mit_tmp(tmp_path))), base_url="http://localhost")
    for quelle in ("dr4", "dr3", "demo"):
        assert client.post(f"/api/galaxis/auswerten?quelle={quelle}").status_code == 409, quelle     # leer
    assert client.post("/api/galaxis/auswerten?quelle=quatsch").status_code == 422
    assert client.get("/api/galaxis/status").json()["kataloge"]["dr4"]["auswertung"] is None


# ---------------------------------------------------------------- Gleiches Verhalten: Demo wie echt
TESS_FELDER = {"toi", "tic", "demo", "status", "status_text", "periode_tage", "radius_erde",
               "temperatur_k", "abstand_bogensek"}


def test_demo_galaxis_hat_tess_und_2mass_wie_echte_daten(api):
    import pandas as pd
    from scanner import physik
    from scanner.demo_daten import DEMO_TOI_STATUS
    api.get("/api/galaxis/stern/1007?quelle=demo")                         # erzeugt toi_demo.csv
    toi = pd.read_csv(api.tmp / "katalog_demo" / "toi_demo.csv", dtype={"toi": str})
    assert len(toi) == 20 and set(toi["tfopwg_disp"]) <= set(DEMO_TOI_STATUS)
    # Wirtsstern des ersten TOI über die Sternliste finden (Position auf 2000 zurückgerechnet)
    _, s = hole_sterne(api, {"bereiche": {"distanz_pc": [None, 40]}})
    ids = [int(i) for i in s["id"]]
    gefunden = None
    for sid in ids:
        d = api.get(f"/api/galaxis/stern/{sid}?quelle=demo").json()
        w = d["werte"]
        if w["tess"]:
            gefunden = d
            break
    assert gefunden is not None, "kein Demo-Stern mit TESS-Kandidat gefunden"
    t0 = gefunden["werte"]["tess"][0]
    assert set(t0) == TESS_FELDER and t0["demo"] is True and t0["toi"].startswith("DEMO-")
    assert t0["abstand_bogensek"] < 0.05                               # Eigenbewegung korrekt berücksichtigt
    assert gefunden["werte"]["ks_m"] is not None                       # 2MASS auch in der Demo
    w = gefunden["werte"]
    ra0, dec0 = physik.position_zur_epoche(w["ra"], w["dec"], w["pmra"], w["pmdec"],
                                          api.app.state.galaxis.konfig["tess"]["epoche"] - api.app.state.galaxis.abfrage["dr4"]["referenzepoche"])
    assert physik.winkelabstand_bogensek(ra0, dec0, toi["ra"], toi["dec"]).min() < 0.05


def test_demo_toi_aus_anderer_epoche_wird_neu_erzeugt(tmp_path):
    """Die Demo rechnet seit der Umstellung mit der DR4-Epoche (2017,5). Eine ältere toi_demo.csv (2016) passte nicht mehr zu
    den Sternen: Schnelle Sterne verloren ihren TESS-Kandidaten."""
    from webapp.galaxis import GalaxisDienst
    k = lade_konfiguration(konfig_mit_tmp(tmp_path, kachel_stufe=0))
    g = GalaxisDienst(k)
    g.kataloge["demo"].speichere_kachel("nah", 0, bereite_kachel_auf(erzeuge_demo_daten(40, seed=5), schicht(k, "nah"), 8178.0))
    frisch = g._demo_toi()
    datei = g.kataloge["demo"].ordner / "toi_demo.csv"
    frisch.drop(columns="gaia_epoche").assign(ra=1.0).to_csv(datei, index=False)            # wie von der alten Version geschrieben
    g._demo_toi_tabelle = None
    assert np.allclose(g._demo_toi()["ra"], frisch["ra"]) and (pd.read_csv(datei)["gaia_epoche"] == 2017.5).all()
    vorher = datei.stat().st_mtime_ns
    g._demo_toi_tabelle = None
    assert np.allclose(g._demo_toi()["ra"], frisch["ra"]) and datei.stat().st_mtime_ns == vorher      # passende Datei bleibt


def test_alte_kacheln_ohne_2mass_spalten(tmp_path, konfig):
    """Kacheln aus der Zeit vor 2MASS: Spalten fehlen ganz -> als leere Werte ergänzen."""
    k = Katalog(tmp_path / "k", konfig["galaxis"]["schichten"])
    alt = bereite_kachel_auf(bj_kachel(10), schicht(konfig, "nah"), 8178.0).drop(
        columns=["j_m", "h_m", "ks_m", "tmass_ph_qual"])
    k.speichere_kachel("nah", 0, alt)
    zeile = k.stern(int(alt["source_id"].iloc[0]))
    assert "ks_m" in zeile and (zeile["ks_m"] is None or pd.isna(zeile["ks_m"]))


# ---------------------------------------------------------------- Kein Sternlimit
def test_ohne_limit_kommen_alle_sterne(katalog):
    alle, gesamt, grenze = katalog.abfrage({}, 0, uebersicht=True)
    assert len(alle) == gesamt > 0 and grenze is None          # nichts abgeschnitten, nichts nachzuladen
    wenige, gesamt2, grenze2 = katalog.abfrage({}, 5, uebersicht=True)
    assert len(wenige) == 5 and gesamt2 == gesamt and grenze2 is not None


def test_config_hat_kein_sternlimit_und_sternliste_unkomprimiert(api, konfig):
    assert konfig["galaxis"]["max_punkte_global"] == 0
    antwort = api.post("/api/galaxis/sterne?quelle=demo", json={})
    assert antwort.headers["content-encoding"] == "identity"
    kopf, _ = binaer.dekodiere(antwort.content)
    assert kopf["anzahl"] == kopf["gesamt"] and not kopf["rest_vorhanden"]


def test_planetenzahl_mit_19_stelligen_ids_exakt():
    """Zwei Nachbar-IDs, die als Kommazahl gleich wären, dürfen nicht verwechselt werden."""
    basis = (4472832130942575872 // 512) * 512            # Kommazahlen sind hier nur auf 512 genau
    a, b = basis + 1, basis + 2
    assert float(a) == float(b)
    spalte = pd.Series([a, b, None], dtype="Int64")
    assert werte_je_id(spalte, {a: 3}).tolist() == [3, 0, 0]
    assert werte_je_id(spalte, {b: 2, a: 3, 5: 1}).tolist() == [3, 2, 0]
    assert werte_je_id(spalte, {}).tolist() == [0, 0, 0]


# ---------------------------------------------------------------- Lade-Reihenfolge
def test_verteilte_reihenfolge_deckt_den_himmel_frueh_ab():
    r = kacheln.lade_reihenfolge(2, "verteilt")
    assert sorted(r) == list(range(192))                              # jede Kachel genau einmal
    assert {k // 16 for k in r[:12]} == set(range(12))                # nach 12 Kacheln: alle Grundfelder
    assert {(k // 16, (k % 16) // 4) for k in r[:48]} == {(f, v) for f in range(12) for v in range(4)}
    assert kacheln.lade_reihenfolge(2, "nummer") == list(range(192))
    assert sorted(kacheln.lade_reihenfolge(0)) == list(range(12))
    with pytest.raises(ValueError):
        kacheln.lade_reihenfolge(2, "zufall")


@BEIDE_WEGE
def test_download_laedt_verteilt_und_ueberspringt_vorhandene(tmp_path, monkeypatch, release):
    from webapp.galaxis import GalaxisDienst
    k = lade_konfiguration(konfig_mit_tmp(tmp_path, kachel_stufe=1))      # 48 Kacheln
    k["galaxis"]["schichten"] = k["galaxis"]["schichten"][:1]
    g = GalaxisDienst(k)
    g.kataloge[release].speichere_kachel("nah", 0, bereite_kachel_auf(bj_kachel(3), k["galaxis"]["schichten"][0], 8178.0))
    geladen = []
    original = g.kataloge[release].speichere_kachel
    monkeypatch.setattr(g.kataloge[release], "speichere_kachel", lambda s, nr, df: (geladen.append(nr), original(s, nr, df))[1])
    SimuliertesArchiv(lambda nr: bj_kachel(3)).einbauen(monkeypatch)
    g.starte_download(release)
    warte(lambda: g.downloads[release].status not in ("laeuft", "wartet"), max_s=120)
    assert g.downloads[release].status == "fertig"
    assert geladen == [n for n in kacheln.lade_reihenfolge(1) if n != 0]   # Kachel 0 war schon da


# ---------------------------------------------------------------- Wächter: Archiv antwortet nicht
class HaengendesArchiv:
    """Ahmt eine Netzverbindung ohne Zeitlimit nach: get_phase kehrt nie zurück."""

    def __init__(self, haengt_bei="phase"):
        import threading
        self.haengt_bei, self.nie, self.abbrueche = haengt_bei, threading.Event(), []
        archiv_ersatz = self

        class Verbindung:
            def execute_tappost(self, subcontext, data):
                archiv_ersatz.abbrueche.append(data)

        class Auftrag:
            jobid, connHandler = "1", Verbindung()

            def get_phase(self, update=False):
                if archiv_ersatz.haengt_bei == "phase":
                    archiv_ersatz.nie.wait()
                return "COMPLETED"

            def get_results(self):
                archiv_ersatz.nie.wait()

        self.auftrag = Auftrag()

    def launch_job_async(self, adql, background=False):
        return self.auftrag

    def remove_jobs(self, ids):
        pass


@pytest.mark.parametrize("haengt_bei", ["phase", "ergebnis"])
def test_anhalten_wirkt_auch_wenn_das_archiv_nicht_antwortet(monkeypatch, haengt_bei):
    ersatz = HaengendesArchiv(haengt_bei)
    monkeypatch.setattr(archiv.anmeldung, "_gaia_klasse", lambda: ersatz)
    start = time.time()
    with pytest.raises(archiv.DownloadAbgebrochen):
        archiv.lade_kachel("SELECT 1", abbrechen=lambda: time.time() - start > 0.3, pruef_intervall_s=0.1)
    assert time.time() - start < 8 and any("ABORT" in a for a in ersatz.abbrueche)
    ersatz.nie.set()


def test_zeitlimit_beendet_endloses_warten(monkeypatch):
    ersatz = HaengendesArchiv("phase")
    monkeypatch.setattr(archiv.anmeldung, "_gaia_klasse", lambda: ersatz)
    start = time.time()
    with pytest.raises(RuntimeError, match="antwortet nicht"):
        archiv.lade_kachel("SELECT 1", pruef_intervall_s=0.1, zeitlimit_s=0.5)
    assert time.time() - start < 8
    ersatz.nie.set()


def test_netz_zeitlimit_gilt_fuer_neue_verbindungen(konfig):
    import socket
    alt = socket.getdefaulttimeout()
    try:
        archiv.setze_netz_zeitlimit(konfig["abfrage"]["netz_zeitlimit_s"])
        assert socket.getdefaulttimeout() == 300
        s = socket.socket()
        assert s.gettimeout() == 300
        s.close()
    finally:
        socket.setdefaulttimeout(alt)


def test_standard_wertet_nach_jeder_kachel_aus(konfig):
    """Neue Kuchenstücke sollen nicht lange ohne Markierungen bleiben."""
    assert konfig["galaxis"]["auswerten_alle_kacheln"] == 1


# ---------------------------------------------------------------- Qualitätsfilter (Vertrauenswert)
def test_abfragen_mit_vertrauenswert(konfig, konfig_dr3):
    nah = schicht(konfig, "nah")
    adql = archiv.baue_kachel_abfrage(nah, konfig_dr3["abfrage"], konfig["galaxis"], 0, 10)
    assert "external.gaiaedr3_spurious AS q ON g.source_id = q.source_id" in adql and "q.fidelity_v2 AS fidelity" in adql
    assert "spurious" not in archiv.baue_kachel_abfrage(nah, konfig["abfrage"], konfig["galaxis"], 0, 10)
    nur = archiv.baue_fidelity_abfrage(nah, konfig_dr3["abfrage"], 5, 9)
    assert "BETWEEN 5 AND 9" in nur and nah["bedingung"] in nur and "allwise" not in nur


def test_unzuverlaessige_zaehlen_bei_keinem_detektor(tmp_path, monkeypatch):
    from webapp.dienst import QUALITAET_BIT
    from webapp.galaxis import GalaxisDienst
    k = lade_konfiguration(konfig_mit_tmp(tmp_path, kachel_stufe=0))
    g = GalaxisDienst(k)
    roh = bj_kachel(300)
    roh["fidelity"] = 0.99
    schlecht = roh["source_id"].iloc[:40]
    roh.loc[roh["source_id"].isin(schlecht), ["fidelity", "ruwe"]] = [0.05, 9.0]      # sonst RUWE-Treffer
    g.kataloge["dr3"].speichere_kachel("nah", 0, bereite_kachel_auf(roh, k["galaxis"]["schichten"][0], 8178.0))
    g.werte_detektoren_aus("dr3")
    df, _, _ = g.kataloge["dr3"].abfrage({}, 0)
    schlechte = df[df["source_id"].isin(schlecht)]
    assert (schlechte["flags"] == QUALITAET_BIT).all()               # gekennzeichnet, kein Detektor-Treffer
    assert (df[~df["source_id"].isin(schlecht)]["flags"] & QUALITAET_BIT).eq(0).all()
    meta = g.kataloge["dr3"].auswertung()
    assert meta["unzuverlaessig"] == 40 and meta["sterne"] == 260 and meta["ohne_vertrauenswert"] == 0
    sid = int(schlecht.iloc[0])
    w = g.stern_json("dr3", sid)["werte"]
    assert w["unzuverlaessig"] is True and w["fidelity"] == pytest.approx(0.05)


def test_vertrauenswert_wird_in_alte_kacheln_nachgetragen(tmp_path, monkeypatch):
    from webapp.galaxis import GalaxisDienst
    k = lade_konfiguration(konfig_mit_tmp(tmp_path, kachel_stufe=0))
    k["galaxis"]["schichten"] = k["galaxis"]["schichten"][:1]
    g = GalaxisDienst(k)
    kat = g.kataloge["dr3"]
    basis = 4472832130942575872                                     # 19 Stellen: exakt zuordnen!
    for nr in range(12):
        roh = bj_kachel(4, seed=nr)
        roh["source_id"] = [basis + nr * 1000 + i for i in range(len(roh))]
        alt = bereite_kachel_auf(roh, k["galaxis"]["schichten"][0], 8178.0)
        kat.speichere_kachel("nah", nr, alt.drop(columns=["fidelity"]) if nr < 2 else alt)
    assert sorted(kat.kacheln_ohne_spalte("nah", "fidelity")) == [0, 1]
    abfragen = []

    def ersatz(adql, **kw):
        abfragen.append(adql)
        nr = 0 if len(abfragen) == 1 else 1
        nr = kat.kacheln_ohne_spalte("nah", "fidelity")[0]
        return pd.DataFrame({"source_id": [basis + nr * 1000 + 1, basis + nr * 1000], "fidelity": [0.1, 0.9]})

    monkeypatch.setattr(archiv, "lade_kachel", ersatz)
    g.starte_download("dr3")
    warte(lambda: g.downloads["dr3"].status not in ("laeuft", "wartet"))
    assert g.downloads["dr3"].status == "fertig" and len(abfragen) == 2
    assert all("fidelity_v2" in a and "allwise" not in a for a in abfragen)   # nur nachgetragen
    assert kat.kacheln_ohne_spalte("nah", "fidelity") == []
    zeile = kat.stern(basis + 1000 + 1)
    assert zeile["fidelity"] == pytest.approx(0.1) and kat.stern(basis + 1000)["fidelity"] == pytest.approx(0.9)
    assert pd.isna(kat.stern(basis + 1000 + 2)["fidelity"])          # ohne Wert bleibt leer


# ---------------------------------------------------------------- Mitbeweger
def test_mitbeweger_rechnung_mit_und_ohne_radialgeschwindigkeit():
    from scanner import physik
    v_ref = np.array([20.0, -5.0, 3.0])
    pos = np.array([[10.0, 0, 0], [10.0, 1, 0], [0, 10.0, 0], [10.0, 0, 1]])
    quer = lambda v, p: v - (v @ (p / np.linalg.norm(p))) * (p / np.linalg.norm(p))
    vel = np.array([v_ref + [0.5, 0, 0],            # fast gleich, volle 3D
                    quer(v_ref, pos[1]),            # gleiche Bewegung, Radialgeschwindigkeit fehlt
                    quer(v_ref, pos[2]),            # andere Blickrichtung: Perspektive zählt!
                    v_ref + [0, 40.0, 0]])          # ganz anders
    abstand, sicher = physik.geschwindigkeitsabstand(pos, vel, [True, False, False, True], v_ref, True)
    assert abstand[0] == pytest.approx(0.5) and sicher.tolist() == [True, False, False, True]
    assert abstand[1] == pytest.approx(0, abs=1e-9) and abstand[2] == pytest.approx(0, abs=1e-9)
    assert abstand[3] > 30
    _, ohne = physik.geschwindigkeitsabstand(pos, vel, [True] * 4, v_ref, False)
    assert not ohne.any()                           # fehlt sie beim Bezugsstern: nur Kandidaten


def als_ausgewertet(katalog: Katalog) -> None:
    """Auswertung ohne Treffer speichern – wie in der App nach jeder Kachel. Ohne sie gelten Geschwindigkeiten als ungeprüft (scanner/datenlage.py)."""
    ids = katalog._df("SELECT source_id FROM sterne_gemessen")["source_id"].astype("int64")
    katalog.speichere_flags(pd.DataFrame({"source_id": ids, "flags": 0}), {"sterne": len(ids), "treffer": {}})


def test_mitbeweger_findet_gruppe_und_nicht_den_zufall(tmp_path):
    from webapp.dienst import QUALITAET_BIT
    from webapp.galaxis import GalaxisDienst
    k = lade_konfiguration(konfig_mit_tmp(tmp_path, kachel_stufe=0))
    g = GalaxisDienst(k)
    rng = np.random.default_rng(3)
    n, gruppe = 400, 25
    df = pd.DataFrame({"source_id": np.arange(1, n + 1, dtype="int64"), "schicht": "nah",
                       "x": 40 + rng.uniform(-8, 8, n), "y": rng.uniform(-8, 8, n), "z": rng.uniform(-8, 8, n),
                       "vx": rng.normal(0, 30, n), "vy": rng.normal(0, 30, n), "vz": rng.normal(0, 30, n),
                       "radial_velocity": 1.0, "zufall": rng.random(n), "fidelity": 1.0})
    df.loc[:gruppe - 1, ["vx", "vy", "vz"]] = np.array([25.0, -12.0, 4.0]) + rng.normal(0, 0.5, (gruppe, 3))
    df.loc[:gruppe - 1, ["x", "y", "z"]] = np.array([40.0, 0, 0]) + rng.uniform(-3, 3, (gruppe, 3))
    k_ = g.kataloge["dr3"]
    d = np.linalg.norm(df[["x", "y", "z"]], axis=1)                       # Entfernung muss zum gesetzten Ort passen
    k_.speichere_kachel("nah", 0, bereite_kachel_auf(df.assign(l=0.0, b=0.0, ra=0.0, dec=0.0, parallax=25.0), k["galaxis"]["schichten"][0], 8178.0)
                        .assign(distanz_pc=d, distanz_lo=0.99 * d, distanz_hi=1.01 * d, x=df["x"].astype("float32"), y=df["y"].astype("float32"), z=df["z"].astype("float32"),
                                vx=df["vx"].astype("float32"), vy=df["vy"].astype("float32"), vz=df["vz"].astype("float32")))
    als_ausgewertet(k_)
    r = g.mitbeweger("dr3", 1, 12.0, 3.0)
    assert r["anzahl"] == gruppe - 1 and {int(t["source_id"]) for t in r["treffer"]} == set(range(2, gruppe + 1))
    assert r["zufall_erwartet"] < 3 and all(t["sicher"] for t in r["treffer"])
    assert [t["abstand_pc"] for t in r["treffer"]] == sorted(t["abstand_pc"] for t in r["treffer"])
    # Fehlmessungen zählen nicht mit
    k_.speichere_flags(pd.DataFrame({"source_id": [2, 3], "flags": [QUALITAET_BIT] * 2}), {})
    assert g.mitbeweger("dr3", 1, 12.0, 3.0)["anzahl"] == gruppe - 3
    with pytest.raises(ValueError):
        g.mitbeweger("dr3", 1, 9999.0, 3.0)
    with pytest.raises(KeyError):
        g.mitbeweger("dr3", 123456789, 10.0, 3.0)


def test_api_mitbeweger_in_der_demo(api):
    _, s = hole_sterne(api, {"bereiche": {"distanz_pc": [None, 60]}})
    r = api.get(f"/api/galaxis/mitbeweger/{int(s['id'][0])}?quelle=demo").json()
    assert {"anzahl", "geprueft", "zufall_erwartet", "treffer"} <= set(r) and r["geprueft"] > 0
    assert api.get(f"/api/galaxis/mitbeweger/{int(s['id'][0])}?quelle=demo&radius=9999").status_code == 422
    _, spalten = hole_sterne(api, {"bereiche": {"distanz_pc": [None, 30]}})
    assert np.isfinite(spalten["ir_farbe"]).any() and np.isfinite(spalten["fidelity"]).any()


def test_katalogabfrage_wird_bei_voruebergehendem_fehler_einmal_wiederholt(tmp_path, konfig, monkeypatch):
    import duckdb
    k = Katalog(tmp_path / "k", konfig["galaxis"]["schichten"])
    k.speichere_kachel("nah", 0, bereite_kachel_auf(bj_kachel(5), schicht(konfig, "nah"), 8178.0))
    original, aufrufe = k._sql, []

    def einmal_kaputt(*a):
        aufrufe.append(1)
        if len(aufrufe) == 1:
            raise duckdb.Error("don't know what type: ")
        return original(*a)

    monkeypatch.setattr(k, "_sql", einmal_kaputt)
    assert len(k.abfrage({}, 0)[0]) == 5

    def immer_kaputt(*a):
        aufrufe.append(1)
        raise duckdb.Error("kaputt")

    aufrufe.clear()
    monkeypatch.setattr(k, "_sql", immer_kaputt)
    with pytest.raises(duckdb.Error):
        k.abfrage({}, 0)
    assert len(aufrufe) == 2                                   # kein endloses Wiederholen


# ---------------------------------------------------------------- Parallaxen-Nullpunkt, Staub, Export, Suche
def test_nullpunkt_wird_vor_der_entfernung_abgezogen(konfig):
    roh = bj_kachel(50)
    ohne = bereite_kachel_auf(roh, schicht(konfig, "nah"), 8178.0)
    mit = bereite_kachel_auf(roh, schicht(konfig, "nah"), 8178.0, nullpunkt_mas=-0.017)
    assert np.allclose(mit["parallax"], roh["parallax"])                     # Rohwert bleibt erhalten
    assert np.allclose(mit["distanz_pc"], entfernung_posterior(roh["parallax"] + 0.017, roh["parallax_error"], (0.5,))[:, 0])
    assert (mit["distanz_pc"] < ohne["distanz_pc"]).all()                    # korrigiert: etwas näher
    assert (mit["parallaxe_nullpunkt"] == -0.017).all()
    # Bailer-Jones-Schichten sind schon korrigiert -> dort nichts abziehen
    fern = bereite_kachel_auf(roh, schicht(konfig, "fern"), 8178.0, nullpunkt_mas=-0.017)
    assert np.allclose(fern["distanz_pc"], roh["r_med_geo"]) and (fern["parallaxe_nullpunkt"] == 0).all()


def test_alte_kacheln_werden_beim_start_umgerechnet(tmp_path):
    from webapp.galaxis import GalaxisDienst
    k = lade_konfiguration(konfig_mit_tmp(tmp_path, kachel_stufe=0))
    kat = Katalog(k["galaxis"]["katalog_ordner"], k["galaxis"]["schichten"])
    roh = bj_kachel(200)
    alt = bereite_kachel_auf(roh, schicht(k, "nah"), 8178.0).drop(columns=["parallaxe_nullpunkt", "a_g", "e_bp_rp"])
    kat.speichere_kachel("nah", 3, alt)
    g = GalaxisDienst(k)                                   # Pflege läuft im Arbeiter
    warte(lambda: not kat.kacheln_ohne_spalte("nah", "parallaxe_nullpunkt"))
    g._arbeiter.submit(lambda: None).result(timeout=60)    # Auswertung danach abwarten
    neu = pd.read_parquet(kat.kachel_datei("nah", 3))
    assert "a_g" not in neu.columns                        # Staubwerte bleiben "fehlend" -> werden nachgetragen
    assert np.allclose(neu["distanz_pc"], entfernung_posterior(alt["parallax"] + 0.017, alt["parallax_error"], (0.5,))[:, 0])
    assert kat.auswertung()["parallaxe_nullpunkt_mas"] == pytest.approx(-0.017)
    spalten_dr3 = [n[1] for n in g._nachtraege("dr3")]
    spalten_dr4 = [n[1] for n in g._nachtraege("dr4")]
    assert ["a_g", "e_bp_rp"] in spalten_dr3 and ["a_g", "e_bp_rp"] not in spalten_dr4      # Staub (GSP-Phot) nur für DR3
    assert any("pmra_error" in s for s in spalten_dr3) and spalten_dr4 == []   # DR4: unvollständige Kacheln werden ganz ersetzt
    from scanner import kachel_dr4
    in_dr4 = {archiv.spalten_name(s) for s in kachel_dr4.gaia_spalten(g.abfrage["dr4"])}
    assert {"pmra_error", "pmdec_error", "radial_velocity_error", archiv.NEUESTE_FEHLER_SPALTE, "tentative_parallax_bias"} <= in_dr4      # gleich mitgeladen
    messfehler = next(s for s in spalten_dr3 if "pmra_error" in s)
    assert messfehler[0] == archiv.NEUESTE_FEHLER_SPALTE and len(set(messfehler)) == len(messfehler)
    assert {"w3mpro_error", "phot_bp_rp_excess_factor", "wise_mates", "nu_eff_used_in_astrometry"} <= set(messfehler)
    from scanner.katalog import KATALOG_SPALTEN
    assert set(messfehler) <= set(KATALOG_SPALTEN)                     # jede nachgetragene Spalte ist bekannt


def test_staub_wird_herausgerechnet(konfig, konfig_dr3):
    roh = erzeuge_demo_daten(40, seed=3)
    roh["a_g"], roh["e_bp_rp"] = 0.3, 0.15
    roh.loc[roh.index[:5], ["a_g", "e_bp_rp"]] = np.nan              # ohne Wert -> unverändert
    hr = dict(konfig["hr_diagramm"], staub_korrektur=True)
    d = detektoren.bereite_vor(roh, hr)
    assert np.allclose(d["abs_g0"].iloc[5:], d["abs_g"].iloc[5:] - 0.3)
    assert np.allclose(d["bp_rp0"].iloc[5:], d["bp_rp"].iloc[5:] - 0.15)
    assert np.allclose(d["abs_g0"].iloc[:5], d["abs_g"].iloc[:5])
    aus = detektoren.bereite_vor(roh, dict(hr, staub_korrektur=False))
    assert np.allclose(aus["abs_g0"], aus["abs_g"])
    nah = schicht(konfig, "nah")
    assert "g.ag_gspphot AS a_g" in archiv.baue_kachel_abfrage(nah, konfig_dr3["abfrage"], konfig["galaxis"], 0, 1)
    nur = archiv.baue_staub_abfrage(nah, konfig_dr3["abfrage"], 5, 9)
    assert "ebpminrp_gspphot AS e_bp_rp" in nur and "BETWEEN 5 AND 9" in nur and "allwise" not in nur


def test_ueberlastung_nur_bei_alleinstehender_429():
    assert archiv.ist_ueberlastet("HTTP Error 429: Too Many Requests")
    assert archiv.ist_ueberlastet("the maximum number of jobs was reached")
    # Echter Fall: Speicherfehler, dessen Abfragetext eine Gaia-Nummer mit "429" mittendrin enthält
    assert not archiv.ist_ueberlastet("BETWEEN 4035225266123964416 AND 4071254063142928383 … ERROR: Out of memory")
    assert archiv.ist_zu_gross("ERROR: Out of memory  (seg4 slice1)") and not archiv.ist_zu_gross("Timeout")


def test_zu_grosse_kachel_wird_in_teilen_nachgetragen(tmp_path, monkeypatch):
    from webapp.galaxis import DownloadZustand, GalaxisDienst
    g = GalaxisDienst(lade_konfiguration(konfig_mit_tmp(tmp_path, kachel_stufe=0)))
    bereiche = []

    def ersatz(adql, abbrechen=None, zeitlimit_s=None):
        von, bis = (int(x) for x in adql.split("BETWEEN ")[1].split("\n")[0].split(" AND "))
        if bis - von > 400:                        # "zu viele Sterne" für den Archiv-Speicher
            raise RuntimeError("Archiv-Auftrag endete mit Phase ERROR: Out of memory")
        bereiche.append((von, bis))
        return pd.DataFrame({"source_id": [von, bis]})

    monkeypatch.setattr(archiv, "lade_kachel", ersatz)
    k = g.abfrage["dr3"]
    werte = g._lade_in_teilen(archiv.baue_staub_abfrage, schicht(g.konfig, "nah"), k, 0, 1599, DownloadZustand())
    assert len(bereiche) == 4 and bereiche[0][0] == 0 and bereiche[-1][1] == 1599          # lückenlos halbiert
    assert all(b[0] == a[1] + 1 for a, b in zip(bereiche, bereiche[1:], strict=False)) and len(werte) == 8
    monkeypatch.setattr(archiv, "lade_kachel", lambda *a, **kw: (_ for _ in ()).throw(RuntimeError("Out of memory")))
    with pytest.raises(RuntimeError):                                                        # höchstens 4 Ebenen tief
        g._lade_in_teilen(archiv.baue_staub_abfrage, schicht(g.konfig, "nah"), k, 0, 1599, DownloadZustand())


def test_alles_unzuverlaessig_loescht_alte_markierungen(tmp_path):
    from webapp.dienst import QUALITAET_BIT
    from webapp.galaxis import GalaxisDienst
    k = lade_konfiguration(konfig_mit_tmp(tmp_path, kachel_stufe=0))
    k["ruwe"]["heller_begleiter_mag"] = 0     # hier geht es ums Löschen alter Markierungen: alle Wackler melden
    g = GalaxisDienst(k)
    roh = bj_kachel(100)
    roh["fidelity"], roh["ruwe"] = 0.99, 5.0                          # erst: alle RUWE-Treffer
    g.kataloge["dr3"].speichere_kachel("nah", 0, bereite_kachel_auf(roh, schicht(k, "nah"), 8178.0))
    g.werte_detektoren_aus("dr3")
    assert (g.kataloge["dr3"].abfrage({}, 0)[0]["flags"] == 2).all()
    roh["fidelity"] = 0.01                                            # jetzt: alle unglaubwürdig
    g.kataloge["dr3"].speichere_kachel("nah", 0, bereite_kachel_auf(roh, schicht(k, "nah"), 8178.0))
    g.werte_detektoren_aus("dr3")
    assert (g.kataloge["dr3"].abfrage({}, 0)[0]["flags"] == QUALITAET_BIT).all()


def test_suche_mit_zu_langer_nummer(api):
    antwort = api.get("/api/galaxis/suche?quelle=demo&q=99999999999999999999")
    assert antwort.status_code == 200 and "19 Stellen" in antwort.json()["meldung"]


def test_export_meldet_abschneiden(api):
    galaxis = api.app.state.galaxis
    antwort = api.post("/api/galaxis/export?quelle=demo", json={"bereiche": {"distanz_pc": [None, 30]}})
    assert antwort.headers["X-Export-Geliefert"] == antwort.headers["X-Export-Passend"]
    alt = galaxis.g.get("max_export_sterne")
    galaxis.g["max_export_sterne"] = 5
    try:
        antwort = api.post("/api/galaxis/export?quelle=demo", json={"bereiche": {"distanz_pc": [None, 30]}})
    finally:
        galaxis.g["max_export_sterne"] = alt
    assert antwort.headers["X-Export-Geliefert"] == "5" and int(antwort.headers["X-Export-Passend"]) > 5
    with zipfile.ZipFile(io.BytesIO(antwort.content)) as z:
        meta = json.loads(z.read("metadaten.json"))
        assert meta["abgeschnitten"] is True and "max_export_sterne" in meta["hinweis"]
        assert len(pd.read_csv(z.open("sterne.csv"))) == 5


def test_api_bahn_rechnet_im_hintergrund(api):
    _, s = hole_sterne(api, {"nur_mit_rv": True, "bereiche": {"distanz_pc": [None, 40]}})
    sid = str(int(s["id"][0]))
    galaxis = api.app.state.galaxis
    alt = dict(galaxis.konfig["bahnen"])
    galaxis.konfig["bahnen"].update(zeitraum_myr=10, schritte=21)          # schnell für den Test
    try:
        erste = api.get(f"/api/galaxis/bahn/{sid}?quelle=demo").json()
        assert erste["status"] in ("rechnet", "fertig") and erste["population"] is not None
        warte(lambda: api.get(f"/api/galaxis/bahn/{sid}?quelle=demo").json()["status"] != "rechnet", 120)
        b = api.get(f"/api/galaxis/bahn/{sid}?quelle=demo").json()
    finally:
        galaxis.konfig["bahnen"].clear(); galaxis.konfig["bahnen"].update(alt)
    assert b["status"] == "fertig", b
    assert len(b["punkte"]) == 21 and b["punkte"][10][0] == 0 and b["potential"] == "McMillan17"
    d = api.get(f"/api/galaxis/stern/{sid}?quelle=demo").json()["werte"]
    assert b["punkte"][10][1:] == pytest.approx([d["x"], d["y"], d["z"]], abs=0.02)   # heute = Kartenposition
    assert abs(sum(b["population"]["wahrscheinlichkeit"].values()) - 1) < 1e-3
    assert api.get("/api/galaxis/bahn/1?quelle=demo").status_code == 404


def test_api_gruppensuche_im_hintergrund(api):
    _, s = hole_sterne(api, {"bereiche": {"distanz_pc": [None, 40]}})
    sid = str(int(s["id"][0]))
    erste = api.get(f"/api/galaxis/haufen/{sid}?quelle=demo&radius=30").json()
    assert erste["status"] in ("rechnet", "fertig")
    warte(lambda: api.get(f"/api/galaxis/haufen/{sid}?quelle=demo&radius=30").json()["status"] != "rechnet", 120)
    r = api.get(f"/api/galaxis/haufen/{sid}?quelle=demo&radius=30").json()
    assert r["status"] == "fertig", r
    assert r["geprueft"] > 0 and r["radius_pc"] == 30 and isinstance(r["zufall_gruppen"], int)
    for g in r["gruppen"]:                       # nur Gruppen mit deutlichem Kontrast werden geliefert
        assert g["kompakt"] and g["kontrast"] >= 5 and len(g["mitglieder"]) == g["anzahl"]
        assert all(isinstance(i, str) and len(i) >= 15 for i in g["mitglieder"])
    # Zweiter Aufruf kommt aus dem Zwischenspeicher (gleiches Ergebnis)
    assert api.get(f"/api/galaxis/haufen/{sid}?quelle=demo&radius=30").json() == r
    assert api.get(f"/api/galaxis/haufen/{sid}?quelle=demo&radius=999").status_code == 422     # wie bei allen Eingabefehlern
    assert api.get("/api/galaxis/haufen/1?quelle=demo").status_code == 404


def test_api_mitbeweger_mit_bindungspruefung(api):
    _, s = hole_sterne(api, {"bereiche": {"distanz_pc": [None, 60]}})
    r = api.get(f"/api/galaxis/mitbeweger/{int(s['id'][0])}?quelle=demo&radius=20&dv=5").json()
    assert isinstance(r["gebunden"], int) and r["masse_sonnen"] > 0
    assert all({"gebunden", "s_pc", "v_flucht_kms"} <= set(t) for t in r["treffer"])
    assert r["gebunden"] == sum(t["gebunden"] for t in r["treffer"]) or len(r["treffer"]) < r["anzahl"]


def test_gebundener_partner_auch_jenseits_der_tempo_grenze(tmp_path):
    """Enges Paar: Bahnbewegung ~2 km/s > Tempo-Grenze 0,5 km/s – trotzdem als (gebundener) Mitbeweger gemeldet."""
    from scanner import physik
    from webapp.galaxis import GalaxisDienst
    k = lade_konfiguration(konfig_mit_tmp(tmp_path, kachel_stufe=0))
    g = GalaxisDienst(k)
    roh = bj_kachel(30, seed=5).reset_index(drop=True)
    roh.loc[0, ["ra", "dec", "parallax", "pmra", "pmdec", "radial_velocity", "phot_g_mean_mag", "bp_rp"]] = \
        [100.0, 30.0, 50.0, 200.0, -100.0, 20.0, 5.0, 0.8]
    # Partner 20" daneben (400 AE bei 20 pc), gleiche Entfernung, Bahnbewegung 2 km/s nach Osten
    _, ost, nord = physik.position._icrs_achsen(100.0 + 20 / 3600 / np.cos(np.radians(30)), 30.0)
    r1, o1, n1 = physik.position._icrs_achsen(100.0, 30.0)
    kf = physik.KMS_PRO_AE_PRO_JAHR * 20.0 / 1000.0
    v = 20.0 * r1 + kf * 200.0 * o1 - kf * 100.0 * n1
    roh.loc[1, ["ra", "dec", "parallax", "pmra", "pmdec", "radial_velocity", "phot_g_mean_mag", "bp_rp"]] = \
        [100.0 + 20 / 3600 / np.cos(np.radians(30)), 30.0, 50.0, (ost @ v + 2.0) / kf, (nord @ v) / kf, 20.0, 6.0, 1.0]
    roh["parallax_error"] = 0.02
    roh["l"], roh["b"] = 180.0, 10.0
    from astropy import units as u
    from astropy.coordinates import SkyCoord
    gal = SkyCoord(ra=roh["ra"].to_numpy() * u.deg, dec=roh["dec"].to_numpy() * u.deg).galactic
    roh["l"], roh["b"] = gal.l.deg, gal.b.deg
    g.kataloge["dr3"].speichere_kachel("nah", 0, bereite_kachel_auf(roh, schicht(k, "nah"), 8178.0))
    als_ausgewertet(g.kataloge["dr3"])
    sid_a, sid_b = int(roh.loc[0, "source_id"]), int(roh.loc[1, "source_id"])
    r = g.mitbeweger("dr3", sid_a, 5.0, 0.5)
    partner = [t for t in r["treffer"] if t["source_id"] == str(sid_b)]
    assert partner and partner[0]["gebunden"] and partner[0]["dv_kms"] > 0.5 and r["gebunden"] == 1


def test_katalog_in_ordner_mit_hochkomma(tmp_path, konfig):
    """Pfade stehen im SQL-Text – ein Hochkomma im Ordnernamen darf die Abfragen nicht zerbrechen."""
    from scanner.katalog import sql_pfad
    assert sql_pfad("C:/a'b/*.parquet") == "'C:/a''b/*.parquet'"
    k = Katalog(tmp_path / "O'Brien" / "katalog", konfig["galaxis"]["schichten"])
    roh = archiv.normalisiere(erzeuge_demo_daten(15, seed=4))
    k.speichere_kachel("nah", 0, bereite_kachel_auf(roh, schicht(konfig, "nah"), float(konfig["galaxis"]["r0_pc"])))
    assert k.statistik()["sterne"] > 0


def test_export_aus_leerem_katalog(tmp_path, konfig):
    k = Katalog(tmp_path / "leer", konfig["galaxis"]["schichten"])
    assert k.anzahl({}) == 0 and k.export_csv({}, 10).startswith("source_id,")


def test_download_geht_nach_neustart_von_selbst_weiter(tmp_path, monkeypatch):
    """Die App startet den Server bei Änderungen neu – ein laufender Download muss danach weiterlaufen,
    ein bewusst angehaltener nicht."""
    from webapp.galaxis import GalaxisDienst
    k = lade_konfiguration(konfig_mit_tmp(tmp_path, kachel_stufe=0))
    k["galaxis"]["schichten"] = k["galaxis"]["schichten"][:1]
    gestartet = []
    monkeypatch.setattr(GalaxisDienst, "_lade_kacheln", lambda self, r="dr4": gestartet.append(r))
    g = GalaxisDienst(k)
    assert gestartet == [] and not g.soll_laufen("dr4")                # nichts gewollt -> nichts startet
    g.starte_download("dr4")
    warte(lambda: gestartet == ["dr4"])
    g2 = GalaxisDienst(k)                                              # "Neustart"
    warte(lambda: gestartet == ["dr4", "dr4"])
    assert g2.soll_laufen("dr4")
    g2.downloads["dr4"].status = "laeuft"
    g2.stoppe_download("dr4")                                          # bewusst angehalten
    GalaxisDienst(k)
    time.sleep(0.3)
    assert gestartet == ["dr4", "dr4"]                                 # kein weiterer Start
    g2._merke_wunsch("dr3", True)                                      # DR3 ist nur Nachschlagewerk: lädt nie von selbst
    GalaxisDienst(k)
    time.sleep(0.3)
    assert gestartet == ["dr4", "dr4"]
    k["galaxis"]["download_fortsetzen"] = False                        # abschaltbar
    g2._merke_wunsch("dr4", True)
    GalaxisDienst(k)
    time.sleep(0.3)
    assert gestartet == ["dr4", "dr4"]


def test_jede_spaetere_spalte_wird_nachgetragen(tmp_path):
    """Was die Kachel-Abfrage heute lädt, muss bei alten Kacheln auch nachgetragen werden können. Anlass: Den ersten
    23 Kacheln fehlte das 2MASS-Ks, nachgetragen wurde aber nur dessen Messfehler – der Infrarot-Detektor wich
    dort still auf das schlechtere W1 aus."""
    from webapp.galaxis import GalaxisDienst
    k = lade_konfiguration(konfig_mit_tmp(tmp_path, kachel_stufe=0))
    g = GalaxisDienst(k)
    von_anfang_an = {"source_id", "ra", "dec", "l", "b", "parallax", "parallax_error", "parallax_over_error", "pmra", "pmdec",
                     "radial_velocity", "phot_g_mean_mag", "bp_rp", "ruwe", "w1mpro", "w2mpro", "w3mpro", "w4mpro",
                     "ph_qual", "cc_flags"}
    adql = archiv.baue_kachel_abfrage(schicht(k, "nah"), g.abfrage["dr3"], g.g, 0, 1)
    geladen = {s.split(" AS ")[-1].split(".")[-1].strip() for s in adql.split("\nFROM ")[0].removeprefix("SELECT ").split(",")}
    nachtragbar = {s for _, spalten, _ in g._nachtraege("dr3") for s in spalten}
    assert geladen - von_anfang_an <= nachtragbar
    # und jede Nachtrag-Abfrage holt auch wirklich, was sie verspricht
    for _, spalten, baue in g._nachtraege("dr3"):
        kopf = baue(schicht(k, "nah"), g.abfrage["dr3"], 0, 1).split("\nFROM ")[0]
        assert all(s in kopf for s in spalten), spalten


def test_textspalte_wird_als_text_nachgetragen(tmp_path):
    k = lade_konfiguration(konfig_mit_tmp(tmp_path, kachel_stufe=0))
    kat = Katalog(k["galaxis"]["katalog_ordner"], k["galaxis"]["schichten"])
    voll = bereite_kachel_auf(bj_kachel(5), schicht(k, "nah"), 8178.0)
    kat.speichere_kachel("nah", 0, voll.drop(columns=["ks_m", "tmass_ph_qual"]))
    ids = voll["source_id"].to_numpy()
    werte = pd.DataFrame({"source_id": ids[:3], "ks_m": [5.0, 6.0, np.nan], "tmass_ph_qual": [b"AAA", "AAB", None]})
    kat.trage_nach("nah", 0, werte, ["ks_m", "tmass_ph_qual"])
    neu = pd.read_parquet(kat.kachel_datei("nah", 0)).set_index("source_id").loc[ids]
    assert neu["tmass_ph_qual"].iloc[:2].tolist() == ["AAA", "AAB"] and neu["tmass_ph_qual"].iloc[2:].isna().all()
    assert neu["ks_m"].iloc[:2].tolist() == [5.0, 6.0] and neu["ks_m"].iloc[2:].isna().all()
    assert kat.kacheln_ohne_spalte("nah", "ks_m") == []


def test_nur_lesen_schreibt_auch_keine_neue_auswertung(tmp_path, monkeypatch):
    """Anlass (17.12.2026): Mit nur_lesen liefen beim Start trotzdem die Spektroskopie-Zuordnung und danach alle Detektoren, und flags.parquet wurde neu geschrieben."""
    import copy
    import time

    from webapp.galaxis import GalaxisDienst
    k = copy.deepcopy(lade_konfiguration(konfig_mit_tmp(tmp_path)))
    k["galaxis"]["nur_lesen"], k["spektren"]["aktiv"] = True, True
    gerufen = []
    monkeypatch.setattr(GalaxisDienst, "_werte_sicher_aus", lambda self, *a, **b: gerufen.append("auswertung"))
    monkeypatch.setattr(GalaxisDienst, "_lade_pma", lambda self, ordner: gerufen.append("pma"))
    monkeypatch.setattr(GalaxisDienst, "_pflege_kataloge", lambda self: gerufen.append("pflege"))
    dienst = GalaxisDienst(k)
    for _ in range(100):
        if dienst.spektren_status["status"] != "wartet":
            break
        time.sleep(0.02)
    assert dienst.spektren_status == {"status": "aus"} and gerufen == []
