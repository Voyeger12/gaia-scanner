"""Stellt Lern-, Eich- und Prüfsterne bereit und baut künstliche Sonderfälle ein (python -m argus.pruefaufgaben [Lernsterne]).

Läuft in der normalen Umgebung (.venv). Das Ergebnis sind einfache .npy-Dateien, die auch die KI-Umgebung lesen kann.
Zwei getrennte Prüfungen: "probe" zum Entwickeln, "schluss" erst für das Endergebnis. Sonst wählte man das Rezept aus,
das zufällig zu den Prüfsternen passt.
"""

import glob
import json
import os
import sys
from pathlib import Path

import duckdb
import numpy as np
import pandas as pd

from argus.merkmale import BEWERTET, GRUPPEN, MERKMALE, PAARE, SPALTEN, berechne, messfehler
from scanner.extinktion import koeffizienten

# Versuche mit anderen Merkmalen bekommen einen eigenen Ordner (Umgebungsvariable ARGUS_ORDNER)
ORDNER = Path(os.environ.get("ARGUS_ORDNER", "daten/argus"))
STAND = Path("daten/argus/sterne.parquet")   # eingefrorener Katalogstand: Der Download läuft sonst unter der Studie weiter
SAMEN = 20261216
# Die Sternnummer entscheidet, wozu ein Stern dient (Los 0 bis 999)
LOSE = {"eichen": "los < 70", "probe": "los between 70 and 139", "schluss": "los between 140 and 209", "lernen": "los >= 210"}
ANZAHL_FAELLE = 20_000
WISE = ["w1mpro", "w2mpro", "w3mpro", "w4mpro"]
# Wie stark Staub in der Sichtlinie jedes Band schwächt, A_Band/A_V: Wang & Chen (2019, Tab. 3), W4 nach Xue et al. (2016)
A_JE_AV = {"j_m": 0.243, "h_m": 0.131, "ks_m": 0.078, "w1mpro": 0.039, "w2mpro": 0.026, "w3mpro": 0.040, "w4mpro": 0.028}
AV_JE_E = 2.8   # A_V je Einheit E der Staubkarte (Edenhofer et al. 2024, Abschn. 7)


def heller(df: pd.DataFrame, baender: list[str], mag: float) -> pd.DataFrame:
    """Die Sterne leuchten in diesen Bändern um mag Größenklassen heller (negativ = schwächer)."""
    aus = df.copy()
    for b in baender:
        aus[b] = aus[b] - mag
    return aus


def vertauscht(tabelle: np.ndarray, rng: np.random.Generator) -> np.ndarray:
    """Je Stern stammt EIN gemessener Wert von einem zufälligen anderen Stern."""
    aus = tabelle.copy()
    for i in range(len(aus)):
        j = rng.choice(np.flatnonzero(np.isfinite(tabelle[i, :len(BEWERTET)])))
        spender = np.flatnonzero(np.isfinite(tabelle[:, j]))
        aus[i, j] = tabelle[rng.choice(spender), j]
    return aus


def schreibe_plan() -> None:
    """Merkmale, Gruppen und Paare als Nummern für die KI-Umgebung (dort gibt es kein pandas)."""
    nr = MERKMALE.index
    plan = {"merkmale": MERKMALE, "bewertet": len(BEWERTET), "gruppen": [[nr(m) for m in g] for g in GRUPPEN],
            "paare": [[g, nr(m)] for g, m in PAARE]}
    (ORDNER / "plan.json").write_text(json.dumps(plan), encoding="utf-8")


def friere_ein() -> None:
    dateien = sorted(glob.glob("daten/katalog_dr4/nah/*.parquet"))
    duckdb.sql(f"copy (select {', '.join(SPALTEN)}, hash(source_id + {SAMEN}) as h, h % 1000 as los "
               f"from read_parquet({dateien!r}, union_by_name=true) order by h) to '{STAND.as_posix()}' (format parquet)")


