"""Die einmalige Schlussprüfung von Argus 1.0. Regeln: PRUEFPLAN.md, Grenzwerte: KRITERIEN hier; beides steht vor dem Training fest.

python -m argus.schluss baeume                 (Entscheidungsbäume zum Vergleich lernen)
python -m argus.schluss vorbereiten ersatz     (Generalprobe mit Sternen aus den Sterngruppen, ohne Schlusssterne)
python -m argus.schluss einfrieren             (Netze, Eichung, Programm und Regeln festschreiben)
python -m argus.schluss vorbereiten schluss FREIGABE-B
.venv-ki: python -m argus.endgueltig schluss SATZ
python -m argus.schluss auswerten SATZ
python -m argus.schluss seltenheit             (Bestätigung des fünften Blicks, getrennt von der Schlussprüfung)
"""

import json
import os
import subprocess
import sys
import time
from importlib.metadata import version
from pathlib import Path

import duckdb
import joblib
import numpy as np
import pandas as pd

from argus.aufteilung import EINGABE, ORDNER, streuzahl
from argus.aufteilung_pruefen import ANZAHL, SCHLUSS, eigene_zeilen, lernzeilen, pruefe_eingefroren, pruefsumme
from argus.echte_sterne import flaeche, kontrolle
from argus.merkmale import FRAGEN
from argus.messlatte import beurteile_baeume, lerne_baeume
from argus.messlage import MINDESTENS, beurteilbar, kontextgrenzen, messlage
from argus.pruefaufgaben import grundsterne, sonderfaelle, zusatzfaelle
from argus.vergleich import seltenheit

ZIEL = ORDNER / "probe" if os.environ.get("ARGUS_PROBE") else ORDNER
ROC_SELTENHEIT = 0.90      # Ziel für den fünften Blick; verfehlt er es, heißt er in der App "experimentell"
BUDGET = 0.001             # je Frage, auch für die fünfte
WEITER = 0.05              # so viele Sterne gehen im mehrstufigen Verfahren zum zweiten Netz
MINDESTZAHL_ECHT = 30      # weniger echte Vergleichsobjekte: "nicht ausreichend beurteilbar"
# Verbindliche Grenzen (Duncan und Lexy, 17.12.2026). "min": mindestens, "max": höchstens
KRITERIEN = {"treffer_neun_aufgaben": ("min", 0.60), "fehlalarme_vier_fragen": ("max", 0.005), "stoerung_luecken": ("max", 0.015),
             "stoerung_rauschen": ("max", 0.015), "roc_staubscheiben": ("min", 0.95)}
# Zweierteam in der Entwicklung (argus/README.md). Nur zum Vergleich: Mehr als 10 Punkte darunter wird ausdrücklich genannt
ENTWICKLUNG = {"dunkel_0.2": 0.556, "dunkel_0.5": 0.862, "dunkel_1.0": 0.949, "staub_0.5": 0.384, "staub_1.0": 0.659, "staub_2.0": 0.931,
               "vertauscht": 0.604, "wise_0.2": 0.266, "wise_0.5": 0.736}
NEUN = ["dunkel_0.2", "dunkel_0.5", "dunkel_1.0", "staub_0.5", "staub_1.0", "staub_2.0", "vertauscht", "wise_0.2", "wise_0.5"]
# Wann eine Aufgabe als gelöst zählt (PRUEFPLAN.md, Korrektur vom 17.12.2026): bei Staub und Infrarot nur mit der eigenen Frage,
# sonst mit irgendeiner der vier. Genau so entstanden auch die Werte in ENTWICKLUNG und die Grenze von 60 %.
NUR_EIGENE_FRAGE = {"staub": "Staub", "wise": "Infrarot"}


def geloest(name: str, ja: dict[str, np.ndarray]) -> np.ndarray:
    """Je Stern: Ist diese Aufgabe gelöst? ja: gemeldet oder nicht, je Frage."""
    for kuerzel, frage in NUR_EIGENE_FRAGE.items():
        if name.startswith(kuerzel):
            return ja[frage]
    return np.any([ja[f] for f in FRAGEN], 0)


