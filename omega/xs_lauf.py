"""ΩA: Omega-XS in der Modellwelt trainieren und prüfen (.venv-ki: python -m omega.xs_lauf training|ressourcen [probe] [cpu]).

Keine Leistungsaussage (Freigabe ΩA): Gezeigt wird technisches Zusammenspiel (Plan 6.9, Stufe 1), Stabilität, Ressourcen und ob
der Zustand die bekannte Wahrheit der Modellwelt enthält. Die Modellwelt ist Simulation (Plan 10.10).

Eingaben nur aus MODELLWELT_EINGABEN (schnittstellen.py). Wahrheiten (Entfernungsmodul, Staub, Metallgehalt, Ursache, gezogenes
Rauschen) liest nur die Auswertung, über die Methode Welt.wahrheit.

Training: höchstens drei Ziele gleichzeitig (Plan 5): L1 (verdeckte Werte), L3 (gleicher Stern, andere Beobachtung), L5 (Ursache).
Dazu die Aufwandsstrafe des gelernten Abschlusses als Regularisierung. L2 und L4 werden für die Konfliktmessung nur berechnet.
"""

from __future__ import annotations

import json
import sys
import time
from pathlib import Path

import numpy as np
import torch

from argus.netz import log_dichte
from omega.aufwand import Steckbrief
from omega.schnittstellen import MODELLWELT_EINGABEN, Konfiguration, neutral
from omega.xs import Eingabe, OmegaXS, OperatorF

WELT = Path("daten/omega/modellwelt/welt_300000.npz")
PLAN = Path("daten/omega/stand_1/argus1/plan.json")
# Maskengruppen wie in Ω1 (leckgerecht, ohne G). Mit den Gruppen von Argus 1.0 bliebe beim Verdecken von abs_g die Parallaxen-
# schärfe sichtbar, ein in Ω0 belegter Leckweg (Leckprobe Schärfe). Gleiche Merkmalsliste wie PLAN, wird beim Laden geprüft.
GRUPPEN = Path("daten/omega/arbeit/omega1/arme/masken/plan.json")
ORDNER = Path("daten/omega/arbeit/omegaA")
PROBE = "probe" in sys.argv
ZUFALL = 20261221_20
# Modellwelt: Die Farbgüte wird dort unabhängig von den Sterneigenschaften gezogen, ist also nicht vorhersagbar. Beschluss
# 21.12.2026: aus dem gemeinsamen Hauptverlust der Modellwelt ausgeschlossen, als Kontrollmerkmal für nicht vorhersagbare
# Information weiter gemessen. Gilt nur hier; Bewertung echter Sterne und Ω1 bleiben unverändert.
KONTROLLMERKMALE = ("farbguete",)
VOLL = dict(residuen="an", physik="an", beobachtungsmodell="an", gedaechtnis="an", hypothesen="an", spektrum="an", latent="an",
            anfragen="an", koordination="gelernt")