def grundsterne(normal: pd.DataFrame) -> tuple[np.ndarray, np.ndarray]:
    """Welche Zeilen zu Sonderfällen werden: (Staub: gutes W3, alle übrigen: gutes Ks, W1 und W2)."""
    guete = normal["ph_qual"].fillna("").astype(str)
    return (np.flatnonzero(guete.str[2:3].isin(["A", "B"]))[:ANZAHL_FAELLE],
            np.flatnonzero(normal["ks_m"].notna() & (guete.str[:2] == "AA"))[:ANZAHL_FAELLE])


def sonderfaelle(normal: pd.DataFrame) -> dict[str, tuple[np.ndarray, np.ndarray]]:
    """Künstlich veränderte Sterne: Name -> (Merkmale, Messfehler)."""
    w3, nah = (normal.iloc[i] for i in grundsterne(normal))
    neu = {f"staub_{m}": heller(w3, ["w3mpro", "w4mpro"], m) for m in (0.5, 1.0, 2.0)}
    neu |= {f"wise_{m}": heller(nah, ["w1mpro", "w2mpro", "w3mpro", "w4mpro"], m) for m in (0.2, 0.5)}
    # Verdunkelt im sichtbaren Licht, Infrarot unverändert (so wirkte eine teilweise Hülle)
    neu |= {f"dunkel_{m}": heller(nah, ["phot_g_mean_mag", "abs_g"], -m) for m in (0.2, 0.5, 1.0)}
    aus = {n: (berechne(t), messfehler(t)) for n, t in neu.items()}
    aus["vertauscht"] = (vertauscht(berechne(nah), np.random.default_rng(SAMEN)), messfehler(nah))
    return aus


def staubvorhang(df: pd.DataFrame, a_v: float) -> pd.DataFrame:
    """Staub zwischen uns und dem Stern: schwächer UND röter, nach der gemessenen Extinktionskurve."""
    aus, e = df.copy(), a_v / AV_JE_E
    a_g, roetung = (k * e for k in koeffizienten(df["bp_rp"].to_numpy(float), e))
    aus["phot_g_mean_mag"], aus["abs_g"], aus["bp_rp"] = df["phot_g_mean_mag"] + a_g, df["abs_g"] + a_g, df["bp_rp"] + roetung
    for band, a in A_JE_AV.items():
        aus[band] = df[band] + a * a_v
    return aus


def moeglicher_nachbar(nah: pd.DataFrame, rng: np.random.Generator) -> pd.DataFrame:
    """Ein fremder Stern in 3 bis 8 Bogensekunden, der im WISE-Bild mit dem Stern verschmilzt. 2MASS und Gaia trennen beide.

    Sein Licht verschiebt auch den Schwerpunkt. Nur Fälle bis 1,5 Bogensekunden: darüber ordnet der Scanner die WISE-Quelle
    dem Stern nicht mehr zu (config.toml, ir_max_abstand_bogensek), solche Sterne gibt es im Katalog nicht. Findet sich kein
    möglicher Nachbar, bleibt der Stern unverändert."""
    aus, n = nah.copy(), len(nah)
    abstand, wahl = rng.uniform(3, 8, n), np.full(n, -1)
    w1 = 10 ** (-0.4 * nah["w1mpro"].to_numpy(float))
    anteil = np.zeros(n)
    for _ in range(200):   # so lange andere Sterne ziehen, bis einer physikalisch möglich ist
        offen = np.flatnonzero(wahl < 0)
        kandidat = rng.integers(0, n, len(offen))
        f = w1[kandidat] / (w1[kandidat] + w1[offen])
        gut = (f * abstand[offen] < 1.4) & (f > 0.02)
        wahl[offen[gut]], anteil[offen[gut]] = kandidat[gut], f[gut]
    ja = wahl >= 0
    for band in WISE:
        a, b = nah[band].to_numpy(float), nah[band].to_numpy(float)[wahl]
        aus[band] = np.where(ja & np.isfinite(b), -2.5 * np.log10(10 ** (-0.4 * a) + 10 ** (-0.4 * b)), a)
    versatz = nah["wise_abstand"].to_numpy(float)
    return aus.assign(ir_nachbar_abstand=np.where(ja, abstand, nah["ir_nachbar_abstand"]), wise_abstand=np.where(ja, np.hypot(versatz, anteil * abstand), versatz))


