"""Teilt den ganzen Katalog für Argus 1.0 auf (python -m argus.aufteilung, normale Umgebung).

Teil 0 bis 4: fünf Sterngruppen. Die zwei Netze einer Gruppe lernen aus den vier anderen und beurteilen nur ihre eigene.
Teil 5 (SCHLUSS): nur für die einmalige Schlussprüfung, in keinem Training, in keiner Eichung.
Teil 6 (GESPERRT): Sterne, die sich eine Infrarotquelle mit einem Schlussstern teilen; auch sie lernt kein Netz.

Sterne mit gemeinsamer Infrarotquelle (auch über Dritte) liegen immer im selben Teil.
"""

import glob
import hashlib
import json
import subprocess
import sys
from importlib.metadata import version
from pathlib import Path

import duckdb
import numpy as np
import pandas as pd

from argus.aufteilung_pruefen import ANZAHL, GESPERRT, SCHLUSS, eigene_zeilen, lernzeilen
from argus.merkmale import BEWERTET, FREMDLICHT, GRUPPEN, MERKMALE, PAARE, SPALTEN, berechne, messfehler
from argus.pruefaufgaben import SAMEN
from argus.verwandte import MESSUNGEN, gruppen

ORDNER = Path("daten/argus1")
MAX_PC = 250.0                                    # Gültigkeitsbereich: weiter entfernte Sterne lernt Argus nicht
EINGABE = MERKMALE[:len(MERKMALE) - len(FREMDLICHT)]   # das Fremdlicht bleibt eine Anzeige, keine Eingabe


def streuzahl(nummern: np.ndarray) -> np.ndarray:
    """Feste Zufallszahl je Sternnummer (SplitMix64). Unabhängig von Programmversionen, anders als hash() der Datenbank."""
    with np.errstate(over="ignore"):
        z = nummern.astype(np.uint64) + np.uint64(SAMEN) * np.uint64(0x9E3779B97F4A7C15)
        z = (z ^ (z >> np.uint64(30))) * np.uint64(0xBF58476D1CE4E5B9)
        z = (z ^ (z >> np.uint64(27))) * np.uint64(0x94D049BB133111EB)
        return z ^ (z >> np.uint64(31))


def schichten(df: pd.DataFrame) -> np.ndarray:
    """Grobe Sorten, die gleichmäßig auf die fünf Gruppen kommen sollen. Nur Messwerte, keine Detektor-Ergebnisse."""
    g = np.clip(np.nan_to_num(df["phot_g_mean_mag"].to_numpy(float), nan=21), 5, 21).astype(int)
    zwerg = (df["abs_g"] > 3.2 * df["bp_rp"] + 9.5).to_numpy()
    w3 = df["ph_qual"].fillna("").astype(str).str[2:3].isin(["A", "B"]).to_numpy()
    luecken = (df[["bp_rp", "j_m", "w1mpro", "ruwe"]].isna().any(axis=1)).to_numpy()
    return g * 16 + zwerg * 8 + w3 * 4 + luecken * 2 + df["nss_typ"].notna().to_numpy()


def teile(nummer: np.ndarray, gruppe: np.ndarray, schluss: np.ndarray, sorte: np.ndarray) -> np.ndarray:
    """Teil je Stern. Ganze Gruppen gemeinsam, je Sorte reihum: so bekommt jede Sterngruppe gleich viele von jeder Sorte."""
    n = gruppe.max() + 1
    hat_schluss = np.zeros(n, dtype=bool)
    hat_schluss[gruppe[schluss]] = True
    # Je Gruppe steht ihr kleinster Stern für alle
    reihe = np.lexsort((nummer, gruppe))
    erster = reihe[np.r_[True, gruppe[reihe][1:] != gruppe[reihe][:-1]]]
    ordnung = np.lexsort((streuzahl(nummer[erster]), sorte[erster]))
    frei = ordnung[~hat_schluss[gruppe[erster][ordnung]]]
    teil_der_gruppe = np.full(n, GESPERRT, dtype=np.int8)
    teil_der_gruppe[gruppe[erster][frei]] = np.arange(len(frei)) % ANZAHL
    teil = teil_der_gruppe[gruppe]
    teil[schluss] = SCHLUSS
    return teil


