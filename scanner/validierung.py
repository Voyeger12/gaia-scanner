"""Wie gut sind die Detektoren? Eingeschleuste Testfälle (Fachbegriff: "Injection-Recovery").

Idee: In ECHTE Sterne wird eine künstliche Auffälligkeit bekannter Stärke eingebaut – etwa ein
Infrarot-Überschuss von 0,5 mag. Dann laufen die Detektoren ganz normal. Der Anteil der wiedergefundenen
Testfälle zeigt, ab welcher Stärke ein Detektor zuverlässig anschlägt (Empfindlichkeit); die Trefferquote
OHNE Einschleusung ist die Grundrate, mit der er sowieso anschlägt (echte Fälle + Fehlalarme).

Arten (staerke):
  infrarot              W3 und W4 um 'staerke' mag heller (zusätzliche Wärmestrahlung, wie bei Abwärme)
  unsichtbare_begleiter RUWE auf 'staerke' gesetzt (Bahnbewegung um einen Begleiter)
  schnelllaeufer        zusätzliche Querbewegung von 'staerke' km/s in zufälliger Richtung
  hr_sonderlinge        'staerke' mag lichtschwächer bei gleicher Farbe (unter der Hauptreihe)

Eingebaut wird nur in Sterne, die der Detektor vorher NICHT gemeldet hat, und nur in wenige (Standard
0,2 %), damit die Vergleichsstatistik der Detektoren praktisch unverändert bleibt.
Reine Rechnung, kein Netzwerk.

Aufruf: python -m scanner.validierung [--sterne 300000] [--anzahl 500]   (liest den lokalen DR3-Katalog)
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path

import numpy as np
import pandas as pd

from . import detektoren, physik
from .physik import KMS_PRO_AE_PRO_JAHR

STANDARD_STAERKEN = {
    "infrarot": [0.1, 0.2, 0.3, 0.5, 0.75, 1.0, 1.5],
    "unsichtbare_begleiter": [1.2, 1.4, 1.6, 2.0, 3.0],
    "schnelllaeufer": [50, 100, 150, 200, 300, 400],
    "hr_sonderlinge": [0.5, 1.0, 1.5, 2.0, 3.0],
}
DETEKTOR_NAME = {"infrarot": "infrarot_ueberschuss", "unsichtbare_begleiter": "unsichtbare_begleiter",
                 "schnelllaeufer": "schnelllaeufer", "hr_sonderlinge": "hr_sonderlinge"}


def geeignet(roh: pd.DataFrame, art: str, konfig: dict) -> np.ndarray:
    """Wo lässt sich die Auffälligkeit sinnvoll einbauen? (Infrarot: nur saubere W3-Messungen)"""
    if art == "infrarot":
        k = konfig["infrarot"]
        return detektoren.wise_band_sauber(roh, "w3", list(k["erlaubte_qualitaet"])).to_numpy()
    if art == "schnelllaeufer":
        return (np.isfinite(roh["pmra"].to_numpy(float)) & np.isfinite(roh["distanz_pc"].to_numpy(float))
                & (roh["distanz_pc"].to_numpy(float) > 0))
    if art == "hr_sonderlinge":
        return np.isfinite(roh["phot_g_mean_mag"].to_numpy(float)) & np.isfinite(roh["bp_rp"].to_numpy(float))
    # Unsichtbarer Begleiter: Ein dunkler Begleiter verändert die Helligkeit nicht -> nur in Sterne einbauen,
    # die nicht schon über der Hauptreihe stehen (dort meldet der Detektor bewusst nichts, siehe [ruwe])
    grenze = float(konfig["ruwe"].get("heller_begleiter_mag") or 0)
    ok = np.isfinite(roh["ruwe"].to_numpy(float))
    if grenze:
        hell = (roh["abs_g"] if "abs_g" in roh.columns
                else physik.absolute_helligkeit(roh["phot_g_mean_mag"], 1000.0 / roh["distanz_pc"].to_numpy(float)))
        ok &= ~(physik.hoehe_ueber_hauptreihe(roh["bp_rp"], hell) < -grenze)
    return ok


def schleuse_ein(roh: pd.DataFrame, art: str, staerke: float, ziele: np.ndarray, seed: int = 0) -> pd.DataFrame:
    """Kopie von 'roh' mit eingebauter Auffälligkeit in den Zeilen 'ziele' (Positionen)."""
    df = roh.copy()
    rng = np.random.default_rng(seed)
    if art == "infrarot":
        for band in ("w3mpro", "w4mpro"):
            spalte = df.columns.get_loc(band)
            df.iloc[ziele, spalte] = df.iloc[ziele, spalte].to_numpy(float) - float(staerke)
    elif art == "unsichtbare_begleiter":
        df.iloc[ziele, df.columns.get_loc("ruwe")] = float(staerke)
    elif art == "schnelllaeufer":
        parallaxe = 1000.0 / df["distanz_pc"].to_numpy(float)[ziele]
        winkel = rng.uniform(0, 2 * np.pi, len(ziele))
        mas = float(staerke) * parallaxe / KMS_PRO_AE_PRO_JAHR          # km/s -> mas/Jahr bei dieser Entfernung
        for spalte, anteil in (("pmra", np.cos(winkel)), ("pmdec", np.sin(winkel))):
            i = df.columns.get_loc(spalte)
            df.iloc[ziele, i] = df.iloc[ziele, i].to_numpy(float) + mas * anteil
    elif art == "hr_sonderlinge":
        i = df.columns.get_loc("phot_g_mean_mag")
        df.iloc[ziele, i] = df.iloc[ziele, i].to_numpy(float) + float(staerke)
    else:
        raise ValueError(f"Unbekannte Art '{art}'")
    return df


def _treffer(roh: pd.DataFrame, art: str, konfig: dict, nullpunkt_mas: float) -> set[int]:
    daten = detektoren.bereite_vor(roh, konfig["hr_diagramm"], nullpunkt_mas)
    funktion, abschnitt = detektoren.DETEKTOREN[DETEKTOR_NAME[art]]
    return set(funktion(daten, konfig[abschnitt])["source_id"].astype("int64"))


def vermesse(roh: pd.DataFrame, konfig: dict, art: str, staerken=None, anzahl: int = 500, seed: int = 0,
             nullpunkt_mas: float = 0.0) -> dict:
    """Empfindlichkeit eines Detektors: Wiederfindungsquote je Stärke + Grundrate.

    Rückgabe: {"art", "grundrate", "geeignet", "stufen": [{"staerke", "eingeschleust", "gefunden", "quote"}],
               "einzeln": DataFrame (je Testfall: staerke, source_id, gefunden – für Aufschlüsselungen)}
    """
    roh = roh.reset_index(drop=True)
    vorher = _treffer(roh, art, konfig, nullpunkt_mas)
    ids = roh["source_id"].to_numpy(np.int64)
    kandidaten = np.flatnonzero(geeignet(roh, art, konfig) & ~np.isin(ids, list(vorher)))
    rng = np.random.default_rng(seed)
    stufen, einzeln = [], []
    for j, staerke in enumerate(staerken or STANDARD_STAERKEN[art]):
        ziele = rng.choice(kandidaten, size=min(anzahl, len(kandidaten)), replace=False)
        nachher = _treffer(schleuse_ein(roh, art, staerke, ziele, seed + j), art, konfig, nullpunkt_mas)
        gefunden = np.isin(ids[ziele], list(nachher))
        stufen.append({"staerke": float(staerke), "eingeschleust": int(len(ziele)), "gefunden": int(gefunden.sum()),
                       "quote": float(gefunden.mean()) if len(ziele) else float("nan")})
        einzeln.append(pd.DataFrame({"staerke": float(staerke), "zeile": ziele, "gefunden": gefunden}))
    return {"art": art, "grundrate": len(vorher) / max(len(roh), 1), "geeignet": int(len(kandidaten)),
            "stufen": stufen, "einzeln": pd.concat(einzeln, ignore_index=True) if einzeln else pd.DataFrame()}


def schwelle_50(stufen: list[dict]) -> float | None:
    """Stärke, ab der die Hälfte der Testfälle gefunden wird (linear interpoliert), None = nie erreicht."""
    for a, b in zip(stufen, stufen[1:]):
        if a["quote"] < 0.5 <= b["quote"]:
            return a["staerke"] + (0.5 - a["quote"]) / (b["quote"] - a["quote"]) * (b["staerke"] - a["staerke"])
    return stufen[0]["staerke"] if stufen and stufen[0]["quote"] >= 0.5 else None


def main() -> None:
    from .katalog import Katalog
    from .konfiguration import lade_konfiguration

    p = argparse.ArgumentParser(description="Empfindlichkeit der Detektoren mit eingeschleusten Testfällen messen")
    p.add_argument("--konfig", default="config.toml")
    p.add_argument("--katalog", default=None, help="Katalogordner (Standard: aus config.toml)")
    p.add_argument("--sterne", type=int, default=300_000, help="Stichprobe aus dem Katalog (feste Auswahl)")
    p.add_argument("--anzahl", type=int, default=500, help="Testfälle je Stärke")
    p.add_argument("--arten", nargs="*", default=list(STANDARD_STAERKEN))
    p.add_argument("--ziel", default="daten/validierung.json")
    a = p.parse_args()
    k = lade_konfiguration(a.konfig)
    kat = Katalog(a.katalog or k["galaxis"]["katalog_ordner"], k["galaxis"]["schichten"])
    roh = kat.daten_fuer_detektoren()
    roh = roh[~detektoren.ist_unzuverlaessig(roh, k["qualitaet"]["min_vertrauen"])]
    roh = roh.sort_values("zufall").head(a.sterne) if len(roh) > a.sterne else roh    # feste, gleichmäßige Stichprobe
    nullpunkt = float(k["abfrage"].get("parallaxe_nullpunkt_mas", 0.0))
    bericht = {"sterne": int(len(roh)), "anzahl_je_stufe": a.anzahl, "arten": {}}
    for art in a.arten:
        e = vermesse(roh, k, art, anzahl=a.anzahl, nullpunkt_mas=nullpunkt)
        bericht["arten"][art] = {"grundrate": e["grundrate"], "stufen": e["stufen"], "schwelle_50": schwelle_50(e["stufen"])}
        if art == "infrarot" and len(e["einzeln"]):
            # Aufschlüsselung nach W3-Qualität: Wie sehr hängt die Empfindlichkeit an der Messgüte?
            q = roh.reset_index(drop=True)["ph_qual"].str[2].to_numpy()[e["einzeln"]["zeile"].to_numpy()]
            tab = e["einzeln"].assign(w3q=q).groupby(["staerke", "w3q"])["gefunden"].mean().unstack()
            bericht["arten"][art]["nach_w3_qualitaet"] = {str(s): {str(k2): float(v) for k2, v in zeile.items()}
                                                          for s, zeile in tab.iterrows()}
        print(f"\n{art}: Grundrate {100 * e['grundrate']:.2f} %, 50 %-Schwelle {schwelle_50(e['stufen'])}")
        for s in e["stufen"]:
            print(f"   Stärke {s['staerke']:>6}: {s['gefunden']:4d}/{s['eingeschleust']} = {100 * s['quote']:5.1f} %")
    Path(a.ziel).parent.mkdir(parents=True, exist_ok=True)
    Path(a.ziel).write_text(json.dumps(bericht, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"\nGespeichert: {a.ziel}")


if __name__ == "__main__":
    main()