def zusatzfaelle(normal: pd.DataFrame) -> dict[str, tuple[np.ndarray, np.ndarray]]:
    """Weitere Auffälligkeiten ("echt_") und getrennt davon Messprobleme ("stoerung_"), bei denen NICHTS anschlagen soll."""
    rng = np.random.default_rng(SAMEN + 1)
    nah = normal.iloc[grundsterne(normal)[1]]
    stern, optisch = ["j_m", "h_m", "ks_m", "w1mpro", "w2mpro"], ["phot_g_mean_mag", "abs_g"]
    neu = {"echt_tempo_3fach": nah.assign(v_tan_kms=nah["v_tan_kms"] * 3),
           # Teilweise Hülle: Sternlicht überall 0,3 mag schwächer, dafür 1 mag mehr Wärmestrahlung
           "echt_huelle": heller(heller(nah, [*optisch, *stern], -0.3), ["w3mpro", "w4mpro"], 1.0),
           # Gleiche Farben, aber 1 mag zu schwach für seine Entfernung
           "echt_zu_schwach_1.0": heller(nah, [*optisch, *stern, "w3mpro", "w4mpro"], -1.0),
           "echt_staubvorhang_av1": staubvorhang(nah, 1.0)}
    aus = {n: (berechne(t), messfehler(t)) for n, t in neu.items()}

    x, f = berechne(nah), messfehler(nah)
    luecken = x.copy()
    luecken[:, :len(BEWERTET)][rng.random((len(x), len(BEWERTET))) < 0.3] = np.nan
    aus["stoerung_luecken"] = (luecken, f)
    # Doppelter Messfehler: der Wert streut zusätzlich um Wurzel(2² − 1²) Fehler, und der genannte Fehler ist doppelt so groß
    verrauscht = x.copy()
    verrauscht[:, :len(BEWERTET)] += (np.sqrt(3) * f * rng.normal(size=f.shape)).astype(np.float32)
    aus["stoerung_rauschen"] = (verrauscht, 2 * f)
    # Ein fremder Stern steht 5 Bogensekunden daneben, und sein WISE-Licht ist mit in der Messung
    fremd, licht = nah.iloc[rng.permutation(len(nah))], nah.copy()
    for band in WISE:
        a, b = nah[band].to_numpy(float), fremd[band].to_numpy(float)
        licht[band] = np.where(np.isfinite(b), -2.5 * np.log10(10 ** (-0.4 * a) + 10 ** (-0.4 * b)), a)
    licht = licht.assign(ir_nachbar_abstand=5.0, wise_mates=1.0)
    aus["stoerung_nachbar"] = (berechne(licht), messfehler(licht))
    licht = moeglicher_nachbar(nah, np.random.default_rng(SAMEN + 2))
    aus["stoerung_nachbar_moeglich"] = (berechne(licht), messfehler(licht))
    return aus


def main() -> None:
    ORDNER.mkdir(parents=True, exist_ok=True)
    schreibe_plan()
    if not STAND.exists():
        friere_ein()
    for name, bedingung in LOSE.items():
        grenze = f" limit {int(sys.argv[1])}" if name == "lernen" and len(sys.argv) > 1 else ""
        df = duckdb.sql(f"select * from '{STAND.as_posix()}' where {bedingung} order by h{grenze}").df()
        assert df["source_id"].is_unique
        dateien = {name: (berechne(df), messfehler(df))}
        if name in ("probe", "schluss"):
            dateien |= {f"{name}_{n}": t for n, t in sonderfaelle(df).items()} | {f"plus-{name}_{n}": t for n, t in zusatzfaelle(df).items()}
        for n, (merkmale, fehler) in dateien.items():
            np.save(ORDNER / f"m_{n}.npy", merkmale)
            np.save(ORDNER / f"f_{n}.npy", fehler)
        print(name, len(df), {n: len(t) for n, (t, _) in dateien.items() if n != name})


if __name__ == "__main__":
    main()