def vorbereiten(satz: str) -> None:
    ordner = ZIEL / satz
    if (ordner / "urteilsgruppe.npy").exists():
        raise SystemExit(f"{satz} ist schon vorbereitet.")
    if satz == "schluss":
        if "FREIGABE-B" not in sys.argv:
            raise SystemExit("Die Schlussprüfung braucht Duncans ausdrückliche Freigabe B.")
        pruefe_eingefroren(ZIEL / "argus1.json")
    ordner.mkdir(parents=True)
    alle = pd.read_parquet(ORDNER / "sterne.parquet")
    if satz == "schluss":
        df = alle[alle["teil"] == SCHLUSS].reset_index(drop=True)
        urteil = (streuzahl(df["source_id"].to_numpy(np.int64)) % np.uint64(ANZAHL)).astype(int)
    else:   # Ersatz: aus jeder Sterngruppe die ersten Sterne; es urteilt ihr eigenes Netzpaar
        df = alle[alle["teil"] < ANZAHL].groupby("teil").head(20_000).reset_index(drop=True)
        urteil = df["teil"].to_numpy(int)
    np.save(ordner / "urteilsgruppe.npy", urteil)
    df[["source_id", "gruppe", "phot_g_mean_mag", "abs_g", "bp_rp", "nss_typ"]].to_parquet(ordner / "sterne.parquet", index=False)
    w3, nah = grundsterne(df)
    from argus.merkmale import berechne, messfehler
    saetze = {"sterne": (berechne(df), messfehler(df), np.arange(len(df)))}
    for n, (m, f) in (sonderfaelle(df) | zusatzfaelle(df)).items():
        saetze[n] = (m, f, w3 if n.startswith("staub") else nah)
    for n, (m, f, basis) in saetze.items():
        assert len(m) == len(basis)
        np.save(ordner / f"m_{n}.npy", m[:, :len(EINGABE)])
        np.save(ordner / f"f_{n}.npy", f)
        np.save(ordner / f"basis_{n}.npy", basis)
    print(f"{satz}: {len(df)} Sterne, {len(saetze) - 1} Aufgaben")


def baeume() -> None:
    """Die Entscheidungsbäume lernen dieselben Sterne wie die Netze der ersten Sterngruppe und werden an dieser geeicht."""
    teil, alle = np.load(ORDNER / "teil.npy"), np.load(ORDNER / "m_alle.npy", mmap_mode="r")
    grenze = 50_000 if os.environ.get("ARGUS_PROBE") else None
    modelle = lerne_baeume(alle[lernzeilen(teil, 0)[:grenze]])
    joblib.dump({"modelle": modelle, "eichung": beurteile_baeume(modelle, alle[eigene_zeilen(teil, 0)[:grenze]])[0]}, ZIEL / "baeume.joblib", compress=3)


def baeume_pruefen(satz: str) -> dict:
    """Dieselben Aufgaben, dasselbe Budget von 0,1 % je Frage."""
    ordner, stand = ZIEL / satz, joblib.load(ZIEL / "baeume.joblib")
    e = stand["eichung"]
    grenze = {f: np.quantile(r, BUDGET, method="lower") for f, r in seltenheit([e], [e], selbst=True).items()}
    aus = {}
    for name in ["sterne", *NEUN, "stoerung_luecken", "stoerung_rauschen"]:
        ja = {f: r <= grenze[f] for f, r in seltenheit([beurteile_baeume(stand["modelle"], np.load(ordner / f"m_{name}.npy"))[0]], [e]).items()}
        aus[name] = float(geloest(name, ja).mean())
    aus["mittel_neun"] = float(np.mean([aus[n] for n in NEUN]))
    (ordner / "baeume.json").write_text(json.dumps(aus, indent=1), encoding="utf-8")
    return aus


