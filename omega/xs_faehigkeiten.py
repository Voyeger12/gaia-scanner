"""ΩA Versuch B: Sind die Fähigkeitslücken trainings- oder architekturbedingt? (.venv-ki: python -m omega.xs_faehigkeiten [probe])

Versuchsplan vom 21.12.2026 samt Korrekturen (Argus Research/OmegaA_Versuchsplan_Tiefe_und_Faehigkeiten.md). Nur mit
omega/gpu_waechter.ps1 starten. Fundament: gesteuerte Interpolation, variable Tiefe 2–8, volles Omega-XS, 120 000 Lernsterne.

Arme:
  B0 vorhandene Netze (xs_stabil, variabel2_8_keine)                     – nur Messung
  B1 24 statt 6 Durchgänge
  B2 Trainingsdaten: 10 % der Sterne ein sichtbares Band (J, H, Ks, W1, W2) um ±0,3–0,5 mag verfälscht (Ursache 3, fest je Stern);
     Staubscheiben auf 25 % der Lernsterne angehoben (gleich viele Lernsterne, gewöhnliche entsprechend weniger); je Stapel jedes
     sichtbare Infrarotband mit 15 % entfernt
  B3 Lernziele: L5 × 5, L1-Gewicht von W3, W4 und abs_g × 3
  B4 B1 + B2 + B3
  B5 Kontrolle ohne Rekursion: MLP mit denselben Eingaben, Daten (B2), Durchgängen (24), Stapeln, Lernrate, Masken und Zielen (L1
     und L5 gewichtet wie B3, L3). Kanäle, die Omega anfordern könnte, sind für das MLP sichtbar (für das MLP günstiger). Kein L4,
     kein Abschluss.
Gemessen wird auf denselben unveränderten Prüfsternen der Modellwelt (Rolle prüfen, nie gelernt) mit festen Eingriffen. Jede Lücke
mit Werten je Netz und einem Bereich über Prüfsterne (Ziehen der Sterne, 200-mal) getrennt vom Bereich über Samen.
"""

from __future__ import annotations

import json
import math
import sys
import time
from pathlib import Path

import numpy as np
import torch
from torch import nn

from argus.netz import GLOCKEN, log_dichte, quantil
from omega import gpu_schutz as S
from omega.schnittstellen import Konfiguration, neutral
from omega.xs import Ausgabe, Eingabe
from omega.xs_lauf import VOLL, Welt, baue, training
from omega.xs_stabil import ORDNER as STABIL, _geraet

ORDNER = Path("daten/omega/arbeit/omegaA/faehigkeiten")
SAMEN = (20261241, 20261242, 20261243)
# Regel des Versuchsplans: bis zu 3 weitere Samen je Arm, wenn ein 95-%-Bereich eine Entscheidungsgrenze schneidet. Nach den ersten
# drei Samen (21.12.2026) betraf das B1 bis B4; B0 und B5 entschieden ihre Grenzen bereits.
SAMEN_ZUSATZ = (20261244, 20261245, 20261246)
ARME_ZUSATZ = ("B1_lang", "B2_daten", "B3_ziele", "B4_alles")
LERNSTERNE, PRUEFSTERNE, STAPEL, T_PRUEF = 120_000, 8192, 2048, 8
CFG = neutral().mit(**VOLL, residuen_stabil="keine")
GEWICHTE_B3 = {"g_w3": 3.0, "g_w4": 3.0, "abs_g": 3.0}
ARME = {  # Name -> (Durchgänge, Daten B2, Lernziele B3, Modell)
    "B1_lang": (24, False, False, "omega"), "B2_daten": (6, True, False, "omega"), "B3_ziele": (6, False, True, "omega"),
    "B4_alles": (24, True, True, "omega"), "B5_mlp": (24, True, True, "mlp")}


