"""Berichtigungen der ESA zu DR4 (scanner/esa_korrekturen.py): nur die gelisteten Lösungen, nur DR4, Kacheln unverändert."""

from __future__ import annotations

import pandas as pd
import pytest

from scanner import esa_korrekturen
from scanner.dateien import schreibe_tabelle
from scanner.katalog import Katalog

TAUSCH, WEG = (esa_korrekturen.tabelle()[s]["source_id"] for s in ("tauschen", "entfernen"))
FREI = 4242
SPALTEN = ["nss_typ", "nss_periode", "nss_a0_mas", "m1", "m1_lo", "m1_hi", "m2", "m2_lo", "m2_hi", "begleiter_licht", "masse_methode"]
SB1, SB2 = "ECLIPSINGSPECTROSB1_M1", "ECLIPSINGSPECTROSB2"


def zeile(nr, typ="EclipsingSpectroSB2", methode=SB2, licht=0.5):
    return dict(zip(["source_id", "schicht", *SPALTEN], [nr, "nah", typ, 3.0, 0.2, 1.0, 0.9, 1.1, 2.0, 1.8, 2.2, licht, methode], strict=True))


@pytest.fixture
def lies(tmp_path):
    def lies(zeilen, ordner="katalog_dr4"):
        kat = Katalog(tmp_path / ordner, [{"name": "nah"}])
        datei = kat.kachel_datei("nah", 0)
        schreibe_tabelle(pd.DataFrame(zeilen), datei)
        vorher = datei.read_bytes()
        d = kat._df(f"SELECT source_id, {', '.join(SPALTEN)} FROM sterne").set_index("source_id")
        assert datei.read_bytes() == vorher                       # berichtigt wird beim Lesen, Gaias Werte bleiben auf der Platte
        return d.astype(object).where(d.notna(), None)
    return lies


def test_listen_sind_vollstaendig_und_exakt():
    """Anzahl wie von der ESA genannt (686 und 560); 19-stellige Nummern dürfen nicht als Kommazahl gerundet sein."""
    assert (len(set(TAUSCH)), len(set(WEG))) == (686, 560) and not set(TAUSCH) & set(WEG)
    assert all(isinstance(i, int) for i in TAUSCH + WEG)
    assert {5973956568490734080, 6767607494757342464} <= set(TAUSCH + WEG)          # erste bzw. letzte Zeile der ESA-Dateien


def test_vertauschte_sb2_loesung_wird_zurueckgetauscht(lies):
    d = lies([zeile(TAUSCH[0]), zeile(FREI)])
    assert d.loc[TAUSCH[0], SPALTEN[3:]].tolist() == [2.0, 1.8, 2.2, 1.0, 0.9, 1.1, 2.0, SB2]           # auch die Grenzen; Lichtverhältnis umgekehrt
    assert d.loc[TAUSCH[0], "nss_periode"] == 3.0 and d.loc[FREI, SPALTEN].tolist() == list(zeile(FREI).values())[2:]


def test_vertauschte_sb1_loesung_hat_keine_begleitermasse(lies):
    """Anlass: vier Sterne im Katalog hätten sonst Begleiter von 0,005 bis 0,10 Sonnenmassen, scheinbar Planeten auf Bahnen unter 14 Stunden."""
    d = lies([zeile(TAUSCH[0], "EclipsingSpectroSB1", SB1), zeile(FREI, "EclipsingSpectroSB1", SB1)])
    assert d.loc[TAUSCH[0], SPALTEN[3:]].tolist() == [1.0, 0.9, 1.1, None, None, None, None, SB1]
    assert d.loc[FREI, "m2"] == 2.0


def test_zurueckgezogene_loesung_verschwindet_ganz(lies):
    d = lies([zeile(WEG[0]), zeile(WEG[1], "EclipsingSpectroSB1", SB1)])
    assert d.isna().all(axis=None)


def test_andere_loesungen_desselben_sterns_bleiben(lies):
    """Die Listen betreffen nur die Bedeckungs-Lösung. Eine astrometrische Bahn oder Masse desselben Sterns ist eine eigene Messung."""
    a, b = zeile(TAUSCH[0], methode="ORBITAL_SB2"), zeile(WEG[0], "Orbital", "ORBITAL_M1")
    d = lies([a, b])
    assert d.loc[TAUSCH[0]].tolist() == list(a.values())[2:] and d.loc[WEG[0]].tolist() == list(b.values())[2:]


@pytest.mark.parametrize("ordner", ["katalog", "katalog_demo"])
def test_nur_dr4(lies, ordner):
    """Dieselbe Nummer kann in DR3 ein anderer Stern sein."""
    d = lies([zeile(TAUSCH[0]), zeile(WEG[0])], ordner)
    assert d["m2"].tolist() == [2.0, 2.0] and d["nss_typ"].notna().all()


def test_falsche_g_helligkeit_wird_ersetzt(tmp_path):
    """Der bekannte falsche Wert, und nur der: Steht inzwischen ein anderer da, hat ihn die ESA oder ein neuer Download berichtigt."""
    sterne = esa_korrekturen.helligkeit()["sterne"]
    assert len({s[0] for s in sterne}) == esa_korrekturen.helligkeit()["anzahl"] == 79
    nr, alt, neu = max(sterne, key=lambda s: abs(s[1] - s[2]))
    nr2, alt2, _ = sterne[0]
    for ordner, erwartet in (("katalog_dr4", [neu, neu - 5, alt2 + 1, 10.0]), ("katalog", [alt, alt - 5, alt2 + 1, 10.0])):
        kat = Katalog(tmp_path / ordner, [{"name": "nah"}])
        d = pd.DataFrame({"source_id": [nr, nr2], "schicht": "nah", "phot_g_mean_mag": [alt, alt2 + 1], "abs_g": [alt - 5, 10.0]}).astype({"abs_g": "float32"})
        schreibe_tabelle(d, kat.kachel_datei("nah", 0))
        z = kat._df("SELECT * FROM sterne").set_index("source_id")
        assert [z.phot_g_mean_mag[nr], z.abs_g[nr], z.phot_g_mean_mag[nr2], z.abs_g[nr2]] == pytest.approx(erwartet, abs=1e-5)


def test_ohne_lichtverhaeltnis_und_mit_null(lies):
    d = lies([zeile(TAUSCH[0], licht=None), zeile(TAUSCH[1], licht=0.0)])
    assert d["begleiter_licht"].tolist() == [None, None] and d["m1"].tolist() == [2.0, 2.0]
