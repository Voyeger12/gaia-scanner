"""Argus an echten, bekannten Sternen (python -m argus.echte_sterne bereite | pruefe NETZ).

Nur Sterne, die Argus nicht kennt: Eich- und Probesterne und alles, was nach dem eingefrorenen Stand dazukam. Wer sich eine
Infrarotquelle mit einem Lernstern teilt, zählt nicht. Die Schlusssterne (Los 140 bis 209) bleiben unberührt.
Die Meldegrenzen stammen unverändert aus der Eichung; sie werden nicht an die bekannten Objekte angepasst.
"""

import glob
import json
import sys

import duckdb
import numpy as np
import pandas as pd
from scipy.spatial import cKDTree

from argus.merkmale import BEWERTET, FRAGEN, FREMDLICHT, MERKMALE, SPALTEN, berechne, messfehler
from argus.pruefaufgaben import ORDNER, SAMEN, STAND
from argus.vergleich import FEHLALARM, anteil_darueber, je_merkmal, seltenheit
from argus.verwandte import MESSUNGEN, gruppen

EXTRA = ["ra", "dec", "pmra", "pmdec", "cc_flags", "parallax", "nss_typ", "tmass_ph_qual"]


def lies_katalog() -> pd.DataFrame:
    """Der ganze heutige Katalog und die Hephaistos-Kandidaten (einige liegen knapp jenseits von 250 pc)."""
    from scanner import literatur
    from scanner.konfiguration import lade_konfiguration
    dateien = sorted(glob.glob("daten/katalog_dr4/nah/*.parquet"))
    spalten = list(dict.fromkeys([*SPALTEN, *EXTRA, *(s for teil in MESSUNGEN.values() for s in teil)]))
    df = duckdb.sql(f"select {', '.join(spalten)} from read_parquet({dateien!r}, union_by_name=true)").df().drop_duplicates("source_id")
    konfig = lade_konfiguration("config.toml")
    schicht = next(s for s in konfig["galaxis"]["schichten"] if s.get("mit_wise"))
    h = literatur.lade_hephaistos(konfig, schicht, STAND.parent.parent / "spektren/hephaistos_dr4.parquet")
    neu = h[~h["source_id"].isin(df["source_id"])]
    df = pd.concat([df, neu[[s for s in spalten if s in neu.columns]]], ignore_index=True)
    los = duckdb.sql(f"select hash(source_id + {SAMEN}) % 1000 as los from df").df()["los"].to_numpy(int)
    eingefroren = df["source_id"].isin(duckdb.sql(f"select source_id from '{STAND.as_posix()}'").df()["source_id"]).to_numpy()
    df["gelernt"], df["schluss"] = eingefroren & (los >= 210), (los >= 140) & (los < 210)
    g = gruppen(df)
    beruehrt = np.zeros(g.max() + 1, dtype=bool)
    beruehrt[g[df["gelernt"].to_numpy()]] = True
    df["verwandt"] = beruehrt[g] & ~df["gelernt"]
    df["geeignet"] = ~df["gelernt"] & ~df["schluss"] & ~df["verwandt"]
    return df


def bereite() -> None:
    df = lies_katalog()
    df.to_parquet(ORDNER / "echt_alle.parquet", index=False)
    gut = df[df["geeignet"]].reset_index(drop=True)
    merkmale = len(MERKMALE) - len(FREMDLICHT)   # Argus 1.0 bekommt das Fremdlicht nicht als Eingabe
    np.save(ORDNER / "m_echt.npy", berechne(gut)[:, :merkmale])
    np.save(ORDNER / "f_echt.npy", messfehler(gut))
    print(f"{len(df)} Sterne; gelernt {df['gelernt'].sum()}, Schlussprüfung {df['schluss'].sum()}, verwandt {df['verwandt'].sum()}, geeignet {len(gut)}")


def urteile(name: str) -> pd.DataFrame:
    """Je geeignetem Stern und Frage: Seltenheit und ob gemeldet; dazu das auffälligste Merkmal."""
    gut = pd.read_parquet(ORDNER / "echt_alle.parquet").query("geeignet").reset_index(drop=True)
    frei = ~np.load(ORDNER / "verwandt_eichen.npy")
    e, t = ({k: np.load(ORDNER / f"p_{name}-{k}_{n}.npy") for k in ("wahrsch", "abstand")} for n in ("eichen", "echt"))
    e = {k: v[frei] for k, v in e.items()}
    for frage in FRAGEN:
        masse = ["wahrsch", "abstand"] if frage == "Staub" else ["wahrsch"]
        grenze = np.quantile(seltenheit([e[k] for k in masse], [e[k] for k in masse], selbst=True)[frage], FEHLALARM, method="lower")
        gut[frage] = seltenheit([t[k] for k in masse], [e[k] for k in masse])[frage]
        gut[f"{frage}_ja"] = gut[frage] <= grenze
    gut["gemeldet"] = gut[[f"{f}_ja" for f in FRAGEN]].any(axis=1)
    p = je_merkmal(anteil_darueber(t["wahrsch"], e["wahrsch"]))
    gut["merkmal"] = np.array(BEWERTET)[np.where(np.isfinite(p), p, 2).argmin(1)]
    return gut


