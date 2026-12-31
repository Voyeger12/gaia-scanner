"""Wie genau kennt man den Ort eines Sterns in ferner Zeit? Gemessen an echten Sternen und ihren echten Messfehlern.

Für eine Zufallsauswahl aus dem Katalog werden je Stern viele mögliche wahre Werte gezogen (Parallaxe, Eigenbewegung, Radialgeschwindigkeit mit
Fehlern und Korrelationen) und alle Bahnen mit galpy im Potential von McMillan (2017) gerechnet. Angegeben wird der mittlere Abstand (Median)
zwischen der Bahn aus den Messwerten und den möglichen Bahnen. Sterne ohne Radialgeschwindigkeit bekommen die Werte zufälliger anderer Sterne.

Nicht enthalten ist der Fehler des Modells selbst (Balken, Spiralarme, Begegnungen) – die Zahlen sind also Untergrenzen.

Aufruf (einmalig, einige Minuten): python -m scanner.bahnunsicherheit -> webapp/frontend/src/tabellen/bahnunsicherheit.json"""

from __future__ import annotations

import argparse
import json
from pathlib import Path

import numpy as np
import pandas as pd

from . import physik
from .konfiguration import STANDARD_KONFIG, lade_konfiguration

ZIEL = Path(__file__).resolve().parents[1] / "webapp" / "frontend" / "src" / "tabellen" / "bahnunsicherheit.json"
ZEITEN_MYR = (1.0, 3.0, 10.0, 30.0, 100.0, 300.0, 600.0, 1000.0)
SPALTEN = ["parallax", "parallax_error", "parallaxe_nullpunkt", "pmra", "pmdec", "pmra_error", "pmdec_error", "pmra_pmdec_corr", "parallax_pmra_corr",
           "parallax_pmdec_corr", "radial_velocity", "rv_fehler", "distanz_pc", "distanz_lo", "distanz_hi"]


def orte(ort_pc: np.ndarray, tempo_kms: np.ndarray, sonne_kms, z_sonne_pc: float) -> np.ndarray:
    """(n Bahnen, Zeiten, 3) in kpc, galaktozentrisch. ort_pc/tempo_kms: (n, 3) sonnenzentriert, galaktisch."""
    physik.galpy_c_vorbereiten()
    from astropy import units as u
    from galpy.orbit import Orbit
    from galpy.potential.mwpotentials import McMillan17
    from galpy.util.conversion import get_physical
    skala = get_physical(McMillan17)
    # galpy rechnet selbst ins Zentrum der Milchstraße um (wie physik.integriere_bahn). Nur so ist auch berücksichtigt, dass deren Ebene
    # gegen b = 0 leicht gekippt ist, weil die Sonne z_sonne_pc darüber steht: Von Hand ohne diese Kippung fehlten nach 600 Mio. Jahren 15 pc
    d = np.linalg.norm(ort_pc, axis=1)
    lang, breit = np.degrees(np.arctan2(ort_pc[:, 1], ort_pc[:, 0])) % 360.0, np.degrees(np.arcsin(ort_pc[:, 2] / d))
    u0, v0, w0 = (float(x) for x in sonne_kms)
    bahn = Orbit(np.column_stack([lang, breit, d / 1000.0, tempo_kms]), lb=True, uvw=True, zo=z_sonne_pc / 1000.0, solarmotion=[-u0, v0, w0], **skala)
    t = np.r_[0.0, ZEITEN_MYR] * u.Myr
    bahn.integrate(t, McMillan17, method="dop853_c")
    return np.stack([np.atleast_2d(getattr(bahn, a)(t, use_physical=True)) for a in "xyz"], axis=2)[:, 1:, :]


def unsicherheit(sterne: pd.DataFrame, konfig: dict, ziehungen: int, rv_vorrat: np.ndarray | None = None, seed: int = 0) -> list[float]:
    """Median-Abstand (pc) je Zeit. rv_vorrat: Radialgeschwindigkeiten zum Ziehen für Sterne ohne eigene Messung."""
    w = {s: pd.to_numeric(sterne[s], errors="coerce").to_numpy(float) for s in SPALTEN}
    w["distanz_quelle"] = np.full(len(sterne), "parallaxe")
    z = physik.ziehe_messwerte(w, ziehungen, seed)
    if rv_vorrat is not None:
        z["rv"] = np.random.default_rng(seed).choice(rv_vorrat, z["rv"].shape)
    xyz = sterne[["x", "y", "z"]].to_numpy(float)
    richtung = xyz / np.linalg.norm(xyz, axis=1, keepdims=True)
    pos, vel = physik.bewegung_aus_ziehungen(sterne["ra"], sterne["dec"], richtung, z)
    sonne, hoehe = konfig["geschwindigkeit"]["sonne_pekuliar_kms"], float(konfig["galaxis"]["z_sonne_pc"])
    mitte = orte(xyz, sterne[["vx", "vy", "vz"]].to_numpy(float), sonne, hoehe)
    wolke = orte(pos.reshape(-1, 3), vel.reshape(-1, 3), sonne, hoehe).reshape(len(sterne), ziehungen, len(ZEITEN_MYR), 3)
    abstand = np.linalg.norm(wolke - mitte[:, None], axis=3) * 1000.0
    return [float(f"{v:.3g}") for v in np.median(abstand, axis=(0, 1))]


def main() -> None:
    from .katalog import Katalog
    p = argparse.ArgumentParser(description="Unsicherheit der Sternbahnen aus den Messfehlern")
    p.add_argument("--sterne", type=int, default=400)
    p.add_argument("--ziehungen", type=int, default=10)
    p.add_argument("--konfig", default=str(STANDARD_KONFIG))
    a = p.parse_args()
    konfig = lade_konfiguration(a.konfig)
    kat = Katalog(Path("daten/katalog_dr4"), konfig["galaxis"]["schichten"])
    wahl = f"SELECT ra, dec, x, y, z, vx, vy, vz, {', '.join(SPALTEN)} FROM sterne WHERE pmra_error IS NOT NULL AND radial_velocity IS {{}} NULL ORDER BY zufall LIMIT {a.sterne}"
    mit, ohne = kat._df(wahl.format("NOT")), kat._df(wahl.format(""))
    ergebnis = {"quelle": "scanner/bahnunsicherheit.py (galpy, McMillan17)", "sterne": a.sterne, "ziehungen": a.ziehungen, "zeit_myr": list(ZEITEN_MYR),
                "mit_rv_pc": unsicherheit(mit, konfig, a.ziehungen), "ohne_rv_pc": unsicherheit(ohne, konfig, a.ziehungen, mit["radial_velocity"].to_numpy(float))}
    ZIEL.write_text(json.dumps(ergebnis, indent=1), encoding="utf-8")
    print(json.dumps(ergebnis, indent=1))


if __name__ == "__main__":
    main()
