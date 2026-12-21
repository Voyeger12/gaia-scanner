"""Omega-XS: das erste neuronale Gesamtsystem von Omega (.venv-ki). Jeder Mechanismus in kleinster echter Form, in EINEM Netz.

Schnittstellen und Schalter: omega/schnittstellen.py. Größere Stufen benutzen denselben Code mit größerer Breite (Fassung 5, 6.5).

Ein Durchgang:
  1. Kanal-Encoder machen aus den Belegen Bausteine (Wert, Messfehler, Zustand; verdeckte Kanäle zeigen weder Wert noch Fehler).
  2. Operator F schreibt den Zustand Z, mehrmals mit denselben Gewichten. Jeder Weg (Belege, Residuen, Gedächtnis, Spektrum,
     angeforderte Messung) hat eine eigene Cross-Attention; ihr Beitrag wird mit dem Gewicht des Koordinators multipliziert und
     addiert. Die Hypothesen sind Plätze in Z; ihre Rückkopplung läuft über die Self-Attention (oder den Mixer) über alle
     Plätze, nicht über einen eigenen Weg. Ein Tor alpha je Platz (gelernt, aber nicht vom Stern abhängig) begrenzt die Änderung.
  3. Die Vorhersage liest Z und gibt je bewertetem Kanal eine Gauß-Mischung (wie Argus 1.0). Physik-Pfad: abs_g = G − µ + Rest.
  4. Residuen der sichtbaren Belege gehen in den nächsten Schritt; die geprüfte Gruppe ist verdeckt und bleibt es (6.1).
"""

from __future__ import annotations

import math
from dataclasses import dataclass, field

import torch
from torch import Tensor, nn

from argus.netz import GLOCKEN, log_dichte
from omega.schnittstellen import Konfiguration

WELLEN = 8
URSACHEN = 4
SPEKTRUM = 8


@dataclass
class Eingabe:
    """Belege eines Stapels, genormt. zu: verdeckt (geprüfte Gruppe); da: gemessen; vorrat: Werte nicht abgefragter Kanäle, die
    eine Anfrage liefern könnte (nur in der Modellwelt oder über das Datentor), sonst None."""
    x: Tensor                      # (B,K) genormte Werte
    da: Tensor                     # (B,K) gemessen
    zu: Tensor                     # (B,K) verdeckt
    lg_fehler: Tensor              # (B,K) log10 des genormten Fehlers, NaN = unbekannt
    spektrum: Tensor | None = None       # (B,8)
    spektrum_zu: Tensor | None = None    # (B,) Spektrum verdeckt
    bedingung: Tensor | None = None      # (B,) 0 = DR4, 1 = DR3
    nicht_abgefragt: Tensor | None = None  # (B,K) vorhanden, aber noch nicht abgefragt
    roh_g: Tensor | None = None          # (B,) G in Magnituden, für den Physik-Pfad


@dataclass
class Ausgabe:
    gewicht: Tensor
    mitte: Tensor
    breite: Tensor
    schritte: list[tuple[Tensor, Tensor, Tensor]] = field(default_factory=list)   # Vorhersage nach jedem Schritt (Ziel L2)
    hypothesen: Tensor | None = None
    latent: tuple[Tensor, Tensor] | None = None      # (Vorhersage, Ziel) für L4
    gewichte_wege: list[dict[str, Tensor]] = field(default_factory=list)
    abschluss: Tensor | None = None                   # erwartete Schrittzahl je Stern (gelernt) oder None
    ausgefuehrte_schritte: Tensor | None = None       # tatsächlich gerechnete Schritte je Stern
    angefragt: list[Tensor] = field(default_factory=list)
    spur: list[dict] = field(default_factory=list)
    entfernungsmodul: Tensor | None = None


