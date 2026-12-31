"""Argus: Merkmale, künstliche Sonderfälle und der faire Vergleich (ohne PyTorch, läuft überall)."""

import numpy as np
import pandas as pd
import pytest

from argus.merkmale import BEWERTET, FRAGEN, GRUPPEN, MERKMALE, PAARE, berechne, messfehler
from argus.pruefaufgaben import heller, vertauscht
from argus.vergleich import seltenheit


def sterne(n: int = 3) -> pd.DataFrame:
    werte = {"source_id": 0, "abs_g": 5.0, "phot_g_mean_mag": 10.0, "bp_rp": 0.9, "j_m": 8.8, "h_m": 8.5, "ks_m": 8.4, "w1mpro": 8.35, "w2mpro": 8.4,
                 "w3mpro": 8.3, "w4mpro": 8.2, "ph_qual": "AABU", "ruwe": 1.0, "astrometric_excess_noise": 0.0, "v_tan_kms": 10.0,
                 "farbguete_c_stern": 0.01, "phot_g_mean_flux_over_error": 1000.0, "parallax_over_error": 100.0, "ir_nachbar_abstand": 30.0, "wise_abstand": 0.1,
                 "ext_flag": 0.0, "wise_mates": 0.0, "ipd_frac_multi_peak": 0.0, "ipd_gof_harmonic_amplitude": 0.02, "ks_msigcom": 0.02,
                 "phot_bp_mean_flux_over_error": 300.0, "phot_rp_mean_flux_over_error": 400.0, "w1mpro_error": 0.02, "w3mpro_error": np.nan, "w4mpro_error": 0.3}
    return pd.DataFrame([werte] * n)


def wert(tabelle: np.ndarray, name: str) -> np.ndarray:
    return tabelle[:, MERKMALE.index(name)]


def test_merkmale_stimmen_und_obergrenzen_gelten_als_nicht_gemessen():
    t = berechne(sterne())
    assert wert(t, "g_w3") == pytest.approx(1.7) and wert(t, "lg_tempo") == pytest.approx(1.0)
    assert np.isnan(wert(t, "g_w4")).all()            # ph_qual "U": nur eine Obergrenze


def test_position_und_detektorergebnisse_sieht_die_ki_nicht():
    from argus.merkmale import SPALTEN
    assert not {"ra", "dec", "l", "b", "ecl_lat", "flags", "teff", "logg", "mh"} & set(SPALTEN)


def test_zusaetzlicher_staub_aendert_nur_das_infrarot():
    vorher, nachher = berechne(sterne()), berechne(heller(sterne(), ["w3mpro", "w4mpro"], 1.0))
    assert wert(nachher, "g_w3") - wert(vorher, "g_w3") == pytest.approx(1.0)
    anders = [m for m in MERKMALE if not np.array_equal(wert(vorher, m), wert(nachher, m), equal_nan=True)]
    assert anders == ["g_w3"]


def test_verdunkelung_laesst_das_echte_infrarotlicht_gleich():
    vorher, nachher = berechne(sterne()), berechne(heller(sterne(), ["phot_g_mean_mag", "abs_g"], -0.5))
    for m in ("g_j", "g_ks", "g_w3"):                 # G ist 0,5 mag schwächer, das Infrarot unverändert
        assert wert(nachher, m) - wert(vorher, m) == pytest.approx(0.5, abs=1e-5)
    assert wert(nachher, "abs_g") - wert(vorher, "abs_g") == pytest.approx(0.5)


def test_vertauschen_aendert_hoechstens_einen_gemessenen_wert():
    rng = np.random.default_rng(1)
    t = rng.normal(size=(50, len(MERKMALE))).astype(np.float32)
    t[::2, MERKMALE.index("g_w4")] = np.nan
    v = vertauscht(t, rng)
    assert ((v != t) & ~(np.isnan(v) & np.isnan(t))).sum(axis=1).max() == 1
    assert np.array_equal(np.isnan(v), np.isnan(t))   # aus einer Lücke wird nie ein Messwert


def test_jedes_bewertete_merkmal_wird_auch_einzeln_verdeckt():
    assert {m for g, m in PAARE if len(GRUPPEN[g]) == 1} == set(BEWERTET)
    assert ["g_w3", "g_w4"] in GRUPPEN                # sonst verriete W4 den Überschuss in W3


