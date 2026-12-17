"""Die einmalige Schlussprüfung von Argus 1.0. Regeln: PRUEFPLAN.md, Grenzwerte: KRITERIEN hier; beides steht vor dem Training fest.

python -m argus.schluss vorbereiten ersatz     (Probe mit Sternen aus den Sterngruppen, ohne Schlusssterne)
python -m argus.schluss vorbereiten schluss    (erst nach Freigabe)
.venv-ki: python -m argus.endgueltig schluss SATZ
python -m argus.schluss auswerten SATZ
python -m argus.schluss seltenheit             (Bestätigung des fünften Blicks, getrennt von der Schlussprüfung)
"""

import json
import os
import sys
from pathlib import Path

import duckdb
import numpy as np
import pandas as pd

from argus.aufteilung import EINGABE, ORDNER, streuzahl
from argus.aufteilung_pruefen import ANZAHL, SCHLUSS
from argus.echte_sterne import flaeche, kontrolle
from argus.merkmale import FRAGEN
from argus.messlage import MINDESTENS, messlage
from argus.pruefaufgaben import grundsterne, sonderfaelle, zusatzfaelle
from argus.vergleich import ZUSTAENDIG, seltenheit

ZIEL = ORDNER / "probe" if os.environ.get("ARGUS_PROBE") else ORDNER
ROC_SELTENHEIT = 0.90      # Ziel für den fünften Blick; verfehlt er es, heißt er in der App "experimentell"
BUDGET = 0.001             # je Frage, auch für die fünfte
WEITER = 0.05              # so viele Sterne gehen im mehrstufigen Verfahren zum zweiten Netz
MINDESTZAHL_ECHT = 30      # weniger echte Vergleichsobjekte: "nicht ausreichend beurteilbar"
# Verbindliche Grenzen (Duncan und Lexy, 17.12.2026). "min": mindestens, "max": höchstens
KRITERIEN = {"treffer_neun_aufgaben": ("min", 0.60), "fehlalarme_vier_fragen": ("max", 0.005), "stoerung_luecken": ("max", 0.015),
             "stoerung_rauschen": ("max", 0.015), "roc_staubscheiben": ("min", 0.95)}
NEUN = ["dunkel_0.2", "dunkel_0.5", "dunkel_1.0", "staub_0.5", "staub_1.0", "staub_2.0", "vertauscht", "wise_0.2", "wise_0.5"]


