"""Hipparcos–Gaia-Eigenbewegungsanomalie (PMa) – ein zweiter, unabhängiger Nachweis für Begleiter.

Kervella, Arenou & Thévenin (2022, A&A 657, A7) vergleichen für ~117 000 helle Sterne die Eigenbewegung aus
Hipparcos (1991) und Gaia mit der langfristigen Bewegung zwischen beiden Positionen (25 Jahre). Ein Begleiter
lässt den Stern um den gemeinsamen Schwerpunkt kreisen – die kurzfristige Bewegung weicht dann von der
langfristigen ab. Signal/Rauschen > 3 gilt dort als bedeutsam. Unabhängig von RUWE, weil über 25 Jahre statt
über die ~3 Jahre der Gaia-Messungen: findet auch Begleiter auf weiten Bahnen, die RUWE nicht sieht.

VizieR-Tabelle J/A+A/657/A7/tablea1; Spalten: GaiaEDR3 (= DR3-Nummer), snrPMaH2EG3a (S/N der Anomalie zur
Gaia-EDR3-Epoche), dVt / e_dVt (Anomalie als Geschwindigkeit, m/s). Reine Rechnung; geladen wird in archiv.py.
"""

from __future__ import annotations

import pandas as pd

QUELLE = "J/A+A/657/A7/tablea1"
SPALTEN = ["GaiaEDR3", "snrPMaH2EG3a", "dVt", "e_dVt"]
SCHWELLE = 3.0                       # S/N, ab dem Kervella et al. eine Anomalie als bedeutsam werten


def vereinheitliche(roh: pd.DataFrame) -> pd.DataFrame:
    """VizieR-Text-Tabelle -> source_id (exakt als Ganzzahl), pma_snr, pma_dvt_ms, pma_dvt_fehler_ms."""
    if roh.empty:
        return pd.DataFrame(columns=["source_id", "pma_snr", "pma_dvt_ms", "pma_dvt_fehler_ms"])
    ids = roh["GaiaEDR3"].astype(str).str.strip()
    df = pd.DataFrame({
        # exakt (keine Kommazahl): 19-stellige Nummern verlören sonst ihre letzten Stellen
        "source_id": pd.array([int(t) if t.isdigit() and len(t) <= 19 else pd.NA for t in ids], dtype="Int64"),
        "pma_snr": pd.to_numeric(roh["snrPMaH2EG3a"], errors="coerce"),
        "pma_dvt_ms": pd.to_numeric(roh["dVt"], errors="coerce"),
        "pma_dvt_fehler_ms": pd.to_numeric(roh["e_dVt"], errors="coerce"),
    })
    df = df[df["source_id"].notna() & df["pma_snr"].notna()]
    return df.astype({"source_id": "int64"}).drop_duplicates("source_id").reset_index(drop=True)


def gegenprobe(pma: pd.DataFrame, im_katalog: set[int], ruwe_treffer: set[int], ueber_hauptreihe: set[int]) -> dict:
    """Wie viele Sterne mit bedeutsamer Anomalie (S/N > 3) meldet der RUWE-Detektor? Ohne die über der Hauptreihe
    (dort meldet er bewusst nichts). Erwartet ist KEINE volle Übereinstimmung: PMa sieht weite Bahnen (Jahrzehnte),
    RUWE enge (bis einige Jahre) – die Quote zeigt die Überschneidung, nicht einen Fehler."""
    bedeutsam = set(pma.loc[pma["pma_snr"] > SCHWELLE, "source_id"].astype("int64")) & im_katalog
    geprueft = bedeutsam - ueber_hauptreihe
    gefunden = geprueft & ruwe_treffer
    return {"bedeutsam_im_katalog": len(bedeutsam), "ueber_hauptreihe": len(bedeutsam & ueber_hauptreihe),
            "geprueft": len(geprueft), "auch_ruwe": len(gefunden),
            "quote": (len(gefunden) / len(geprueft)) if geprueft else None}
