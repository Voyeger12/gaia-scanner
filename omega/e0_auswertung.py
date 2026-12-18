"""Auswertung von E0.1, E0.2, E1 (15.2) und den Ausgangswerten der Fähigkeiten F1, F5, F7 für Argus 1.0 (python -m omega.e0_auswertung).

Alles auf Entwicklungssternen der Gruppe 3, Meldegrenzen aus den Eichsternen der Gruppe 3, bewertet vom Netzpaar der Gruppe 3.
Bereiche: 95 %, gezogen werden ganze Verwandtschaften (argus/nachpruefung.py, ziehe).
"""

from __future__ import annotations

import json
from pathlib import Path

import numpy as np

from argus import merkmale as M
from argus.nachpruefung import ziehe
from argus.pruefaufgaben import grundsterne
from argus.schluss import NEUN, geloest
from omega import bewertung as B
from omega import faehigkeiten as F
from omega.datentor import Datentor
from omega.e0 import GRUPPE, KONTROLLE, ORDNER, PAAR_VERSAETZE, PAARFAELLE, entwicklungssterne

WER = ("a", "b", "team")
BUDGETS = (0.0001, 0.0003, 0.001, 0.003, 0.01)      # vorab festgelegt: logarithmisch gleichmäßig um 0,1 %


def _p(name: str, wer: str, mass: str, ordner: Path = ORDNER) -> np.ndarray:
    return np.load(ordner / f"p_{name}_{wer}_{mass}.npy")


def _roh(name: str, wer: str) -> dict[str, np.ndarray]:
    aus = {m: _p(name, wer, m) for m in ("wahrsch", "abstand", "nll")}
    if wer == "team":
        aus["kette"] = _p(name, wer, "kette")
    return aus


def kontrolle(tor: Datentor) -> dict:
    """S0 neu gerechnet gegen die gespeicherten Ausgaben von Argus 1.0 (dieselben Sterne, andere Stapel)."""
    pos = np.load(ORDNER / "positionen_entwicklung.npy")[:KONTROLLE]
    aus = {}
    for wer in WER:
        for mass in ("wahrsch", "abstand"):
            alt = tor.lade_gruppenwerte(f"argus1/p_g{GRUPPE}_{wer}_{mass}.npy", GRUPPE, pos)
            neu = _p("kontrolle", wer, mass)
            da = np.isfinite(alt) | np.isfinite(neu)
            aus[f"{wer}_{mass}"] = {"bitgleich_anteil": float(np.mean((alt == neu) | (np.isnan(alt) & np.isnan(neu)))),
                                    "nan_gleich": bool(np.array_equal(np.isnan(alt), np.isnan(neu))),
                                    "max_abweichung": float(np.nanmax(np.abs(alt - neu)[da])), "median_wert": float(np.nanmedian(alt))}
    return aus