# ---------------------------------------------------------------------------------------------- B2: geänderte Trainingsdaten
class DatenWelt(Welt):
    """Nur für das Lernen. Die Prüfung nutzt immer eine unveränderte Welt."""
    BAENDER = ("g_j", "g_h", "g_ks", "g_w1", "g_w2")

    def __init__(self) -> None:
        super().__init__()
        k = self.kanaele
        rng = np.random.default_rng(20261222_11)
        n = self.n
        self.falsch = rng.random(n) < 0.10
        band = rng.integers(len(self.BAENDER), size=n)
        delta = rng.choice([-1.0, 1.0], n) * rng.uniform(0.3, 0.5, n)
        self.m_rein = self._eingaben["m_dr4"].copy()
        m = self.m_rein.copy()
        for j, name in enumerate(self.BAENDER):
            wo = self.falsch & (band == j)
            m[wo, k.index(name)] += delta[wo]
        self.falsch &= np.isfinite(self.m_rein[np.arange(n), [k.index(self.BAENDER[b]) for b in band]])
        self._eingaben["m_dr4"] = m
        self.ir = np.array([k.index(b) for b in ("g_j", "g_h", "g_ks", "g_w1", "g_w2", "g_w3", "g_w4")])

    def lernsterne(self) -> np.ndarray:
        """Gleich viele Lernsterne wie sonst, davon 25 % Staubscheiben (mit Wiederholung)."""
        basis = self.lernen[:LERNSTERNE]
        scheibe = basis[self.wahrheit("wahr_ursache", basis) == 1]
        rng = np.random.default_rng(20261222_12)
        n_s = LERNSTERNE // 4
        rest = rng.choice(basis[self.wahrheit("wahr_ursache", basis) != 1], LERNSTERNE - n_s, replace=False)
        return rng.permutation(np.r_[rng.choice(scheibe, n_s, replace=True), rest])

    def wahrheit(self, name: str, idx: np.ndarray) -> np.ndarray:
        if name == "ursache_dr4":
            return np.where(self.falsch[idx], 3, super().wahrheit(name, idx))
        return super().wahrheit(name, idx)

    def stapel(self, idx, cfg, rng, geraet, verdeckt=None, release="dr4", bedingung_zufall=True):
        e, ziel, maske = super().stapel(idx, cfg, rng, geraet, verdeckt=verdeckt, release=release, bedingung_zufall=bedingung_zufall)
        if verdeckt is None:              # nur im Training: sichtbare Infrarotbänder mit 15 % entfernen
            weg = torch.zeros_like(e.da)
            weg[:, self.ir] = torch.as_tensor(rng.random((len(idx), len(self.ir))) < 0.15, device=geraet)
            weg &= ~e.zu
            e.da = e.da & ~weg
            if e.nicht_abgefragt is not None:
                e.nicht_abgefragt = e.nicht_abgefragt & ~weg
        return e, ziel, maske