class KanalEncoder(nn.Module):
    def __init__(self, kanaele: int, breite: int) -> None:
        super().__init__()
        self.name = nn.Parameter(torch.randn(kanaele, breite) * 0.02)
        self.fehlt = nn.Parameter(torch.randn(kanaele, breite) * 0.02)
        self.verdeckt = nn.Parameter(torch.randn(kanaele, breite) * 0.02)
        self.register_buffer("wellen", math.pi * 2.0 ** torch.arange(-2, WELLEN - 2))
        self.wert = nn.Sequential(nn.Linear(1 + 2 * WELLEN, breite), nn.GELU(), nn.Linear(breite, breite))
        self.fehler = nn.Linear(2, breite)

    def forward(self, x: Tensor, da: Tensor, zu: Tensor, lg_fehler: Tensor) -> Tensor:
        sichtbar = da & ~zu
        w = torch.where(sichtbar, x, 0.0)[..., None]
        p = w * self.wellen
        bekannt = sichtbar & torch.isfinite(lg_fehler)
        f = torch.stack([torch.where(bekannt, lg_fehler, 0.0), bekannt.float()], -1)
        e = self.wert(torch.cat([w, p.sin(), p.cos()], -1)) + self.fehler(f)
        leer = torch.where(zu[..., None], self.verdeckt, self.fehlt)
        return torch.where(sichtbar[..., None], e, leer) + self.name


class Pfad(nn.Module):
    """Cross-Attention vom Zustand auf die Bausteine eines Wegs."""

    def __init__(self, breite: int, koepfe: int) -> None:
        super().__init__()
        self.norm_kv = nn.LayerNorm(breite)
        self.attn = nn.MultiheadAttention(breite, koepfe, batch_first=True)

    def forward(self, q: Tensor, kv: Tensor) -> Tensor:
        k = self.norm_kv(kv)
        return self.attn(q, k, k, need_weights=False)[0]


class OperatorF(nn.Module):
    WEGE = ("belege", "residuen", "gedaechtnis", "spektrum", "anfragen")

    def __init__(self, breite: int, koepfe: int, plaetze: int, art: str) -> None:
        super().__init__()
        self.art = art
        self.norm_q = nn.LayerNorm(breite)
        self.pfade = nn.ModuleDict({w: Pfad(breite, koepfe) for w in self.WEGE})
        self.norm_s = nn.LayerNorm(breite)
        if art == "attention":
            self.selbst: nn.Module = nn.MultiheadAttention(breite, koepfe, batch_first=True)
        else:
            self.selbst = nn.Sequential(nn.Linear(plaetze, 2 * plaetze), nn.GELU(), nn.Linear(2 * plaetze, plaetze))  # mischt die Plätze
        self.norm_m = nn.LayerNorm(breite)
        self.mlp = nn.Sequential(nn.Linear(breite, 4 * breite), nn.GELU(), nn.Linear(4 * breite, breite))
        self.alpha = nn.Parameter(torch.zeros(plaetze))          # Tor je Platz, sigmoid(0) = 0,5

    def forward(self, z: Tensor, kontext: dict[str, Tensor], gewicht: dict[str, Tensor]) -> Tensor:
        q = self.norm_q(z)
        h = z + self.pfade["belege"](q, kontext["belege"])
        for w in self.WEGE[1:]:
            if w in kontext:
                h = h + gewicht[w][:, None, None] * self.pfade[w](q, kontext[w])
        s = self.norm_s(h)
        if self.art == "attention":
            h = h + self.selbst(s, s, s, need_weights=False)[0]
        else:                                                   # Mixer: ein MLP über die Plätze statt Self-Attention (R09)
            h = h + self.selbst(s.transpose(1, 2)).transpose(1, 2)
        h = h + self.mlp(self.norm_m(h))
        a = torch.sigmoid(self.alpha[:z.shape[1]])[None, :, None]
        return z + a * (h - z)


