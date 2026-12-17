"""Herkunftsgraph von Omega, mit künstlichen Sternen (keine echten Daten nötig)."""

import numpy as np
import pandas as pd
import pytest

from argus import merkmale as M
from omega import herkunft as H


def _sterne(n: int = 20_000, samen: int = 1) -> pd.DataFrame:
    """Künstliche Sterne mit allen Rohgrößen; die Katalogspalten werden wie im Katalog daraus berechnet.
    Messschärfen folgen festen Kurven, damit Fehlermodelle genau prüfbar sind."""
    r = np.random.default_rng(samen)
    g = r.uniform(8, 19, n)
    farbe = r.uniform(0.3, 3.5, n)
    df = pd.DataFrame({
        "source_id": np.arange(n, dtype=np.int64) + 10, "phot_g_mean_mag": g, "bp_rp": farbe,
        "parallax": r.uniform(4.5, 60, n), "parallax_error": 0.02 * 10 ** (0.2 * (g - 15)), "parallaxe_nullpunkt": -0.056,
        "pmra": r.normal(0, 80, n), "pmdec": r.normal(0, 80, n), "ruwe": r.uniform(0.8, 3, n), "astrometric_excess_noise": r.uniform(0, 1, n),
        "phot_bp_rp_excess_factor": 1.2 + 0.05 * farbe + r.normal(0, 0.01, n),
        "phot_g_mean_flux_over_error": 10 ** (3 - 0.2 * (g - 15)),
        "phot_bp_mean_flux_over_error": 10 ** (2.5 - 0.2 * (g - 15) - 0.1 * farbe), "phot_rp_mean_flux_over_error": 10 ** (2.8 - 0.2 * (g - 15)),
        "ph_qual": r.choice(["AAAA", "AABU", "ABCX", "UUUU", None], n),
        "ir_nachbar_abstand": r.uniform(1, 30, n), "wise_abstand": r.uniform(0, 1.5, n), "ext_flag": r.integers(0, 2, n).astype(float),
        "wise_mates": r.integers(0, 2, n).astype(float), "ipd_frac_multi_peak": r.integers(0, 10, n).astype(float),
        "ipd_gof_harmonic_amplitude": r.uniform(0, 0.2, n)})
    for band, abstand in (("j_m", 1.0), ("h_m", 1.5), ("ks_m", 1.7), ("w1mpro", 1.8), ("w2mpro", 1.9), ("w3mpro", 2.0), ("w4mpro", 2.1)):
        df[band] = g - abstand * farbe / 2
    df["ks_msigcom"] = 0.02 * 10 ** (0.2 * (df["ks_m"] - 12))
    for b in ("w1mpro", "w3mpro", "w4mpro"):
        df[f"{b}_error"] = 0.03 * 10 ** (0.2 * (df[b] - 10))
    df.loc[r.random(n) < 0.1, "ruwe"] = np.nan                          # Lücken
    df["farbguete_c_stern"] = r.normal(0, 0.02, n)                    # in DR4 vom Archiv geliefert
    sterne, _, offen = H.neu_berechnen(df, H.roh())
    assert offen == ["farbguete_c_stern"]
    return sterne


@pytest.fixture(scope="module")
def sterne():
    return _sterne()


def _gleich(a: np.ndarray, b: np.ndarray) -> bool:
    return a.dtype == b.dtype and a.shape == b.shape and a.tobytes() == b.tobytes()


def test_ohne_eingriff_bitgleich(sterne):
    m0, f0 = M.berechne(sterne), M.messfehler(sterne)
    e = H.eingriff(sterne, {})
    m1, f1 = H.merkmale(e.sterne)
    assert _gleich(m0, m1) and _gleich(f0, f1) and e.geaendert == set()
    neu, geaendert, offen = H.neu_berechnen(sterne, set())
    assert geaendert == set() and offen == [] and neu.equals(sterne)


def test_jede_spalte_von_argus1_steht_im_graphen():
    knoten = {k.von for k in H.kanten()} | {k.nach for k in H.kanten()}
    assert set(M.SPALTEN) - {"source_id"} <= {H.spalte(k) for k in knoten}
    assert set(H.MERKMAL) == set(M.MERKMALE)
    assert {H.knoten(m) for m in M.MERKMALE} <= knoten


def _gestoert(df: pd.DataFrame, spalte: str) -> pd.DataFrame:
    aus = df.copy()
    if spalte == "ph_qual":
        aus[spalte] = df[spalte].map({"AAAA": "UUUU", "AABU": "AAAA", "ABCX": "XXAA", "UUUU": "ABCA"})
    else:
        aus[spalte] = df[spalte] * 1.37 + 0.11
    return aus