class Welt:
    def __init__(self, datei: Path = WELT, anzahl: int | None = None) -> None:
        roh = np.load(datei)
        n = len(roh["m_dr4"]) if anzahl is None else anzahl
        self._eingaben = {k: np.asarray(roh[k][:n]) for k in MODELLWELT_EINGABEN}
        self._wahr = {k: np.asarray(roh[k][:n]) for k in roh.files if k not in MODELLWELT_EINGABEN}
        plan = json.loads(PLAN.read_text(encoding="utf-8"))
        gruppen = json.loads(GRUPPEN.read_text(encoding="utf-8"))
        if gruppen["merkmale"] != plan["merkmale"] or gruppen["bewertet"] != plan["bewertet"]:
            raise ValueError("Maskengruppen passen nicht zur Merkmalsliste")
        self.kanaele, self.bewertet, self.gruppen = plan["merkmale"], plan["bewertet"], gruppen["gruppen"]
        self.n = n
        self.lernen = np.arange(int(0.8 * n))
        self.pruefen = np.arange(int(0.8 * n), n)
        m = self._eingaben["m_dr4"][self.lernen]
        q = np.nanquantile(m, [0.16, 0.5, 0.84], axis=0)
        breit = (q[2] - q[0]) / 2
        breite = np.where(breit > 0.01, breit, np.nanstd(m, axis=0))
        # konstante oder leere Spalten (in der Modellwelt zum Beispiel "ausgedehnt") bekommen Mitte 0 und Breite 1
        self.mitte = np.nan_to_num(q[1])
        self.breite = np.where(np.isfinite(breite) & (breite > 0), breite, 1.0)

    def rohziel(self, idx: np.ndarray, release: str = "dr4") -> np.ndarray:
        """Genormte Werte ohne Begrenzung, für die Auswertung. Die Welt-Datei selbst bleibt unverändert."""
        return (self._eingaben[f"m_{release}"][idx] - self.mitte) / self.breite

    def begrenzung(self) -> dict:
        """Wie viele gemessene Werte der Prüfsterne die Begrenzung auf ±50 Breiten trifft, je bewertetem Kanal."""
        z = np.abs(self.rohziel(self.pruefen))
        da = np.isfinite(z)
        return {k: {"anteil": float((z[:, i] > 50).sum()) / max(int(da[:, i].sum()), 1), "anzahl": int((z[:, i] > 50).sum()),
                    "groesster_wert_in_breiten": float(np.nanmax(z[:, i])) if da[:, i].any() else None}
                for i, k in enumerate(self.kanaele[:self.bewertet])}

    def wahrheit(self, name: str, idx: np.ndarray) -> np.ndarray:
        """Nur für Ziele, Sonden und Bewertung."""
        return self._wahr[name][idx]

    def stapel(self, idx: np.ndarray, cfg: Konfiguration, rng: np.random.Generator, geraet: torch.device,
               verdeckt: list[int] | None = None, release: str = "dr4", bedingung_zufall: bool = True) -> tuple[Eingabe, torch.Tensor, torch.Tensor]:
        """Eingabe, genormte Zielwerte (DR4 oder, bei Bedingung 1, DR3) und Zielmaske."""
        b, k = len(idx), len(self.kanaele)
        m = self._eingaben[f"m_{release}"][idx]
        # wie argus.training.Daten.genormt: weit draußen genügt „sehr weit“ (±50), sonst sprengt ein Ausreißer die Wellen und den Verlust
        x = np.clip((m - self.mitte) / self.breite, -50, 50)
        da = np.isfinite(x)
        if verdeckt is None:                      # wie Argus 1.0: halb ganze Prüfgruppen, halb zufällig viel
            zu = np.zeros((b, k), bool)
            gruppe = rng.random(b) < 0.5
            for i in np.flatnonzero(gruppe):
                zu[i, self.gruppen[rng.integers(len(self.gruppen))]] = True
            zufall = rng.random((b, self.bewertet)) < rng.random((b, 1)) * 0.6
            zu[~gruppe, :self.bewertet] = zufall[~gruppe]
        else:
            zu = np.zeros((b, k), bool)
            zu[:, verdeckt] = True
        bedingung = (rng.random(b) < 0.5).astype(np.int64) if (cfg.an("beobachtungsmodell") and bedingung_zufall) else np.zeros(b, np.int64)
        f = fehler_der_ziele(self._eingaben[f"f_{release}"][idx], self._eingaben["f_dr3"][idx], zu[:, :self.bewertet], bedingung)
        f = f / self.breite[:self.bewertet]
        lg = np.full((b, k), np.nan, np.float32)
        lg[:, :self.bewertet] = np.log10(np.where(f > 0, f, np.nan))
        ziel = np.where(bedingung[:, None] == 1, np.clip((self._eingaben["m_dr3"][idx] - self.mitte) / self.breite, -50, 50), x)
        nicht = None
        if cfg.an("anfragen"):
            nicht = da & ~zu & (rng.random((b, k)) < 0.15)
            nicht[:, self.bewertet:] = False
        t = lambda a, dt=torch.float32: torch.as_tensor(np.asarray(a), dtype=dt, device=geraet)  # noqa: E731
        e = Eingabe(x=t(np.nan_to_num(x)), da=t(da, torch.bool), zu=t(zu, torch.bool), lg_fehler=t(lg),
                    spektrum=t(self._eingaben["spektrum"][idx]) if cfg.an("spektrum") else None,
                    spektrum_zu=t(rng.random(b) < 0.5, torch.bool) if cfg.an("spektrum") else None,
                    bedingung=t(bedingung, torch.long), nicht_abgefragt=None if nicht is None else t(nicht, torch.bool),
                    roh_g=t(np.nan_to_num(m[:, self.kanaele.index("g_mag")])))
        ziel_t = t(np.nan_to_num(ziel))
        maske = t(zu & np.isfinite(ziel), torch.bool)
        return e, ziel_t, maske