def vorbereiten(satz: str) -> None:
    ordner = ZIEL / satz
    if (ordner / "urteilsgruppe.npy").exists():
        raise SystemExit(f"{satz} ist schon vorbereitet.")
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
        self.eich = {w: [lies(w, "wahrsch"), lies(w, "abstand")] for w in ("a", "team")}
        zeilen = np.load(ZIEL / f"zeilen_g{g}.npy")
        self.klasse = messlage(np.load(ORDNER / "m_alle.npy", mmap_mode="r")[zeilen])
        self.einsam = [np.load(ZIEL / f"einsam_g{g}{n}.npy") for n in "ab"]
        self.rang = {w: self.fragen(w, self.eich[w], True) for w in ("a", "team")}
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

    def urteile(self, name: str, klasse: np.ndarray | None) -> tuple[dict[str, np.ndarray], dict[str, np.ndarray], dict[str, np.ndarray]]:
        """(Rang je Frage, gemeldet vom Team, gemeldet im mehrstufigen Verfahren)."""
        r = {w: self.fragen(w, [np.load(self.ordner / f"p_{name}_g{self.g}_{w}_{m}.npy") for m in ("wahrsch", "abstand")], False) for w in ("a", "team")}
        if klasse is not None:
            s = [rang_gegen(np.load(self.ordner / f"einsam_g{self.g}{n}.npy"), klasse, e, self.klasse, False) for n, e in zip("ab", self.einsam)]
            r["a"]["Seltenheit"], r["team"]["Seltenheit"] = s[0], np.sqrt(s[0] * s[1])
        weiter = np.min(list(r["a"].values()), 0) <= self.tor
        return r["team"], {f: x <= self.grenze[f] for f, x in r["team"].items()}, {f: weiter & (x <= self.grenze_stufen[f]) for f, x in r["team"].items()}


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
    sterne, urteil = pd.read_parquet(ordner / "sterne.parquet"), np.load(ordner / "urteilsgruppe.npy")
    gruppen = [Gruppe(g, ordner) for g in range(ANZAHL)]
    vier, verwandt = list(FRAGEN), sterne["gruppe"].to_numpy()
    bericht: dict = {"satz": satz, "sterne": len(sterne), "je_frage": {}, "aufgaben": {}, "mehrstufig": {}}
    klassen = messlage(np.load(ordner / "m_sterne.npy"))
    for name in sorted(p.stem[2:] for p in ordner.glob("m_*.npy")):
        basis = np.load(ordner / f"basis_{name}.npy")
        rang, team, stufen = ({f: np.zeros(len(basis), dtype=t) for f in [*vier, "Seltenheit"]} for t in (float, bool, bool))
        for g in gruppen:
            mein = urteil[basis] == g.g
            for ziel, quelle in zip((rang, team, stufen), g.urteile(name, klassen[basis][mein] if name == "sterne" else None)):
                for f, x in quelle.items():
                    ziel[f][mein] = x
        frage = next((f for kuerzel, f in ZUSTAENDIG.items() if name.startswith(kuerzel)), "insgesamt")
        def zaehle(ja: dict[str, np.ndarray]) -> np.ndarray:
            return np.any([ja[f] for f in vier], 0) if frage == "insgesamt" else ja[frage]
        if name == "sterne":
            for f in [*vier, "Seltenheit"]:
                bericht["je_frage"][f] = anteil(team[f], verwandt)
                bericht["je_frage"][f]["je_sterngruppe"] = [float(team[f][urteil == g].mean()) for g in range(ANZAHL)]
            bericht["vier_fragen"], bericht["fuenf_fragen"] = anteil(np.any([team[f] for f in vier], 0), verwandt), anteil(np.any(list(team.values()), 0), verwandt)
            bericht["mehrstufig"]["fuenf_fragen"] = anteil(np.any(list(stufen.values()), 0), verwandt)
            for f, r in rang.items():
                sterne[f], sterne[f"{f}_ja"] = r, team[f]
        else:
            bericht["aufgaben"][name], bericht["mehrstufig"][name] = anteil(zaehle(team), verwandt[basis]), anteil(zaehle(stufen), verwandt[basis])
    bericht["echte_staubscheiben"] = staubscheiben(sterne)
    mittel = {w: float(np.mean([q[n]["wert"] for n in NEUN])) for w, q in (("team", bericht["aufgaben"]), ("mehrstufig", bericht["mehrstufig"]))}
    gemessen = {"treffer_neun_aufgaben": mittel["team"], "fehlalarme_vier_fragen": bericht["vier_fragen"]["wert"],
                "stoerung_luecken": bericht["aufgaben"]["stoerung_luecken"]["wert"], "stoerung_rauschen": bericht["aufgaben"]["stoerung_rauschen"]["wert"],
                "roc_staubscheiben": bericht["echte_staubscheiben"]["roc"]}
    bericht["mittel_neun"] = mittel
    bericht["kriterien"] = {k: {"gemessen": gemessen[k], "grenze": g, "art": art, "erfuellt": None if gemessen[k] is None else bool(gemessen[k] >= g if art == "min" else gemessen[k] <= g)}
                            for k, (art, g) in KRITERIEN.items()}
    sterne.to_parquet(ordner / "urteile.parquet", index=False)
    (ordner / "bericht.json").write_text(json.dumps(bericht, indent=1), encoding="utf-8")
    return bericht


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
    if ja.sum() < MINDESTZAHL_ECHT:
        return {"anzahl": int(ja.sum()), "roc": None, "hinweis": "nicht ausreichend beurteilbar"}
    k = kontrolle(s, ja, (bit == 0) & s["nss_typ"].isna().to_numpy() & ~scheibe & w3, je=200)
    f, von, bis = flaeche(s["Staub"].to_numpy()[ja], s["Staub"].to_numpy()[k])
    return {"anzahl": int(ja.sum()), "kontrollsterne": len(k), "roc": f, "von": von, "bis": bis}


def seltenheit_bestaetigen() -> dict:
    """Erkennt der fünfte Blick seltene Sterne, die über Helligkeitsschwankungen gefunden wurden? Nur mit Sternen, die bei der
    Auswahl des Verfahrens nicht benutzt wurden, und jeder beurteilt von einem Netzpaar, das ihn nicht kennt."""
    liste = json.loads(Path(__file__).with_name("seltene_sterne.json").read_text(encoding="utf-8"))
    nummer = pd.read_parquet(ORDNER / "sterne.parquet", columns=["source_id"])["source_id"].to_numpy()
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
    elif sys.argv[1] == "vorbereiten":
        vorbereiten(sys.argv[2])
    else:
        b = auswerten(sys.argv[2])
        print(json.dumps({k: b[k] for k in ("satz", "sterne", "kriterien", "mittel_neun", "vier_fragen", "fuenf_fragen", "echte_staubscheiben")}, indent=1))
