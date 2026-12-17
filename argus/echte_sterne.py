"""Argus an echten, bekannten Sternen (python -m argus.echte_sterne bereite | pruefe NETZ | rangfolge NETZ).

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


def gueltig(u: pd.DataFrame) -> pd.DataFrame:
    """Darf Argus diesen Stern beurteilen? Je Grund eine Spalte (True = in Ordnung).

    Außerhalb des gelernten Bereichs ist "ungewöhnlich" keine Aussage über den Stern: Argus kennt dort nichts zum Vergleichen."""
    lern = np.load(ORDNER / "m_lernen.npy", mmap_mode="r")
    tief, hoch = np.nanquantile(lern[:500_000], [0.0001, 0.9999], axis=0)
    m = np.load(ORDNER / "m_echt.npy")
    kontext = range(len(BEWERTET), m.shape[1])
    infrarot = [BEWERTET.index(x) for x in ("g_j", "g_h", "g_ks", "g_w1", "g_w2")]
    return pd.DataFrame({"entfernung": 1000 / u["parallax"].to_numpy(float) <= 250,   # alle Lernsterne sind näher
                         "kontext_bekannt": ~np.any([(m[:, j] < tief[j]) | (m[:, j] > hoch[j]) for j in kontext], axis=0),
                         "farben_gemessen": np.isfinite(m[:, BEWERTET.index("bp_rp")]) & (np.isfinite(m[:, infrarot]).sum(1) >= 3),
                         "w3_gemessen": np.isfinite(m[:, BEWERTET.index("g_w3")])})


def flaeche(gruppe: np.ndarray, vergleich: np.ndarray) -> tuple[float, float, float]:
    """Fläche unter der ROC-Kurve mit 95-%-Bereich (Bootstrap): Wie oft ist ein Stern der Gruppe seltener als ein Vergleichsstern?
    0,5 = Zufall, 1 = perfekt getrennt. Kleine Werte von "Seltenheit" sind auffälliger."""
    v = np.sort(vergleich)
    je = 1 - (np.searchsorted(v, gruppe, "left") + np.searchsorted(v, gruppe, "right")) / (2 * len(v))
    ziehung = np.random.default_rng(1).choice(je, (2000, len(je))).mean(1)
    return float(je.mean()), *np.quantile(ziehung, [0.025, 0.975]).tolist()


def rangfolge(netz: str) -> None:
    """Ordnet Argus bekannte Sonderfälle weit oben ein? Getrennt von der Frage, wo die Meldegrenze liegt."""
    u, o = urteile(netz), pd.read_parquet(ORDNER / "echt_objekte_g7_lang.parquet")
    g = gueltig(u)
    flags = duckdb.sql("select source_id, flags as bits from read_parquet('daten/katalog_dr4/flags.parquet')").df().drop_duplicates("source_id")
    u = u.merge(flags, on="source_id", how="left")
    bit = u["bits"].fillna(0).astype(int)
    basis = (g["entfernung"] & g["kontext_bekannt"] & g["farben_gemessen"]).to_numpy()
    print("Gültigkeitsbereich:", {k: f"{v:.2%}" for k, v in g.mean().items()}, f"| alles zusammen (ohne W3) {basis.mean():.1%}")
    art = dict(zip(o["source_id"], o["gruppe"]))
    gr = u["source_id"].map(art)
    ohne = ((bit == 0) & u["nss_typ"].isna() & gr.isna()).to_numpy()
    w3 = g["w3_gemessen"].to_numpy()
    faelle = [("Dyson-Kandidaten (bis 250 pc)", gr == "Dyson-Kandidat", "Staub", w3), ("Staubscheiben, alle", gr == "Staubscheibe", "Staub", w3),
              ("Staubscheiben mit WISE-Überschuss", (gr == "Staubscheibe") & ((bit & 33) > 0), "Staub", w3), ("Detektor: Infrarot belegt", (bit & 1) > 0, "Staub", w3),
              ("Detektor: Infrarot, Herkunft offen", (bit & 32) > 0, "Staub", w3), ("Detektor: Schnellläufer", (bit & 4) > 0, "Bewegung", True),
              ("Detektor: Begleiter", (bit & 2) > 0, "Bewegung", True), ("Detektor: HR-Sonderling", (bit & 8) > 0, "Licht", True),
              ("Gaia-Doppelsternbahn", u["nss_typ"].notna(), "Bewegung", True)]
    print(f"\n{'Gruppe':<37}{'Frage':<10}{'Sterne':>7}{'ROC-Fläche (95 %)':>24}   Anteil unter den auffälligsten 0,1 / 1 / 5 % der ähnlichen Sterne   Anreicherung bei 1 %")
    for name, ja, frage, noetig in faelle:
        ja = ja.to_numpy(bool) & basis & noetig
        if ja.sum() < 2:
            print(f"{name:<37}{frage:<10}{ja.sum():>7}   zu wenige")
            continue
        k = kontrolle(u, ja, ohne & basis & noetig, je=200 if ja.sum() < 3000 else 20)
        x, v = u[frage].to_numpy()[ja], u[frage].to_numpy()[k]
        f, lo, hi = flaeche(x, v)
        teile = [(x <= np.quantile(v, q)).mean() for q in (0.001, 0.01, 0.05)]
        print(f"{name:<37}{frage:<10}{ja.sum():>7}{f:>12.3f} ({lo:.3f}–{hi:.3f})   " + "".join(f"{t:>9.1%}" for t in teile) + f"{teile[1] / 0.01:>40.0f}x")
    # Recall@K der Staubfrage: wie viele bekannte Überschüsse stehen unter den ersten K?
    s = u["Staub"].where(basis & w3, 9).to_numpy()
    reihe, bekannt = np.argsort(s, kind="stable"), ((bit & 33) > 0).to_numpy() & basis & w3
    print("\nStaub-Rangliste, erste K von", int((basis & w3).sum()), "| bekannte Überschüsse:", int(bekannt.sum()))
    for k in (100, 1000, 5000, 10000, 20000):
        t = bekannt[reihe[:k]].sum()
        print(f"   K = {k:>6}: {t:>5} bekannte = {t / k:.0%} der Liste, {t / bekannt.sum():.0%} aller bekannten (Zufall: {bekannt.sum() / (basis & w3).sum():.1%} der Liste)")
    print("\nWer findet was (je Frage, offizielle Grenze, gültiger Bereich): beide / nur Detektor / nur Argus")
    for frage, maske in (("Staub", 33), ("Bewegung", 6), ("Licht", 8)):
        d, a = ((bit & maske) > 0).to_numpy() & basis, u[f"{frage}_ja"].to_numpy() & basis
        print(f"   {frage:<10}{(d & a).sum():>6}{(d & ~a).sum():>8}{(a & ~d).sum():>8}")
    for _, r in o[o["gruppe"] == "Dyson-Kandidat"].iterrows():
        i = int(np.flatnonzero(u["source_id"] == r["source_id"])[0])
        eins = np.zeros(len(u), dtype=bool)
        eins[i] = True
        v = u["Staub"].to_numpy()[kontrolle(u, eins, ohne & basis & w3, je=2000)]
        print(f"   {r['name']}: {1000 / r['parallax']:.0f} pc, {'gültig' if basis[i] else 'AUSSERHALB'}; auffälliger als {np.mean(v > u['Staub'].iloc[i]):.2%} von 2000 ähnlichen Sternen (Staub)")


if __name__ == "__main__":
    {"pruefe": pruefe, "rangfolge": rangfolge}[sys.argv[1]](sys.argv[2]) if len(sys.argv) > 2 else bereite()