# ---------------------------------------------------------------------------------------------- B5: MLP ohne Rekursion
class VergleichsMLP(nn.Module):
    """Gleiche Ein- und Ausgaben wie Omega-XS (Gauß-Mischung je bewertetem Kanal mit Fehler-Verbreiterung, Ursachenkopf), aber ohne
    Zustand, Rekursion, Wege, Anfragen, Gedächtnis, L4 und Abschluss. Drei Schichten mit 256."""

    def __init__(self, cfg: Konfiguration, kanaele: list[str], bewertet: int, breite: int = 256) -> None:
        super().__init__()
        self.cfg, self.kanaele, self.bewertet = cfg, list(kanaele), bewertet
        k = len(kanaele)
        ein = 4 * k + 8 + 1 + 2                       # Wert, sichtbar, verdeckt, Fehler (+ bekannt) je Kanal; Spektrum; verdeckt; Release
        self.netz = nn.Sequential(nn.Linear(ein, breite), nn.GELU(), nn.Linear(breite, breite), nn.GELU(), nn.Linear(breite, breite), nn.GELU())
        self.aus = nn.Linear(breite, bewertet * 3 * GLOCKEN)
        self.hyp = nn.Linear(breite, 4)
        self.register_buffer("gedaechtnis_x", torch.zeros(64, k))       # nur, damit das Training denselben Ablauf hat
        self.gedaechtnis_version = "keins"

    def setze_gedaechtnis(self, *_args) -> None:
        pass

    def forward(self, e: Eingabe, schritte: int | None = None) -> Ausgabe:
        sichtbar = e.da & ~e.zu                        # anforderbare Kanäle sind für das MLP sichtbar
        lg_bekannt = sichtbar & torch.isfinite(e.lg_fehler)
        sp = torch.zeros(len(e.x), 8, device=e.x.device) if e.spektrum is None else torch.nan_to_num(e.spektrum)
        sp_zu = torch.ones(len(e.x), device=e.x.device) if e.spektrum_zu is None else e.spektrum_zu.float()
        sp = sp * (1 - sp_zu[:, None])
        bed = torch.zeros(len(e.x), 2, device=e.x.device)
        bed[torch.arange(len(e.x)), (e.bedingung if e.bedingung is not None else torch.zeros(len(e.x), dtype=torch.long, device=e.x.device))] = 1
        x = torch.cat([torch.where(sichtbar, e.x, 0.0), sichtbar.float(), e.zu.float(), torch.where(lg_bekannt, e.lg_fehler, 0.0),
                       sp, sp_zu[:, None], bed], -1)
        h = self.netz(x)
        o = self.aus(h).view(len(x), self.bewertet, 3 * GLOCKEN)
        gewicht, mitte, breite = o.split(GLOCKEN, -1)
        f = torch.where(torch.isfinite(e.lg_fehler), 10 ** e.lg_fehler, 0.0)[:, :self.bewertet]
        breite = 0.5 * torch.log((2 * breite.clamp(-7, 3)).exp() + f[..., None] ** 2)
        v = (gewicht.log_softmax(-1), mitte, breite)
        a = Ausgabe(*v)
        a.schritte = [v]
        a.hypothesen = self.hyp(h)
        return a


def baue_mlp(cfg: Konfiguration, welt: Welt, geraet: torch.device) -> VergleichsMLP:
    return VergleichsMLP(cfg, welt.kanaele, welt.bewertet).to(geraet)


