"""ΩA Versuch A2: schrittweise Evidenz, Anfragen und Widerspruch in der Modellwelt (.venv-ki).

    python -m omega.xs_widerspruch vorpruefung [cpu]      Erkennbarkeit der Verfälschung (Regel vor dem Versuch)

Ergebnis der Vorprüfung am 21.12.2026: Die Verfälschung ist schon aus den anfangs sichtbaren Merkmalen erkennbar (AUC 0,993; mit
BP−RP anforderbar 0,991; Regel ≤ 0,65). Nach der Regel des Versuchsplans ist A2 in dieser Form nicht durchführbar; Training und
Prüfung von A2 wurden darum nicht gebaut.

Versuchsplan vom 21.12.2026 samt Korrekturen (Argus Research/OmegaA_Versuchsplan_Tiefe_und_Faehigkeiten.md).
Verdeckt: W3 und W4 (Vorhersage, L1) und die Ursache (L5). Anforderbar (ein Kanal je Schritt, vorhandener Anfrageweg): J, H, W2
(nach der Vorprüfungsregel gegebenenfalls auch BP−RP). Alles Übrige ist sichtbar. Bei 30 % der Sterne ist Ks in der Beobachtung
um ±0,3–0,5 mag verfälscht (fest je Stern; der angegebene Fehler bleibt gleich). Ursache dann „Beobachtung fehlerhaft“ (Klasse 3,
wie „Fehler zu klein“: beides ein Fehler des Beobachtungsprozesses). Kein Release-Wechsel (Bedingung immer DR4, L3 entfällt).
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
import torch
from torch import nn

from omega.xs_lauf import Welt
from omega.xs_stabil import _geraet

ORDNER = Path("daten/omega/arbeit/omegaA/tiefe_noetig/widerspruch")
ANTEIL_FALSCH, ZUFALL_FALSCH = 0.30, 20261222_7
SAMEN = (20261231, 20261232, 20261233)
LERNSTERNE, DURCHGAENGE, PRUEFSTERNE, STAPEL = 120_000, 6, 8192, 2048


class WiderspruchWelt(Welt):
    def __init__(self, anforderbar: tuple[str, ...] = ("g_j", "g_h", "g_w2"), sofort: bool = False) -> None:
        super().__init__()
        k = self.kanaele
        self.i_ks, self.i_w3, self.i_w4 = k.index("g_ks"), k.index("g_w3"), k.index("g_w4")
        self.anforderbar = np.zeros(len(k), bool)
        self.anforderbar[[k.index(n) for n in anforderbar]] = True
        self.sofort = sofort
        rng = np.random.default_rng(ZUFALL_FALSCH)                 # fest je Stern, unabhängig vom Arm
        n = self.n
        self.falsch = rng.random(n) < ANTEIL_FALSCH
        self.delta = np.where(self.falsch, rng.choice([-1.0, 1.0], n) * rng.uniform(0.3, 0.5, n), 0.0)
        self.m_rein = self._eingaben["m_dr4"].copy()
        m = self.m_rein.copy()
        m[:, self.i_ks] = m[:, self.i_ks] + self.delta              # G − Ks; NaN bleibt NaN
        self._eingaben["m_dr4"] = m

    def wahrheit(self, name: str, idx: np.ndarray) -> np.ndarray:
        if name == "ursache_dr4":
            return np.where(self.falsch[idx] & np.isfinite(self.m_rein[idx, self.i_ks]), 3, super().wahrheit(name, idx))
        return super().wahrheit(name, idx)

    def stapel(self, idx, cfg, rng, geraet, verdeckt=None, release="dr4", bedingung_zufall=True, rein: bool = False):
        if verdeckt is None:
            verdeckt = [self.i_w3, self.i_w4]
        if rein:
            alt, self._eingaben["m_dr4"] = self._eingaben["m_dr4"], self.m_rein
        try:
            e, ziel, maske = super().stapel(idx, cfg, rng, geraet, verdeckt=verdeckt, bedingung_zufall=False)
        finally:
            if rein:
                self._eingaben["m_dr4"] = alt
        if cfg.an("anfragen") and not self.sofort and verdeckt:
            e.nicht_abgefragt = e.da & torch.as_tensor(self.anforderbar, device=geraet)[None] & ~e.zu
        else:
            e.nicht_abgefragt = None
        return e, ziel, maske


# ---------------------------------------------------------------------------------------------- Vorprüfung
def _auc(y: np.ndarray, s: np.ndarray) -> float:
    r = s.argsort().argsort() + 1
    return float((r[y == 1].sum() - y.sum() * (y.sum() + 1) / 2) / (y.sum() * (1 - y).sum()))


def _klassifikator(x: np.ndarray, y: np.ndarray, lern: np.ndarray, pruef: np.ndarray, geraet: torch.device) -> float:
    torch.manual_seed(0)
    mu, sd = x[lern].mean(0), x[lern].std(0) + 1e-6
    X = torch.as_tensor((x - mu) / sd, dtype=torch.float32, device=geraet)
    Y = torch.as_tensor(y, dtype=torch.float32, device=geraet)
    netz = nn.Sequential(nn.Linear(x.shape[1], 128), nn.GELU(), nn.Linear(128, 128), nn.GELU(), nn.Linear(128, 1)).to(geraet)
    opt = torch.optim.AdamW(netz.parameters(), lr=1e-3, weight_decay=1e-3)
    rng = np.random.default_rng(0)
    for _ in range(30):
        for _a in range(0, len(lern), 1024):
            k = torch.as_tensor(rng.choice(lern, 1024), device=geraet)
            verlust = nn.functional.binary_cross_entropy_with_logits(netz(X[k])[:, 0], Y[k])
            opt.zero_grad(set_to_none=True)
            verlust.backward()
            opt.step()
    with torch.no_grad():
        return _auc(y[pruef], netz(X[pruef])[:, 0].cpu().numpy())


def vorpruefung(geraet: torch.device) -> dict[str, object]:
    """AUC verfälscht gegen unverfälscht (nur Sterne mit gemessenem Ks): (a) aus den anfangs sichtbaren Merkmalen samt Qualitäts-
    merkmalen, (b) zusätzlich mit den anforderbaren Kanälen, (a′) wie (a), aber BP−RP anforderbar statt sichtbar."""
    w = WiderspruchWelt()
    k = w.kanaele
    lern = w.lernen[:60_000]
    pruef = w.pruefen[:20_000]
    alle = np.r_[lern, pruef]
    m = w._eingaben["m_dr4"][alle]
    ks_da = np.isfinite(m[:, w.i_ks])
    x = np.clip((m - w.mitte) / w.breite, -50, 50)
    f = w._eingaben["f_dr4"][alle] / w.breite[:w.bewertet]
    lg = np.full_like(x, np.nan)
    lg[:, :w.bewertet] = np.log10(np.where(f > 0, f, np.nan))
    y = w.falsch[alle].astype(int)
    verdeckt = {w.i_w3, w.i_w4}

    def merkmale(sichtbar: list[int]) -> np.ndarray:
        return np.c_[np.nan_to_num(x[:, sichtbar]), np.isfinite(x[:, sichtbar]), np.nan_to_num(lg[:, sichtbar]), np.isfinite(lg[:, sichtbar])]
    anf = ["g_j", "g_h", "g_w2"]
    anfangs = [i for i in range(len(k)) if i not in verdeckt and k[i] not in anf]
    mit = [i for i in range(len(k)) if i not in verdeckt]
    ohne_bp = [i for i in anfangs if k[i] != "bp_rp"]
    ll = np.flatnonzero(ks_da[:len(lern)])
    pp = len(lern) + np.flatnonzero(ks_da[len(lern):])
    aus: dict[str, object] = {name: _klassifikator(merkmale(s), y, ll, pp, geraet) for name, s in
           (("a_anfangs_sichtbar", anfangs), ("b_mit_anforderbaren", mit), ("a2_ohne_bp_rp_anfangs", ohne_bp))}
    aus["regel"] = "aussagekräftig, wenn a ≤ 0,65 und b ≥ 0,80; sonst BP−RP anforderbar (a2) und erneut prüfen"
    aus["sterne_lernen_pruefen"] = [int(len(ll)), int(len(pp))]
    return aus


if __name__ == "__main__" and len(sys.argv) > 1 and sys.argv[1] == "vorpruefung":
    g = torch.device("cpu") if "cpu" in sys.argv else _geraet()
    torch.set_num_threads(4)
    ORDNER.mkdir(parents=True, exist_ok=True)
    r = vorpruefung(g)
    (ORDNER / "vorpruefung.json").write_text(json.dumps(r, indent=1, ensure_ascii=False), encoding="utf-8")
    print(json.dumps(r, indent=1, ensure_ascii=False))