def kontrolle(u: pd.DataFrame, gruppe: np.ndarray, gewoehnlich: np.ndarray, je: int = 20) -> np.ndarray:
    """Zu jedem Stern der Gruppe die ähnlichsten gewöhnlichen Sterne (scheinbare und absolute Helligkeit, Farbe)."""
    x = u[["phot_g_mean_mag", "abs_g", "bp_rp"]].to_numpy(float)
    ok = np.isfinite(x).all(1)
    frei = np.flatnonzero(gewoehnlich & ok & ~gruppe)
    _, i = cKDTree(x[frei]).query(x[gruppe & ok], k=je)
    return frei[np.unique(i)]


# Weiße Zwerge mit Infrarotüberschuss durch Staubscheiben (Farihi 2016, New Astron. Rev. 71, 9; Rocchetto et al. 2015, MNRAS 449, 574, Tab. 3)
STAUBIGE_ZWERGE = ["0106-328", "0110-565", "0146+187", "0246+734", "0300-013", "0307+078", "0408-041", "0435+410", "0735+187", "0842+231", "0843+516",
                   "0956-017", "1015+161", "1018+410", "1041+091", "1116+026", "1145+017", "1150-153", "1219+130", "1225-079", "1226+110", "1349-230",
                   "1455+298", "1457-086", "1541+651", "1551+175", "1554+094", "1615+164", "1729+371", "1929+011", "2115-560", "2132+096", "2207+121",
                   "2221-165", "2326+049", "2328+107"]


def liste_zwerge(konfig: dict) -> pd.DataFrame:
    """Orte der Weißen Zwerge über SIMBAD (Sesame), einmal geladen und dann lokal."""
    import requests
    from scanner.archiv.kataloge import frage_sesame
    datei = ORDNER / "staubige_zwerge.json"
    orte = json.loads(datei.read_text(encoding="utf-8")) if datei.exists() else {}
    for n in [z for z in STAUBIGE_ZWERGE if z not in orte] * 3:   # bis zu drei Anläufe; was da ist, bleibt gespeichert
        if n in orte:
            continue
        try:
            orte[n] = frage_sesame(f"WD {n}", konfig["simbad"])
        except requests.RequestException:
            continue
        datei.write_text(json.dumps(orte), encoding="utf-8")
    print("Weiße Zwerge ohne Antwort von SIMBAD:", [n for n in STAUBIGE_ZWERGE if n not in orte], "| unbekannter Name:", [n for n, o in orte.items() if not o or "ra" not in o])
    return pd.DataFrame([{"name": f"WD {n}", "ra": o["ra"], "dec": o["dec"]} for n, o in orte.items() if o and "ra" in o])