# ---------------------------------------------------------------------------------------------- Messung
class Messung:
    def __init__(self, welt: Welt, geraet: torch.device) -> None:
        self.w, self.g = welt, geraet
        k = welt.kanaele
        self.i = {n: k.index(n) for n in ("g_w1", "g_w2", "g_w3", "g_w4", "abs_g", "g_mag")}
        pool = welt.pruefen
        m4 = welt._eingaben["m_dr4"]
        alle = np.isfinite(m4[pool][:, [self.i[n] for n in ("g_w1", "g_w2", "g_w3", "g_w4")]]).all(1)
        self.normal = pool[alle & (welt.wahrheit("ursache_dr4", pool) == 0)][:PRUEFSTERNE]
        self.scheibe = pool[alle & (welt.wahrheit("wahr_ursache", pool) == 1)][:PRUEFSTERNE]
        self.mu_sterne = pool[PRUEFSTERNE:PRUEFSTERNE + 10_000]
        self.gruppe_absg = next(gr for gr in welt.gruppen if gr[0] == self.i["abs_g"])

    def eingabe(self, idx, m, verdeckt):
        e, ziel, maske = self.w.stapel(idx, m.cfg, np.random.default_rng(5), self.g, verdeckt=verdeckt, bedingung_zufall=False)
        e.nicht_abgefragt = None
        return e, ziel, maske

    def lauf(self, m, e) -> Ausgabe:
        return S.stapelweise(m, e, T_PRUEF, STAPEL)

    def mitte_mag(self, a: Ausgabe, kanal: str) -> np.ndarray:
        i = self.i[kanal]
        return ((a.gewicht.exp() * a.mitte).sum(-1)[:, i] * self.w.breite[i] + self.w.mitte[i]).cpu().numpy()

    def alles(self, m) -> dict:
        """Je Lücke die Werte je Prüfstern (für das Ziehen) und die Kennzahl."""
        i3, i4, i1 = self.i["g_w3"], self.i["g_w4"], self.i["g_w1"]
        aus: dict = {}
        # L1 Fehlbeobachtung: W1 0,3 mag zu hell, W3 und W4 verdeckt
        e, _, _ = self.eingabe(self.normal, m, [i3, i4])
        a0 = self.lauf(m, e)
        e.x[:, i1] += 0.3 / self.w.breite[i1]
        a1 = self.lauf(m, e)
        aus["L1_uebertragung"] = ((self.mitte_mag(a1, "g_w3") - self.mitte_mag(a0, "g_w3")) / 0.3).tolist()
        p = lambda a: torch.softmax(a.hypothesen, -1)[:, 3].cpu().numpy()  # noqa: E731
        aus["L1_anstieg_p_fehlbeobachtung"] = (p(a1) - p(a0)).tolist()
        # L2 Staubscheibe: W3 verdeckt, W4 sichtbar; Regression der Vorhersage auf den wahren Überschuss bei rauschfreier Photosphäre
        e, _, _ = self.eingabe(self.scheibe, m, [i3])
        a = self.lauf(m, e)
        g_erw = self.w.wahrheit("prozess_dr4_erwartet_g", self.scheibe)
        aus["L2"] = {"vorhersage": self.mitte_mag(a, "g_w3").tolist(), "photosphaere": (g_erw - self.w.wahrheit("wahr_band_w3mpro", self.scheibe)).tolist(),
                     "ueberschuss": (-self.w.wahrheit("wahr_stoerung_scheibe_w3mpro", self.scheibe)).tolist()}
        # L2 Erkennbarkeit: W3 und W4 verdeckt, NLL je Stern
        nll = []
        for idx in (self.scheibe, self.normal):
            e, ziel, maske = self.eingabe(idx, m, [i3, i4])
            a = self.lauf(m, e)
            k = m.bewertet
            d = -(log_dichte(ziel[:, :k], a.gewicht, a.mitte, a.breite) * maske[:, :k]).sum(1) / maske[:, :k].sum(1).clamp(min=1)
            nll.append(d.cpu().numpy().tolist())
        aus["L2_nll_scheibe_normal"] = nll
        # L3 fehlende Information: W3 verdeckt; alle da gegen W4, W2, W1 entfernt. Abdeckung 68/95 %, Breite, NLL je Stern
        aus["L3"] = {}
        for name, weg in (("alle_da", []), ("drei_entfernt", ["g_w4", "g_w2", "g_w1"])):
            e, ziel, maske = self.eingabe(self.normal, m, [i3])
            for n in weg:
                e.da[:, self.i[n]] = False
            a = self.lauf(m, e)
            w_, mi, br = a.gewicht[:, i3], a.mitte[:, i3], a.breite[:, i3]
            x = ziel[:, i3]
            cdf = (w_.exp() * 0.5 * (1 + torch.erf((x[:, None] - mi) / (br.exp() * math.sqrt(2))))).sum(-1)
            p_ = w_.exp()
            mittel = (p_ * mi).sum(-1)
            streu = ((p_ * (br.exp() ** 2 + mi ** 2)).sum(-1) - mittel ** 2).clamp(min=0).sqrt() * float(self.w.breite[i3])
            ok = maske[:, i3]
            aus["L3"][name] = {"in68": ((cdf > 0.16) & (cdf < 0.84))[ok].float().cpu().numpy().tolist(),
                               "in95": ((cdf > 0.025) & (cdf < 0.975))[ok].float().cpu().numpy().tolist(),
                               "breite_mag": streu[ok].cpu().numpy().tolist(),
                               "nll": (-log_dichte(x[:, None], w_[:, None], mi[:, None], br[:, None])[:, 0][ok]).cpu().numpy().tolist()}
        # L4 Entfernungsmodul: abs_g samt Umwegen verdeckt; µ = G − abs_g, als Mittel und als Median derselben Mischung
        e, ziel, maske = self.eingabe(self.mu_sterne, m, self.gruppe_absg)
        a = self.lauf(m, e)
        ia = self.i["abs_g"]
        g_roh = self.w._eingaben["m_dr4"][self.mu_sterne, self.i["g_mag"]]
        b_, mt = float(self.w.breite[ia]), float(self.w.mitte[ia])
        mittel = (a.gewicht[:, ia].exp() * a.mitte[:, ia]).sum(-1).cpu().numpy() * b_ + mt
        median = quantil(0.5, a.gewicht[:, [ia]], a.mitte[:, [ia]], a.breite[:, [ia]])[:, 0].cpu().numpy() * b_ + mt
        aus["L4"] = {"mu_mittel": (g_roh - mittel).tolist(), "mu_median": (g_roh - median).tolist(),
                     "wahr": self.w.wahrheit("wahr_entfernungsmodul", self.mu_sterne).tolist()}
        return aus