def test_gewoehnliche_sterne_loesen_je_frage_die_versprochene_quote_aus():
    rng = np.random.default_rng(7)
    e, t = (rng.normal(size=(20000, len(PAARE))) for _ in range(2))
    t[rng.random(t.shape) < 0.3] = np.nan             # Lücken dürfen die Quote nicht über das Versprochene heben
    for frage, p in seltenheit([t], [e]).items():
        assert 0.004 < (p <= 0.01).mean() < 0.0125, frage


def test_staub_faellt_nur_bei_der_staubfrage_auf():
    e = np.random.default_rng(7).normal(size=(20000, len(PAARE)))
    stern = np.full((1, len(PAARE)), 0.0)
    stern[0, [k for k, (_, m) in enumerate(PAARE) if m == "g_w3"]] = 9.0
    p = seltenheit([stern], [e])
    # W3 wird in 4 Gruppen geprüft, die Staubfrage hat 2 Merkmale
    assert p["Staub"][0] == pytest.approx(4 * 2 / 20001) and min(p[f][0] for f in ("Infrarot", "Licht", "Bewegung")) > 0.3


def test_jedes_merkmal_gehoert_zu_genau_einer_frage():
    assert sorted(m for namen in FRAGEN.values() for m in namen) == sorted(BEWERTET)


def test_messfehler_in_groessenklassen():
    f = messfehler(sterne())
    # BP 1/300 und RP 1/400 relativ -> Wurzel der Quadrate 1/240, mal 1,0857
    assert f[0, BEWERTET.index("bp_rp")] == pytest.approx(1.0857 / 240, rel=1e-4)
    assert f[0, BEWERTET.index("g_w3")] == 0.0        # nicht genannt: kein erfundener Wert
    assert f[0, BEWERTET.index("g_w4")] == pytest.approx(0.3)


def test_mehrere_pruefungen_desselben_merkmals_zaehlen_als_eine():
    from argus.vergleich import je_merkmal
    p = np.full((1, len(PAARE)), np.nan)
    w3 = [k for k, (_, m) in enumerate(PAARE) if m == "g_w3"]
    p[0, w3] = [0.5, 0.001, 0.2, 0.9]
    z = je_merkmal(p)
    assert z[0, BEWERTET.index("g_w3")] == pytest.approx(0.004) and np.isfinite(z).sum() == 1


def test_pruefsterne_fuer_den_schluss_sind_nie_lern_oder_probesterne():
    import duckdb
    from argus.pruefaufgaben import LOSE
    treffer = " + ".join(f"({b})::int" for b in LOSE.values())
    assert duckdb.sql(f"select min(n), max(n) from (select {treffer} as n from range(1000) t(los))").fetchall() == [(1, 1)]


def test_verwandte_auch_ueber_dritte():
    from argus.verwandte import MESSUNGEN, gruppen
    spalten = [s for teil in MESSUNGEN.values() for s in teil]
    rng = np.random.default_rng(5)
    df = pd.DataFrame(rng.uniform(5, 15, size=(5, len(spalten))), columns=spalten)
    df["ra"], df["dec"] = 100.0, [10.0, 10.0 + 1 / 3600, 10.0 + 2 / 3600, 10.0 + 3 / 3600, 40.0]
    df.loc[1, MESSUNGEN["WISE"]] = df.loc[0, MESSUNGEN["WISE"]]      # Stern 0 und 1: eine WISE-Quelle
    df.loc[2, MESSUNGEN["2MASS"]] = df.loc[1, MESSUNGEN["2MASS"]]    # Stern 1 und 2: eine 2MASS-Quelle
    df.loc[4, MESSUNGEN["WISE"]] = df.loc[3, MESSUNGEN["WISE"]]      # gleiche Werte, aber 30 Grad entfernt: Zufall
    g = gruppen(df)
    assert g[0] == g[1] == g[2] and len({g[0], g[3], g[4]}) == 3