def einfrieren() -> None:
    """Prüfsummen von allem, was das Ergebnis bestimmt. Danach sperrt jede Änderung die Schlussprüfung."""
    if (ZIEL / "argus1.json").exists():
        raise SystemExit("Argus 1.0 ist schon eingefroren.")
    def git(*a: str) -> str:
        return subprocess.run(["git", *a], capture_output=True, text=True).stdout.strip()
    if git("status", "--porcelain", "argus") and not os.environ.get("ARGUS_PROBE"):
        raise SystemExit("Im Ordner argus gibt es ungespeicherte Änderungen; erst committen.")
    netze = sorted(ZIEL.glob("netz_argus1_*.pt"))
    if len(netze) != 2 * ANZAHL:
        raise SystemExit(f"Es sind erst {len(netze)} von {2 * ANZAHL} Netzen fertig.")
    eichung = [p for muster in ("p_g*.npy", "zeilen_g*.npy", "karte_g*.npy", "einsam_g*.npy", "baeume.joblib") for p in sorted(ZIEL.glob(muster))]
    daten = [ORDNER / n for n in ("sterne.parquet", "m_alle.npy", "f_alle.npy", "teil.npy", "gruppe.npy", "plan.json", "aufteilung.json")]
    fremd = [Path(n) for n in ("daten/spektren/cotten_song2016.parquet", "daten/katalog_dr4/flags.parquet")]
    programm = [p for p in sorted(Path("argus").iterdir()) if p.suffix in (".py", ".json", ".txt") or p.name == "PRUEFPLAN.md"]
    stand = {"version": "Argus 1.0", "zeit": time.strftime("%Y-%m-%d %H:%M:%S"), "commit": git("rev-parse", "HEAD"),
             "pakete": {p: version(p) for p in ("numpy", "pandas", "duckdb", "scipy", "scikit-learn")},
             "sha256": {p.as_posix(): pruefsumme(p) for p in [*netze, *eichung, *daten, *fremd, *programm]}}
    (ZIEL / "argus1.json").write_text(json.dumps(stand, indent=1), encoding="utf-8")
    print(f"Eingefroren: {len(stand['sha256'])} Dateien, Stand {stand['commit'][:7]}")


def rang_gegen(werte: np.ndarray, klasse: np.ndarray, bezug: np.ndarray, bezug_klasse: np.ndarray, selbst: bool) -> np.ndarray:
    """Anteil der Bezugssterne gleicher Messlage, die mindestens so einsam sind; 1, wo es zu wenige zum Vergleichen gibt."""
    aus = np.ones(len(werte))
    for k in np.unique(klasse):
        b = np.sort(bezug[bezug_klasse == k])
        if len(b) >= MINDESTENS or os.environ.get("ARGUS_PROBE") and len(b) >= 50:
            hier = klasse == k
            aus[hier] = (1 + len(b) - selbst - np.searchsorted(b, werte[hier], "left")) / (1 + len(b) - selbst)
    return aus