def e0_1_paare(tor: Datentor, budget: float = 0.001) -> dict:
    """E0.1 über die Netzpaare der Gruppen 0 bis 3: Trefferquote der neun Aufgaben je Netz, Differenz a − b je Paar.

    Gruppen 0 bis 2: Trainingssterne der eigenen Gruppe ohne Explorationsprobe, Grenzen aus der Eichhälfte (omega/e0.py,
    vorbereiten_gruppe). Gruppe 3: Entwicklung, Grenzen aus der Eichung. Die Paare überschneiden sich in ihren Lernsternen
    (jedes lernt aus drei der vier übrigen Gruppen), die Differenzen sind darum nicht ganz unabhängig (Plan 14)."""
    from omega.e0 import ordner_gruppe
    aus: dict = {"budget": budget, "je_paar": {}}
    for g in range(GRUPPE + 1):
        ordner = ordner_gruppe(g)
        if not (ordner / "p_vertauscht_team_wahrsch.npy").exists():
            continue
        if g == GRUPPE:
            pos_eich, rolle = np.load(ordner / "positionen_eichung.npy"), "entwicklung"
            df, _ = entwicklungssterne(tor, [s for s in M.SPALTEN if s != "source_id"])
        else:
            pos_eich, rolle = np.load(ordner / "positionen_eichung.npy"), "training"
            z = np.load(ordner / "zeilen_aufgaben.npy")
            nummern = tor._zeilen_nummer[z]
            df = tor.lade(nummern, [s for s in M.SPALTEN if s != "source_id"], "eingabe").set_index("source_id").loc[nummern].reset_index()
        eich = {w: [tor.lade_gruppenwerte(f"argus1/p_g{g}_{w}_{m}.npy", g, pos_eich) for m in ("wahrsch", "abstand")] for w in WER}
        eich_r = {w: B.s0_raenge(eich[w], eich[w], True) for w in WER}
        grenze = {w: B.grenzen(eich_r[w], budget) for w in WER}
        je_budget: dict = {str(b_): {w: [] for w in WER} for b_ in BUDGETS}
        verwandt = tor.rollen.set_index("source_id").loc[df["source_id"], "gruppe"].to_numpy()
        staub_i, nah_i = grundsterne(df)
        je_stern: dict[str, list[np.ndarray]] = {w: [] for w in WER}
        gruppen_je_stern = []
        treffer = {}
        for n in NEUN:
            ja = {}
            for w in WER:
                r = B.s0_raenge([np.load(ordner / f"p_{n}_{w}_{m}.npy") for m in ("wahrsch", "abstand")], eich[w])
                ja[w] = geloest(n, B.gemeldet(r, grenze[w])).astype(float)
                for b_ in BUDGETS:
                    je_budget[str(b_)][w].append(100 * float(geloest(n, B.gemeldet(r, B.grenzen(eich_r[w], b_))).mean()))
                je_stern[w].append(ja[w] / len(NEUN))
            gruppen_je_stern.append(verwandt[staub_i if n.startswith("staub") else nah_i])
            treffer[n] = {w: 100 * float(ja[w].mean()) for w in WER}
        g_all = np.concatenate(gruppen_je_stern)
        a, b, t = (np.concatenate(je_stern[w]) for w in WER)
        # Mittel über die neun Aufgaben je Stern-Aufgabe-Paar; gezogen werden ganze Verwandtschaften über alle Aufgaben
        aus["je_paar"][g] = {"rolle": rolle, "eichsterne": int(len(pos_eich)), "aufgabensterne_je_aufgabe": int(len(nah_i)),
                             "mittel_neun": {w: float(np.mean([treffer[n][w] for n in NEUN])) for w in WER},
                             "a_minus_b": 100 * len(NEUN) * float((a - b).mean()), "a_minus_b_bereich": [100 * len(NEUN) * float(x) for x in ziehe(g_all, a - b)],
                             "treffer": treffer, "mittel_je_budget": {b_: {w: float(np.mean(v)) for w, v in x.items()} for b_, x in je_budget.items()}}
    paare = aus["je_paar"]
    if len(paare) >= 2:
        d = np.array([p["a_minus_b"] for p in paare.values()])
        einzel = np.array([[p["mittel_neun"]["a"], p["mittel_neun"]["b"]] for p in paare.values()])
        team = np.array([p["mittel_neun"]["team"] for p in paare.values()])
        # Streuung zwischen zwei Netzen gleichen Rezepts: Var(a − b) = 2 σ²; geschätzt aus den Differenzen der Paare
        sigma_netz = float(np.sqrt(np.mean(d ** 2) / 2))
        aus["zusammen"] = {"paare": len(paare), "differenzen_a_minus_b": d.tolist(), "sigma_einzelnetz_punkte": sigma_netz,
                           "sigma_paar_punkte_geschaetzt": sigma_netz / np.sqrt(2),
                           "streuung_der_paarmittel_punkte": float(np.std(team, ddof=1)), "mittel_einzelnetze": float(einzel.mean()),
                           "mittel_paare": float(team.mean()),
                           "noetige_laeufe_je_variante": {f"{d_} Punkte": int(np.ceil(2 * ((1.96 + 0.8416) * sigma_netz / d_) ** 2)) for d_ in (1, 2, 3)}}
    if len(paare) >= 2:
        massstab: dict = {}
        for name, budgets in (("treffer_0.1%", ("0.001",)), ("treffer_1%", ("0.01",)), ("treffer_budgets", tuple(str(b_) for b_ in BUDGETS))):
            werte = {g: {w: float(np.mean([p["mittel_je_budget"][b_][w] for b_ in budgets])) for w in WER} for g, p in paare.items()}
            d = np.array([v["a"] - v["b"] for v in werte.values()])
            signal = np.array([v["team"] - (v["a"] + v["b"]) / 2 for v in werte.values()])
            sigma = float(np.sqrt(np.mean(d ** 2) / 2))
            massstab[name] = {"je_paar": werte, "sigma_einzelnetz_punkte": sigma, "paar_besser_als_einzel_in": int((signal > 0).sum()),
                              "paar_minus_einzel_mittel": float(signal.mean()), "signal_durch_sigma": float(signal.mean() / sigma),
                              "laeufe_fuer_2_punkte": int(np.ceil(2 * ((1.96 + 0.8416) * sigma / 2) ** 2)),
                              "laeufe_fuer_1_punkt": int(np.ceil(2 * ((1.96 + 0.8416) * sigma / 1) ** 2))}
        aus["massstab_ueber_paare"] = massstab
    return aus