def test_verwandte_auch_wenn_fremde_dazwischen_liegen():
    from argus.verwandte import MESSUNGEN, gruppen
    spalten = [s for teil in MESSUNGEN.values() for s in teil]
    df = pd.DataFrame(np.random.default_rng(6).uniform(5, 15, size=(3, len(spalten))), columns=spalten)
    df[MESSUNGEN["WISE"]] = df.loc[0, MESSUNGEN["WISE"]].to_numpy()   # alle drei mit gleichen Werten
    # Nach Deklination liegt der weit entfernte Stern 1 genau zwischen den echten Nachbarn 0 und 2; dazu der Sprung 360 -> 0 Grad
    df["ra"], df["dec"] = [359.9999, 200.0, 0.0001], [10.0, 10.0005, 10.001]
    g = gruppen(df)
    assert g[0] == g[2] != g[1]


def test_eichsterne_werden_nur_mit_den_uebrigen_verglichen():
    from argus.vergleich import anteil_darueber
    e = np.random.default_rng(8).normal(size=(300, 2))
    e[:50, 1] = np.nan
    einzeln = np.vstack([anteil_darueber(e[[i]], np.delete(e, i, axis=0)) for i in range(len(e))])
    assert np.allclose(anteil_darueber(e, e, selbst=True), einzeln, equal_nan=True)


def test_zwei_masse_gemeinsam_bleiben_nach_neuer_eichung_bei_der_versprochenen_quote():
    rng = np.random.default_rng(9)
    def ziehe(n):
        a = rng.normal(size=(n, len(PAARE)))
        return [a, 0.8 * a + 0.6 * rng.normal(size=a.shape)]   # zwei Maße, die stark zusammenhängen
    e, t = ziehe(20000), ziehe(20000)
    grenzen = {f: np.quantile(s, 0.01, method="lower") for f, s in seltenheit(e, e, selbst=True).items()}
    for frage, s in seltenheit(t, e).items():
        assert (s <= grenzen[frage]).mean() == pytest.approx(0.01, abs=0.0035), frage
        assert grenzen[frage] < 0.01                           # ungeeicht wären es zu viele Meldungen


def test_staubvorhang_macht_schwaecher_und_roeter_aber_kaum_im_infraroten():
    from argus.pruefaufgaben import staubvorhang
    d = berechne(staubvorhang(sterne(), 1.0)) - berechne(sterne())
    assert 0.6 < wert(d, "abs_g")[0] < 1.0 and 0.2 < wert(d, "bp_rp")[0] < 0.6
    # G verliert A_G, Ks nur 0,078 mag: Die Farbe G - Ks wächst genau um den Unterschied
    assert wert(d, "g_ks")[0] == pytest.approx(wert(d, "abs_g")[0] - 0.078, abs=1e-5)


def test_zusatzaufgaben_aendern_nur_was_sie_sollen():
    from argus.pruefaufgaben import zusatzfaelle
    s = sterne(40)
    s["ph_qual"], s["w3mpro_error"], vorher = "AAAA", 0.05, None
    vorher = berechne(s)
    z = {n: t - vorher for n, (t, _) in zusatzfaelle(s).items()}
    assert wert(z["echt_tempo_3fach"], "lg_tempo") == pytest.approx(np.log10(3)) and not wert(z["echt_tempo_3fach"], "g_ks").any()
    assert wert(z["echt_zu_schwach_1.0"], "abs_g") == pytest.approx(1.0) and wert(z["echt_zu_schwach_1.0"], "g_w3") == pytest.approx(0.0, abs=1e-6)
    assert wert(z["echt_huelle"], "g_w3") == pytest.approx(1.3) and wert(z["echt_huelle"], "g_ks") == pytest.approx(0.0, abs=1e-6)
    # Gleich heller Nachbar im selben Bildpunkt: doppeltes Licht = 0,753 mag heller, und die Umgebung nennt ihn
    assert wert(z["stoerung_nachbar"], "g_w1") == pytest.approx(0.7526, abs=1e-3) and wert(z["stoerung_nachbar"], "nachbar") == pytest.approx(-25.0)
    assert 0.2 < np.isnan(z["stoerung_luecken"][:, :len(BEWERTET)]).mean() < 0.4


