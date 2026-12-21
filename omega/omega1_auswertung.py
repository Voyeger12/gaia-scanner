"""Ω1 Grundlinie: wissenschaftliche Auswertung (.venv: python -m omega.omega1_auswertung). Nur Entwicklungssterne der Gruppe 3.

Festgelegt vor der Auswertung (Freigabe Ω1, 21.12.2026):
  Hauptmaß    Trefferquote der neun Aufgaben bei 1 % Meldequote (Grenzen je Lauf aus seinen eigenen Eichsternen).
  Nebenmaß    dasselbe bei 0,1 % Meldequote (verpflichtend berichtet).
  Skala       logarithmierte Chance (Hauptskala), ergänzt durch Prozentpunkte.
  Schwelle    0,28 Prozentpunkte als vorläufiger praktischer Referenzwert. Die Versuchszahl ist auf einen nachweisbaren Unterschied
              von 0,5 Punkten ausgelegt. Statistische Nachweisbarkeit und praktische Relevanz werden getrennt berichtet.
  Urteil      „besser“/„schlechter“ nur, wenn der 95-%-Bereich die Null nicht enthält; „gleichwertig“ nur, wenn er ganz innerhalb
              ±0,28 Punkten liegt; alles andere ist „unklar“ (unklar ist NICHT gleichwertig).
  Vergleich   jeder Arm gegen E0.5 (Rezept von Argus 1.0, 8 Läufe).

Unsicherheit eines Unterschieds: Streuung zwischen Läufen (Läufe je Arm unabhängig) und Auswahl der Sterne (dieselben Sterne in
allen Armen; gezogen werden ganze Verwandtschaften, gepaart). Beide werden addiert (quadratisch); das ist vorsichtig, weil das
Ziehen der Sterne auf laufgemittelten Werten einen Teil der Laufstreuung noch einmal enthält.

Dazu je Arm: F1 (vertauschter Wert), F7 (Verdunkelung stimmig gegen Messschärfe festgehalten), F5 (gemeinsame Anomalie, S0),
Leckproben (Rauschen DR4/DR3, Eingriffe Tempo ×3, Schärfe ×2, G +0,2 mag), Releaseverschiebung, Aufwand.
"""

from __future__ import annotations

import json
from pathlib import Path

import numpy as np
import pandas as pd

from argus import merkmale as M
from argus.pruefaufgaben import grundsterne
from argus.schluss import NEUN, geloest
from omega import bewertung as B
from omega import faehigkeiten as F
from omega.datentor import Datentor
from omega.e0 import ORDNER as E0
from omega.e0 import PAARFAELLE, entwicklungssterne
from omega.leckproben import ORDNER as LECK
from omega.omega1_daten import ARME, ORDNER

MASSE = {"hauptmass_1%": 0.01, "nebenmass_0.1%": 0.001}
SCHWELLE, NACHWEIS = 0.28, 0.5
ZIEHUNGEN = 1000


def laeufe(arm: str) -> list[Path]:
    return sorted((ORDNER / "arme" / arm / "laeufe").glob("lauf*/fertig.json"), key=lambda p: int(p.parent.name[4:]))


def _p(lauf: Path, satz: str) -> list[np.ndarray]:
    return [np.load(lauf / f"p_{satz}_{m}.npy") for m in ("wahrsch", "abstand")]


def geloest_je_lauf(lauf: Path) -> dict[str, dict[str, np.ndarray]]:
    """Je Maß und Aufgabe: gelöst ja/nein je Aufgabenstern."""
    eich = _p(lauf, "eichung")
    eich_r = B.s0_raenge(eich, eich, True)
    grenze = {mass: B.grenzen(eich_r, b) for mass, b in MASSE.items()}
    aus: dict[str, dict[str, np.ndarray]] = {mass: {} for mass in MASSE}
    for n in NEUN:
        r = B.s0_raenge(_p(lauf, n), eich)
        for mass in MASSE:
            aus[mass][n] = geloest(n, B.gemeldet(r, grenze[mass]))
    return aus


def _ziehgewichte(gruppen: np.ndarray, rng: np.random.Generator) -> tuple[np.ndarray, list[np.ndarray]]:
    g = np.unique(gruppen, return_inverse=True)[1]
    anzahl = int(np.max(g)) + 1
    return g, [np.asarray(rng.poisson(1, anzahl)) for _ in range(ZIEHUNGEN)]