def fehler_der_ziele(f_eingabe: np.ndarray, f_dr3: np.ndarray, zu: np.ndarray, bedingung: np.ndarray) -> np.ndarray:
    """Messfehler je Kanal: sichtbare Kanäle mit dem Fehler der Eingabe; verdeckte mit dem Fehler des Zielwerts, bei Bedingung 1
    also aus DR3. Wie in Argus 1.0 verbreitert der Fehler des Zielwerts nur dessen vorhergesagte Verteilung. Fehler bis
    21.12.2026: L3 (Ziel DR3) wurde mit dem DR4-Fehler verbreitert (DR3: Parallaxe 1,5-, Eigenbewegung 2,9-mal größer)."""
    return np.where(zu & (bedingung[:, None] == 1), f_dr3, f_eingabe)


def baue(cfg: Konfiguration, welt: Welt, geraet: torch.device) -> OmegaXS:
    return OmegaXS(cfg, welt.kanaele, welt.bewertet, welt.mitte.tolist(), welt.breite.tolist()).to(geraet)


def ziele(m: OmegaXS, e: Eingabe, ziel: torch.Tensor, maske: torch.Tensor, ursache: torch.Tensor, schritte: int | None = None,
          kanal_gewicht: torch.Tensor | None = None) -> dict[str, torch.Tensor]:
    """Alle fünf Ziele einzeln (trainiert werden nur L1, L3, L5). kanal_gewicht (je bewertetem Kanal): gewichtete NLL; ohne bleibt
    alles wie zuvor (Versuch B3, 21.12.2026)."""
    a = m(e, schritte=schritte)
    k = m.bewertet
    dr3 = (e.bedingung == 1)[:, None] if e.bedingung is not None else torch.zeros_like(maske[:, :1])
    haupt = torch.tensor([n not in KONTROLLMERKMALE for n in m.kanaele[:k]], device=maske.device)
    z = maske[:, :k] & haupt
    kontrolle = maske[:, :k] & ~haupt

    def nll(v, wo):
        d = log_dichte(ziel[:, :k], *v)
        if kanal_gewicht is None:
            return -(d * wo).sum() / wo.sum().clamp(min=1)
        g = wo * kanal_gewicht
        return -(d * g).sum() / g.sum().clamp(min=1)
    aus = {"L1": nll((a.gewicht, a.mitte, a.breite), z & ~dr3), "L3": nll((a.gewicht, a.mitte, a.breite), z & dr3),
           "L2": torch.stack([nll(v, z & ~dr3) for v in a.schritte]).mean()}
    if kontrolle.any():                                    # nur gemessen, nie trainiert
        aus["kontrolle"] = nll((a.gewicht, a.mitte, a.breite), kontrolle & ~dr3).detach()
    if a.hypothesen is not None:
        aus["L5"] = torch.nn.functional.cross_entropy(a.hypothesen, ursache)
    if a.latent is not None and e.spektrum_zu is not None:
        w = e.spektrum_zu.float()
        aus["L4"] = ((a.latent[0] - a.latent[1]).pow(2).mean(-1) * w).sum() / w.sum().clamp(min=1)
    if a.abschluss is not None:
        aus["aufwand"] = a.abschluss.mean() / (schritte or m.cfg.schritte)
    return aus


