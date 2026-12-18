"""Leckproben an Argus 1.0 (Forschungsplan 2.7): Rausch-, Eingriffs- und Lückenprobe. Nur Entwicklungssterne der Gruppe 3.

    .venv:    python -m omega.leckproben vorbereiten
    .venv-ki: python -m omega.argus1_lauf daten/omega/arbeit/leck 3
    .venv:    python -m omega.leckproben auswerten

Rauschprobe: Dieselben Sterne einmal mit DR4-, einmal mit DR3-Messungen; verdeckt ist die absolute Helligkeit. Die Sterne sind
dieselben, nur das Messrauschen ist anders. Folgt die Vorhersage dem Unterschied DR4 − DR3 der verdeckten Größe, verrät eine
sichtbare Eingabe deren Rauschen. Getrennt nach dem Anteil aus G und dem aus der Parallaxe.
  Grenzen: Infrarot ist in beiden Releases dieselbe Messung; astrometric_excess_noise und der 2MASS-Nachbarabstand fehlen in den
  DR3-Kacheln und werden aus DR4 übernommen. DR3 und DR4 beruhen teilweise auf denselben Rohdaten, das Rauschen ist also nur
  teilweise unabhängig (Plan, Abschnitt 5).
Eingriffsprobe: Eigenbewegung mal 3 bei gleicher Parallaxe (die wahre absolute Helligkeit bleibt gleich) und Parallaxenschärfe
  mal 2 (nur die Messschärfe ändert sich). Gemessen wird, wie weit die vorhergesagte absolute Helligkeit mitgeht.
Lückenprobe: Wie gut sagt das Muster fehlender Eingaben die Doppelsternlösung (Klasse C) voraus?
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

from argus import merkmale as M
from omega import herkunft as H
from omega.datentor import Datentor
from omega.e0 import GRUPPE, entwicklungssterne

ORDNER = Path("daten/omega/arbeit/leck")
ZUFALL = 20261218_3
EINGRIFF_STERNE = 20_000
# Gaia-Spalten, die für die Rauschprobe aus DR3 kommen
DR3_SPALTEN = ["phot_g_mean_mag", "bp_rp", "abs_g", "v_tan_kms", "ruwe", "parallax", "parallax_over_error", "phot_g_mean_flux_over_error",
               "phot_bp_mean_flux_over_error", "phot_rp_mean_flux_over_error", "ipd_frac_multi_peak", "ipd_gof_harmonic_amplitude",
               "phot_bp_rp_excess_factor", "distanz_pc"]


def dr3_fassung(tor: Datentor, df: pd.DataFrame) -> tuple[pd.DataFrame, np.ndarray]:
    """Dieselben Sterne mit DR3-Messungen (nur Sterne mit DR3-Partner). Rückgabe: Tabelle in DR3-Fassung, Maske der Sterne mit Partner."""
    mit = df["dr3_source_id"].notna().to_numpy()
    dr3 = tor.lade(df.loc[mit, "dr3_source_id"].astype(np.int64).to_numpy(), DR3_SPALTEN, "eingabe", katalog="dr3").set_index("source_id")
    da = df["dr3_source_id"].isin(dr3.index).to_numpy() & mit
    aus = df[da].copy()
    werte = dr3.loc[aus["dr3_source_id"].astype(np.int64).to_numpy()]
    for s in DR3_SPALTEN:
        if s != "phot_bp_rp_excess_factor":
            aus[s] = werte[s].to_numpy()
    aus["farbguete_c_stern"] = H.farbguete_dr3(werte.reset_index())
    return aus, da


def vorbereiten(tor: Datentor, ordner: Path = ORDNER) -> dict:
    ordner.mkdir(parents=True, exist_ok=True)
    spalten = list(dict.fromkeys([*(s for s in M.SPALTEN if s != "source_id"), "dr3_source_id", "parallax", "parallax_error", "parallaxe_nullpunkt",
                                  "pmra", "pmdec", "distanz_pc"]))
    df, zeilen = entwicklungssterne(tor, spalten)
    breite = len(H.EINGABE)
    saetze = {}
    # Rauschprobe
    df3, mit = dr3_fassung(tor, df)
    saetze["rausch_dr4"] = (M.berechne(df[mit])[:, :breite], M.messfehler(df[mit]))
    saetze["rausch_dr3"] = (M.berechne(df3)[:, :breite], M.messfehler(df3))
    np.save(ordner / "rausch_zeilen.npy", zeilen[mit])
    pd.DataFrame({"g4": df.loc[mit, "phot_g_mean_mag"].to_numpy(), "g3": df3["phot_g_mean_mag"].to_numpy(),
                  "d4": df.loc[mit, "distanz_pc"].to_numpy(), "d3": df3["distanz_pc"].to_numpy(),
                  "absg4": df.loc[mit, "abs_g"].to_numpy(float), "absg3": df3["abs_g"].to_numpy(float)}).to_parquet(ordner / "rausch_werte.parquet")
    # Eingriffsprobe: zufällige Entwicklungssterne mit gemessener Parallaxe und Eigenbewegung
    rng = np.random.default_rng(ZUFALL)
    kandidaten = np.flatnonzero(df[["pmra", "pmdec", "parallax_over_error"]].notna().all(axis=1).to_numpy())
    wahl = np.sort(rng.choice(kandidaten, EINGRIFF_STERNE, replace=False))
    basis = df.iloc[wahl].reset_index(drop=True)
    np.save(ordner / "eingriff_zeilen.npy", zeilen[wahl])
    faelle = {"eingriff_basis": basis,
              "eingriff_tempo_3": H.eingriff(basis, {"pmra": lambda x: x * 3, "pmdec": lambda x: x * 3}).sterne,
              "eingriff_schaerfe_2": basis.assign(parallax_over_error=basis["parallax_over_error"] * 2)}
    for n, t in faelle.items():
        saetze[n] = (M.berechne(t)[:, :breite], M.messfehler(t))
    for name, (m, f) in saetze.items():
        np.save(ordner / f"m_{name}.npy", np.ascontiguousarray(m, dtype=np.float32))
        np.save(ordner / f"f_{name}.npy", np.ascontiguousarray(f, dtype=np.float32))
    (ordner / "gruppe.json").write_text(json.dumps({"gruppe": GRUPPE, "stand": tor.stand_sha, "saetze": {n: len(m) for n, (m, _) in saetze.items()}},
                                                   indent=1), encoding="utf-8")
    return {n: len(m) for n, (m, _) in saetze.items()}


def lueckenprobe(tor: Datentor) -> dict:
    """AUC: sagt das Muster fehlender Eingaben die Doppelsternlösung voraus? Klasse C nur als Bewertung, nie als Eingabe."""
    from sklearn.metrics import roc_auc_score
    df, _ = entwicklungssterne(tor, [s for s in M.SPALTEN if s != "source_id"])
    nss = tor.lade(df["source_id"].to_numpy(), ["nss_typ"], "bewertung").set_index("source_id").loc[df["source_id"], "nss_typ"].notna().to_numpy()
    luecke = ~np.isfinite(M.berechne(df)[:, :len(H.EINGABE)])
    aus: dict = {"sterne": len(df), "anteil_doppelsternloesung": float(nss.mean()), "je_eingabe": {}}
    for j, n in enumerate(H.EINGABE):
        if luecke[:, j].any() and not luecke[:, j].all():
            aus["je_eingabe"][n] = {"auc": float(roc_auc_score(nss, luecke[:, j])), "anteil_luecken": float(luecke[:, j].mean()),
                                    "doppelstern_unter_luecken": float(nss[luecke[:, j]].mean())}
    return aus


def _mag(ordner: Path, satz: str) -> np.ndarray:
    """Median der Vorhersage für die verdeckte absolute Helligkeit, in Magnituden."""
    norm = json.loads((Path("daten/omega/arbeit/e0") / "norm_g3.json").read_text(encoding="utf-8"))
    j = norm["merkmale"].index("abs_g")
    return norm["mitte"][j] + norm["breite"][j] * np.load(ordner / f"p_{satz}_team_mitte_absg.npy")


def auswerten(tor: Datentor, ordner: Path = ORDNER) -> dict:
    """Rauschprobe und Eingriffsprobe. Bereiche: 95 %, ganze Verwandtschaften gezogen."""
    rollen = tor.rollen.set_index("source_id")["gruppe"]
    aus: dict = {}
    # Rauschprobe: Änderung der Vorhersage gegen Änderung der verdeckten Größe, zerlegt in G-Anteil und Entfernungsanteil
    w = pd.read_parquet(ordner / "rausch_werte.parquet")
    verwandt = rollen.loc[tor._zeilen_nummer[np.load(ordner / "rausch_zeilen.npy")]].to_numpy()
    d_pred = _mag(ordner, "rausch_dr4") - _mag(ordner, "rausch_dr3")
    d_g = (w["g4"] - w["g3"]).to_numpy()
    d_entf = 5 * np.log10((1000 / w["d4"]) / (1000 / w["d3"])).to_numpy()       # Anteil der Entfernung an der absoluten Helligkeit
    # Gleiches Lückenmuster: In etwa 20 000 DR3-Zeilen fehlen G-Schärfe, Bildform und Farbgüte. Das ist kein Rauschen
    m4, m3 = np.load(ordner / "m_rausch_dr4.npy"), np.load(ordner / "m_rausch_dr3.npy")
    gleiche_luecken = (np.isfinite(m4) == np.isfinite(m3)).all(1)
    j = M.MERKMALE.index("lg_schaerfe_parallaxe")
    d_schaerfe = m4[:, j] - m3[:, j]
    rng = np.random.default_rng(17)
    for name, auswahl in (("rausch_alle", np.ones(len(d_pred), bool)), ("rausch_gleiche_luecken", gleiche_luecken)):
        da = auswahl & np.isfinite(d_pred) & np.isfinite(d_g) & np.isfinite(d_entf)
        X = np.c_[np.ones(da.sum()), d_g[da], d_entf[da]]
        beta = np.linalg.lstsq(X, d_pred[da], rcond=None)[0]
        gi: np.ndarray = np.unique(verwandt[da], return_inverse=True)[1]
        ziehungen = []
        for _ in range(500):
            sw = np.sqrt(rng.poisson(1, gi.max() + 1)[gi].astype(float))
            ziehungen.append(np.linalg.lstsq(X * sw[:, None], d_pred[da] * sw, rcond=None)[0])
        z = np.array(ziehungen)
        aus[name] = {"paare": int(da.sum()), "anteil_g": float(beta[1]), "anteil_g_bereich": [float(v) for v in np.quantile(z[:, 1], [0.025, 0.975])],
                     "anteil_entfernung": float(beta[2]), "anteil_entfernung_bereich": [float(v) for v in np.quantile(z[:, 2], [0.025, 0.975])],
                     "streuung_dg_mag": float(np.std(d_g[da])), "streuung_dentf_mag": float(np.std(d_entf[da])),
                     "dvorhersage_median_mag": float(np.median(d_pred[da])), "dvorhersage_16_84_mag": [float(v) for v in np.quantile(d_pred[da], [0.16, 0.84])],
                     "dschaerfe_parallaxe_median_dex": float(np.median(d_schaerfe[da])),
                     "korrelation_dvorhersage_dschaerfe": float(np.corrcoef(d_pred[da], d_schaerfe[da])[0, 1])}
    # Eingriffsprobe
    verwandt_e = rollen.loc[tor._zeilen_nummer[np.load(ordner / "eingriff_zeilen.npy")]].to_numpy()
    basis = _mag(ordner, "eingriff_basis")
    from argus.nachpruefung import ziehe
    for satz, voll in (("eingriff_tempo_3", -5 * np.log10(3)), ("eingriff_schaerfe_2", 5 * np.log10(2))):
        d = _mag(ordner, satz) - basis
        ok = np.isfinite(d)
        aus[satz] = {"median_mag": float(np.median(d[ok])), "mittel_mag": float(np.mean(d[ok])),
                     "mittel_bereich": [float(v) for v in ziehe(verwandt_e[ok], d[ok])],
                     "bei_voller_nutzung_als_entfernung_mag": float(voll), "anteil": float(np.median(d[ok]) / voll),
                     "anteil_16_84": [float(v) for v in np.sort(np.quantile(d[ok] / voll, [0.16, 0.84]))]}
    (ordner / "ergebnis.json").write_text(json.dumps(aus, indent=1, ensure_ascii=False), encoding="utf-8")
    return aus


if __name__ == "__main__":
    if sys.argv[1] == "auswerten":
        print(json.dumps(auswerten(Datentor()), indent=1, ensure_ascii=False))
    elif sys.argv[1] == "vorbereiten":
        print(json.dumps(vorbereiten(Datentor()), indent=1))
    elif sys.argv[1] == "luecken":
        print(json.dumps(lueckenprobe(Datentor()), indent=1, ensure_ascii=False))