@pytest.mark.parametrize("spalte", [s for s in M.SPALTEN if s != "source_id"])
def test_kanten_stimmen_mit_argus1_ueberein(sterne, spalte):
    """Eine Spalte verändern: genau die eingetragenen Merkmale und Messfehler ändern sich, sonst keine."""
    m0, f0 = M.berechne(sterne), M.messfehler(sterne)
    s = _gestoert(sterne, spalte)
    m1, f1 = M.berechne(s), M.messfehler(s)
    anders = {H.knoten(n) for i, n in enumerate(M.MERKMALE) if not np.array_equal(m0[:, i], m1[:, i], equal_nan=True)}
    fehler_namen = {i: f"fehler_{n}" for i, n in enumerate(M.BEWERTET) if f"fehler_{n}" in H.MESSFEHLER}
    anders |= {H.knoten(fehler_namen[i]) for i in fehler_namen if not np.array_equal(f0[:, i], f1[:, i], equal_nan=True)}
    gleich_null = [n for i, n in enumerate(M.BEWERTET) if i not in fehler_namen]
    assert not f1[:, [M.BEWERTET.index(n) for n in gleich_null]].any()      # ohne eingetragenen Fehler: immer 0
    erwartet = {H.knoten(z) for z, ein in (H.MERKMAL | H.MESSFEHLER).items() if spalte in {H.spalte(e) for e in ein}}
    assert anders == erwartet


def test_katalogformeln(sterne):
    p = sterne["parallax"] - sterne["parallaxe_nullpunkt"]
    genau = (sterne["parallax_error"] / p) < 0.002
    assert np.allclose(sterne.loc[genau, "distanz_pc"], 1000 / p[genau], rtol=1e-4)
    erwartet = sterne["phot_g_mean_mag"] + 5 * np.log10(1000 / sterne["distanz_pc"] / 100)
    assert np.allclose(sterne["abs_g"], erwartet, atol=1e-5) and sterne["abs_g"].dtype == np.float32
    v = 4.740470446 * np.hypot(sterne["pmra"], sterne["pmdec"]) * sterne["distanz_pc"] / 1000
    assert np.allclose(sterne["v_tan_kms"], v, rtol=1e-5)
    assert np.allclose(sterne["parallax_over_error"], sterne["parallax"] / sterne["parallax_error"])


def test_eingriff_heller_mit_messschaerfe(sterne):
    e = H.eingriff(sterne, {"phot_g_mean_mag": -0.5}, bezug=sterne)
    s = e.sterne
    innen = (sterne["phot_g_mean_mag"] > 9.5) & (sterne["phot_g_mean_mag"] < 18.5)      # Kurve überall definiert
    # Die Kurven der künstlichen Sterne sind exakt: 0,5 mag heller -> Signal/Rausch x 10^0,1, Parallaxenfehler x 10^-0,1
    assert np.allclose((s["phot_g_mean_flux_over_error"] / sterne["phot_g_mean_flux_over_error"])[innen], 10 ** 0.1, rtol=2e-3)
    assert np.allclose((s["parallax_error"] / sterne["parallax_error"])[innen], 10 ** -0.1, rtol=2e-3)
    assert np.allclose(s["parallax_over_error"], s["parallax"] / s["parallax_error"])
    # Kleinerer Parallaxenfehler: der Median der Entfernung (mit Vorwissen) rückt näher an 1000/Parallaxe, der Stern wird etwas
    # näher und damit absolut minimal schwächer. Die Abweichung von genau −0,5 mag ist darum positiv und wächst mit dem Fehler.
    rest = (s["abs_g"] - sterne["abs_g"]).to_numpy(float) + 0.5
    rel = (sterne["parallax_error"] / sterne["parallax"]).to_numpy()
    assert (rest > -2e-6).all() and rest.max() < 3e-3 and np.abs(rest[rel < 0.01]).max() < 1e-3
    m0, m1 = M.berechne(sterne), M.berechne(s)
    for n in ("g_mag", "g_j", "g_ks"):
        i = M.MERKMALE.index(n)
        assert np.allclose(m1[:, i] - m0[:, i], -0.5, atol=1e-5, equal_nan=True)
    for n in ("bp_rp", "lg_ruwe", "nachbar", "farbguete"):
        i = M.MERKMALE.index(n)
        assert np.array_equal(m1[:, i], m0[:, i], equal_nan=True)
    i = M.MERKMALE.index("lg_tempo")                    # nur über die minimal geänderte Entfernung
    assert np.nanmax(np.abs(m1[:, i] - m0[:, i])) < 1e-3
    assert {"phot_g_mean_flux_over_error", "parallax_error", "parallax_over_error", "distanz_pc", "abs_g", "v_tan_kms"} <= e.geaendert
    assert "bp_rp" not in e.geaendert and e.festgehalten == []
    assert e.nicht_nachrechenbar == ["farbguete_c_stern"]           # C* rechnet in DR4 nur das Archiv