def gradientenkonflikte(m: OmegaXS, welt: Welt, rng: np.random.Generator, geraet: torch.device) -> dict:
    """Kosinus zwischen den Gradienten der Ziele auf den Parametern von F (geteilte Gewichte)."""
    idx = rng.choice(welt.pruefen, min(2048, len(welt.pruefen)), replace=False)
    e, ziel, maske = welt.stapel(idx, m.cfg, rng, geraet)
    ursache = torch.as_tensor(welt.wahrheit("ursache_dr4", idx), dtype=torch.long, device=geraet)
    params = [p for p in m.f.parameters() if p.requires_grad]
    grad = {}
    for name, wert in ziele(m, e, ziel, maske, ursache).items():
        if not wert.requires_grad:
            continue
        g = torch.autograd.grad(wert, params, retain_graph=True, allow_unused=True)
        grad[name] = torch.cat([(x if x is not None else torch.zeros_like(p)).flatten() for x, p in zip(g, params)])
    namen = list(grad)
    return {"ziele": namen, "kosinus": [[float(torch.nn.functional.cosine_similarity(grad[a], grad[b], dim=0)) for b in namen] for a in namen],
            "norm": {n: float(grad[n].norm()) for n in namen}}


def stabilitaet(m: OmegaXS, welt: Welt, rng: np.random.Generator, geraet: torch.device, schritte: int = 16) -> dict:
    """Rekursion über mehr Schritte als im Training. Nicht nur die Größe von Z (Beschluss 21.12.2026), sondern auch
    Vorhersagequalität je Schritt (Hauptmerkmale und Kontrolle getrennt), relative Zustandsänderung, Gradient des Verlusts
    nach Z je Schritt, Wegegewichte und die Update-Tore je Platzgruppe."""
    m.eval()
    idx = rng.choice(welt.pruefen, min(4096, len(welt.pruefen)), replace=False)
    alt = m.cfg
    m.cfg = alt.mit(spur="an")
    e, ziel, maske = welt.stapel(idx, m.cfg, rng, geraet, bedingung_zufall=False)
    m.diagnose_zustaende = []
    m.f.tore = []
    try:
        a = m(e, schritte=schritte)
        k = m.bewertet
        haupt = torch.tensor([n not in KONTROLLMERKMALE for n in m.kanaele[:k]], device=geraet)
        mh, mk = maske[:, :k] & haupt, maske[:, :k] & ~haupt

        def nll(v, wo):
            return -(log_dichte(ziel[:, :k], *v) * wo).sum() / wo.sum().clamp(min=1)
        nll(a.schritte[-1], mh).backward()
        zs = m.diagnose_zustaende
        gradient = [float(z.grad.norm(dim=-1).mean()) if z.grad is not None else 0.0 for z in zs]
    finally:
        tore_je_schritt = m.f.tore or []
        m.f.tore = None
        m.diagnose_zustaende = None
        m.cfg = alt
        m.zero_grad(set_to_none=True)
    with torch.no_grad():
        norm = [float(z.norm(dim=-1).mean()) for z in zs]
        aenderung = [float(((zs[t] - zs[t - 1]).norm(dim=-1) / zs[t - 1].norm(dim=-1).clamp(min=1e-6)).mean()) for t in range(1, len(zs))]
        lay, mit_h = alt.layout, alt.an("hypothesen")
        gruppen = ("stern", "beobachtung", "steuerung") + (("hypothesen",) if mit_h else ())
        # mittleres Update-Tor je Platzgruppe und Schritt (bei additiv das feste alpha, bei interpolation/gru je Stern gelernt)
        tore = {g: [float(t_[lay.bereich(g, mit_h)].mean()) for t_ in tore_je_schritt] for g in gruppen}
        tor = torch.stack(tore_je_schritt).mean(0) if tore_je_schritt else torch.sigmoid(m.f.alpha)
        return {"z_norm_je_schritt": norm, "relative_aenderung_je_schritt": aenderung, "gradient_z_je_schritt": gradient,   # Betrag je Zustandsvektor für den über alle Ziele gemittelten Verlust
                "gradient_z_relativ_zum_letzten": [g / gradient[-1] if gradient[-1] > 0 else None for g in gradient],
                "nll_haupt_je_schritt": [float(nll(v, mh)) for v in a.schritte],
                "nll_kontrolle_je_schritt": [float(nll(v, mk)) for v in a.schritte] if mk.any() else None,
                "wege_je_schritt": [{w: float(g.mean()) for w, g in s["gewichte"].items()} for s in a.spur if "gewichte" in s],
                "update_tore_je_gruppe_und_schritt": tore, "update_tore_mittel_je_platz": tor.tolist(), "aktualisierung": alt.stellung("aktualisierung"),
                "trainierte_schritte": alt.schritte,
                "erwartete_schritte": None if a.abschluss is None else float(a.abschluss.mean()), "ausgefuehrte_schritte": schritte}