def vergleich(a: dict, ref: dict, verwandt: dict[str, np.ndarray], mass: str) -> dict:
    """Unterschied Arm − Referenz in Prozentpunkten und auf der Logit-Skala, mit 95-%-Bereich und Urteil."""
    pa, pr = np.array(a["mittel_je_lauf"][mass]), np.array(ref["mittel_je_lauf"][mass])
    d = float(pa.mean() - pr.mean())
    se_lauf = float(np.sqrt(pa.var(ddof=1) / len(pa) + pr.var(ddof=1) / len(pr))) if len(pa) > 1 and len(pr) > 1 else float("nan")
    # Sterne: je Aufgabe Differenz der laufgemittelten Lösungsquote je Stern; ganze Verwandtschaften gepaart gezogen
    rng = np.random.default_rng(23)
    ziehung = np.zeros(ZIEHUNGEN)
    for n in NEUN:
        diff = a["je_stern"][mass][n] - ref["je_stern"][mass][n]
        g, gewichte = _ziehgewichte(verwandt[n], rng)
        n_g, s_g = np.bincount(g), np.bincount(g, diff)
        ziehung += np.array([(w @ s_g) / (w @ n_g) for w in gewichte])
    ziehung = 100 * ziehung / len(NEUN)
    se_sterne = float(ziehung.std())
    se = float(np.hypot(se_lauf, se_sterne))
    bereich = [d - 1.96 * se, d + 1.96 * se]
    p = (pa.mean() + pr.mean()) / 200
    d_logit = float(F.logit(pa.mean() / 100) - F.logit(pr.mean() / 100))
    se_logit = se / 100 / (p * (1 - p))
    # Relevanz gesichert nur, wenn der ganze Bereich jenseits der Schwelle liegt; sonst „möglich“ (Schätzwert jenseits) oder „nicht“
    if bereich[0] > 0:
        urteil = "besser, " + ("praktisch relevant (gesichert)" if bereich[0] >= SCHWELLE else
                               "Relevanz möglich, nicht gesichert" if d >= SCHWELLE else "unter der Relevanzschwelle")
    elif bereich[1] < 0:
        urteil = "schlechter, " + ("praktisch relevant (gesichert)" if bereich[1] <= -SCHWELLE else
                                   "Relevanz möglich, nicht gesichert" if d <= -SCHWELLE else "unter der Relevanzschwelle")
    elif -SCHWELLE < bereich[0] and bereich[1] < SCHWELLE:
        urteil = "gleichwertig innerhalb ±0,28 Punkten"
    else:
        urteil = "unklar"
    return {"unterschied_punkte": d, "bereich_95_punkte": bereich, "se_laeufe": se_lauf, "se_sterne": se_sterne,
            "unterschied_logit": d_logit, "bereich_95_logit": [d_logit - 1.96 * se_logit, d_logit + 1.96 * se_logit],
            "nachweisbar_80_prozent_punkte": 2.8 * se, "urteil": urteil}


def _mag(lauf: Path, satz: str) -> np.ndarray:
    norm = json.loads((lauf / "fertig.json").read_text(encoding="utf-8"))["norm"]
    j = norm["merkmale"].index("abs_g")
    return norm["mitte"][j] + norm["breite"][j] * np.load(lauf / f"p_{satz}_mitte_absg.npy")


def leckproben(lauf: Path) -> dict:
    """Wie omega/leckproben.py (auswerten), für ein Einzelnetz; dazu die G-Eingriffsprobe."""
    w = pd.read_parquet(LECK / "rausch_werte.parquet")
    d_pred = _mag(lauf, "rausch_dr4") - _mag(lauf, "rausch_dr3")
    d_g = (w["g4"] - w["g3"]).to_numpy()
    d_entf = 5 * np.log10((1000 / w["d4"]) / (1000 / w["d3"])).to_numpy()
    m4, m3 = np.load(LECK / "m_rausch_dr4.npy"), np.load(LECK / "m_rausch_dr3.npy")
    gleiche = (np.isfinite(m4) == np.isfinite(m3)).all(1)
    aus: dict = {}
    for name, auswahl in (("rausch_alle", np.ones(len(d_pred), bool)), ("rausch_gleiche_luecken", gleiche)):
        da = auswahl & np.isfinite(d_pred) & np.isfinite(d_g) & np.isfinite(d_entf)
        beta = np.linalg.lstsq(np.c_[np.ones(da.sum()), d_g[da], d_entf[da]], d_pred[da], rcond=None)[0]
        aus[name] = {"anteil_g": float(beta[1]), "anteil_entfernung": float(beta[2]), "paare": int(da.sum()),
                     "releaseverschiebung_median_mag": float(np.median(d_pred[da])),
                     "releaseverschiebung_16_84_mag": [float(v) for v in np.quantile(d_pred[da], [0.16, 0.84])]}
    basis = _mag(lauf, "eingriff_basis")
    for satz, voll in (("eingriff_tempo_3", -5 * np.log10(3)), ("eingriff_schaerfe_2", 5 * np.log10(2)), ("eingriff_g_0.2", 0.2)):
        d = _mag(lauf, satz) - basis
        ok = np.isfinite(d)
        aus[satz] = {"median_mag": float(np.median(d[ok])), "bei_voller_nutzung_mag": float(voll), "anteil": float(np.median(d[ok]) / voll)}
    return aus