class Gruppe:
    """Ein Netzpaar mit seiner Eichung. Geeicht wird nur an der eigenen Sterngruppe, die beide Netze nie gesehen haben."""

    def __init__(self, g: int, ordner: Path) -> None:
        self.g, self.ordner = g, ordner
        lies = lambda wer, mass: np.load(ZIEL / f"p_g{g}_{wer}_{mass}.npy")  # noqa: E731
        self.eich = {w: [lies(w, "wahrsch"), lies(w, "abstand")] for w in ("a", "b", "team")}
        zeilen = np.load(ZIEL / f"zeilen_g{g}.npy")
        alle = np.load(ORDNER / "m_alle.npy", mmap_mode="r")
        self.klasse = messlage(alle[zeilen])
        self.kontext = kontextgrenzen(alle[lernzeilen(np.load(ORDNER / "teil.npy"), g)[:500_000]])
        self.einsam = [np.load(ZIEL / f"einsam_g{g}{n}.npy") for n in "ab"]
        self.rang = {w: self.fragen(w, self.eich[w], True) for w in ("a", "b", "team")}
        self.grenze_einzeln = {w: {f: np.quantile(r, BUDGET, method="lower") for f, r in self.rang[w].items()} for w in "ab"}
        selten = [rang_gegen(e, self.klasse, e, self.klasse, True) for e in self.einsam]
        self.rang["a"]["Seltenheit"], self.rang["team"]["Seltenheit"] = selten[0], np.sqrt(selten[0] * selten[1])
        self.grenze = {f: np.quantile(r, BUDGET, method="lower") for f, r in self.rang["team"].items()}
        # Mehrstufig: Wer beim ersten Netz in irgendeiner Frage auffällig genug ist, kommt zum zweiten. Danach wird neu geeicht
        self.tor = np.quantile(np.min(list(self.rang["a"].values()), 0), WEITER)
        weiter = np.min(list(self.rang["a"].values()), 0) <= self.tor
        self.grenze_stufen = {f: np.quantile(np.where(weiter, r, 9), BUDGET, method="lower") for f, r in self.rang["team"].items()}

    def fragen(self, wer: str, werte: list[np.ndarray], selbst: bool) -> dict[str, np.ndarray]:
        r = seltenheit(werte[:1], self.eich[wer][:1], selbst)
        r["Staub"] = seltenheit(werte, self.eich[wer], selbst)["Staub"]
        return r

    def urteile(self, name: str, klasse: np.ndarray | None) -> tuple[dict[str, np.ndarray], ...]:
        """(Rang je Frage, gemeldet vom Team, im mehrstufigen Verfahren, von Netz a allein, von Netz b allein)."""
        r = {w: self.fragen(w, [np.load(self.ordner / f"p_{name}_g{self.g}_{w}_{m}.npy") for m in ("wahrsch", "abstand")], False) for w in ("a", "b", "team")}
        einzeln = [{f: r[w][f] <= self.grenze_einzeln[w][f] for f in FRAGEN} for w in "ab"]
        if klasse is not None:
            s = [rang_gegen(np.load(self.ordner / f"einsam_g{self.g}{n}.npy"), klasse, e, self.klasse, False) for n, e in zip("ab", self.einsam)]
            r["a"]["Seltenheit"], r["team"]["Seltenheit"] = s[0], np.sqrt(s[0] * s[1])
        weiter = np.min(list(r["a"].values()), 0) <= self.tor
        return r["team"], {f: x <= self.grenze[f] for f, x in r["team"].items()}, {f: weiter & (x <= self.grenze_stufen[f]) for f, x in r["team"].items()}, *einzeln


def anteil(ja: np.ndarray, gruppe: np.ndarray) -> dict:
    """Anteil mit 95-%-Bereich. Gezogen werden ganze Verwandtschaften, denn deren Sterne sind nicht unabhängig."""
    _, g = np.unique(gruppe, return_inverse=True)
    n, k = np.bincount(g), np.bincount(g, ja)
    rng = np.random.default_rng(17)
    z = [(lambda w: (w @ k) / (w @ n))(rng.poisson(1, len(n))) for _ in range(1000)]
    return {"wert": float(ja.mean()), "von": float(np.quantile(z, 0.025)), "bis": float(np.quantile(z, 0.975)), "treffer": int(ja.sum()), "anzahl": len(ja)}