def kennzahlen(r: dict, rng: np.random.Generator | None = None) -> dict:
    """Kennzahlen einer Messung. Mit rng: Prüfsterne mit Zurücklegen gezogen (für den Bereich über Prüfbeispiele); Listen über
    dieselben Sterne (gleiche Länge) bekommen dieselbe Ziehung, damit Paare (vorher/nachher, Stufen) zusammenbleiben."""
    ziehung: dict[int, np.ndarray] = {}

    def w(x, _=None):
        x = np.asarray(x, float)
        if rng is None:
            return x
        if len(x) not in ziehung:
            ziehung[len(x)] = rng.integers(0, len(x), len(x))
        return x[ziehung[len(x)]]
    idx = None
    aus = {"L1_uebertragung": float(np.mean(w(r["L1_uebertragung"], idx))), "L1_anstieg_p": float(np.mean(w(r["L1_anstieg_p_fehlbeobachtung"], idx)))}
    L2 = r["L2"]
    y, ph, ue = (w(L2[s], idx) for s in ("vorhersage", "photosphaere", "ueberschuss"))
    X = np.c_[np.ones(len(y)), ph, ue]
    aus["L2_wiedergabe"] = float(np.linalg.lstsq(X, y, rcond=None)[0][2])
    s_, n_ = (w(v, idx) for v in r["L2_nll_scheibe_normal"])
    yy = np.r_[np.ones(len(s_)), np.zeros(len(n_))]
    sc = np.r_[s_, n_]
    rk = sc.argsort().argsort() + 1
    aus["L2_auc"] = float((rk[yy == 1].sum() - yy.sum() * (yy.sum() + 1) / 2) / (yy.sum() * (1 - yy).sum()))
    for name in ("alle_da", "drei_entfernt"):
        for q in ("in68", "in95", "breite_mag", "nll"):
            aus[f"L3_{name}_{q}"] = float(np.mean(w(r["L3"][name][q], idx)))
    aus["L3_breitenzuwachs"] = aus["L3_drei_entfernt_breite_mag"] / aus["L3_alle_da_breite_mag"] - 1
    L4 = r["L4"]
    wahr = w(L4["wahr"], idx)
    for art in ("mittel", "median"):
        mu = w(L4[f"mu_{art}"], idx)
        ok = np.isfinite(mu) & np.isfinite(wahr)
        aus[f"L4_r2_{art}"] = float(1 - np.var(wahr[ok] - mu[ok]) / np.var(wahr[ok]))
    return aus


def bereich_pruefbeispiele(r: dict, ziehungen: int = 200) -> dict:
    """95-%-Bereich je Kennzahl aus dem Ziehen der Prüfsterne (mit Zurücklegen), für EIN Netz."""
    rng = np.random.default_rng(31)
    z = [kennzahlen(r, rng) for _ in range(ziehungen)]
    return {k: [float(np.quantile([x[k] for x in z], 0.025)), float(np.quantile([x[k] for x in z], 0.975))] for k in z[0]}