class Vorhersage(nn.Module):
    def __init__(self, bewertet: int, breite: int, koepfe: int) -> None:
        super().__init__()
        self.bewertet = bewertet
        self.frage = nn.Parameter(torch.randn(bewertet, breite) * 0.02)
        self.bedingung = nn.Embedding(2, breite)
        nn.init.zeros_(self.bedingung.weight)
        self.norm = nn.LayerNorm(breite)
        self.attn = nn.MultiheadAttention(breite, koepfe, batch_first=True)
        self.aus = nn.Linear(breite, 3 * GLOCKEN)
        nn.init.normal_(self.aus.weight, std=0.01)
        with torch.no_grad():
            grund = torch.zeros(3 * GLOCKEN)
            grund[GLOCKEN:2 * GLOCKEN] = torch.linspace(-1, 1, GLOCKEN)
            self.aus.bias.copy_(grund)

    def forward(self, z: Tensor, bedingung: Tensor | None) -> tuple[Tensor, Tensor, Tensor]:
        q = self.frage.expand(z.shape[0], -1, -1)
        if bedingung is not None:
            q = q + self.bedingung(bedingung)[:, None]
        k = self.norm(z)
        o = self.aus(self.attn(q, k, k, need_weights=False)[0]).float()
        gewicht, mitte, breite = o.split(GLOCKEN, -1)
        return gewicht.log_softmax(-1), mitte, breite.clamp(-7, 3)