def auswerten(satz: str) -> dict:
    ordner = ZIEL / satz
    if not (ordner / "fertig.txt").exists():
        raise SystemExit("Noch nicht bewertet.")
    if satz == "schluss":
        pruefe_eingefroren(ZIEL / "argus1.json")
    if (ZIEL / "baeume.joblib").exists() and not (ordner / "baeume.json").exists():
        baeume_pruefen(satz)
    sterne, urteil = pd.read_parquet(ordner / "sterne.parquet"), np.load(ordner / "urteilsgruppe.npy")
    gruppen = [Gruppe(g, ordner) for g in range(ANZAHL)]
    vier, verwandt = list(FRAGEN), sterne["gruppe"].to_numpy()
    bericht: dict = {"satz": satz, "sterne": len(sterne), "je_frage": {}, "aufgaben": {}, "mehrstufig": {}, "netz_a": {}, "netz_b": {}}
    klassen = messlage(np.load(ordner / "m_sterne.npy"))
    for name in sorted(p.stem[2:] for p in ordner.glob("m_*.npy")):
        basis = np.load(ordner / f"basis_{name}.npy")
        rang, team, stufen, netz_a, netz_b = ({f: np.zeros(len(basis), dtype=t) for f in [*vier, "Seltenheit"]} for t in (float, bool, bool, bool, bool))
        werte = np.load(ordner / f"m_{name}.npy")
        darf = {f: np.zeros(len(basis), dtype=bool) for f in team}
        for g in gruppen:
            mein = urteil[basis] == g.g
            for f, x in beurteilbar(werte[mein], g.kontext).items():
                darf[f][mein] = x
            for ziel, quelle in zip((rang, team, stufen, netz_a, netz_b), g.urteile(name, klassen[basis][mein] if name == "sterne" else None)):
                for f, x in quelle.items():
                    ziel[f][mein] = x
        if name == "sterne":
            # Für die Seltenheit braucht es genug Sterne gleicher Messlage im Bezug
            for g in gruppen:
                haeufig = np.bincount(g.klasse, minlength=klassen.max() + 1) >= MINDESTENS
                darf["Seltenheit"][urteil == g.g] &= haeufig[klassen[urteil == g.g]]
            gueltig = darf["Infrarot"]   # die gemeinsame Voraussetzung aller Fragen
            bericht["beurteilbar"] = {"stern": anteil(gueltig, verwandt), **{f: anteil(d, verwandt) for f, d in darf.items()}}
            for f in [*vier, "Seltenheit"]:
                bericht["je_frage"][f] = anteil((team[f] & darf[f])[gueltig], verwandt[gueltig])
                bericht["je_frage"][f]["je_sterngruppe"] = [float((team[f] & darf[f])[gueltig & (urteil == g)].mean()) for g in range(ANZAHL)]
            zusammen = lambda ja, fragen: np.any([ja[f] & darf[f] for f in fragen], 0)[gueltig]  # noqa: E731
            bericht["vier_fragen"], bericht["fuenf_fragen"] = (anteil(zusammen(team, f), verwandt[gueltig]) for f in (vier, [*vier, "Seltenheit"]))
            bericht["vier_fragen_auch_nicht_beurteilbare"] = anteil(np.any([team[f] for f in vier], 0), verwandt)
            bericht["mehrstufig"]["fuenf_fragen"] = anteil(zusammen(stufen, [*vier, "Seltenheit"]), verwandt[gueltig])
            for f, r in rang.items():
                sterne[f], sterne[f"{f}_ja"], sterne[f"{f}_beurteilbar"] = r, team[f] & darf[f], darf[f]
        else:
            for ziel, ja in (("aufgaben", team), ("mehrstufig", stufen), ("netz_a", netz_a), ("netz_b", netz_b)):
                bericht[ziel][name] = anteil(geloest(name, ja), verwandt[basis])
            bericht["aufgaben"][name]["je_sterngruppe"] = [float(geloest(name, team)[urteil[basis] == g].mean()) for g in range(ANZAHL)]
            bericht["aufgaben"][name]["jede_frage_einzeln"] = {f: float(team[f].mean()) for f in vier}
            if name in ENTWICKLUNG:
                bericht["aufgaben"][name]["entwicklung"] = ENTWICKLUNG[name]
                bericht["aufgaben"][name]["deutlich_schlechter"] = bool(bericht["aufgaben"][name]["wert"] < ENTWICKLUNG[name] - 0.10)
    bericht["echte_staubscheiben"] = staubscheiben(sterne)
    mittel = {w: float(np.mean([q[n]["wert"] for n in NEUN])) for w, q in (("team", bericht["aufgaben"]), *((w, bericht[w]) for w in ("mehrstufig", "netz_a", "netz_b")))}
    gemessen = {"treffer_neun_aufgaben": mittel["team"], "fehlalarme_vier_fragen": bericht["vier_fragen"]["wert"],
                "stoerung_luecken": bericht["aufgaben"]["stoerung_luecken"]["wert"], "stoerung_rauschen": bericht["aufgaben"]["stoerung_rauschen"]["wert"],
                "roc_staubscheiben": bericht["echte_staubscheiben"]["roc"]}
    bericht["mittel_neun"] = mittel
    bericht["kriterien"] = {k: {"gemessen": gemessen[k], "grenze": g, "art": art, "erfuellt": None if gemessen[k] is None else bool(gemessen[k] >= g if art == "min" else gemessen[k] <= g)}
                            for k, (art, g) in KRITERIEN.items()}
    bericht["folgen"] = folgen({k: v["erfuellt"] for k, v in bericht["kriterien"].items()})
    if (ordner / "baeume.json").exists():
        bericht["entscheidungsbaeume"] = json.loads((ordner / "baeume.json").read_text(encoding="utf-8"))
    sterne.to_parquet(ordner / "urteile.parquet", index=False)
    (ordner / "bericht.json").write_text(json.dumps(bericht, indent=1), encoding="utf-8")
    return bericht


