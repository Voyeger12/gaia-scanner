"""Nachprüfung der Vorbehalte zu Argus 1.0 (Regeln standen vorher fest, siehe Bericht zur Schlussprüfung). Kein Training.

.venv:    python -m argus.nachpruefung bauen HOLDOUT-ORDNER     Aufgaben aus Entwicklungssternen, einmal wie bisher, einmal stimmig
.venv-ki: python -m argus.nachpruefung bewerten                 nur das Netzpaar der Gruppe 3, das diese Sterne nicht kennt
.venv:    python -m argus.nachpruefung auswerten                Unterschied an denselben Sternen mit 95-%-Bereich
.venv:    python -m argus.nachpruefung bereich                  95-%-Bereich der mittleren Trefferquote der Schlussprüfung

"Stimmig" heißt: Ein schwächerer Stern ist auch ungenauer gemessen. Wie viel ungenauer, steht im Katalog selbst.
"""

import json
import sys
from pathlib import Path

import numpy as np

A1, ZIEL = Path("daten/argus1"), Path("daten/argus1_nachpruefung")
GRUPPE, ANZAHL = 3, 20_000
FAKTOREN = (0.5, 0.8, 1.25, 2.0)          # Prüfung B: nur die Messschärfe der Parallaxe ändern
DUNKEL = (0.2, 0.5, 1.0)


def kurve(x: np.ndarray, y: np.ndarray, breite: float = 0.25, mindestens: int = 50) -> tuple[np.ndarray, np.ndarray]:
    """Median von y in Streifen von x (nur Streifen mit genug Sternen)."""
    ok = np.isfinite(x) & np.isfinite(y)
    k = np.floor(x[ok] / breite).astype(int)
    paare = [((i + 0.5) * breite, np.median(y[ok][k == i])) for i in np.unique(k) if (k == i).sum() >= mindestens]
    return np.array([a for a, _ in paare]), np.array([b for _, b in paare])


def verschiebung(kurven: tuple[np.ndarray, np.ndarray], x: np.ndarray, um: float) -> np.ndarray:
    """So viel ändert sich der übliche Wert, wenn x um diesen Betrag wächst. Der Stern behält seinen Abstand vom Üblichen."""
    return np.interp(x + um, *kurven) - np.interp(x, *kurven)


def rollen(ordner: Path):
    """Entwicklungs- und Eichsterne der Gruppe 3. Bricht ab, wenn ein Stern des gesperrten Research-Holdouts dabei wäre."""
    import hashlib

    import pandas as pd
    stand = json.loads((ordner / "holdout.json").read_text(encoding="utf-8"))["sha256_ergebnis"]
    for n in ("holdout.parquet", "rollen.parquet"):
        if hashlib.sha256((ordner / n).read_bytes()).hexdigest() != stand[n]:
            raise SystemExit(f"{n} wurde verändert")
    d = pd.read_parquet(A1 / "sterne.parquet")
    d["zeile"] = np.arange(len(d))
    r = pd.read_parquet(ordner / "rollen.parquet", columns=["source_id", "rolle"])
    d = d.merge(r[r["rolle"].isin(["entwicklung", "eichung"])], on="source_id", validate="one_to_one")
    gesperrt = pd.read_parquet(ordner / "holdout.parquet", columns=["source_id"])["source_id"]
    if d["source_id"].isin(gesperrt).any() or not (d["teil"] == GRUPPE).all():
        raise SystemExit("Ein gesperrter oder fremder Stern ist dabei")
    return d


