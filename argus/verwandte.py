"""Findet Sterne, die sich eine Infrarotquelle teilen (python -m argus.verwandte, normale Umgebung).

Enge Nachbarn verschmelzen im unscharfen WISE- oder 2MASS-Bild und bekommen dann dieselbe Messung. Liegt der eine bei den
Lernsternen und der andere bei den Prüfsternen, hat das Netz diese Messung schon gesehen. Die Nummer der Quelle speichert
unser Katalog nicht. Als dieselbe Quelle gilt darum: alle Messwerte gleich UND weniger als 30 Bogensekunden entfernt.
Verbindungen zählen auch über Dritte (A und B teilen WISE, B und C teilen 2MASS -> eine Gruppe).
"""

import glob

import duckdb
import numpy as np
import pandas as pd
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
from scipy.spatial import cKDTree

from argus.pruefaufgaben import LOSE, ORDNER, STAND

MESSUNGEN = {"WISE": ["w1mpro", "w2mpro", "w3mpro", "w4mpro", "w1mpro_error", "w3mpro_error", "w4mpro_error"],
             "2MASS": ["j_m", "h_m", "ks_m", "ks_msigcom"]}
MAX_ABSTAND = 30.0


def gruppen(df: pd.DataFrame) -> np.ndarray:
    """Nummer der Gruppe je Stern (Spalten: ra, dec und die Messwerte). Sterne ohne Partner haben eine eigene Nummer."""
    df = df.reset_index(drop=True)
    ra, dec = np.radians(df["ra"].to_numpy(float)), np.radians(df["dec"].to_numpy(float))
    ort = np.column_stack([np.cos(dec) * np.cos(ra), np.cos(dec) * np.sin(ra), np.sin(dec)])
    # ALLE Paare innerhalb des Abstands (Sehne auf der Einheitskugel), nicht nur Nachbarn in einer Sortierung
    a, b = cKDTree(ort).query_pairs(2 * np.sin(np.radians(MAX_ABSTAND / 3600) / 2), output_type="ndarray").T
    verbunden = np.zeros(len(a), dtype=bool)
    for spalten in MESSUNGEN.values():
        w = df[spalten].to_numpy(float)
        gleich = (w[a] == w[b]) | (np.isnan(w[a]) & np.isnan(w[b]))
        verbunden |= gleich.all(axis=1) & np.isfinite(w[a, 0])
    a, b = a[verbunden], b[verbunden]
    return connected_components(coo_matrix((np.ones(len(a)), (a, b)), shape=(len(df), len(df))), directed=False)[1]


def main() -> None:
    dateien = sorted(glob.glob("daten/katalog_dr4/nah/*.parquet"))
    spalten = ", ".join(f"s.{s}" for teil in MESSUNGEN.values() for s in teil)
    df = duckdb.sql(f"select s.source_id, s.los, {spalten}, k.ra, k.dec from '{STAND.as_posix()}' s join (select source_id, any_value(ra) as ra, "
                    f"any_value(dec) as dec from read_parquet({dateien!r}, union_by_name=true) group by 1) k using (source_id) order by s.h").df()
    g = gruppen(df)
    teile = {n: duckdb.sql(f"select {b} as ja from df").df()["ja"].to_numpy(bool) for n, b in LOSE.items()}
    # Eine Gruppe darf nur in EINEM Teil vorkommen. Das gilt auch zwischen Eich- und Prüfsternen, nicht nur zu den Lernsternen
    vorhanden = np.zeros((len(teile), g.max() + 1), dtype=np.int8)
    for i, ja in enumerate(teile.values()):
        vorhanden[i, g[ja]] = 1
    mehrfach = vorhanden.sum(0) > 1
    for n in ("eichen", "probe", "schluss"):
        verwandt = mehrfach[g[teile[n]]]
        assert len(verwandt) == len(np.load(ORDNER / f"m_{n}.npy", mmap_mode="r"))
        np.save(ORDNER / f"verwandt_{n}.npy", verwandt)
        print(f"{n}: {verwandt.mean():.2%} teilen sich eine Infrarotquelle mit einem Stern aus einem anderen Teil")


if __name__ == "__main__":
    main()