def main() -> dict:
    tor = Datentor()
    df, _ = entwicklungssterne(tor, [s for s in M.SPALTEN if s != "source_id"] + ["ra", "dec", "pmra", "pmdec"])
    verwandt = tor.rollen.set_index("source_id").loc[df["source_id"], "gruppe"].to_numpy()
    staub_i, nah_i = grundsterne(df)
    stern_der_aufgabe = {n: (staub_i if n.startswith("staub") else nah_i) for n in NEUN}
    ergebnis: dict = {"kontrolle": kontrolle(tor), "e0_1_paare": e0_1_paare(tor)}

    eich = {w: _roh("eichung", w) for w in WER}
    eich_r = {w: B.s0_raenge([eich[w]["wahrsch"], eich[w]["abstand"]], [eich[w]["wahrsch"], eich[w]["abstand"]], True) for w in WER}
    grenzen = {w: {b: B.grenzen(eich_r[w], b) for b in BUDGETS} for w in WER}

    # ---------------------------------------------------------------- neun Aufgaben je Netz und Budget (S0)
    treffer: dict = {w: {} for w in WER}
    geloest_je: dict = {w: {} for w in WER}
    for w in WER:
        for n in NEUN:
            r = B.s0_raenge([_p(n, w, "wahrsch"), _p(n, w, "abstand")], [eich[w]["wahrsch"], eich[w]["abstand"]])
            geloest_je[w][n] = {b: geloest(n, B.gemeldet(r, grenzen[w][b])) for b in BUDGETS}
            treffer[w][n] = {str(b): float(v.mean()) for b, v in geloest_je[w][n].items()}
    ergebnis["treffer_neun"] = treffer

    # ---------------------------------------------------------------- E0.1 Schwankung: Netz a gegen b, Paar gegen Einzelnetz
    e01: dict = {}
    for n in NEUN:
        g = verwandt[stern_der_aufgabe[n]]
        a, b, t = (geloest_je[w][n][0.001].astype(float) for w in WER)
        e01[n] = {"a_minus_b": 100 * float((a - b).mean()), "a_minus_b_bereich": [100 * float(x) for x in ziehe(g, a - b)],
                  "team_minus_einzel": 100 * float((t - (a + b) / 2).mean()), "team_minus_einzel_bereich": [100 * float(x) for x in ziehe(g, t - (a + b) / 2)]}
    mittel = {w: 100 * float(np.mean([treffer[w][n]["0.001"] for n in NEUN])) for w in WER}
    e01["mittel_neun"] = mittel
    ergebnis["e0_1"] = e01

    # ---------------------------------------------------------------- E0.2 Kandidaten für das Hauptmaß
    def mass_treffer(w: str, budget: float | None) -> float:
        bs = BUDGETS if budget is None else (budget,)
        return float(np.mean([geloest_je[w][n][b].mean() for n in NEUN for b in bs]))

    entw = {w: _roh("entwicklung", w) for w in WER}
    einzeln = [k for k, (g, _) in enumerate(M.PAARE) if g < len(M.BEWERTET)]       # jede Prüfgruppe mit einem einzigen Merkmal
    from scanner import literatur
    import pandas as pd
    cotten = pd.read_parquet(tor.datei("spektren/cotten_song2016.parquet"))
    i = literatur.ordne_zu(df, cotten, 2017.5)
    scheibe = np.zeros(len(df), bool)
    scheibe[i[i >= 0]] = True
    w3 = df["ph_qual"].fillna("").astype(str).str[2:3].isin(["A", "B", "C"]).to_numpy()
    from sklearn.metrics import roc_auc_score
    kandidaten: dict = {}
    for w in WER:
        r = B.s0_raenge([entw[w]["wahrsch"], entw[w]["abstand"]], [eich[w]["wahrsch"], eich[w]["abstand"]])
        kandidaten[w] = {"treffer_0.1%": mass_treffer(w, 0.001), "treffer_1%": mass_treffer(w, 0.01), "treffer_budgets": mass_treffer(w, None),
                         "nll_mittel": float(np.nanmean(np.nanmean(entw[w]["nll"][:, einzeln], 0))),
                         "roc_staubscheiben": float(roc_auc_score(scheibe[w3], -r["Staub"][w3])) if scheibe[w3].any() else None}
    # Schwankung jedes Maßes durch die Auswahl der Sterne (Paar): Ziehen ganzer Verwandtschaften
    rng = np.random.default_rng(17)

    def gezogen(werte_je_stern: np.ndarray, sterne: np.ndarray, anzahl: int = 300) -> float:
        _, g = np.unique(verwandt[sterne], return_inverse=True)
        n, s = np.bincount(g), np.bincount(g, werte_je_stern)
        return float(np.std([(wt @ s) / (wt @ n) for wt in (rng.poisson(1, len(n)) for _ in range(anzahl))]))

    sd = {"treffer_0.1%": np.mean([gezogen(geloest_je["team"][n][0.001].astype(float), stern_der_aufgabe[n]) for n in NEUN]) / np.sqrt(len(NEUN)),
          "nll_mittel": gezogen(np.nan_to_num(np.nanmean(entw["team"]["nll"][:, einzeln], 1)), np.arange(len(df)))}
    e02: dict = {"werte": kandidaten, "staubscheiben_mit_w3": int(scheibe[w3].sum()), "budgets": BUDGETS}
    for mass_name in ("treffer_0.1%", "treffer_1%", "treffer_budgets", "nll_mittel", "roc_staubscheiben"):
        werte = {w: kandidaten[w][mass_name] for w in WER}
        if any(v is None for v in werte.values()):
            continue
        besser = -1 if mass_name == "nll_mittel" else 1
        signal = besser * (werte["team"] - (werte["a"] + werte["b"]) / 2)
        e02.setdefault("bekannter_unterschied", {})[mass_name] = {
            "team_minus_einzel": signal, "netz_a_minus_b": werte["a"] - werte["b"],
            "ordnet_richtig": bool(signal > 0), "signal_durch_netzschwankung": float(signal / max(abs(werte["a"] - werte["b"]) / np.sqrt(2), 1e-12)),
            "signal_durch_sternschwankung": float(signal / sd[mass_name]) if mass_name in sd else None}
    ergebnis["e0_2"] = e02

    # ---------------------------------------------------------------- S1 (negative Log-Likelihood) auf denselben Aufgaben
    eich_s1 = B.raenge(eich["team"], eich["team"], True, {"score": "S1"})
    g_s1 = B.grenzen(eich_s1)
    ergebnis["s1_treffer_neun"] = {n: float(geloest(n, B.gemeldet(B.raenge(_roh(n, "team"), eich["team"], stellung={"score": "S1"}), g_s1)).mean())
                                   for n in NEUN}
    ergebnis["s1_mittel_neun"] = 100 * float(np.mean(list(ergebnis["s1_treffer_neun"].values())))

    # ---------------------------------------------------------------- F1: den vertauschten Wert finden
    nah = df.iloc[nah_i]
    original = M.berechne(nah)[:, :len(M.BEWERTET)]
    vert = np.load(ORDNER / "m_vertauscht.npy")[:, :len(M.BEWERTET)]
    anders = ~((vert == original) | (np.isnan(vert) & np.isnan(original)))
    eindeutig = anders.sum(1) == 1
    f1: dict = {}
    for w in WER:
        auff = _p("vertauscht", w, "wahrsch")[:, :len(M.BEWERTET)]
        f1[w] = F.f1_platz(auff[eindeutig], np.argmax(anders[eindeutig], 1))
    f1["sterne_mit_genau_einem_geaenderten_wert"] = int(eindeutig.sum())
    ergebnis["f1"] = f1

    # ---------------------------------------------------------------- F7: Verdunkelung, Messschärfe festgehalten gegen stimmig
    f7 = {}
    for m in ("0.2", "0.5", "1.0"):
        eintrag: dict = {}
        for art, satz in (("wie_argus1", f"dunkel_{m}"), ("stimmig", f"stimmig_schaerfe_dunkel_{m}"), ("stimmig_voll", f"stimmig_voll_dunkel_{m}")):
            if not (ORDNER / f"p_{satz}_team_wahrsch.npy").exists():
                continue
            r = B.s0_raenge([_p(satz, "team", "wahrsch"), _p(satz, "team", "abstand")], [eich["team"]["wahrsch"], eich["team"]["abstand"]])
            ja = B.gemeldet(r, grenzen["team"][0.001])
            g = verwandt[nah_i]
            eintrag[art] = {"aufgabe": 100 * float(geloest(f"dunkel_{m}", ja).mean()), "licht": 100 * float(ja["Licht"].mean()),
                            "licht_bereich": [100 * float(x) for x in ziehe(g, ja["Licht"].astype(float))],
                            "licht_logit": float(F.logit(ja["Licht"].mean()))}
        f7[m] = eintrag
    ergebnis["f7"] = f7

    # ---------------------------------------------------------------- F5 und E1 15.2: gemeinsame Anomalie, Kettenregel
    eich_s2 = B.s2_raenge(eich["team"]["kette"], eich["team"]["kette"], True)
    g_s2 = {k: float(np.nanquantile(v, 0.001, method="lower")) for k, v in eich_s2.items()}
    f5 = {}
    if (ORDNER / "p_paar_basis_team_wahrsch.npy").exists():
        basis = _roh("paar_basis", "team")
        for name in PAARFAELLE:
            for art in [f"{a}_{v}" for v in PAAR_VERSAETZE[name] for a in ("gegen", "gleich")]:
                if not (ORDNER / f"p_paar_{name}_{art}_team_wahrsch.npy").exists():
                    continue
                roh = _roh(f"paar_{name}_{art}", "team")
                paar: dict = {}
                for score, (r_fall, r_basis, grenze) in {
                        "S0_infrarot": (B.raenge(roh, eich["team"])["Infrarot"], B.raenge(basis, eich["team"])["Infrarot"], grenzen["team"][0.001]["Infrarot"]),
                        "S2_paar": (B.s2_raenge(roh["kette"], eich["team"]["kette"])[name], B.s2_raenge(basis["kette"], eich["team"]["kette"])[name], g_s2[name])}.items():
                    da = np.isfinite(r_fall) & np.isfinite(r_basis)
                    y = np.r_[np.ones(da.sum()), np.zeros(da.sum())]
                    paar[score] = {"roc": float(roc_auc_score(y, -np.r_[r_fall[da], r_basis[da]])), "gemeldet": float((r_fall[da] <= grenze).mean()),
                                      "gemeldet_ohne_eingriff": float((r_basis[da] <= grenze).mean()), "sterne": int(da.sum())}
                # wie klein ist die Abweichung je Merkmal? Abstand in halben 68-%-Spannen bei Einzelverdeckung
                a, b = (M.BEWERTET.index({"w1mpro": "g_w1", "w2mpro": "g_w2", "j_m": "g_j", "h_m": "g_h"}[s]) for s in PAARFAELLE[name])
                paar["abstand_median_einzeln"] = [float(np.nanmedian(roh["abstand"][:, a])), float(np.nanmedian(roh["abstand"][:, b]))]
                f5[f"{name}_{art}"] = paar
    ergebnis["f5"] = f5
    if (ORDNER / "p_entwicklung_team_kette_rueck.npy").exists():
        hin, rueck = entw["team"]["kette"], np.load(ORDNER / "p_entwicklung_team_kette_rueck.npy")
        from scipy.stats import spearmanr
        e15: dict = {}
        for k, name in enumerate(B.KETTEN):
            da = np.isfinite(hin[:, k]) & np.isfinite(rueck[:, k])
            d = hin[da, k] - rueck[da, k]
            e15[name] = {"sterne": int(da.sum()), "spearman_reihenfolge": float(spearmanr(hin[da, k], rueck[da, k])[0]),
                         "differenz_median_nat": float(np.median(d)), "differenz_68_nat": [float(x) for x in np.quantile(d, [0.16, 0.84])],
                         "kette_streuung_68_nat": [float(x) for x in np.quantile(hin[da, k], [0.16, 0.84])]}
        ergebnis["e1_kettenregel"] = e15
    (ORDNER / "ergebnis.json").write_text(json.dumps(ergebnis, indent=1, ensure_ascii=False), encoding="utf-8")
    return ergebnis


if __name__ == "__main__":
    print(json.dumps(main(), indent=1, ensure_ascii=False))