def folgen(erfuellt: dict[str, bool | None]) -> dict:
    """Was ein Ergebnis für die App bedeutet (vor dem Training vereinbart). None = nicht ausreichend beurteilbar."""
    sperrt = [k for k in ("treffer_neun_aufgaben", "fehlalarme_vier_fragen", "stoerung_luecken", "stoerung_rauschen") if erfuellt[k] is not True]
    experimentell = ["Staub"] if erfuellt["roc_staubscheiben"] is not True else []
    return {"veroeffentlichen": not sperrt, "ursachen_suchen": sperrt, "experimentell": experimentell}


def staubscheiben(sterne: pd.DataFrame) -> dict:
    """Ordnet Argus bekannte Staubscheiben (Cotten & Song 2016) mit gemessenem WISE-Überschuss vor ähnlichen gewöhnlichen Sternen ein?"""
    from scanner import literatur
    ort = duckdb.sql("select source_id, any_value(ra) as ra, any_value(dec) as dec, any_value(pmra) as pmra, any_value(pmdec) as pmdec, any_value(ph_qual) as ph_qual "
                     "from read_parquet('daten/katalog_dr4/nah/*.parquet', union_by_name=true) group by 1").df()
    s = sterne.merge(ort, on="source_id", how="left", validate="one_to_one")
    flags = duckdb.sql("select source_id, flags as bits from read_parquet('daten/katalog_dr4/flags.parquet')").df().drop_duplicates("source_id")
    s = s.merge(flags, on="source_id", how="left")
    bit = s["bits"].fillna(0).astype(int).to_numpy()
    cs = pd.read_parquet("daten/spektren/cotten_song2016.parquet")
    i = np.unique(literatur.ordne_zu(s, cs, 2017.5))
    scheibe = np.zeros(len(s), dtype=bool)
    scheibe[i[i >= 0]] = True
    w3 = s["ph_qual"].fillna("").astype(str).str[2:3].isin(["A", "B", "C"]).to_numpy()
    ja = scheibe & ((bit & 33) > 0) & w3
    ausgeschlossen = {"bekannt_im_satz": int(scheibe.sum()), "ohne_wise_ueberschuss": int((scheibe & ((bit & 33) == 0)).sum()), "ohne_w3_messung": int((scheibe & ((bit & 33) > 0) & ~w3).sum())}
    if ja.sum() < MINDESTZAHL_ECHT:
        return {"anzahl": int(ja.sum()), "roc": None, "hinweis": "nicht ausreichend beurteilbar", **ausgeschlossen}
    k = kontrolle(s, ja, (bit == 0) & s["nss_typ"].isna().to_numpy() & ~scheibe & w3, je=200)
    f, von, bis = flaeche(s["Staub"].to_numpy()[ja], s["Staub"].to_numpy()[k])
    g = s["phot_g_mean_mag"].to_numpy()
    return {"anzahl": int(ja.sum()), "roc": f, "von": von, "bis": bis, **ausgeschlossen, "kontrollsterne": len(k),
            "kontrolle": "ähnliche Helligkeit und Farbe, W3 gemessen, kein Detektortreffer, keine Doppelsternbahn, keine bekannte Scheibe",
            "median_g": {"scheiben": float(np.median(g[ja])), "kontrolle": float(np.median(g[k]))}}