def pruefe(netz: str) -> None:
    from scanner import literatur
    from scanner.konfiguration import lade_konfiguration
    konfig = lade_konfiguration("config.toml")
    alle, u = pd.read_parquet(ORDNER / "echt_alle.parquet"), urteile(netz)
    spektren = STAND.parent.parent / "spektren"
    h = pd.read_parquet(spektren / "hephaistos_dr4.parquet")
    dr4 = dict(zip(h["dr3_source_id"].astype("int64"), h["source_id"].astype("int64")))
    cs = pd.read_parquet(spektren / "cotten_song2016.parquet")
    wz = liste_zwerge(konfig)
    i_cs, i_wz = (literatur.ordne_zu(alle, li, 2017.5, max_g=g) for li, g in ((cs, 13.0), (wz, 21.0)))
    gold = json.loads((STAND.parent.parent / "katalog/goldstandard_namen.json").read_text(encoding="utf-8"))
    nr = alle["source_id"].to_numpy()
    objekte = [("Dyson-Kandidat", f"Hephaistos {k['name']}", dr4[int(k["dr3"])]) for k in literatur.HEPHAISTOS]
    objekte += [("Staubscheibe", n.strip(), nr[i]) for n, i in zip(cs["name"], i_cs) if i >= 0]
    objekte += [("Staubiger Weißer Zwerg", n, nr[i]) for n, i in zip(wz["name"], i_wz) if i >= 0]
    print("Goldstandard-Datei:", str(gold)[:300])
    o = pd.DataFrame(objekte, columns=["gruppe", "name", "source_id"]).drop_duplicates("source_id")
    o = o.merge(alle[["source_id", "gelernt", "schluss", "verwandt", "geeignet"]], on="source_id", how="left")
    print(o.groupby("gruppe")[["gelernt", "schluss", "verwandt", "geeignet"]].sum().assign(gefunden=o.groupby("gruppe").size()).to_string())
    o = o[o["geeignet"]].merge(u.drop(columns=["gelernt", "schluss", "verwandt", "geeignet"]), on="source_id")
    o.to_parquet(ORDNER / f"echt_objekte_{netz}.parquet", index=False)
    flags = duckdb.sql("select source_id, flags, hr_grund, hr_erklaerung, ir_vorbehalt, begleiter_art from read_parquet('daten/katalog_dr4/flags.parquet')").df().drop_duplicates("source_id")
    u = u.merge(flags, on="source_id", how="left")
    print(f"Detektor-Ergebnis bekannt für {u['flags'].notna().mean():.1%} der geeigneten Sterne")
    bit = u["flags"].fillna(0).astype(int)
    guete = u["ph_qual"].fillna("").astype(str).str[2:3].isin(["A", "B"])
    fremd = u["cc_flags"].fillna("0000").astype(str).str.zfill(4).str[2:3] != "0"
    bekannt = u["source_id"].isin(o["source_id"])
    gewoehnlich = ((bit == 0) & u["flags"].notna() & u["nss_typ"].isna() & ~bekannt).to_numpy()
    def auswahl(g: str) -> pd.Series:
        return u["source_id"].isin(o.loc[o["gruppe"] == g, "source_id"])
    gruppen_ = {"Dyson-Kandidaten": auswahl("Dyson-Kandidat"), "Staubscheiben (Cotten & Song), alle": auswahl("Staubscheibe"),
                "  davon Detektor: Überschuss": auswahl("Staubscheibe") & ((bit & 33) > 0), "Staubige Weiße Zwerge": auswahl("Staubiger Weißer Zwerg"),
                "Detektor: Infrarot belegt": (bit & 1) > 0, "Detektor: Infrarot, Herkunft offen": (bit & 32) > 0, "Detektor: Begleiter": (bit & 2) > 0,
                "Detektor: Schnellläufer": (bit & 4) > 0, "Detektor: HR-Sonderling": (bit & 8) > 0,
                "Gaia-Doppelsternbahn": u["nss_typ"].notna(), "W3 laut WISE gestört (cc_flags)": guete & fremd, "W3 laut WISE sauber": guete & ~fremd,
                "gewöhnlich (kein Detektor, keine Bahn)": pd.Series(gewoehnlich)}
    for g, n in u.loc[(bit & 8) > 0, "hr_erklaerung"].fillna("ohne").value_counts().head(6).items():
        gruppen_[f"  HR: {g}"[:44]] = ((bit & 8) > 0) & (u["hr_erklaerung"].fillna("ohne") == g)
    print(f"\n{'Gruppe':<46}{'Sterne':>8}{'gemeldet':>10}{'Kontrolle':>10}   " + "".join(f"{f:>10}" for f in FRAGEN))
    for name, ja in gruppen_.items():
        ja = ja.to_numpy(bool)
        if not ja.any():
            continue
        k = kontrolle(u, ja, gewoehnlich) if ja.sum() < 60000 and "gewöhnlich" not in name else None
        print(f"{name:<46}{ja.sum():>8}{u['gemeldet'][ja].mean():>10.1%}" + (f"{u['gemeldet'].to_numpy()[k].mean():>10.2%}" if k is not None else f"{'':>10}")
              + "   " + "".join(f"{u[f'{f}_ja'][ja].mean():>10.1%}" for f in FRAGEN))
    spalten = ["gruppe", "name", "source_id", "phot_g_mean_mag", "ph_qual", "cc_flags", "ir_nachbar_abstand", "ext_flag", *FRAGEN, "merkmal", "gemeldet"]
    print("\n" + o[o["gruppe"] != "Staubscheibe"][spalten].to_string(index=False, float_format=lambda x: f"{x:.2g}"))


if __name__ == "__main__":
    pruefe(sys.argv[2]) if sys.argv[1:2] == ["pruefe"] else bereite()