def test_fremdlicht_aus_dem_schwerpunkt():
    from argus.merkmale import fremdlicht
    # Gleich heller Nachbar in 2 Bogensekunden: Schwerpunkt in der Mitte, Licht verdoppelt
    f = fremdlicht(np.array([1.0, 0.0, 0.1]), np.array([2.0, 5.0, np.nan]))
    assert f["fremdlicht_mag"][0] == pytest.approx(0.7526, abs=1e-3) and f["fremdlicht_mag"][1] == 0
    assert np.isnan(f["fremdlicht_mag"][2])           # kein Nachbar bekannt: keine Angabe statt "kein Fremdlicht"
    assert fremdlicht(np.array([0.1]), np.array([12.0]))["ueberlapp_w4"][0] == pytest.approx(1 / 16)


def test_moeglicher_nachbar_verschiebt_den_schwerpunkt_passend_zu_seinem_licht():
    from argus.merkmale import fremdlicht
    from argus.pruefaufgaben import moeglicher_nachbar
    s = sterne(300).assign(wise_abstand=0.0)
    s["w1mpro"] = np.random.default_rng(1).uniform(6, 14, 300)
    n = moeglicher_nachbar(s, np.random.default_rng(2))
    neu = n["ir_nachbar_abstand"] != s["ir_nachbar_abstand"]
    s, n = s[neu], n[neu]
    heller_um = s["w1mpro"] - n["w1mpro"]
    assert len(n) > 250 and n["wise_abstand"].max() < 1.5
    assert fremdlicht(n["wise_abstand"].to_numpy(), n["ir_nachbar_abstand"].to_numpy())["fremdlicht_mag"] == pytest.approx(heller_um.to_numpy(), abs=1e-6)


def zufallskatalog(n: int = 6000):
    """Sternnummern, Gruppen (viele Paare, einige Ketten), Schlusssterne und Sorten."""
    rng = np.random.default_rng(11)
    nummer = rng.choice(2**60, n, replace=False)
    gruppe = np.arange(n)
    gruppe[1:1200:2] = gruppe[0:1199:2]                          # 600 Paare
    gruppe[2000:2300] = np.repeat(np.arange(2000, 2300, 5), 5)   # 60 Fünfer (indirekte Ketten)
    gruppe = np.unique(gruppe, return_inverse=True)[1]
    misch = rng.permutation(n)
    return nummer[misch], gruppe[misch], (rng.random(n) < 0.07)[misch], rng.integers(0, 6, n)[misch]


def test_aufteilung_haelt_verwandte_zusammen_und_schliesst_schlusssterne_aus():
    from argus.aufteilung import ANZAHL, GESPERRT, SCHLUSS, pruefe_lecks, teile
    nummer, gruppe, schluss, sorte = zufallskatalog()
    t = teile(nummer, gruppe, schluss, sorte)
    assert (t[schluss] == SCHLUSS).all() and (t[~schluss] != SCHLUSS).all()
    for g in np.unique(gruppe):
        mit = t[gruppe == g]
        # Entweder alle in derselben Sterngruppe, oder die Gruppe berührt die Schlussprüfung und niemand lernt sie
        assert (len(set(mit)) == 1 and mit[0] < ANZAHL) or set(mit) <= {SCHLUSS, GESPERRT}
    pruefe_lecks(t, gruppe, nummer)


def test_lecks_werden_wirklich_erkannt():
    from argus.aufteilung import SCHLUSS, pruefe_lecks, teile
    nummer, gruppe, schluss, sorte = zufallskatalog()
    gut = teile(nummer, gruppe, schluss, sorte)
    paar = np.flatnonzero((np.bincount(gruppe)[gruppe] == 2) & (gut < 5))[0]
    for falsch in ((gut[paar] + 1) % 5, SCHLUSS):                # Verwandter in anderer Gruppe, Verwandter in der Schlussprüfung
        t = gut.copy()
        t[paar] = falsch
        with pytest.raises(RuntimeError, match="Leck"):
            pruefe_lecks(t, gruppe, nummer)
    doppelt = nummer.copy()
    doppelt[1] = doppelt[0]
    with pytest.raises(RuntimeError, match="doppelt"):
        pruefe_lecks(gut, gruppe, doppelt)