def pruefe_lecks(teil: np.ndarray, gruppe: np.ndarray, nummer: np.ndarray) -> None:
    """Bricht ab, wenn ein Netz einen Stern oder dessen Verwandten schon kennen könnte."""
    if len(np.unique(nummer)) != len(nummer):
        raise RuntimeError("Ein Stern steht doppelt im Katalog")
    for k in range(ANZAHL):
        for name, ziel in (("eigene Gruppe", eigene_zeilen(teil, k)), ("Schlussprüfung", np.flatnonzero(teil == SCHLUSS))):
            if np.intersect1d(gruppe[lernzeilen(teil, k)], gruppe[ziel]).size:
                raise RuntimeError(f"Leck: Netze der Gruppe {k} kennen Verwandte aus: {name}")


def pruefsumme(datei: Path) -> str:
    h = hashlib.sha256()
    with datei.open("rb") as f:
        while block := f.read(1 << 24):
            h.update(block)
    return h.hexdigest()


def main() -> None:
    if (ORDNER / "aufteilung.json").exists() and "neu" not in sys.argv:
        raise SystemExit("Die Aufteilung steht schon fest (daten/argus1/aufteilung.json).")
    ORDNER.mkdir(parents=True, exist_ok=True)
    dateien = sorted(glob.glob("daten/katalog_dr4/nah/*.parquet"))
    spalten = list(dict.fromkeys([*SPALTEN, "ra", "dec", "parallax", "cc_flags", "nss_typ", *(s for t in MESSUNGEN.values() for s in t)]))
    df = duckdb.sql(f"select {', '.join(spalten)}, hash(source_id + {SAMEN}) % 1000 as los from read_parquet({dateien!r}, union_by_name=true)").df()
    df = df.drop_duplicates("source_id")
    df = df[1000 / df["parallax"] <= MAX_PC]
    df = df.iloc[np.argsort(streuzahl(df["source_id"].to_numpy()))].reset_index(drop=True)   # zufällige, feste Reihenfolge
    nummer, gruppe = df["source_id"].to_numpy(np.int64), gruppen(df)
    teil = teile(nummer, gruppe, df["los"].between(140, 209).to_numpy(), schichten(df))
    pruefe_lecks(teil, gruppe, nummer)
    df["gruppe"], df["teil"] = gruppe, teil
    df.to_parquet(ORDNER / "sterne.parquet", index=False)
    np.save(ORDNER / "m_alle.npy", berechne(df)[:, :len(EINGABE)])
    np.save(ORDNER / "f_alle.npy", messfehler(df))
    np.save(ORDNER / "teil.npy", teil)
    np.save(ORDNER / "gruppe.npy", gruppe.astype(np.int64))
    nr = EINGABE.index
    (ORDNER / "plan.json").write_text(json.dumps({"merkmale": EINGABE, "bewertet": len(BEWERTET), "gruppen": [[nr(m) for m in g] for g in GRUPPEN],
                                                  "paare": [[g, nr(m)] for g, m in PAARE]}), encoding="utf-8")
    stand = {"sterne": len(df), "je_teil": np.bincount(teil, minlength=7).tolist(), "kacheln": len(dateien), "samen": SAMEN, "max_pc": MAX_PC,
             "commit": subprocess.run(["git", "rev-parse", "HEAD"], capture_output=True, text=True).stdout.strip(),
             "pakete": {p: version(p) for p in ("numpy", "pandas", "duckdb", "scipy", "pyarrow")},
             "sha256": {n: pruefsumme(ORDNER / n) for n in ("m_alle.npy", "f_alle.npy", "teil.npy", "gruppe.npy", "plan.json")}}
    (ORDNER / "aufteilung.json").write_text(json.dumps(stand, indent=1), encoding="utf-8")
    print(json.dumps({k: stand[k] for k in ("sterne", "je_teil", "kacheln")}))


if __name__ == "__main__":
    main()