def stimmig_dunkler(df, mag: float, alle, rng, rauschen: bool):
    """Um mag schwächer, mit passender Messschärfe von G und Parallaxe. rauschen: dazu BP/RP ungenauer und alle Werte entsprechend verrauscht."""
    from argus.pruefaufgaben import heller
    aus = heller(df, ["phot_g_mean_mag", "abs_g"], -mag)
    g = df["phot_g_mean_mag"].to_numpy(float)
    ag = alle["phot_g_mean_mag"].to_numpy(float)
    d_g = verschiebung(kurve(ag, np.log10(alle["phot_g_mean_flux_over_error"])), g, mag)
    d_plx = verschiebung(kurve(ag, np.log10(alle["parallax"] / alle["parallax_over_error"])), g, mag)   # Parallaxenfehler bei dieser Helligkeit
    aus["phot_g_mean_flux_over_error"] = df["phot_g_mean_flux_over_error"] * 10 ** d_g
    aus["parallax_over_error"] = df["parallax_over_error"] / 10 ** d_plx
    if rauschen:
        farbe, afarbe = df["bp_rp"].to_numpy(float), alle["bp_rp"].to_numpy(float)
        zusatz = np.zeros(len(df))
        for band in ("bp", "rp"):
            s, neu = f"phot_{band}_mean_flux_over_error", np.zeros(len(df))
            for unten, oben in ((-9, 1), (1, 1.8), (1.8, 2.8), (2.8, 99)):   # rote Sterne sind in BP viel schwächer als in G
                hier = (farbe >= unten) & (farbe < oben)
                da = (afarbe >= unten) & (afarbe < oben)
                neu[hier] = verschiebung(kurve(ag[da], np.log10(alle[s].to_numpy(float)[da])), g[hier], mag)
            aus[s] = df[s] * 10 ** neu
            alt_f, neu_f = 1.0857 / df[s].to_numpy(float), 1.0857 / aus[s].to_numpy(float)
            zusatz += np.maximum(neu_f ** 2 - alt_f ** 2, 0)
        aus["bp_rp"] = df["bp_rp"] + np.sqrt(zusatz) * rng.normal(size=len(df))
        # Die Parallaxe streut stärker: das ändert Entfernung, absolute Helligkeit und Tempo gemeinsam
        rel = np.sqrt(np.maximum(1 / aus["parallax_over_error"].to_numpy(float) ** 2 - 1 / df["parallax_over_error"].to_numpy(float) ** 2, 0))
        faktor = np.clip(1 + rel * rng.normal(size=len(df)), 0.3, None)
        aus["abs_g"] = aus["abs_g"] + 5 * np.log10(faktor)
        aus["v_tan_kms"] = aus["v_tan_kms"] / faktor
    return aus


def stimmig_heller(df, baender: list[str], mag: float, alle):
    """Heller im Infrarot, mit den kleineren Messfehlern, die so helle Quellen üblicherweise haben (W2 hat im Katalog keinen Fehler)."""
    from argus.pruefaufgaben import heller
    aus = heller(df, baender, mag)
    for b in baender:
        if f"{b}_error" in alle:
            k = kurve(alle[b].to_numpy(float), np.log10(alle[f"{b}_error"].to_numpy(float)))
            aus[f"{b}_error"] = df[f"{b}_error"] * 10 ** verschiebung(k, df[b].to_numpy(float), -mag)
    return aus