# ---------------------------------------------------------------------------------------------- Ablauf
def main() -> None:
    probe = "probe" in sys.argv
    geraet = _geraet()
    grenze = S.begrenze(geraet)
    print(f"Gerät {geraet}, PyTorch-Speichergrenze {grenze} MB", flush=True)
    torch.set_num_threads(4)
    pruefwelt = Welt()                     # unverändert, für alle Arme dieselbe
    mess = Messung(pruefwelt, geraet)
    ORDNER.mkdir(parents=True, exist_ok=True)
    datei = ORDNER / ("probe.json" if probe else "ergebnis.json")
    erg = json.loads(datei.read_text(encoding="utf-8")) if datei.exists() else []
    fertig = {(r["arm"], r["samen"]) for r in erg}
    datenwelt: DatenWelt | None = None

    def sichern(eintrag: dict) -> None:
        erg.append(eintrag)
        datei.write_text(json.dumps(erg), encoding="utf-8")

    def messen(arm: str, samen: int, m, info: dict) -> None:
        S.stand(geraet, zuruecksetzen=True)
        t0 = time.perf_counter()
        r = mess.alles(m.eval())
        info["messung_s"] = time.perf_counter() - t0
        info["messung_speicher"] = S.stand(geraet)
        sichern({"arm": arm, "samen": samen, "info": info, "roh": r, "kennzahlen": kennzahlen(r), "bereich_pruefbeispiele": bereich_pruefbeispiele(r)})
        k = erg[-1]["kennzahlen"]
        print(f"{arm:9s} {samen}: L1 {k['L1_uebertragung']:+.3f}/{k['L1_anstieg_p']:+.3f} | L2 {k['L2_wiedergabe']:+.3f} AUC {k['L2_auc']:.3f} | "
              f"L3 68 % {k['L3_alle_da_in68']:.3f}→{k['L3_drei_entfernt_in68']:.3f} Breite {k['L3_breitenzuwachs']:+.1%} | "
              f"L4 Mittel {k['L4_r2_mittel']:+.3f} Median {k['L4_r2_median']:+.3f} | {info}", flush=True)

    zusatz = "zusatz" in sys.argv
    samen_liste = SAMEN[:1] if probe else SAMEN_ZUSATZ if zusatz else SAMEN
    # B0: vorhandene Netze, nur Messung (Mittel und Median an denselben Gewichten)
    for samen_alt in (() if zusatz else (20261222,) if probe else (20261222, 20261223, 20261224)):
        if ("B0_ausgang", samen_alt) in fertig:
            continue
        m = baue(CFG, pruefwelt, geraet)
        m.load_state_dict(torch.load(STABIL / f"variabel2_8_keine_{samen_alt}" / "netz.pt", map_location=geraet)["netz"])
        m.gedaechtnis_version = "geladen"
        messen("B0_ausgang", samen_alt, m, {"parameter": sum(p.numel() for p in m.parameters()), "quelle": "xs_stabil"})
        del m
        S.aufraeumen(geraet)
    for samen in samen_liste:
        for arm, (durchgaenge, b2, b3, modell) in ARME.items():
            if (arm, samen) in fertig or (zusatz and arm not in ARME_ZUSATZ):
                continue
            if b2 and datenwelt is None:
                datenwelt = DatenWelt()
            welt: Welt = datenwelt if (b2 and datenwelt is not None) else pruefwelt
            lern = datenwelt.lernsterne() if (b2 and datenwelt is not None) else pruefwelt.lernen[:LERNSTERNE]
            ziel = ORDNER / ("probe" if probe else "") / f"{arm}_{samen}"
            ziel.mkdir(parents=True, exist_ok=True)
            S.stand(geraet, zuruecksetzen=True)
            t0 = time.perf_counter()
            t = training(CFG, welt, geraet, 1 if probe else durchgaenge, ziel, tiefen=None if modell == "mlp" else (2, 8),
                         lernsterne=lern[:5_000] if probe else lern, samen=samen,
                         kanal_gewichte=GEWICHTE_B3 if b3 else None, l5_gewicht=5.0 if b3 else 1.0,
                         modell_bauen=baue_mlp if modell == "mlp" else None)
            m = t.pop("modell")
            info = {"parameter": t["parameter"], "training_s": time.perf_counter() - t0, "training_speicher": S.stand(geraet),
                    "durchgaenge": durchgaenge, "modell": modell}
            S.aufraeumen(geraet)
            messen(arm, samen, m, info)
            del m, t
            S.aufraeumen(geraet)
        if probe:
            return


if __name__ == "__main__":
    main()