class OmegaXS(nn.Module):
    def __init__(self, cfg: Konfiguration, kanaele: list[str], bewertet: int, norm_mitte: list[float], norm_breite: list[float],
                 gedaechtnis: int = 64) -> None:
        super().__init__()
        self.cfg, self.kanaele, self.bewertet = cfg, list(kanaele), bewertet
        d, h = cfg.breite, cfg.koepfe
        lay = cfg.layout
        self.s_max = lay.plaetze(True)
        self.encoder = KanalEncoder(len(kanaele), d)
        self.spektrum_encoder = nn.Sequential(nn.Linear(SPEKTRUM, d), nn.GELU(), nn.Linear(d, d))
        self.spektrum_fehlt = nn.Parameter(torch.randn(1, 1, d) * 0.02)
        self.residuum = nn.Linear(2, d)
        self.plaetze = nn.Parameter(torch.randn(self.s_max, d) * 0.02)
        self.f = OperatorF(d, h, lay.plaetze(cfg.an("hypothesen")), cfg.stellung("operator"))
        self.vorhersage = Vorhersage(bewertet, d, h)
        self.mu = nn.Linear(d, 1)                                     # Entfernungsmodul aus den Beobachtungsplätzen (Physik-Pfad)
        self.hypothesen = nn.Linear(d, URSACHEN)
        self.latent = nn.Linear(d, d)
        self.koordinator = nn.Linear(d, len(OperatorF.WEGE) + 1)     # Gewicht je Weg und Abschluss
        self.anfrage = nn.Linear(d, len(kanaele))
        # Gedächtnis: nur lesbar, versioniert, nie im Training verändert (6.3)
        self.register_buffer("gedaechtnis", torch.zeros(gedaechtnis, d))
        self.gedaechtnis_version = "leer"
        self.register_buffer("norm_mitte", torch.tensor(norm_mitte, dtype=torch.float32))
        self.register_buffer("norm_breite", torch.tensor(norm_breite, dtype=torch.float32))
        self.diagnose_zustaende: list[Tensor] | None = None
        self.i_absg = self.kanaele.index("abs_g")
        self.i_gmag = self.kanaele.index("g_mag")

    def setze_gedaechtnis(self, eintraege: Tensor, version: str) -> None:
        with torch.no_grad():
            self.gedaechtnis.copy_(eintraege)
        self.gedaechtnis_version = version

    # ------------------------------------------------------------------ Teile
    def _gewichte(self, z: Tensor, r_mittel: Tensor | None, wege: list[str]) -> tuple[dict[str, Tensor], Tensor | None]:
        b = z.shape[0]
        stellung = self.cfg.stellung("koordination")
        if stellung == "fest":
            return {w: torch.ones(b, device=z.device) for w in wege}, None
        s = z[:, self.cfg.layout.bereich("steuerung", self.cfg.an("hypothesen"))].mean(1)
        logits = self.koordinator(s)
        if stellung == "gelernt":
            g = {w: torch.sigmoid(logits[:, OperatorF.WEGE.index(w)]) for w in wege}
            return g, torch.sigmoid(logits[:, -1])
        # Regel (vor dem Versuch festgelegt): Residuen nur, solange sie im Mittel über einer Streuung liegen; alles andere offen
        g = {w: torch.ones(b, device=z.device) for w in wege}
        if "residuen" in g and r_mittel is not None:
            g["residuen"] = (r_mittel > 1.0).float()
        return g, None

    def _residuen(self, e: Eingabe, vorhersage: tuple[Tensor, Tensor, Tensor]) -> tuple[Tensor, Tensor]:
        gewicht, mitte, breite = vorhersage
        p = gewicht.exp()
        m = (p * mitte).sum(-1)
        s = (p * breite.exp()).sum(-1)
        x = e.x[:, :self.bewertet]
        sichtbar = (e.da & ~e.zu)[:, :self.bewertet]
        r = torch.where(sichtbar, (x - m) / s, 0.0)
        token = self.residuum(torch.stack([r, sichtbar.float()], -1)) + self.encoder.name[:self.bewertet]
        mittel = (r.abs() * sichtbar).sum(1) / sichtbar.sum(1).clamp(min=1)
        return token, mittel

    def _physik(self, z: Tensor, e: Eingabe, vorhersage: tuple[Tensor, Tensor, Tensor], da: Tensor) -> tuple[tuple[Tensor, Tensor, Tensor], Tensor]:
        """da: was in diesem Schritt sichtbar ist (ohne noch nicht Abgefragtes). Fehler bis 21.12.2026: hier stand e.da, damit
        ging G auch ein, solange es noch nicht abgefragt war."""
        gewicht, mitte, breite = vorhersage
        beob = z[:, self.cfg.layout.bereich("beobachtung", self.cfg.an("hypothesen"))].mean(1)
        mu = self.mu(beob)[:, 0]
        g_sichtbar = (da & ~e.zu)[:, self.i_gmag]
        if e.roh_g is None:
            g_roh = e.x[:, self.i_gmag] * self.norm_breite[self.i_gmag] + self.norm_mitte[self.i_gmag]
        else:
            g_roh = e.roh_g
        phys = (g_roh - mu - self.norm_mitte[self.i_absg]) / self.norm_breite[self.i_absg]
        neu = mitte.clone()
        neu[:, self.i_absg] = torch.where(g_sichtbar[:, None], phys[:, None] + mitte[:, self.i_absg], mitte[:, self.i_absg])
        return (gewicht, neu, breite), mu

    def _fehler(self, breite: Tensor, e: Eingabe) -> Tensor:
        f = torch.where(torch.isfinite(e.lg_fehler), 10 ** e.lg_fehler, 0.0)[:, :self.bewertet]
        return 0.5 * torch.log((2 * breite).exp() + f[..., None] ** 2)

    # ------------------------------------------------------------------ Durchgang
    def forward(self, e: Eingabe, schritte: int | None = None) -> Ausgabe:
        cfg, lay = self.cfg, self.cfg.layout
        mit_h = cfg.an("hypothesen")
        b = e.x.shape[0]
        t_max = schritte or cfg.schritte
        da = e.da.clone()
        # anforderbar ist nur, was gemessen und nicht verdeckt ist (sonst würde eine Anfrage einen nicht gemessenen Wert sichtbar machen)
        nicht_abgefragt = (e.nicht_abgefragt & e.da & ~e.zu) if e.nicht_abgefragt is not None else None
        if nicht_abgefragt is not None:
            # VOR dem ersten Kodieren: nicht Abgefragtes ist noch nicht sichtbar (Fehler bis 21.12.2026: die Belege wurden vorher
            # kodiert, alle nicht abgefragten Werte waren damit von Anfang an sichtbar)
            da = da & ~nicht_abgefragt
        z = self.plaetze[:lay.plaetze(mit_h)].expand(b, -1, -1)
        kontext = {"belege": self.encoder(e.x, da, e.zu, e.lg_fehler)}
        if cfg.an("gedaechtnis"):
            kontext["gedaechtnis"] = self.gedaechtnis.expand(b, -1, -1)
        if cfg.an("spektrum") and e.spektrum is not None:
            tok = self.spektrum_encoder(torch.nan_to_num(e.spektrum))[:, None]
            verdeckt = e.spektrum_zu if e.spektrum_zu is not None else torch.zeros(b, dtype=torch.bool, device=e.x.device)
            kontext["spektrum"] = torch.where(verdeckt[:, None, None], self.spektrum_fehlt.expand(b, 1, -1), tok)
        aus = Ausgabe(*[torch.empty(0)] * 3)
        wege = [w for w in OperatorF.WEGE[1:] if w in kontext or (w == "residuen" and cfg.an("residuen")) or (w == "anfragen" and cfg.an("anfragen"))]
        r_mittel, vorher = None, None
        rest = torch.ones(b, device=e.x.device)                       # Wahrscheinlichkeit, noch nicht abgeschlossen (gelernt)
        anteile: list[Tensor] = []
        schritte_je_stern = torch.zeros(b, device=e.x.device)
        x = e.x
        for t in range(t_max):
            gewicht, abschluss = self._gewichte(z, r_mittel, wege)
            z = self.f(z, kontext, gewicht)
            if self.diagnose_zustaende is not None:               # nur Messung (Gradient je Schritt), ändert nichts am Rechenweg
                z.retain_grad()
                self.diagnose_zustaende.append(z)
            v = self.vorhersage(z, e.bedingung if cfg.an("beobachtungsmodell") else None)
            if cfg.an("physik"):
                v, mu = self._physik(z, e, v, da)
                aus.entfernungsmodul = mu
            v = (v[0], v[1], self._fehler(v[2], e))
            aus.schritte.append(v)
            aus.gewichte_wege.append(gewicht)
            schritte_je_stern = schritte_je_stern + rest
            if abschluss is not None:                                 # gelernter Abschluss (ACT-artig): Anteil dieses Schritts
                p = abschluss if t < t_max - 1 else torch.ones_like(abschluss)   # der letzte Schritt übernimmt den Rest: Summe 1
                anteile.append(rest * p)
                rest = rest * (1 - p)
            if cfg.an("residuen"):
                tok, r_mittel = self._residuen(Eingabe(x, da, e.zu, e.lg_fehler), v)
                kontext["residuen"] = tok
            if cfg.an("anfragen") and nicht_abgefragt is not None:
                # Angefordert werden darf nur, was vorhanden, noch nicht abgefragt und NICHT Teil der geprüften Gruppe ist (6.1)
                nicht_abgefragt = nicht_abgefragt & ~e.zu
                s = self.anfrage(z.mean(1)).masked_fill(~nicht_abgefragt, -1e9)
                wahl = s.argmax(-1)
                hat = nicht_abgefragt.any(1)
                neu = nn.functional.one_hot(wahl, len(self.kanaele)).bool() & hat[:, None]
                aus.angefragt.append(torch.where(hat, wahl, -1))
                # Vorwärts hart (nur der gewählte Kanal wird sichtbar, alle anderen gehen mit exakt 0 ein); rückwärts über die weichen
                # Wahlwahrscheinlichkeiten (Straight-Through). Der Gradient trägt im Training Information über nicht gewählte Werte
                # zum Anfragekopf: ein Lernsignal, keine Eingabe; in der Bewertung gibt es keinen Gradienten.
                weich = torch.softmax(s, -1) * hat[:, None]
                faktor = neu.float() + weich - weich.detach()
                # Imagination nur für die Spur, nie als Beleg (6.8): Erwartungswert der Vorhersage für den gewählten Kanal
                if cfg.an("spur"):
                    # nur für bewertete Kanäle gibt es eine Vorhersage; ohne Anfrage oder für andere Kanäle: NaN (Fehler bis 21.12.2026:
                    # dort stand die Vorhersage eines falschen Kanals)
                    i = wahl.clamp(max=self.bewertet - 1)
                    bild = (v[0].exp() * v[1]).sum(-1).gather(1, i[:, None])[:, 0]
                    bild = torch.where(hat & (wahl < self.bewertet), bild, torch.full_like(bild, float("nan")))
                    aus.spur.append({"imaginiert": bild.detach().cpu(), "kanal": torch.where(hat, wahl, -1).cpu()})
                if (neu & e.zu).any():
                    raise RuntimeError("Anfrage nach einem verdeckten Prüfmerkmal")
                da = da | neu
                nicht_abgefragt = nicht_abgefragt & ~neu
                kandidaten = self.encoder(x, (da | nicht_abgefragt | neu) & ~e.zu, e.zu, e.lg_fehler)
                kontext["anfragen"] = kandidaten * faktor[..., None]
            if cfg.an("spur"):
                aus.spur.append({"schritt": t, "z": z.detach().cpu(), "gewichte": {w: g.detach().cpu() for w, g in gewicht.items()},
                                 "mitte": v[1].detach().cpu()})
            vorher = v
        assert vorher is not None
        if cfg.stellung("koordination") == "gelernt":
            aus.gewicht, aus.mitte, aus.breite = mische_schritte(aus.schritte, anteile)
            aus.abschluss = schritte_je_stern
        else:
            aus.gewicht, aus.mitte, aus.breite = vorher
        aus.ausgefuehrte_schritte = torch.full((b,), float(t_max), device=e.x.device)
        if mit_h:
            aus.hypothesen = self.hypothesen(z[:, lay.bereich("hypothesen", True)].mean(1))
        if cfg.an("latent") and e.spektrum is not None:
            ziel = self.spektrum_encoder(torch.nan_to_num(e.spektrum)).detach()
            aus.latent = (self.latent(z.mean(1)), ziel)
        return aus