def main() -> dict:
    tor = Datentor()
    df, _ = entwicklungssterne(tor, [s for s in M.SPALTEN if s != "source_id"])
    verwandt_alle = tor.rollen.set_index("source_id").loc[df["source_id"], "gruppe"].to_numpy()
    staub_i, nah_i = grundsterne(df)
    stern = {n: (staub_i if n.startswith("staub") else nah_i) for n in NEUN}
    verwandt = {n: verwandt_alle[stern[n]] for n in NEUN}
    # F1: Sterne mit genau einem vertauschten Wert
    original = M.berechne(df.iloc[nah_i])[:, :len(M.BEWERTET)]
    vert = np.load(E0 / "m_vertauscht.npy")[:, :len(M.BEWERTET)]
    anders = ~((vert == original) | (np.isnan(vert) & np.isnan(original)))
    eindeutig = anders.sum(1) == 1
    from sklearn.metrics import roc_auc_score
    arme: dict = {}
    for arm in ARME:
        liste = laeufe(arm)
        if not liste:
            continue
        je_lauf = [geloest_je_lauf(p.parent) for p in liste]
        eintrag: dict = {"laeufe": len(liste), "mittel_je_lauf": {}, "je_stern": {}, "je_aufgabe": {}}
        for mass in MASSE:
            eintrag["mittel_je_lauf"][mass] = [100 * float(np.mean([g[mass][n].mean() for n in NEUN])) for g in je_lauf]
            eintrag["je_stern"][mass] = {n: np.mean([g[mass][n].astype(float) for g in je_lauf], 0) for n in NEUN}
            eintrag["je_aufgabe"][mass] = {n: 100 * float(eintrag["je_stern"][mass][n].mean()) for n in NEUN}
        f1, f7, f5, leck, aufwand = [], [], [], [], []
        for p in liste:
            lauf = p.parent
            eich = _p(lauf, "eichung")
            eich_r = B.s0_raenge(eich, eich, True)
            g01 = B.grenzen(eich_r, 0.001)
            f1.append(F.f1_platz(np.load(lauf / "p_vertauscht_wahrsch.npy")[:, :len(M.BEWERTET)][eindeutig], np.argmax(anders[eindeutig], 1)))
            eintrag_f7 = {}
            for st in ("0.2", "0.5", "1.0"):
                for art, satz in (("wie_argus1", f"dunkel_{st}"), ("stimmig", f"stimmig_schaerfe_dunkel_{st}"), ("stimmig_voll", f"stimmig_voll_dunkel_{st}")):
                    ja = B.gemeldet(B.s0_raenge(_p(lauf, satz), eich), g01)
                    eintrag_f7[f"{art}_{st}"] = 100 * float(ja["Licht"].mean())
            f7.append(eintrag_f7)
            basis_r = B.s0_raenge(_p(lauf, "paar_basis"), eich)["Infrarot"]
            eintrag_f5 = {}
            for name in PAARFAELLE:
                for art in ("gegen", "gleich"):
                    gefunden = next((s.stem[2:-8] for s in lauf.glob(f"p_paar_{name}_{art}_*_wahrsch.npy")), None)
                    if gefunden is None:
                        continue
                    r = B.s0_raenge(_p(lauf, gefunden), eich)["Infrarot"]
                    da = np.isfinite(r) & np.isfinite(basis_r)
                    y = np.r_[np.ones(da.sum()), np.zeros(da.sum())]
                    eintrag_f5[f"{name}_{art}"] = {"roc": float(roc_auc_score(y, -np.r_[r[da], basis_r[da]])),
                                                   "gemeldet_0.1%": 100 * float((r[da] <= g01["Infrarot"]).mean())}
            f5.append(eintrag_f5)
            leck.append(leckproben(lauf))
            a = json.loads((lauf / "aufwand_lauf.json").read_text(encoding="utf-8"))
            fertig = json.loads(p.read_text(encoding="utf-8"))
            aufwand.append({"parameter": a["parameter"], "trainingszeit_s": fertig["trainingszeit_s"], "lernrate": fertig["lernrate"],
                            "inferenz_s_je_1000": a["inferenz_s_je_1000_karte"], "grafikspeicher_mb": a["hoechster_grafikspeicher_mb"]})
        eintrag.update({"f1": f1, "f7": f7, "f5": f5, "leckproben": leck, "aufwand": aufwand})
        arme[arm] = eintrag
    ergebnis: dict = {"festlegungen": {"masse": MASSE, "schwelle_punkte": SCHWELLE, "nachweis_ausgelegt_punkte": NACHWEIS},
                      "arme": {}, "vergleich_gegen_e0_5": {}}
    for arm, e in arme.items():
        zusammen: dict = {"laeufe": e["laeufe"]}
        for mass in MASSE:
            v = np.array(e["mittel_je_lauf"][mass])
            zusammen[mass] = {"mittel_punkte": float(v.mean()), "sigma_laeufe_punkte": float(v.std(ddof=1)) if len(v) > 1 else None,
                              "logit": float(F.logit(v.mean() / 100)), "je_lauf": v.tolist(), "je_aufgabe": e["je_aufgabe"][mass]}

        def mittel(liste: list[dict], schluessel: str) -> dict:
            werte = [x[schluessel] for x in liste]
            return {"mittel": float(np.mean(werte)), "sigma": float(np.std(werte, ddof=1)) if len(werte) > 1 else None}
        zusammen["f1"] = {k: mittel(e["f1"], k) for k in e["f1"][0] if isinstance(e["f1"][0][k], (int, float))}
        zusammen["f7_licht_punkte"] = {k: mittel(e["f7"], k) for k in e["f7"][0]}
        zusammen["f5"] = {k: {"roc": mittel([x[k] for x in e["f5"]], "roc"), "gemeldet_0.1%": mittel([x[k] for x in e["f5"]], "gemeldet_0.1%")}
                          for k in e["f5"][0]}
        zusammen["leckproben"] = {
            "rausch_anteil_g": mittel([x["rausch_alle"] for x in e["leckproben"]], "anteil_g"),
            "rausch_anteil_entfernung": mittel([x["rausch_alle"] for x in e["leckproben"]], "anteil_entfernung"),
            "rausch_gleiche_luecken_anteil_entfernung": mittel([x["rausch_gleiche_luecken"] for x in e["leckproben"]], "anteil_entfernung"),
            "releaseverschiebung_median_mag": mittel([x["rausch_alle"] for x in e["leckproben"]], "releaseverschiebung_median_mag"),
            **{f"{s}_anteil": mittel([x[s] for x in e["leckproben"]], "anteil") for s in ("eingriff_tempo_3", "eingriff_schaerfe_2", "eingriff_g_0.2")}}
        zusammen["aufwand"] = {k: mittel(e["aufwand"], k) for k in ("parameter", "trainingszeit_s", "inferenz_s_je_1000", "grafikspeicher_mb")}
        zusammen["aufwand"]["lernraten"] = sorted({x["lernrate"] for x in e["aufwand"]})
        ergebnis["arme"][arm] = zusammen
    for arm in arme:
        if arm != "e0_5":
            ergebnis["vergleich_gegen_e0_5"][arm] = {mass: vergleich(arme[arm], arme["e0_5"], verwandt, mass) for mass in MASSE}
    (ORDNER / "auswertung.json").write_text(json.dumps(ergebnis, indent=1, ensure_ascii=False), encoding="utf-8")
    return ergebnis


if __name__ == "__main__":
    e = main()
    for arm, z in e["arme"].items():
        print(f"{arm:11s} Hauptmaß {z['hauptmass_1%']['mittel_punkte']:6.2f} ± {z['hauptmass_1%']['sigma_laeufe_punkte'] or 0:.2f} | "
              f"Nebenmaß {z['nebenmass_0.1%']['mittel_punkte']:6.2f} ± {z['nebenmass_0.1%']['sigma_laeufe_punkte'] or 0:.2f}")
    for arm, v in e["vergleich_gegen_e0_5"].items():
        for mass, x in v.items():
            print(f"{arm:11s} {mass:15s} Δ {x['unterschied_punkte']:+.2f} Pkt [{x['bereich_95_punkte'][0]:+.2f}, {x['bereich_95_punkte'][1]:+.2f}] "
                  f"Logit {x['unterschied_logit']:+.3f} | {x['urteil']}")
