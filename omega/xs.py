"""Omega-XS: das erste neuronale Gesamtsystem von Omega (.venv-ki). Jeder Mechanismus in kleinster echter Form, in EINEM Netz.

Schnittstellen und Schalter: omega/schnittstellen.py. Größere Stufen benutzen denselben Code mit größerer Breite (Fassung 5, 6.5).

Ein Durchgang:
  1. Kanal-Encoder machen aus den Belegen Bausteine (Wert, Messfehler, Zustand; verdeckte Kanäle zeigen weder Wert noch Fehler).
  2. Operator F schreibt den Zustand Z, mehrmals mit denselben Gewichten. Jeder Weg (Belege, Residuen, Gedächtnis, Spektrum,
     angeforderte Messung) hat eine eigene Cross-Attention; ihr Beitrag wird mit dem Gewicht des Koordinators multipliziert und
     addiert. Die Hypothesen sind Plätze in Z; ihre Rückkopplung läuft über die Self-Attention (oder den Mixer) über alle
     Plätze, nicht über einen eigenen Weg. Ein Tor alpha je Platz (gelernt, aber nicht vom Stern abhängig) begrenzt die Änderung.
  3. Die Vorhersage liest Z und gibt je bewertetem Kanal eine Gauß-Mischung (wie Argus 1.0). Physik-Pfad: abs_g = G − µ, der
     Ausgang des abs_g-Kanals ist dann die Verteilung von µ (siehe _physik).
  4. Nach jedem Schritt außer dem letzten: Residuen der sichtbaren Belege, Koordinator (Wege des nächsten Schritts, Abschluss
     dieses Schritts, beides aus dem gerade geschriebenen Zustand) und Anfrage. Angeforderte Werte werden dauerhaft Belege.
     Die geprüfte Gruppe ist verdeckt und bleibt es (6.1).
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
    anteile: list[Tensor] = field(default_factory=list)  # Anteil jedes Schritts an der Ausgabe (gelernter Abschluss), sonst leer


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

    AKTUALISIERUNGEN = ("additiv", "postnorm", "gru", "interpolation")

    def __init__(self, breite: int, koepfe: int, plaetze: int, art: str, aktualisierung: str = "interpolation") -> None:
        super().__init__()
        if aktualisierung not in self.AKTUALISIERUNGEN:
            raise ValueError(f"unbekannte Aktualisierung {aktualisierung}")
        self.art, self.aktualisierung = art, aktualisierung
        self.norm_q = nn.LayerNorm(breite)
        self.pfade = nn.ModuleDict({w: Pfad(breite, koepfe) for w in self.WEGE})
        self.norm_s = nn.LayerNorm(breite)
        if art == "attention":
            self.selbst: nn.Module = nn.MultiheadAttention(breite, koepfe, batch_first=True)
        else:
            self.selbst = nn.Sequential(nn.Linear(plaetze, 2 * plaetze), nn.GELU(), nn.Linear(2 * plaetze, plaetze))  # mischt die Plätze
        self.norm_m = nn.LayerNorm(breite)
        self.mlp = nn.Sequential(nn.Linear(breite, 4 * breite), nn.GELU(), nn.Linear(4 * breite, breite))
        self.alpha = nn.Parameter(torch.zeros(plaetze))          # Tor je Platz, sigmoid(0) = 0,5 (additiv, postnorm)
        d = breite
        if aktualisierung == "postnorm":
            self.norm_z = nn.LayerNorm(d)
        elif aktualisierung == "gru":
            # Tore je Stern, Platz und Dimension aus (normierter Zustand, Änderung); Kandidat beschränkt (tanh)
            self.tor_u, self.tor_r, self.kandidat = nn.Linear(2 * d, d), nn.Linear(2 * d, d), nn.Linear(2 * d, d)
        elif aktualisierung == "interpolation":
            # konvexe Mischung aus altem Zustand und normiertem Vorschlag; Tor je Stern, Platz und Dimension
            self.tor_g, self.norm_vorschlag = nn.Linear(2 * d, d), nn.LayerNorm(d)
        self.tore: list[Tensor] | None = None          # nur Messung: mittleres Update-Tor je Platz und Schritt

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
        delta = h - z                                            # was dieser Schritt gelesen und gerechnet hat
        if self.aktualisierung in ("additiv", "postnorm"):
            a = torch.sigmoid(self.alpha[:z.shape[1]])[None, :, None]
            if self.tore is not None:
                self.tore.append(a[0, :, 0].detach().cpu())
            # additiv: z + a·Δ. Weil h schon z enthält, skaliert das Tor nur den Zuwachs; es kann nicht zurückziehen
            # (Befund 21.12.2026: kein Fixpunkt, Norm wächst linear, gleiche Drift für alle Sterne)
            neu = z + a * delta
            return self.norm_z(neu) if self.aktualisierung == "postnorm" else neu
        x = torch.cat([q, delta], -1)
        if self.aktualisierung == "gru":
            u, r = torch.sigmoid(self.tor_u(x)), torch.sigmoid(self.tor_r(x))
            if self.tore is not None:
                self.tore.append(u.detach().mean((0, 2)).cpu())
            c = torch.tanh(self.kandidat(torch.cat([r * q, delta], -1)))
            return (1 - u) * z + u * c
        # gesteuerte Interpolation: z' = (1 − g)·z + g·LN(z + Δ), Tor g je Stern, Platz und Dimension. Konvexe Mischung, daher
        # beschränkt; g → 0 behält, g → 1 ersetzt (Revision); Fixpunkt, wenn der Vorschlag gleich dem Zustand ist.
        g = torch.sigmoid(self.tor_g(x))
        if self.tore is not None:
            self.tore.append(g.detach().mean((0, 2)).cpu())
        return (1 - g) * z + g * self.norm_vorschlag(z + delta)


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

    def forward(self, z: Tensor, bedingung: Tensor | None, zusatz: Tensor | None = None) -> tuple[Tensor, Tensor, Tensor]:
        """zusatz: (B,K_bewertet,D), wird zu den Fragen addiert (Physik-Pfad: ob G sichtbar ist)."""
        q = self.frage.expand(z.shape[0], -1, -1)
        if bedingung is not None:
            q = q + self.bedingung(bedingung)[:, None]
        if zusatz is not None:
            q = q + zusatz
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
        # lernbare Gewichtung der Residuen je Kanal (nur Stellung "gewicht"): 2·sigmoid(β), zu Beginn 1 wie die Referenz
        self.residuum_gewicht = nn.Parameter(torch.zeros(bewertet)) if cfg.stellung("residuen_stabil") == "gewicht" else None
        self.plaetze = nn.Parameter(torch.randn(self.s_max, d) * 0.02)
        self.f = OperatorF(d, h, lay.plaetze(cfg.an("hypothesen")), cfg.stellung("operator"), cfg.stellung("aktualisierung"))
        self.vorhersage = Vorhersage(bewertet, d, h)
        # Physik-Pfad: sagt der abs_g-Frage, ob G sichtbar ist (dann ist ihr Ausgang µ, sonst abs_g selbst); null zu Beginn
        self.physik_zustand = nn.Embedding(2, d)
        nn.init.zeros_(self.physik_zustand.weight)
        self.hypothesen = nn.Linear(d, URSACHEN)
        self.latent = nn.Linear(d, d)
        self.koordinator = nn.Linear(d, len(OperatorF.WEGE) + 1)     # Gewicht je Weg und Abschluss
        self.anfrage = nn.Linear(d, len(kanaele))
        self.keine_anfrage = nn.Parameter(torch.randn(1, 1, d) * 0.02)   # Baustein des Anfragewegs, wenn nichts angefordert wurde
        # Gedächtnis: nur lesbar, versioniert, nie im Training verändert (6.3). Gespeichert sind die Belege der Gedächtnissterne,
        # nicht ihre Kodierung: kodiert wird bei jedem Lesen mit dem aktuellen Encoder, damit Gedächtnis und Belege dieselbe
        # Darstellung haben (Fehler bis 21.12.2026: Einträge stammten vom untrainierten Encoder und blieben so).
        k = len(kanaele)
        self.register_buffer("gedaechtnis_x", torch.zeros(gedaechtnis, k))
        self.register_buffer("gedaechtnis_da", torch.zeros(gedaechtnis, k, dtype=torch.bool))
        self.register_buffer("gedaechtnis_lg", torch.full((gedaechtnis, k), float("nan")))
        self.gedaechtnis_version = "leer"
        self.register_buffer("norm_mitte", torch.tensor(norm_mitte, dtype=torch.float32))
        self.register_buffer("norm_breite", torch.tensor(norm_breite, dtype=torch.float32))
        self.diagnose_zustaende: list[Tensor] | None = None
        self.i_absg = self.kanaele.index("abs_g")
        self.i_gmag = self.kanaele.index("g_mag")

    def setze_gedaechtnis(self, x: Tensor, da: Tensor, lg_fehler: Tensor, version: str) -> None:
        """Belege der Gedächtnissterne (genormt wie die Eingabe), eine Zeile je Eintrag."""
        if x.shape != self.gedaechtnis_x.shape or da.shape != x.shape or lg_fehler.shape != x.shape:
            raise ValueError("Gedächtnis: falsche Form")
        with torch.no_grad():
            self.gedaechtnis_x.copy_(torch.where(da, x, 0.0))
            self.gedaechtnis_da.copy_(da)
            self.gedaechtnis_lg.copy_(lg_fehler)
        self.gedaechtnis_version = version

    def gedaechtnis_bausteine(self) -> Tensor:
        """(E,D): je Eintrag das Mittel seiner Kanal-Bausteine, mit dem aktuellen Encoder."""
        if self.gedaechtnis_version == "leer":
            raise RuntimeError("Gedächtnis ist eingeschaltet, aber leer")
        zu = torch.zeros_like(self.gedaechtnis_da)
        return self.encoder(self.gedaechtnis_x, self.gedaechtnis_da, zu, self.gedaechtnis_lg).mean(1)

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
        """Residuen der sichtbaren Belege gegen die Vorhersage dieses Schritts, je nach residuen_stabil stabilisiert. Das Mittel
        für die Regel des Koordinators ist immer das der unveränderten Residuen (die Regel ist so festgelegt)."""
        stabil = self.cfg.stellung("residuen_stabil")
        if stabil == "unterbrochen":                 # kein Gradient zurück durch die Rückkopplung Vorhersage → Residuen
            vorhersage = (vorhersage[0].detach(), vorhersage[1].detach(), vorhersage[2].detach())
        gewicht, mitte, breite = vorhersage
        p = gewicht.exp()
        m = (p * mitte).sum(-1)
        s = (p * breite.exp()).sum(-1)
        x = e.x[:, :self.bewertet]
        sichtbar = (e.da & ~e.zu)[:, :self.bewertet]
        r = torch.where(sichtbar, (x - m) / s, 0.0)
        mittel = (r.abs() * sichtbar).sum(1) / sichtbar.sum(1).clamp(min=1)
        if stabil == "begrenzt":                     # beschränkte Transformation: |r| < 3, nahe 0 unverändert
            r = 3.0 * torch.tanh(r / 3.0)
        elif stabil == "gewicht":
            assert self.residuum_gewicht is not None
            r = r * 2 * torch.sigmoid(self.residuum_gewicht)
        token = self.residuum(torch.stack([r, sichtbar.float()], -1)) + self.encoder.name[:self.bewertet]
        return token, mittel

    def _g_sichtbar(self, e: Eingabe, da: Tensor) -> Tensor:
        """da: was in diesem Schritt sichtbar ist (ohne noch nicht Abgefragtes; Fehler bis 21.12.2026: e.da)."""
        return (da & ~e.zu)[:, self.i_gmag]

    def _physik(self, e: Eingabe, vorhersage: tuple[Tensor, Tensor, Tensor], g_sichtbar: Tensor) -> tuple[tuple[Tensor, Tensor, Tensor], Tensor]:
        """abs_g ist im Katalog G − µ, mit µ = 5·log10(d) − 5 aus der Parallaxe (Median der Entfernungs-Posterior, ohne Extinktion;
        omega/herkunft.py). Ist G sichtbar, gibt die abs_g-Frage die Verteilung von µ aus (genormt: µ = µ0 + b·u mit
        µ0 = mitte(G) − mitte(abs_g), b = breite(abs_g)); abs_g folgt daraus ohne freien Rest:
            abs_g genormt = (G − mitte(G)) / breite(abs_g) − u.
        Damit ist µ eindeutig das Entfernungsmodul des Katalogs (Fehler bis 21.12.2026: µ aus einem eigenen Kopf plus freier Rest,
        der jedes µ ausgleichen konnte; µ war nicht bestimmt). Das wahre Entfernungsmodul und die Trennung von der Extinktion
        sind damit NICHT bestimmt: dafür bräuchte es weitere Information (Fehlermodell der Parallaxe, Extinktionsmodell).
        Ist G nicht sichtbar, ist der Ausgang abs_g selbst und µ ist NaN."""
        gewicht, mitte, breite = vorhersage
        g_roh = e.roh_g if e.roh_g is not None else e.x[:, self.i_gmag] * self.norm_breite[self.i_gmag] + self.norm_mitte[self.i_gmag]
        b_abs = self.norm_breite[self.i_absg]
        g_teil = (g_roh - self.norm_mitte[self.i_gmag]) / b_abs
        u = mitte[:, self.i_absg]
        neu = mitte.clone()
        neu[:, self.i_absg] = torch.where(g_sichtbar[:, None], g_teil[:, None] - u, u)
        mu_k = self.norm_mitte[self.i_gmag] - self.norm_mitte[self.i_absg] + b_abs * u
        mu = (gewicht[:, self.i_absg].exp() * mu_k).sum(-1)
        return (gewicht, neu, breite), torch.where(g_sichtbar, mu, torch.full_like(mu, float("nan")))

    def _fehler(self, breite: Tensor, e: Eingabe) -> Tensor:
        f = torch.where(torch.isfinite(e.lg_fehler), 10 ** e.lg_fehler, 0.0)[:, :self.bewertet]
        return 0.5 * torch.log((2 * breite).exp() + f[..., None] ** 2)

    # ------------------------------------------------------------------ Durchgang
    def forward(self, e: Eingabe, schritte: int | None = None) -> Ausgabe:
        cfg, lay = self.cfg, self.cfg.layout
        mit_h = cfg.an("hypothesen")
        b = e.x.shape[0]
        t_max = schritte or cfg.schritte
        # anforderbar ist nur, was gemessen und nicht verdeckt ist (sonst würde eine Anfrage einen nicht gemessenen Wert sichtbar machen)
        nicht_abgefragt = (e.nicht_abgefragt & e.da & ~e.zu) if (cfg.an("anfragen") and e.nicht_abgefragt is not None) else None
        # VOR dem ersten Kodieren: nicht Abgefragtes ist noch nicht sichtbar
        da = e.da & ~nicht_abgefragt if nicht_abgefragt is not None else e.da.clone()
        x = e.x
        z = self.plaetze[:lay.plaetze(mit_h)].expand(b, -1, -1)
        kontext = {"belege": self.encoder(x, da, e.zu, e.lg_fehler)}
        if cfg.an("gedaechtnis"):
            kontext["gedaechtnis"] = self.gedaechtnis_bausteine().expand(b, -1, -1)
        if cfg.an("spektrum") and e.spektrum is not None:
            tok = self.spektrum_encoder(torch.nan_to_num(e.spektrum))[:, None]
            verdeckt = e.spektrum_zu if e.spektrum_zu is not None else torch.zeros(b, dtype=torch.bool, device=e.x.device)
            kontext["spektrum"] = torch.where(verdeckt[:, None, None], self.spektrum_fehlt.expand(b, 1, -1), tok)
        aus = Ausgabe(*[torch.empty(0)] * 3)
        wege = [w for w in OperatorF.WEGE[1:] if w in kontext or (w == "residuen" and cfg.an("residuen")) or (w == "anfragen" and cfg.an("anfragen"))]
        r_mittel: Tensor | None = None
        gewicht, _ = self._gewichte(z, None, wege)        # Wege des ersten Schritts (noch ohne gelesene Belege, für alle Sterne gleich)
        rest = torch.ones(b, device=e.x.device)          # Wahrscheinlichkeit, noch nicht abgeschlossen (gelernt)
        anteile: list[Tensor] = []
        schritte_je_stern = torch.zeros(b, device=e.x.device)
        # Straight-Through-Faktor je Kanal: vorwärts immer 1; rückwärts nur für die gewählten Kanäle (siehe Anfrage)
        skala = torch.ones(b, len(self.kanaele), device=e.x.device)
        for t in range(t_max):
            letzter = t == t_max - 1
            z = self.f(z, kontext, gewicht)
            if self.diagnose_zustaende is not None:               # nur Messung (Gradient je Schritt), ändert nichts am Rechenweg
                z.retain_grad()
                self.diagnose_zustaende.append(z)
            g_sichtbar = self._g_sichtbar(e, da) if cfg.an("physik") else None
            zusatz = None
            if g_sichtbar is not None:
                zusatz = torch.zeros(b, self.bewertet, z.shape[-1], device=z.device, dtype=z.dtype)
                zusatz[:, self.i_absg] = self.physik_zustand(g_sichtbar.long())
            v = self.vorhersage(z, e.bedingung if cfg.an("beobachtungsmodell") else None, zusatz)
            if g_sichtbar is not None:
                v, mu = self._physik(e, v, g_sichtbar)
                aus.entfernungsmodul = mu
            v = (v[0], v[1], self._fehler(v[2], e))
            aus.schritte.append(v)
            aus.gewichte_wege.append(gewicht)
            schritte_je_stern = schritte_je_stern + rest
            if cfg.an("spur"):
                aus.spur.append({"schritt": t, "z": z.detach().cpu(), "gewichte": {w: g.detach().cpu() for w, g in gewicht.items()},
                                 "mitte": v[1].detach().cpu(), "sichtbar": (da & ~e.zu).cpu()})
            if letzter:
                # Nach dem letzten Schritt wird nichts mehr gerechnet, was nur der nächste Schritt bräuchte (Fehler bis 21.12.2026:
                # Residuen, Anfrage und Kodierung liefen auch hier). Der letzte Schritt übernimmt den Rest des Abschlusses: Summe 1.
                if cfg.stellung("koordination") == "gelernt":
                    anteile.append(rest)
                break
            if cfg.an("residuen"):
                tok, r_mittel = self._residuen(Eingabe(x, da, e.zu, e.lg_fehler), v)
                kontext["residuen"] = tok
            # Koordinator aus dem gerade geschriebenen Zustand: Abschluss DIESES Schritts und Wege des nächsten (Fehler bis
            # 21.12.2026: der Abschluss kam aus dem Zustand vor dem Schritt; im ersten Schritt war er für alle Sterne gleich)
            gewicht, abschluss = self._gewichte(z, r_mittel, wege)
            if abschluss is not None:
                anteile.append(rest * abschluss)
                rest = rest * (1 - abschluss)
            if nicht_abgefragt is not None:
                # Angefordert werden darf nur, was vorhanden, noch nicht abgefragt und NICHT Teil der geprüften Gruppe ist (6.1)
                s = self.anfrage(z.mean(1)).masked_fill(~nicht_abgefragt, -1e9)
                wahl = s.argmax(-1)
                hat = nicht_abgefragt.any(1)
                neu = nn.functional.one_hot(wahl, len(self.kanaele)).bool() & hat[:, None]
                if (neu & e.zu).any():
                    raise RuntimeError("Anfrage nach einem verdeckten Prüfmerkmal")
                aus.angefragt.append(torch.where(hat, wahl, -1))
                if cfg.an("spur"):
                    # Imagination nur für die Spur, nie als Beleg (6.8); nur bewertete Kanäle haben eine Vorhersage, sonst NaN
                    i = wahl.clamp(max=self.bewertet - 1)
                    bild = (v[0].exp() * v[1]).sum(-1).gather(1, i[:, None])[:, 0]
                    bild = torch.where(hat & (wahl < self.bewertet), bild, torch.full_like(bild, float("nan")))
                    aus.spur.append({"imaginiert": bild.detach().cpu(), "kanal": torch.where(hat, wahl, -1).cpu()})
                da = da | neu
                nicht_abgefragt = nicht_abgefragt & ~neu
                # Straight-Through NUR über den gewählten Kanal: Faktor 1 + p − p (vorwärts genau 1). Der Gradient zur Anfrage hängt
                # damit nur vom gewählten, jetzt sichtbaren Wert ab (Fehler bis 21.12.2026: die weichen Gewichte aller Kanäle
                # multiplizierten deren Kodierung, der Gradient trug Information über nicht gewählte Werte).
                p_wahl = torch.softmax(s, -1).gather(1, wahl[:, None])[:, 0]
                skala = torch.where(neu, (1 + p_wahl - p_wahl.detach())[:, None], skala)
                # Angefordertes ist ab jetzt dauerhaft Beleg (Fehler bis 21.12.2026: nur einen Schritt im Anfrageweg)
                belege = self.encoder(x, da, e.zu, e.lg_fehler) * skala[..., None]
                kontext["belege"] = belege
                # Anfrageweg: der Baustein des eben angeforderten Kanals (Neuigkeit), sonst ein fester Baustein „keine Anfrage“
                neuer = (belege * neu[..., None]).sum(1, keepdim=True)
                kontext["anfragen"] = torch.where(hat[:, None, None], neuer, self.keine_anfrage.expand(b, 1, -1))
        if cfg.stellung("koordination") == "gelernt":
            aus.gewicht, aus.mitte, aus.breite = mische_schritte(aus.schritte, anteile)
            aus.abschluss = schritte_je_stern
            aus.anteile = anteile
        else:
            aus.gewicht, aus.mitte, aus.breite = aus.schritte[-1]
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