@torch.no_grad()
def zustand(m: OmegaXS, welt: Welt, idx: np.ndarray, geraet: torch.device, rng: np.random.Generator) -> np.ndarray:
    """Mittel der Stern- und Beobachtungsplätze nach dem letzten Schritt, nichts verdeckt."""
    alt = m.cfg
    m.cfg = alt.mit(spur="an")
    teile = []
    for a in range(0, len(idx), 4096):
        e, _, _ = welt.stapel(idx[a:a + 4096], m.cfg, rng, geraet, verdeckt=[], bedingung_zufall=False)
        e.spektrum_zu = None if e.spektrum is None else torch.zeros_like(e.spektrum_zu)
        e.nicht_abgefragt = None
        aus = m(e)
        z = [s["z"] for s in aus.spur if "z" in s][-1]
        lay = alt.layout
        teile.append(torch.cat([z[:, lay.bereich("stern", alt.an("hypothesen"))].mean(1), z[:, lay.bereich("beobachtung", alt.an("hypothesen"))].mean(1)], -1).numpy())
    m.cfg = alt
    return np.concatenate(teile)


def _r2_linear(x: np.ndarray, y: np.ndarray) -> float:
    """Lineare Sonde (Ridge, geschlossene Form), Hälfte lernen, Hälfte prüfen."""
    n = len(y) // 2
    mu, sd = x[:n].mean(0), x[:n].std(0) + 1e-9
    a, b = (x[:n] - mu) / sd, (x[n:] - mu) / sd
    a, b = np.c_[a, np.ones(len(a))], np.c_[b, np.ones(len(b))]
    w = np.linalg.solve(a.T @ a + 1e-2 * np.eye(a.shape[1]), a.T @ y[:n])
    rest = y[n:] - b @ w
    return float(1 - rest.var() / y[n:].var())


def sonden(m: OmegaXS, welt: Welt, rng: np.random.Generator, geraet: torch.device) -> dict:
    """Ist die bekannte Wahrheit aus Z linear ablesbar? Auslesbar heißt nicht genutzt (Hinweis vom 21.12.2026)."""
    m.eval()
    idx = rng.choice(welt.pruefen, min(20_000, len(welt.pruefen)), replace=False)
    z = zustand(m, welt, idx, geraet, rng)
    roh = (welt._eingaben["m_dr4"][idx] - welt.mitte) / welt.breite
    roh = np.c_[np.nan_to_num(roh), np.isfinite(roh)]
    aus = {}
    for name in ("wahr_entfernungsmodul", "wahr_a_v", "wahr_mh"):
        y = welt.wahrheit(name, idx).astype(float)
        aus[name] = {"aus_z": _r2_linear(z, y), "aus_rohmerkmalen": _r2_linear(roh, y)}
    return aus