def mische_schritte(schritte: list[tuple[Tensor, Tensor, Tensor]], anteile: list[Tensor]) -> tuple[Tensor, Tensor, Tensor]:
    """Gauß-Mischungen mehrerer Schritte zu EINER Mischung: alle Komponenten aneinandergehängt, log-Gewicht = log(Anteil des
    Schritts) + log-Gewicht im Schritt. Die Anteile müssen sich je Stern zu 1 summieren; dann ist auch die Mischung normiert.
    Mitten und Breiten bleiben unverändert (eine Mischung von Mischungen ist wieder eine Mischung)."""
    summe = torch.stack(anteile).sum(0)
    if not torch.allclose(summe, torch.ones_like(summe), atol=1e-5):
        raise ValueError("Die Anteile der Schritte summieren sich nicht zu 1")
    gewicht = torch.cat([w + torch.log(a.clamp(min=1e-30))[:, None, None] for (w, _, _), a in zip(schritte, anteile)], -1)
    mitte = torch.cat([m for _, m, _ in schritte], -1)
    breite = torch.cat([s for _, _, s in schritte], -1)
    return gewicht, mitte, breite


def nll(aus_vorhersage: tuple[Tensor, Tensor, Tensor], x: Tensor, ziel: Tensor) -> Tensor:
    """Mittlere negative Log-Likelihood der Werte, wo ziel wahr ist (bewertete Kanäle)."""
    gewicht, mitte, breite = aus_vorhersage
    k = gewicht.shape[1]
    d = log_dichte(x[:, :k], gewicht, mitte, breite)
    z = ziel[:, :k]
    return -(d * z).sum() / z.sum().clamp(min=1)