def test_aufteilung_ist_ausgewogen_und_haengt_nicht_von_der_reihenfolge_ab():
    from argus.aufteilung import teile
    nummer, gruppe, schluss, sorte = zufallskatalog()
    t = teile(nummer, gruppe, schluss, sorte)
    for s in range(6):
        je = np.bincount(t[(sorte == s) & (t < 5)], minlength=5)
        assert je.max() - je.min() < 0.12 * je.mean()
    um = np.random.default_rng(3).permutation(len(nummer))
    andere_namen = np.random.default_rng(4).permutation(gruppe.max() + 1)[gruppe]   # gleiche Gruppen, andere Nummerierung
    assert np.array_equal(teile(nummer[um], andere_namen[um], schluss[um], sorte[um]), t[um])


def test_rang_in_klasse_vergleicht_nur_gleiche_messlage():
    from argus.messlage import rang_in_klasse
    rng = np.random.default_rng(2)
    klasse = np.repeat([0, 1, 2], [4000, 2000, 50])
    werte = rng.normal(size=4050 + 2000)[:6050] + np.repeat([0, 10, 0], [4000, 2000, 50])   # Klasse 1 liegt insgesamt weit draußen
    r = rang_in_klasse(werte, klasse)
    for k, n in ((0, 4000), (1, 2000)):                          # trotzdem sind in jeder Klasse gleich viele selten
        assert np.sort(r[klasse == k]) == pytest.approx(np.arange(1, n + 1) / n)
        assert r[klasse == k].argmin() == werte[klasse == k].argmax()
    assert np.isnan(r[klasse == 2]).all()                        # 50 Sterne sind zu wenige für einen Rang


def test_kriterien_der_schlusspruefung_stehen_fest():
    from argus import schluss
    # Vor dem Training vereinbart (PRUEFPLAN.md). Wer das ändert, ändert die Prüfung nachträglich.
    assert schluss.KRITERIEN == {"treffer_neun_aufgaben": ("min", 0.60), "fehlalarme_vier_fragen": ("max", 0.005), "stoerung_luecken": ("max", 0.015),
                                 "stoerung_rauschen": ("max", 0.015), "roc_staubscheiben": ("min", 0.95)}
    assert (schluss.BUDGET, schluss.WEITER, schluss.MINDESTZAHL_ECHT, schluss.ROC_SELTENHEIT, len(schluss.NEUN)) == (0.001, 0.05, 30, 0.90, 9)


def test_rang_gegen_bezugssterne_gleicher_messlage():
    from argus.schluss import rang_gegen
    bezug, klasse = np.r_[np.arange(2000.0), np.arange(10.0)], np.repeat([4, 9], [2000, 10])
    r = rang_gegen(np.array([1999.0, 5000.0, 0.0, 5.0, 5.0]), np.array([4, 4, 4, 9, 7]), bezug, klasse, False)
    assert r[:3] == pytest.approx([2 / 2001, 1 / 2001, 1.0]) and r[3] == r[4] == 1   # zu wenige oder keine Vergleichssterne: nie "selten"
    selbst = rang_gegen(bezug[:2000], klasse[:2000], bezug, klasse, True)
    assert np.sort(selbst) == pytest.approx(np.arange(1, 2001) / 2000)


