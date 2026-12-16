"""WISE und 2MASS direkt den DR4-Sternen zuordnen – ohne Umweg über DR3.

Die ESA liefert für DR4 keine fertigen Zuordnungstabellen. Also selbst: Jeden Stern mit seiner Eigenbewegung an den Ort
zurückdrehen, an dem der Katalog ihn gesehen hat (WISE Mitte 2010, 2MASS 1997–2001), und dort die nächste Quelle nehmen.

Geprüft (15.12.2026, eine Himmelskachel, 16 506 Sterne) gegen die offizielle ESA-Zuordnung für DR3: WISE 14 391 von
14 392 und 2MASS 15 151 von 15 151 identisch – und zusätzlich 1 333 bzw. 712 Sterne, die vorher keine Werte hatten.
Abgefragt wird das Originalarchiv am Caltech (IRSA), ~30 s je Kachel und Katalog.
"""

from __future__ import annotations

import numpy as np
import pandas as pd

WISE_EPOCHE = 2010.5589                 # mittlere Epoche der AllWISE-Positionen (AllWISE Explanatory Supplement)
TMASS_EPOCHE = 1999.5                   # grobe Mitte für die Suche; genau gerechnet wird mit dem Aufnahmetag jeder Quelle
SUCHRADIUS = 3.0                        # Bogensekunden: so weit wird gesucht, entschieden wird mit max_abstand

WISE_SPALTEN = {"w1mpro": "w1mpro", "w2mpro": "w2mpro", "w3mpro": "w3mpro", "w4mpro": "w4mpro", "ph_qual": "ph_qual", "cc_flags": "cc_flags",
                "ext_flg": "ext_flag", "w1sigmpro": "w1mpro_error", "w3sigmpro": "w3mpro_error", "w4sigmpro": "w4mpro_error"}
TMASS_SPALTEN = {"j_m": "j_m", "h_m": "h_m", "k_m": "ks_m", "k_msigcom": "ks_msigcom", "ph_qual": "tmass_ph_qual", "prox": "ir_nachbar_abstand"}
ERGEBNIS = [*WISE_SPALTEN.values(), "wise_mates", "wise_abstand", *TMASS_SPALTEN.values()]


def ort_im_jahr(ra, dec, pmra, pmdec, jahr, epoche: float) -> tuple[np.ndarray, np.ndarray]:
    """Position (Grad) im gegebenen Jahr. pmra enthält schon cos(dec), darum wird hier durch ihn geteilt."""
    ra, dec = np.asarray(ra, float), np.asarray(dec, float)
    dt = np.asarray(jahr, float) - epoche
    d = dec + np.nan_to_num(np.asarray(pmdec, float)) * dt / 3.6e6
    r = ra + np.nan_to_num(np.asarray(pmra, float)) * dt / 3.6e6 / np.maximum(np.cos(np.radians(dec)), 1e-6)
    return r % 360.0, np.clip(d, -90.0, 90.0)


def abstand_bogensek(ra1, dec1, ra2, dec2) -> np.ndarray:
    """Kleiner Winkelabstand in Bogensekunden (Haversine, stabil auch bei 0)."""
    r1, d1, r2, d2 = (np.radians(np.asarray(v, float)) for v in (ra1, dec1, ra2, dec2))
    h = np.sin((d2 - d1) / 2) ** 2 + np.cos(d1) * np.cos(d2) * np.sin((r2 - r1) / 2) ** 2
    return np.degrees(2 * np.arcsin(np.sqrt(np.clip(h, 0, 1)))) * 3600.0


def baue_abfrage(katalog: str) -> str:
    """ADQL für IRSA; die Sternliste (nr, ra_g, dec_g) wird als TAP_UPLOAD.my_table hochgeladen."""
    tabelle, spalten = (("allwise_p3as_psd", [*WISE_SPALTEN]) if katalog == "wise" else ("fp_psc", [*TMASS_SPALTEN, "jdate"]))
    liste = ", ".join(f"w.{s}" for s in ["designation", "ra", "dec", *spalten])
    return (f"SELECT u.nr, {liste} FROM TAP_UPLOAD.my_table AS u, {tabelle} AS w "
            f"WHERE CONTAINS(POINT('ICRS', w.ra, w.dec), CIRCLE('ICRS', u.ra_g, u.dec_g, {SUCHRADIUS / 3600:.8f})) = 1")


def suchliste(sterne: pd.DataFrame, katalog: str, epoche: float) -> pd.DataFrame:
    ra, dec = ort_im_jahr(sterne["ra"], sterne["dec"], sterne["pmra"], sterne["pmdec"],
                          WISE_EPOCHE if katalog == "wise" else TMASS_EPOCHE, epoche)
    return pd.DataFrame({"nr": np.arange(len(sterne), dtype=np.int32), "ra_g": ra, "dec_g": dec})


def ordne_zu(sterne: pd.DataFrame, gefunden: pd.DataFrame, katalog: str, epoche: float, max_abstand: float) -> pd.DataFrame:
    """Je Stern die nächste Quelle (höchstens max_abstand Bogensekunden). Rückgabe: source_id, Werte, abstand, partner.
    partner = wie viele ANDERE unserer Sterne dieselbe Quelle als nächste haben: Dann gehört das Licht nicht einem allein."""
    spalten = WISE_SPALTEN if katalog == "wise" else TMASS_SPALTEN
    if not len(gefunden):
        return pd.DataFrame({"source_id": pd.Series(dtype="int64"), **{s: pd.Series(dtype=float) for s in [*spalten.values(), "abstand", "partner"]}})
    g = gefunden.reset_index(drop=True)
    s = sterne.iloc[g["nr"].to_numpy(int)].reset_index(drop=True)
    jahr = WISE_EPOCHE if katalog == "wise" else 2000.0 + (pd.to_numeric(g["jdate"], errors="coerce").to_numpy(float) - 2451545.0) / 365.25
    ra, dec = ort_im_jahr(s["ra"], s["dec"], s["pmra"], s["pmdec"], jahr, epoche)
    g["source_id"], g["abstand"] = s["source_id"].to_numpy(np.int64), abstand_bogensek(ra, dec, g["ra"], g["dec"])
    g = g[g["abstand"] <= max_abstand].sort_values("abstand", kind="stable").drop_duplicates("source_id")
    g["partner"] = g.groupby("designation")["source_id"].transform("size") - 1
    return g.rename(columns=spalten)[["source_id", *spalten.values(), "abstand", "partner"]].reset_index(drop=True)


def verbinde(wise: pd.DataFrame, tmass: pd.DataFrame) -> pd.DataFrame:
    """Beide Zuordnungen in den Spaltennamen des Katalogs."""
    w = wise.rename(columns={"abstand": "wise_abstand", "partner": "wise_mates"})
    return w.merge(tmass.drop(columns=["abstand", "partner"]), on="source_id", how="outer").reindex(columns=["source_id", *ERGEBNIS])