def test_eingriff_wie_argus1_festhalten(sterne):
    e = H.eingriff(sterne, {"phot_g_mean_mag": -0.5}, fehler="festhalten")
    assert set(e.festgehalten) == {"phot_g_mean_flux_over_error", "parallax_error", "phot_bp_mean_flux_over_error", "phot_rp_mean_flux_over_error"}
    assert e.sterne["phot_g_mean_flux_over_error"].equals(sterne["phot_g_mean_flux_over_error"])
    assert np.allclose(e.sterne["abs_g"] - sterne["abs_g"], -0.5, atol=1e-5)


def test_eingriff_braucht_bezug_und_rohgroesse(sterne):
    with pytest.raises(ValueError, match="Bezugssterne"):
        H.eingriff(sterne, {"phot_g_mean_mag": 0.5})
    with pytest.raises(ValueError, match="Rohgrößen"):
        H.eingriff(sterne, {"abs_g": 0.5}, fehler="festhalten")
    with pytest.raises(ValueError):
        H.eingriff(sterne, {"ruwe": 0.1}, fehler="vielleicht")


def test_eingriff_ohne_fehlermodell_braucht_keinen_bezug(sterne):
    e = H.eingriff(sterne, {"pmra": lambda x: x * 3, "pmdec": lambda x: x * 3})
    assert np.allclose(e.sterne["v_tan_kms"], sterne["v_tan_kms"] * 3, rtol=1e-5)
    assert e.geaendert == {"pmra", "pmdec", "v_tan_kms"}


def test_eingriff_rauschen(sterne):
    """Schwächer heißt ungenauer: die Parallaxe streut um Wurzel(neu² − alt²) mal den wahren Fehlerfaktor."""
    e = H.eingriff(sterne, {"phot_g_mean_mag": 1.0}, bezug=sterne, rng=np.random.default_rng(5))
    s = e.sterne
    zusatz = H.FEHLER_FAKTOR * np.sqrt(s["parallax_error"] ** 2 - sterne["parallax_error"] ** 2)
    z = ((s["parallax"] - sterne["parallax"]) / zusatz)[sterne["phot_g_mean_mag"].between(9, 17)]
    assert abs(z.std() - 1) < 0.06 and abs(z.mean()) < 0.06
    assert not s["bp_rp"].equals(sterne["bp_rp"]) and {"parallax", "bp_rp", "abs_g"} <= e.geaendert
    assert np.allclose(s["parallax_over_error"], s["parallax"] / s["parallax_error"])


def test_leck_absolute_helligkeit():
    """Der bekannte Umweg von Argus 1.0: die verdeckte absolute Helligkeit steckt in Parallaxenschärfe, Tempo und G."""
    sichtbar = [m for m in H.EINGABE if m != "abs_g"]
    gefunden = {lk.sichtbar: lk for lk in H.leck(["abs_g"], sichtbar)}
    assert gefunden["lg_schaerfe_parallaxe"].art == "rechnung" and "parallax" in gefunden["lg_schaerfe_parallaxe"].gemeinsam
    assert gefunden["lg_tempo"].art == "rechnung" and "distanz_pc" in gefunden["lg_tempo"].gemeinsam
    assert gefunden["g_mag"].art == "rechnung" and gefunden["g_j"].art == "rechnung"
    assert gefunden["lg_schaerfe_g"].art == "fehlermodell"
    assert not {"lg_ruwe", "nachbar", "bp_rp"} & set(gefunden)
    assert gefunden["farbguete"].gemeinsam == ("phot_g_mean_mag",)      # C* rechnet das Archiv in DR4 aus dem G-Fluss


def test_leck_ohne_gemeinsame_herkunft():
    assert H.leck(["lg_ruwe"], [m for m in H.EINGABE if m != "lg_ruwe"]) == []


def test_deckung():
    """Welche Rohmessungen eines verdeckten Merkmals die sichtbaren Merkmale erreichen."""
    m = H.masken_argus1()
    assert m["abs_g"].unberuehrt == []                                  # der Umweg von Argus 1.0: alles erreichbar
    assert set(m["abs_g"].deckung["parallax"]) == {"lg_schaerfe_parallaxe", "lg_tempo"}
    assert set(m["g_w3"].unberuehrt) == {"w3mpro", "ph_qual:w3"}          # das eigene Gütezeichen bleibt verdeckt
    assert m["farbguete"].unberuehrt == ["archiv:bp_plus_rp_fluss"]
    assert m["lg_ruwe"].unberuehrt == ["ruwe"] and m["lg_ruwe"].lecks == []


def test_masken_und_rohgroessen():
    masken = H.masken_argus1()
    assert len(masken) == len(M.GRUPPEN) == 16
    assert {lk.sichtbar for lk in masken["g_w3+g_w4"].lecks} >= {"g_w1", "g_w2", "g_mag"}       # gleiches G
    r = H.roh()
    assert {"parallax", "phot_g_mean_mag", "parallax_error", "ph_qual:w1", "archiv:bp_plus_rp_fluss"} <= r
    assert not {"abs_g", "parallax_over_error", "distanz_pc", "v_tan_kms"} & r