def test_unsicherheit_zaehlt_verwandtschaften_statt_sterne():
    from argus.schluss import anteil
    ja = np.zeros(4000, dtype=bool)
    ja[:400] = True
    einzeln, klumpen = anteil(ja, np.arange(4000)), anteil(ja, np.arange(4000) // 100)   # je 100 Sterne gehören zusammen
    assert einzeln["wert"] == klumpen["wert"] == 0.1 and einzeln["von"] < 0.1 < einzeln["bis"]
    assert klumpen["bis"] - klumpen["von"] > 5 * (einzeln["bis"] - einzeln["von"])


def test_bestaetigungssterne_des_fuenften_blicks_wurden_nicht_zur_auswahl_benutzt():
    import json
    from pathlib import Path
    liste = json.loads((Path(__file__).parents[1] / "argus/seltene_sterne.json").read_text(encoding="utf-8"))
    a, b = ({x for k in liste[s].values() for x in k} for s in ("entwicklung", "bestaetigung"))
    assert not a & b and len(liste["bestaetigung"]["CV"]) == 90 and len(liste["bestaetigung"]["SDB"]) == 16
    assert all(len(v) == len(set(v)) for s in ("entwicklung", "bestaetigung") for v in liste[s].values())   # das Archiv führt Sterne doppelt


def test_folgen_der_schlusspruefung():
    from argus.schluss import KRITERIEN, folgen
    gut = dict.fromkeys(KRITERIEN, True)
    assert folgen(gut) == {"veroeffentlichen": True, "ursachen_suchen": [], "experimentell": []}
    for staub in (False, None):                                  # verfehlt oder nicht ausreichend beurteilbar: sichtbar als experimentell
        assert folgen(gut | {"roc_staubscheiben": staub}) == {"veroeffentlichen": True, "ursachen_suchen": [], "experimentell": ["Staub"]}
    for k in KRITERIEN:
        if k != "roc_staubscheiben":
            assert folgen(gut | {k: False})["veroeffentlichen"] is False and folgen(gut | {k: False})["ursachen_suchen"] == [k]


def test_nicht_beurteilbar_ist_nicht_gewoehnlich():
    from argus.messlage import beurteilbar, kontextgrenzen
    from argus.merkmale import FREMDLICHT
    lern = np.random.default_rng(1).normal(size=(20000, len(MERKMALE) - len(FREMDLICHT))).astype(np.float32)
    t = np.zeros((4, lern.shape[1]), dtype=np.float32)
    t[1, [BEWERTET.index("g_w3"), BEWERTET.index("g_w4")]] = np.nan   # kein W3 und W4: keine Aussage über Staub, sonst schon
    t[2, BEWERTET.index("bp_rp")] = np.nan                             # ohne Farbe gar keine Aussage
    t[3, len(BEWERTET)] = 99                                           # Begleitwert weit außerhalb des Gelernten
    b = beurteilbar(t, kontextgrenzen(lern))
    assert b["Staub"].tolist() == [True, False, False, False] and b["Bewegung"].tolist() == [True, True, False, False]


def test_schlusspruefung_ist_ohne_freigabe_und_nach_aenderungen_gesperrt(tmp_path, monkeypatch):
    import json
    from argus import schluss
    from argus.aufteilung_pruefen import pruefe_eingefroren, pruefsumme
    monkeypatch.setattr(schluss, "ZIEL", tmp_path)
    monkeypatch.setattr(schluss.sys, "argv", ["x", "vorbereiten", "schluss"])
    with pytest.raises(SystemExit, match="Freigabe B"):
        schluss.vorbereiten("schluss")
    monkeypatch.setattr(schluss.sys, "argv", ["x", "vorbereiten", "schluss", "FREIGABE-B"])
    with pytest.raises(SystemExit, match="noch nicht eingefroren"):
        schluss.vorbereiten("schluss")
    assert not (tmp_path / "schluss").exists()                   # nichts angelegt, kein Schlussstern gelesen
    netz = tmp_path / "netz.pt"
    netz.write_bytes(b"gewichte")
    (tmp_path / "argus1.json").write_text(json.dumps({"sha256": {netz.as_posix(): pruefsumme(netz)}}), encoding="utf-8")
    pruefe_eingefroren(tmp_path / "argus1.json")
    netz.write_bytes(b"andere gewichte")
    with pytest.raises(SystemExit, match="geändert"):
        pruefe_eingefroren(tmp_path / "argus1.json")


def test_bestaetigungssterne_mit_bekannten_verwandten_werden_abgelehnt():
    from argus.schluss import pruefe_unbekannt
    teil, verwandt = np.array([0, 0, 1, 2, 5]), np.array([7, 7, 8, 9, 10])
    pruefe_unbekannt(np.array([0, 2, 3]), teil, verwandt)
    with pytest.raises(RuntimeError, match="Verwandten"):
        pruefe_unbekannt(np.array([0]), np.array([0, 3, 1, 2, 5]), verwandt)   # der Verwandte liegt in Gruppe 3, also in den Lernsternen
    with pytest.raises(RuntimeError, match="keiner Sterngruppe"):
        pruefe_unbekannt(np.array([4]), teil, verwandt)                        # ein Schlussstern hat hier nichts zu suchen


def test_aufgaben_werden_gezaehlt_wie_in_der_entwicklung():
    """Anlass (17.12.2026): Das Prüfprogramm zählte Verdunkelung nur mit der Frage Licht, Prüfplan und Entwicklung mit allen vier."""
    from argus.schluss import NEUN, geloest
    for frage in FRAGEN:
        ja = {f: np.array([f == frage]) for f in FRAGEN}          # nur eine einzige Frage schlägt an
        zaehlt = {n for n in NEUN if geloest(n, ja)[0]}
        erwartet = {n for n in NEUN if n.startswith("dunkel") or n == "vertauscht"}
        erwartet |= {n for n in NEUN if n.startswith({"Staub": "staub", "Infrarot": "wise"}.get(frage, "keine"))}
        assert zaehlt == erwartet, frage
        assert geloest("stoerung_luecken", ja)[0] and geloest("sterne", ja)[0]
    assert not any(geloest(n, {f: np.array([False]) for f in FRAGEN} | {"Seltenheit": np.array([True])})[0] for n in NEUN)   # der fünfte Blick zählt hier nicht


def test_nachpruefung_schwaechere_sterne_werden_ungenauer():
    """Ein dunklerer Stern bekommt die Messschärfe, die so schwache Sterne üblicherweise haben, und behält seinen eigenen Abstand davon."""
    from argus.nachpruefung import kurve, stimmig_dunkler, verschiebung
    rng = np.random.default_rng(3)
    g = rng.uniform(8, 20, 20000)
    assert verschiebung(kurve(g, 5 - 0.2 * g), np.array([12.0, 15.0]), 1.0) == pytest.approx([-0.2, -0.2], abs=0.01)
    alle = pd.concat([sterne(1)] * len(g), ignore_index=True).assign(phot_g_mean_mag=g, phot_g_mean_flux_over_error=10 ** (5 - 0.2 * g), parallax=10.0,
                                                                     parallax_over_error=10 / 10 ** (0.1 * g - 2))
    s = alle.iloc[:500].assign(parallax_over_error=lambda d: d["parallax_over_error"] * 1.3)
    neu = stimmig_dunkler(s, 1.0, alle, rng, False)
    innen = s["phot_g_mean_mag"].between(8.2, 18.8).to_numpy()     # am Rand fehlen Vergleichssterne, dort gilt der Randwert
    assert (neu["abs_g"] - s["abs_g"]).to_numpy() == pytest.approx(1.0)
    assert (neu["parallax_over_error"] / s["parallax_over_error"])[innen].to_numpy() == pytest.approx(10 ** -0.1, rel=0.03)
    assert (neu["phot_g_mean_flux_over_error"] / s["phot_g_mean_flux_over_error"])[innen].to_numpy() == pytest.approx(10 ** -0.2, rel=0.03)
    assert neu["bp_rp"].equals(s["bp_rp"])


def test_nachpruefung_nimmt_keine_gesperrten_sterne(tmp_path, monkeypatch):
    import hashlib
    import json
    from argus import nachpruefung
    monkeypatch.setattr(nachpruefung, "A1", tmp_path)
    pd.DataFrame({"source_id": [1, 2, 3], "teil": 3}).to_parquet(tmp_path / "sterne.parquet")

    def lege_an(gesperrt, rollen):
        pd.DataFrame({"source_id": gesperrt}).to_parquet(tmp_path / "holdout.parquet")
        pd.DataFrame({"source_id": [1, 2, 3], "rolle": rollen}).to_parquet(tmp_path / "rollen.parquet")
        summen = {n: hashlib.sha256((tmp_path / n).read_bytes()).hexdigest() for n in ("holdout.parquet", "rollen.parquet")}
        (tmp_path / "holdout.json").write_text(json.dumps({"sha256_ergebnis": summen}), encoding="utf-8")
    lege_an([3], ["entwicklung", "eichung", "holdout_kern"])
    assert nachpruefung.rollen(tmp_path)["source_id"].tolist() == [1, 2]
    lege_an([2], ["entwicklung", "eichung", "holdout_kern"])                 # ein gesperrter Stern steht als Eichstern in der Liste
    with pytest.raises(SystemExit, match="gesperrter"):
        nachpruefung.rollen(tmp_path)
    (tmp_path / "rollen.parquet").write_bytes(b"anders")
    with pytest.raises(SystemExit, match="verändert"):
        nachpruefung.rollen(tmp_path)