def pruefe_unbekannt(zeilen: np.ndarray, teil: np.ndarray, verwandt: np.ndarray) -> None:
    """Bricht ab, wenn das urteilende Netzpaar einen dieser Sterne oder einen seiner Verwandten gelernt hat."""
    for z in zeilen:
        if teil[z] >= ANZAHL:
            raise RuntimeError(f"Zeile {z} gehört zu keiner Sterngruppe")
        familie = np.flatnonzero(verwandt == verwandt[z])
        if np.isin(familie, lernzeilen(teil, teil[z])).any():
            raise RuntimeError(f"Zeile {z}: das Netzpaar kennt einen Verwandten")


def seltenheit_bestaetigen() -> dict:
    """Erkennt der fünfte Blick seltene Sterne, die über Helligkeitsschwankungen gefunden wurden? Nur mit Sternen, die bei der
    Auswahl des Verfahrens nicht benutzt wurden, und jeder beurteilt von einem Netzpaar, das ihn nicht kennt."""
    liste = json.loads(Path(__file__).with_name("seltene_sterne.json").read_text(encoding="utf-8"))
    nummer = pd.read_parquet(ORDNER / "sterne.parquet", columns=["source_id"])["source_id"].to_numpy()
    teil, verwandt = np.load(ORDNER / "teil.npy"), np.load(ORDNER / "gruppe.npy")
    pruefe_unbekannt(np.flatnonzero(np.isin(nummer, [x for k in liste["bestaetigung"].values() for x in k])), teil, verwandt)
    rang, stern = [], []
    for g in range(ANZAHL):
        rang.append(Gruppe(g, ZIEL).rang["team"]["Seltenheit"])
        stern.append(nummer[np.load(ZIEL / f"zeilen_g{g}.npy")])
    r, n = np.concatenate(rang), np.concatenate(stern)
    bekannt = np.isin(n, [x for satz in ("entwicklung", "bestaetigung") for k in liste[satz].values() for x in k])
    aus = {}
    for klasse, nummern in liste["bestaetigung"].items():
        ja = np.isin(n, nummern)
        f, von, bis = flaeche(r[ja], r[~bekannt]) if ja.any() else (None, None, None)
        aus[klasse] = {"anzahl": int(ja.sum()), "roc": f, "von": von, "bis": bis, "unter_den_seltensten_1_prozent": float((r[ja] <= 0.01).mean()) if ja.any() else None,
                       "beurteilbar": bool(ja.sum() >= MINDESTZAHL_ECHT)}
    aus["ziel_erreicht"] = bool(aus["CV"]["beurteilbar"] and aus["CV"]["roc"] >= ROC_SELTENHEIT)
    return aus


if __name__ == "__main__":
    if sys.argv[1] == "seltenheit":
        print(json.dumps(seltenheit_bestaetigen(), indent=1))
    elif sys.argv[1] in ("baeume", "einfrieren"):
        {"baeume": baeume, "einfrieren": einfrieren}[sys.argv[1]]()
    elif sys.argv[1] == "vorbereiten":
        vorbereiten(sys.argv[2])
    else:
        b = auswerten(sys.argv[2])
        print(json.dumps({k: b[k] for k in ("satz", "sterne", "kriterien", "mittel_neun", "vier_fragen", "fuenf_fragen", "beurteilbar", "echte_staubscheiben", "folgen")}, indent=1))