def bauen(ordner: Path) -> None:
    from argus.aufteilung import EINGABE
    from argus.merkmale import berechne, messfehler
    from argus.pruefaufgaben import grundsterne, sonderfaelle
    alle = rollen(ordner)
    df = alle[alle["rolle"] == "entwicklung"].reset_index(drop=True)
    w3, nah_i = grundsterne(df)
    staub, nah, rng = df.iloc[w3].reset_index(drop=True), df.iloc[nah_i].reset_index(drop=True), np.random.default_rng(20261217)
    ZIEL.mkdir(exist_ok=True)
    saetze = {f"alt_{n}": t for n, t in sonderfaelle(df).items()}
    tabellen = {f"schaerfe_dunkel_{m}": stimmig_dunkler(nah, m, alle, rng, False) for m in DUNKEL}
    tabellen |= {f"voll_dunkel_{m}": stimmig_dunkler(nah, m, alle, rng, True) for m in DUNKEL}
    tabellen |= {f"schaerfe_staub_{m}": stimmig_heller(staub, ["w3mpro", "w4mpro"], m, alle) for m in (0.5, 1.0, 2.0)}
    tabellen |= {f"schaerfe_wise_{m}": stimmig_heller(nah, ["w1mpro", "w2mpro", "w3mpro", "w4mpro"], m, alle) for m in (0.2, 0.5)}
    tabellen["normal"] = nah
    tabellen |= {f"parallaxe_{f}": nah.assign(parallax_over_error=nah["parallax_over_error"] * f) for f in FAKTOREN}
    tabellen |= {f"nur_g_{m}": nah.assign(phot_g_mean_mag=nah["phot_g_mean_mag"] + m, **{b: nah[b] + m for b in ("j_m", "h_m", "ks_m", "w1mpro", "w2mpro", "w3mpro", "w4mpro")}) for m in (0.2, 0.5, 1.0)}
    # Prüfung C: Messschärfe zwischen Sternen fast gleicher Helligkeit tauschen (in der Reihe nach G mit dem 25. Nachbarn)
    reihe = np.argsort(nah["phot_g_mean_mag"].to_numpy())
    partner = np.empty(len(nah), dtype=int)
    partner[reihe] = np.roll(reihe, 25)
    tabellen["getauscht"] = nah.assign(**{s: nah[s].to_numpy()[partner] for s in ("phot_g_mean_flux_over_error", "parallax_over_error")})
    saetze |= {n: (berechne(t), messfehler(t)) for n, t in tabellen.items()}
    for n, (m, f) in saetze.items():
        np.save(ZIEL / f"m_{n}.npy", m[:, :len(EINGABE)])
        np.save(ZIEL / f"f_{n}.npy", f)
    noch_da = {str(m): (tabellen[f"schaerfe_dunkel_{m}"]["parallax_over_error"] > 10).to_numpy() for m in DUNKEL}
    np.savez(ZIEL / "grund.npz", staub=staub["gruppe"].to_numpy(), nah=nah["gruppe"].to_numpy(), eich_zeilen=alle.loc[alle["rolle"] == "eichung", "zeile"].to_numpy(),
             g=nah["phot_g_mean_mag"].to_numpy(), **{f"noch_{m}": v for m, v in noch_da.items()})
    print(len(df), "Entwicklungssterne,", int((alle["rolle"] == "eichung").sum()), "Eichsterne,", len(saetze), "Sätze")
    for m in DUNKEL:
        t = tabellen[f"schaerfe_dunkel_{m}"]
        print(f"  {m} mag dunkler: Messschärfe G x {np.median(t['phot_g_mean_flux_over_error'] / nah['phot_g_mean_flux_over_error']):.3f}, Parallaxe x "
              f"{np.median(t['parallax_over_error'] / nah['parallax_over_error']):.3f}; bliebe im Katalog (Parallaxe/Fehler > 10): {noch_da[str(m)].mean():.1%}")


def bewerten() -> None:
    import os
    os.environ["ARGUS_ORDNER"] = str(A1)
    import torch

    from argus import endgueltig as E
    from argus import training as T
    from argus.netz import quantil
    geraet = T.groesste_karte()
    netze = [E.lade(GRUPPE, nr, geraet) for nr in range(2)]
    team, daten = [n for n, _ in netze], netze[0][1]
    h_mitte, z = daten.breite[0], 0                         # abs_g ist das erste Merkmal; seine eigene Prüfgruppe ist die erste
    for datei in sorted(ZIEL.glob("m_*.npy")):
        n = datei.stem[2:]
        sterne = daten.genormt(np.load(datei), np.load(ZIEL / f"f_{n}.npy"))
        for mass, w in T.bewerte(team, *sterne).items():
            if mass != "fehler":
                np.save(ZIEL / f"p_{n}_{mass}.npy", w)
        if n == "normal" or n.startswith(("parallaxe_", "nur_g_")):
            gr, mitten = T.gruppen(geraet)[:1], []
            with torch.no_grad():
                for i in range(0, len(sterne[0]), 8192):
                    t, d, u = (s[i:i + 8192] for s in sterne)
                    einzeln = [netz(t, d, gr.expand(len(t), -1), u) for netz in team]
                    gewicht, mitte, breite = (torch.cat(k, -1)[:, z:z + 1] for k in zip(*einzeln))
                    mitten.append(quantil(0.5, gewicht - np.log(2), mitte, breite)[:, 0].cpu())
            np.save(ZIEL / f"vorhersage_{n}.npy", torch.cat(mitten).numpy() * h_mitte + daten.mitte[0])
        print(n, flush=True)


