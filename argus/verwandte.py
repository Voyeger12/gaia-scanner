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

from argus.pruefaufgaben import LOSE, ORDNER, STAND
from scanner.physik import winkelabstand_bogensek

MESSUNGEN = {"WISE": ["w1mpro", "w2mpro", "w3mpro", "w4mpro", "w1mpro_error", "w3mpro_error", "w4mpro_error"],
             "2MASS": ["j_m", "h_m", "ks_m", "ks_msigcom"]}
MAX_ABSTAND = 30.0


def gruppen(df: pd.DataFrame) -> np.ndarray:
    """Nummer der Gruppe je Stern (Spalten: ra, dec und die Messwerte). Sterne ohne Partner haben eine eigene Nummer."""
    df = df.reset_index(drop=True)
    kanten = [np.empty((2, 0), dtype=np.int64)]
    for spalten in MESSUNGEN.values():
        da = df[df[spalten[0]].notna()]
        nr = da.groupby(spalten, dropna=False, sort=False).ngroup().to_numpy()
        # Innerhalb gleicher Messung nach Deklination ordnen: so liegen echte Nachbarn hintereinander
        reihe = np.lexsort((da["dec"].to_numpy(), nr))
        stern, nr = da.index.to_numpy()[reihe], nr[reihe]
        gleich = nr[1:] == nr[:-1]
        a, b = stern[:-1][gleich], stern[1:][gleich]
        ra, dec = df["ra"].to_numpy(), df["dec"].to_numpy()
        nah = winkelabstand_bogensek(ra[a], dec[a], ra[b], dec[b]) < MAX_ABSTAND
        kanten.append(np.stack([a[nah], b[nah]]))
    a, b = np.concatenate(kanten, axis=1)
    return connected_components(coo_matrix((np.ones(len(a)), (a, b)), shape=(len(df), len(df))), directed=False)[1]


def main() -> None:
    dateien = sorted(glob.glob("daten/katalog_dr4/nah/*.parquet"))
    spalten = ", ".join(f"s.{s}" for teil in MESSUNGEN.values() for s in teil)
    df = duckdb.sql(f"select s.source_id, s.los, {spalten}, k.ra, k.dec from '{STAND.as_posix()}' s join (select source_id, any_value(ra) as ra, "
                    f"any_value(dec) as dec from read_parquet({dateien!r}, union_by_name=true) group by 1) k using (source_id) order by s.h").df()
    g = gruppen(df)
    teile = {n: duckdb.sql(f"select {b} as ja from df").df()["ja"].to_numpy(bool) for n, b in LOSE.items()}
    gelernt = np.zeros(g.max() + 1, dtype=bool)
    gelernt[g[teile["lernen"]]] = True
    for n in ("eichen", "probe", "schluss"):
        verwandt = gelernt[g[teile[n]]]
        assert len(verwandt) == len(np.load(ORDNER / f"m_{n}.npy", mmap_mode="r"))
        np.save(ORDNER / f"verwandt_{n}.npy", verwandt)
        print(f"{n}: {verwandt.mean():.2%} teilen sich eine Infrarotquelle mit einem Lernstern")


if __name__ == "__main__":
    main()
