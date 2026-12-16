"""Sind Gaias angegebene Parallaxenfehler richtig? Geprüft an weiten Doppelsternen (Verfahren: El-Badry et al. 2021).

Zwei Sterne, die umeinander kreisen, sind praktisch gleich weit weg – ihre wahren Parallaxen sind gleich. Der gemessene
Unterschied ist also reiner Messfehler. Geteilt durch den angegebenen Fehler muss er die Streuung 1 haben. Kommt mehr heraus,
sind die Fehler zu klein angegeben, und zwar um genau diesen Faktor (config.toml parallaxe_fehler_faktor).

Aufruf: python -m scanner.fehlereichung   (liest den lokalen DR4-Katalog)
"""

from __future__ import annotations

import numpy as np
import pandas as pd

from .physik import AE_PRO_PC, G_PC_KMS2_PRO_MSONNE, KMS_PRO_AE_PRO_JAHR, MAD_ZU_SIGMA

MASSE_PAAR = 1.5                 # Sonnenmassen; nur für die Grenze der Fluchtgeschwindigkeit
SPALTEN = ("ra", "dec", "pmra", "pmdec", "parallax", "parallax_error", "parallaxe_nullpunkt", "phot_g_mean_mag", "b")


def doppelstern_paare(sterne: pd.DataFrame, min_abstand: float = 4.0, max_abstand: float = 60.0, max_ae: float = 30_000.0,
                      min_bewegung: float = 20.0) -> pd.DataFrame:
    """Paare mit gleicher Eigenbewegung. Die Parallaxe entscheidet NICHT mit, sonst wäre das Ergebnis vorherbestimmt.

    sterne: SPALTEN, schon auf unauffällige Einzelmessungen beschränkt. Abstände in ″, Eigenbewegung in mas/Jahr. Näher als 4″
    stören sich die Bilder. Rückgabe je Paar: z (Parallaxen-Unterschied in angegebenen Fehlern), g (schwächerer Stern), abstand, b."""
    from scipy.spatial import cKDTree
    ra, dec = np.radians(sterne["ra"].to_numpy(float)), np.radians(sterne["dec"].to_numpy(float))
    ort = np.column_stack([np.cos(dec) * np.cos(ra), np.cos(dec) * np.sin(ra), np.sin(dec)])
    i, j = cKDTree(ort).query_pairs(2 * np.sin(np.radians(max_abstand / 3600) / 2), output_type="ndarray").T
    abstand = np.degrees(2 * np.arcsin(np.linalg.norm(ort[i] - ort[j], axis=1) / 2)) * 3600
    w = {s: sterne[s].to_numpy(float) for s in SPALTEN}
    plx = w["parallax"] - w["parallaxe_nullpunkt"]
    d_pc = 1000.0 / np.maximum(plx[i], plx[j])
    ae = abstand * d_pc
    tempo = KMS_PRO_AE_PRO_JAHR * np.hypot(w["pmra"][i] - w["pmra"][j], w["pmdec"][i] - w["pmdec"][j]) * d_pc / 1000.0
    flucht = np.sqrt(2 * G_PC_KMS2_PRO_MSONNE * MASSE_PAAR / (ae / AE_PRO_PC))
    ok = (abstand > min_abstand) & (ae < max_ae) & (tempo < flucht) & (np.hypot(w["pmra"][i], w["pmdec"][i]) > min_bewegung)
    z = (plx[i] - plx[j]) / np.hypot(w["parallax_error"][i], w["parallax_error"][j])
    return pd.DataFrame({"z": z, "g": np.maximum(w["phot_g_mean_mag"][i], w["phot_g_mean_mag"][j]), "abstand": abstand,
                         "b": np.abs(w["b"][i])})[ok].reset_index(drop=True)


def faktor(z, ziehungen: int = 300, seed: int = 0) -> tuple[float, float]:
    """(robuste Streuung von z, ihr Fehler aus Bootstrap). Robust, weil wenige Paare zufällig sind oder selbst wieder doppelt."""
    z = np.asarray(z, float)

    def streuung(x):
        return MAD_ZU_SIGMA * float(np.median(np.abs(x - np.median(x))))
    rng = np.random.default_rng(seed)
    return streuung(z), float(np.std([streuung(rng.choice(z, len(z))) for _ in range(ziehungen)]))


def main() -> None:
    from .katalog import Katalog, release_ordner
    from .konfiguration import lade_konfiguration
    k = lade_konfiguration("config.toml")
    kat = Katalog(release_ordner(k["galaxis"]["katalog_ordner"]), k["galaxis"]["schichten"], k["geschwindigkeit"]["rv_fehlmessung_grenze"])
    sterne = kat._df(f"SELECT {', '.join(SPALTEN)} FROM sterne WHERE ruwe < 1.2 AND nss_typ IS NULL AND ipd_frac_multi_peak <= 2")
    p = doppelstern_paare(sterne)
    f, e = faktor(p["z"])
    print(f"{len(p)} Paare: wahrer / angegebener Parallaxenfehler = {f:.3f} ± {e:.3f}   (eingestellt: {k['abfrage']['parallaxe_fehler_faktor']})")
    for titel, spalte, grenzen in (("G (schwächerer Stern)", "g", [5, 11, 13, 15, 16, 17, 18, 19, 21]), ("Abstand (″)", "abstand", [4, 6, 10, 20, 60]),
                                   ("|b| (Grad)", "b", [0, 10, 30, 90])):
        print(titel)
        for bereich, teil in p.groupby(pd.cut(p[spalte], grenzen), observed=True):
            f, e = faktor(teil["z"])
            print(f"   {str(bereich):>12}  {len(teil):6d}  {f:.3f} ± {e:.3f}")


if __name__ == "__main__":
    main()