def ziehe(gruppe: np.ndarray, werte: np.ndarray, anzahl: int = 2000) -> np.ndarray:
    """95-%-Bereich eines Mittels; gezogen werden ganze Verwandtschaften."""
    _, g = np.unique(gruppe, return_inverse=True)
    n, s = np.bincount(g), np.bincount(g, werte)
    rng = np.random.default_rng(17)
    return np.quantile([(w @ s) / (w @ n) for w in (rng.poisson(1, len(n)) for _ in range(anzahl))], [0.025, 0.975])


def auswerten() -> dict:
    from argus.schluss import BUDGET, NEUN, geloest
    from argus.vergleich import seltenheit
    grund = np.load(ZIEL / "grund.npz")
    zeilen = np.load(A1 / f"zeilen_g{GRUPPE}.npy")
    auswahl = np.isin(zeilen, grund["eich_zeilen"])
    eich = [np.load(A1 / f"p_g{GRUPPE}_team_{m}.npy")[auswahl] for m in ("wahrsch", "abstand")]

    def fragen(werte: list[np.ndarray], selbst: bool) -> dict[str, np.ndarray]:
        r = seltenheit(werte[:1], eich[:1], selbst)
        return r | {"Staub": seltenheit(werte, eich, selbst)["Staub"]}
    grenze = {f: np.quantile(r, BUDGET, method="lower") for f, r in fragen(eich, True).items()}

    def ja(n: str) -> dict[str, np.ndarray]:
        return {f: r <= grenze[f] for f, r in fragen([np.load(ZIEL / f"p_{n}_{m}.npy") for m in ("wahrsch", "abstand")], False).items()}
    aus: dict = {"eichsterne": int(auswahl.sum()), "aufgaben": {}, "grenze_pp": 2.0}
    alt = {n: ja(f"alt_{n}") for n in NEUN}
    for n in NEUN:
        g = grund["staub" if n.startswith("staub") else "nah"]
        eintrag = {"wie_bisher": 100 * float(geloest(n, alt[n]).mean()), "anzahl": len(g)}
        for art in ("schaerfe", "voll"):
            if (ZIEL / f"p_{art}_{n}_wahrsch.npy").exists():
                neu = ja(f"{art}_{n}")
                for name, a, b in (("", geloest(n, alt[n]), geloest(n, neu)), ("_nur_licht", alt[n]["Licht"], neu["Licht"])):
                    if name and not n.startswith("dunkel"):
                        continue
                    d = 100 * (b.astype(float) - a.astype(float))
                    von, bis = ziehe(g, d)
                    eintrag[art + name] = {"treffer": 100 * float(b.mean()), "vorher": 100 * float(a.mean()), "aenderung": float(d.mean()), "von": float(von), "bis": float(bis)}
                if n.startswith("dunkel") and art == "schaerfe":
                    da = grund[f"noch_{n.split('_')[1]}"]
                    eintrag["nur_moegliche_sterne"] = {"anzahl": int(da.sum()), "vorher": 100 * float(geloest(n, alt[n])[da].mean()), "stimmig": 100 * float(geloest(n, neu)[da].mean())}
        aus["aufgaben"][n] = eintrag
    for art in ("schaerfe", "voll"):
        aus[f"mittel_neun_{art}"] = float(np.mean([e.get(art, e.get("schaerfe", {})).get("treffer", e["wie_bisher"]) for e in aus["aufgaben"].values()]))
    aus["mittel_neun_wie_bisher"] = float(np.mean([e["wie_bisher"] for e in aus["aufgaben"].values()]))
    v0 = np.load(ZIEL / "vorhersage_normal.npy")
    aus["umweg_parallaxe"] = {}
    for f in FAKTOREN:
        d = np.load(ZIEL / f"vorhersage_parallaxe_{f}.npy") - v0
        aus["umweg_parallaxe"][str(f)] = {"erwartet_bei_voller_nutzung": 5 * float(np.log10(f)), "median": float(np.median(d)), "anteil": float(np.median(d) / (5 * np.log10(f))),
                                          "anteil_16_84": [float(x) for x in np.sort(np.quantile(d / (5 * np.log10(f)), [0.16, 0.84]))]}
    aus["umweg_helligkeit"] = {str(m): {"median": float(np.median(d := np.load(ZIEL / f"vorhersage_nur_g_{m}.npy") - v0)), "anteil": float(np.median(d) / m)} for m in (0.2, 0.5, 1.0)}
    vier = lambda n: np.any(list(ja(n).values()), 0)  # noqa: E731
    a, b = vier("normal"), vier("getauscht")
    von, bis = ziehe(grund["nah"], 100 * (b.astype(float) - a.astype(float)))
    aus["getauscht"] = {"meldungen_normal": 100 * float(a.mean()), "meldungen_getauscht": 100 * float(b.mean()), "von": float(von), "bis": float(bis)}
    (ZIEL / "ergebnis.json").write_text(json.dumps(aus, indent=1), encoding="utf-8")
    return aus