@torch.no_grad()
def rauschprobe(m: OmegaXS, welt: Welt, rng: np.random.Generator, geraet: torch.device) -> dict:
    """W3 verdeckt. Drei Prüfungen, die sich ergänzen (Hinweis 21.12.2026):
    (a) Eingriff: verdeckter Wert und Fehler völlig anders, die Vorhersage muss gleich bleiben (direkter Weg).
    (b) Regression auf das gezogene Rauschen von G (sichtbar) und W3 (unsichtbar), MIT dem rauschfreien G−W3 als Kontrolle.
        Ohne Kontrolle ist sie verzerrt: es zählen nur erkannte W3-Werte, und die Erkennung hängt vom verrauschten Wert ab;
        dort korreliert das Rauschen mit dem wahren Wert (Fehler bis 21.12.2026: Anteil 1,14 statt etwa 0).
    (c) DR3 gegen DR4 wie bei echten Sternen."""
    m.eval()
    i = welt.kanaele.index("g_w3")
    gruppe = [i]
    idx = welt.pruefen[np.isfinite(welt._eingaben["m_dr4"][welt.pruefen, i]) & np.isfinite(welt._eingaben["m_dr3"][welt.pruefen, i])][:20_000]

    def mitte(release: str, eingriff: bool = False) -> np.ndarray:
        e, _, _ = welt.stapel(idx, m.cfg, np.random.default_rng(ZUFALL + 7), geraet, verdeckt=gruppe, release=release, bedingung_zufall=False)
        e.nicht_abgefragt = None
        if eingriff:
            e.x[:, i] += 3.0
            e.lg_fehler[:, i] = -0.5
        a = m(e)
        return ((a.gewicht.exp() * a.mitte).sum(-1)[:, i] * welt.breite[i] + welt.mitte[i]).cpu().numpy()
    p4, p3, p_eingriff = mitte("dr4"), mitte("dr3"), mitte("dr4", eingriff=True)
    r_g, r_w3 = welt.wahrheit("prozess_dr4_rauschen_g", idx), welt.wahrheit("prozess_dr4_rauschen_w3mpro", idx)
    rauschfrei = welt.wahrheit("prozess_dr4_erwartet_g", idx) - welt.wahrheit("prozess_dr4_erwartet_w3mpro", idx)

    def regression(X: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
        beta = np.linalg.lstsq(X, p4, rcond=None)[0]
        rest = p4 - X @ beta
        se = np.sqrt(np.diag(rest.var() * len(p4) / (len(p4) - X.shape[1]) * np.linalg.inv(X.T @ X)))
        return beta, se
    b0, s0 = regression(np.c_[np.ones(len(idx)), r_g, -r_w3])
    b1, s1 = regression(np.c_[np.ones(len(idx)), r_g, -r_w3, rauschfrei])
    d_pred, d_x = p4 - p3, welt._eingaben["m_dr4"][idx, i] - welt._eingaben["m_dr3"][idx, i]
    return {"sterne": len(idx), "eingriff_max_aenderung": float(np.abs(p4 - p_eingriff).max()),
            "anteil_rauschen_w3_unsichtbar": float(b1[2]), "anteil_rauschen_w3_unsichtbar_fehler": float(s1[2]),
            "anteil_rauschen_g_sichtbar": float(b1[1]), "anteil_rauschen_g_sichtbar_fehler": float(s1[1]),
            "ohne_kontrolle_verzerrt": {"w3": float(b0[2]), "w3_fehler": float(s0[2]), "g": float(b0[1])},
            "korrelation_rauschen_wahrwert_in_auswahl": float(np.corrcoef(r_w3, welt.wahrheit("prozess_dr4_erwartet_w3mpro", idx))[0, 1]),
            "dr3_dr4_anteil": float(np.cov(d_pred, d_x)[0, 1] / np.var(d_x))}


@torch.no_grad()
def verlustanteile(m: OmegaXS, welt: Welt, rng: np.random.Generator, geraet: torch.device) -> dict:
    """Anteil jedes Kanals am Verlust L1 und Anteil der begrenzten Zielwerte; dazu die NLL derselben Ziele ohne Begrenzung."""
    m.eval()
    idx = rng.choice(welt.pruefen, min(8192, len(welt.pruefen)), replace=False)
    e, ziel, maske = welt.stapel(idx, m.cfg, rng, geraet, bedingung_zufall=False)
    e.nicht_abgefragt = None
    a = m(e)
    k = m.bewertet
    roh = torch.as_tensor(np.nan_to_num(welt.rohziel(idx)[:, :k]), dtype=torch.float32, device=geraet)
    mk = maske[:, :k]
    nll = -log_dichte(ziel[:, :k], a.gewicht, a.mitte, a.breite) * mk
    nll_roh = -log_dichte(roh, a.gewicht, a.mitte, a.breite) * mk
    begrenzt = (roh.abs() > 50) & mk
    gesamt = float(nll.sum())
    return {"ziele": int(mk.sum()), "nll_mittel": gesamt / max(int(mk.sum()), 1),
            "je_kanal": {welt.kanaele[i]: {"ziele": int(mk[:, i].sum()), "im_hauptverlust": welt.kanaele[i] not in KONTROLLMERKMALE, "anteil_am_verlust": float(nll[:, i].sum()) / gesamt,
                                           "begrenzte_ziele": int(begrenzt[:, i].sum()),
                                           "anteil_begrenzter_am_verlust": float(nll[:, i][begrenzt[:, i]].sum()) / gesamt,
                                           "nll_mittel": float(nll[:, i].sum() / mk[:, i].sum().clamp(min=1)),
                                           "nll_mittel_ohne_begrenzung": float(nll_roh[:, i].sum() / mk[:, i].sum().clamp(min=1))}
                         for i in range(k)}}


def training(cfg: Konfiguration, welt: Welt, geraet: torch.device, durchgaenge: int, ziel: Path,
             tiefen: tuple[int, int] | None = None, lernsterne: np.ndarray | None = None, samen: int = ZUFALL,
             kanal_gewichte: dict[str, float] | None = None, l5_gewicht: float = 1.0, modell_bauen=None) -> dict:
    """tiefen: (kleinste, größte) Schrittzahl, je Stapel gleichverteilt gezogen; None = immer cfg.schritte (Referenz).
    kanal_gewichte, l5_gewicht: Lernziele (Versuch B3); modell_bauen: anderes Modell mit derselben Schnittstelle (Kontrolle B5).
    Ohne diese Angaben rechnet das Training wie zuvor."""
    torch.manual_seed(samen)
    rng = np.random.default_rng(samen)
    lernen = welt.lernen if lernsterne is None else lernsterne
    m = (modell_bauen or baue)(cfg, welt, geraet)
    gewicht_t = None
    if kanal_gewichte:
        gewicht_t = torch.tensor([kanal_gewichte.get(n, 1.0) for n in welt.kanaele[:welt.bewertet]], device=geraet)
    # Gedächtnis: versioniert, nur lesbar, aus Lernsternen der Modellwelt (Mittel der Eingabe-Bausteine, nichts verdeckt)
    with torch.no_grad():
        auswahl = rng.choice(lernen, m.gedaechtnis_x.shape[0], replace=False)
        e, _, _ = welt.stapel(auswahl, cfg, rng, geraet, verdeckt=[], bedingung_zufall=False)
        # gespeichert werden die Belege; kodiert wird bei jedem Lesen mit dem aktuellen Encoder
        m.setze_gedaechtnis(e.x, e.da, e.lg_fehler, f"modellwelt-{ZUFALL}-lernsterne")
    opt = torch.optim.AdamW(m.parameters(), lr=1e-3, weight_decay=1e-4)
    stapel = 1024
    verlauf = []
    with Steckbrief("training_" + ("voll" if cfg.an("residuen") else "neutral"), ziel) as brief:
        start = time.perf_counter()
        for d in range(durchgaenge):
            reihe = rng.permutation(lernen)
            summe: dict[str, float] = {}
            for a in range(0, len(reihe) - stapel + 1, stapel):
                idx = reihe[a:a + stapel]
                e, z, mk = welt.stapel(idx, cfg, rng, geraet)
                u = torch.as_tensor(welt.wahrheit("ursache_dr4", idx), dtype=torch.long, device=geraet)
                t_stapel = int(rng.integers(tiefen[0], tiefen[1] + 1)) if tiefen is not None else None
                werte = ziele(m, e, z, mk, u, t_stapel, gewicht_t)
                verlust = sum((l5_gewicht if n == "L5" else 1.0) * werte[n] for n in ("L1", "L3", "L5") if n in werte) + 0.01 * werte.get("aufwand", 0.0)   # Kontrolle nie
                opt.zero_grad(set_to_none=True)
                verlust.backward()  # type: ignore[union-attr]
                torch.nn.utils.clip_grad_norm_(m.parameters(), 1.0)
                opt.step()
                for n, w in werte.items():
                    summe[n] = summe.get(n, 0.0) + float(w.detach()) if isinstance(w, torch.Tensor) else float(w)
            schritte = max(len(reihe) // stapel, 1)
            verlauf.append({n: w / schritte for n, w in summe.items()})
            print(f"Durchgang {d + 1}/{durchgaenge}: " + ", ".join(f"{n} {w / schritte:.3f}" for n, w in summe.items()), flush=True)
            if not all(np.isfinite(list(verlauf[-1].values()))):
                raise RuntimeError("Training entgleist")
        brief.melde(gesehene_sterne=durchgaenge * len(lernen), epochen=durchgaenge, parameter=sum(p.numel() for p in m.parameters()))
    torch.save({"netz": m.state_dict(), "cfg": repr(cfg), "gedaechtnis_version": m.gedaechtnis_version}, ziel / "netz.pt")
    return {"verlauf": verlauf, "sekunden": time.perf_counter() - start, "parameter": sum(p.numel() for p in m.parameters()), "modell": m}


def ressourcen(geraet: torch.device) -> dict:
    """Speicher und Zeit je Breite (XS, S, M) mit allen Wegen, Stapel 2048, ein Vorwärts- und Rückwärtsdurchgang."""
    from omega.xs_pruefung import KANAELE, fuelle, zufall
    aus = {}
    for name, breite, koepfe in (("XS", 32, 4), ("S", 192, 8), ("M", 256, 8)):
        cfg = Konfiguration(breite=breite, koepfe=koepfe).mit(**VOLL)
        m = fuelle(OmegaXS(cfg, KANAELE, 13, [0.0] * len(KANAELE), [1.0] * len(KANAELE))).to(geraet)
        e = zufall(2048, mit_anfragen=True)
        e = Eingabe(*(t.to(geraet) if isinstance(t, torch.Tensor) else t for t in (e.x, e.da, e.zu, e.lg_fehler, e.spektrum, e.spektrum_zu,
                                                                                  e.bedingung, e.nicht_abgefragt, e.roh_g)))
        if geraet.type == "cuda":
            torch.cuda.reset_peak_memory_stats(geraet)
            torch.cuda.synchronize(geraet)
        zeiten = []
        for _ in range(4):
            t0 = time.perf_counter()
            a = m(e)
            (a.mitte.mean() + a.hypothesen.mean()).backward()  # type: ignore[union-attr]
            if geraet.type == "cuda":
                torch.cuda.synchronize(geraet)
            zeiten.append(time.perf_counter() - t0)
        aus[name] = {"breite": breite, "parameter": sum(p.numel() for p in m.parameters()), "s_je_stapel": float(np.median(zeiten[1:])),
                     "spitze_grafikspeicher_mb": float(torch.cuda.max_memory_allocated(geraet) / 2 ** 20) if geraet.type == "cuda" else None}
        del m
    return aus


def main() -> None:
    geraet = torch.device("cpu") if "cpu" in sys.argv else torch.device("cuda", max(range(torch.cuda.device_count()),
                                                                                       key=lambda i: torch.cuda.get_device_properties(i).multi_processor_count))
    ORDNER.mkdir(parents=True, exist_ok=True)
    if "ressourcen" in sys.argv:
        (ORDNER / "ressourcen.json").write_text(json.dumps(ressourcen(geraet), indent=1), encoding="utf-8")
        return
    welt = Welt(anzahl=20_000 if PROBE else None)
    ergebnis: dict = {"welt": str(WELT), "sterne": welt.n, "operator_wege": list(OperatorF.WEGE), "begrenzung_pruefsterne": welt.begrenzung(),
                      "kontrollmerkmale_nicht_im_hauptverlust": list(KONTROLLMERKMALE)}
    for name, cfg in (("neutral", neutral()), ("voll", neutral().mit(**VOLL))):
        ziel = ORDNER / ("probe" if PROBE else "") / name
        ziel.mkdir(parents=True, exist_ok=True)
        t = training(cfg, welt, geraet, 1 if PROBE else 6, ziel)
        m = t.pop("modell")
        rng = np.random.default_rng(ZUFALL + 1)
        ergebnis[name] = {"training": t, "stabilitaet": stabilitaet(m, welt, rng, geraet), "sonden": sonden(m, welt, rng, geraet),
                          "rauschprobe": rauschprobe(m, welt, rng, geraet),
                          "verlustanteile": verlustanteile(m, welt, rng, geraet)}
        if name == "voll":
            m.train()
            ergebnis[name]["gradientenkonflikte"] = gradientenkonflikte(m, welt, rng, geraet)
        (ORDNER / ("probe" if PROBE else "") / "ergebnis.json").write_text(json.dumps(ergebnis, indent=1, ensure_ascii=False), encoding="utf-8")
        print(name, "fertig", flush=True)


if __name__ == "__main__":
    main()