def bereich() -> dict:
    """Schwankung der mittleren Trefferquote durch die Auswahl der Sterne, aus den gespeicherten Urteilen der Schlussprüfung.

    Derselbe Stern kommt in mehreren Aufgaben vor. Deshalb werden ganze Verwandtschaften über alle neun Aufgaben gemeinsam gezogen."""
    import pandas as pd

    from argus import schluss as S
    ordner = A1 / "schluss"
    verwandt = pd.read_parquet(ordner / "sterne.parquet", columns=["gruppe"])["gruppe"].to_numpy()
    _, v = np.unique(verwandt, return_inverse=True)
    urteil, gruppen = np.load(ordner / "urteilsgruppe.npy"), [S.Gruppe(g, ordner) for g in range(5)]
    n, k = np.zeros((9, v.max() + 1)), np.zeros((9, v.max() + 1))
    for i, name in enumerate(S.NEUN):
        basis = np.load(ordner / f"basis_{name}.npy")
        ja = np.zeros(len(basis), dtype=bool)
        for g in gruppen:
            mein = urteil[basis] == g.g
            ja[mein] = S.geloest(name, g.urteile(name, None)[1])
        n[i], k[i] = np.bincount(v[basis], minlength=n.shape[1]), np.bincount(v[basis], ja, minlength=n.shape[1])
    rng = np.random.default_rng(17)
    ohne = [i for i, name in enumerate(S.NEUN) if not name.startswith("dunkel")]
    quoten = np.array([(k @ w) / (n @ w) for w in (rng.poisson(1, n.shape[1]).astype(float) for _ in range(2000))])
    echt = k.sum(1) / n.sum(1)
    return {name: {"wert": 100 * float(echt[z].mean()), "von": 100 * float(np.quantile(quoten[:, z].mean(1), 0.025)), "bis": 100 * float(np.quantile(quoten[:, z].mean(1), 0.975))}
            for name, z in (("alle_neun", list(range(9))), ("ohne_verdunkelung", ohne))}


if __name__ == "__main__":
    was = sys.argv[1]
    if was == "bauen":
        bauen(Path(sys.argv[2]))
    elif was == "bewerten":
        bewerten()
    else:
        print(json.dumps({"auswerten": auswerten, "bereich": bereich}[was](), indent=1))
