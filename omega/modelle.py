"""Vergleichsmodelle für R09 (Brauchen wir Attention?), .venv-ki. Gleiche Schnittstelle wie argus.netz.ArgusNetz:

    forward(x, da, zu, fehler) -> (log Gewicht, Mitte, log Breite) je Stern, bewertetem Merkmal und Glockenkurve

Gleich für alle Modelle (Plan 18, R09): dieselben Eingaben (Wert, sichtbar, verdeckt, fehlt), dieselbe Ausgabe (Gauß-Mischung),
derselbe Messfehler (er verbreitert nur die Ausgabe, wie bei Argus 1.0), dieselbe Trainingsschleife (argus.training.trainiere).
Die Gewichtsmatrizen der verborgenen Schichten liegen in `schichten`; dort setzt argus.training den Optimierer Muon an.
"""

from __future__ import annotations

import math

import torch
from torch import Tensor, nn

from argus.netz import GLOCKEN


def _eingang(x: Tensor, da: Tensor, zu: Tensor) -> Tensor:
    """Je Merkmal: Wert (0, wenn nicht sichtbar), sichtbar, verdeckt, fehlt. Verdeckt geht vor fehlt (wie bei Argus 1.0)."""
    sichtbar = da & ~zu
    return torch.cat([torch.where(sichtbar, x, 0.0), sichtbar.float(), zu.float(), (~da & ~zu).float()], -1)


class _Ausgang(nn.Module):
    """Gauß-Mischung je bewertetem Merkmal; Startwerte wie bei Argus 1.0 (Mitten von −1 bis 1)."""

    def __init__(self, breite: int, bewertet: int, mitglieder: int = 1) -> None:
        super().__init__()
        self.bewertet, self.mitglieder = bewertet, mitglieder
        self.linear = nn.Linear(breite, bewertet * 3 * GLOCKEN)
        nn.init.normal_(self.linear.weight, std=0.01)
        with torch.no_grad():
            grund = torch.zeros(bewertet, 3 * GLOCKEN)
            grund[:, GLOCKEN:2 * GLOCKEN] = torch.linspace(-1, 1, GLOCKEN)
            self.linear.bias.copy_(grund.reshape(-1))

    def forward(self, h: Tensor, fehler: Tensor | None) -> tuple[Tensor, Tensor, Tensor]:
        # h: (Sterne, Mitglieder, Breite) -> Mischung über alle Mitglieder
        o = self.linear(h).float().reshape(h.shape[0], self.mitglieder, self.bewertet, 3 * GLOCKEN)
        gewicht, mitte, breite = o.split(GLOCKEN, -1)
        breite = breite.clamp(-7, 3)
        gewicht = gewicht.log_softmax(-1) - math.log(self.mitglieder)
        gewicht, mitte, breite = (t.permute(0, 2, 1, 3).reshape(h.shape[0], self.bewertet, -1) for t in (gewicht, mitte, breite))
        if fehler is not None:
            breite = 0.5 * torch.log((2 * breite).exp() + fehler[:, :self.bewertet, None] ** 2)
        return gewicht, mitte, breite


class EinfachesMLP(nn.Module):
    def __init__(self, merkmale: int, bewertet: int, breite: int = 512, tiefe: int = 3) -> None:
        super().__init__()
        self.schichten = nn.ModuleList([nn.Linear(4 * merkmale, breite)] + [nn.Linear(breite, breite) for _ in range(tiefe - 1)])
        self.ausgang = _Ausgang(breite, bewertet)

    def forward(self, x: Tensor, da: Tensor, zu: Tensor, fehler: Tensor | None = None) -> tuple[Tensor, Tensor, Tensor]:
        h = _eingang(x, da, zu)
        for s in self.schichten:
            h = nn.functional.gelu(s(h))
        return self.ausgang(h[:, None], fehler)


class _Block(nn.Module):
    def __init__(self, breite: int) -> None:
        super().__init__()
        self.norm = nn.LayerNorm(breite)
        self.hoch, self.runter = nn.Linear(breite, 2 * breite), nn.Linear(2 * breite, breite)

    def forward(self, h: Tensor) -> Tensor:
        return h + self.runter(nn.functional.gelu(self.hoch(self.norm(h))))


class ResMLP(nn.Module):
    """Residual-MLP mit Gauß-Mischungen."""

    def __init__(self, merkmale: int, bewertet: int, breite: int = 256, bloecke: int = 3) -> None:
        super().__init__()
        self.rein = nn.Linear(4 * merkmale, breite)
        self.schichten = nn.ModuleList([_Block(breite) for _ in range(bloecke)])
        self.norm = nn.LayerNorm(breite)
        self.ausgang = _Ausgang(breite, bewertet)

    def forward(self, x: Tensor, da: Tensor, zu: Tensor, fehler: Tensor | None = None) -> tuple[Tensor, Tensor, Tensor]:
        h = self.rein(_eingang(x, da, zu))
        for b in self.schichten:
            h = b(h)
        return self.ausgang(self.norm(h)[:, None], fehler)


class _TeamLinear(nn.Module):
    """Gemeinsame Gewichte, je Mitglied eigene Skalen vor und nach der Schicht (BatchEnsemble, Wen et al. 2020; wie TabM)."""

    def __init__(self, rein: int, raus: int, mitglieder: int) -> None:
        super().__init__()
        self.linear = nn.Linear(rein, raus)
        # dreidimensional, damit argus.training sie wie andere Vektoren mit AdamW lernt und Muon nur die Gewichtsmatrix bekommt
        self.r = nn.Parameter(1 + 0.1 * torch.randn(1, mitglieder, rein))
        self.s = nn.Parameter(1 + 0.1 * torch.randn(1, mitglieder, raus))
        self.b = nn.Parameter(torch.zeros(1, mitglieder, raus))

    def forward(self, h: Tensor) -> Tensor:          # h: (Sterne, Mitglieder, rein)
        return nn.functional.linear(h * self.r, self.linear.weight) * self.s + self.b


class TabMTeam(nn.Module):
    """TabM-artiges Team: mehrere Mitglieder mit gemeinsamen Gewichten, Ausgaben zu einer Mischung vereinigt."""

    def __init__(self, merkmale: int, bewertet: int, breite: int = 448, tiefe: int = 3, mitglieder: int = 4) -> None:
        super().__init__()
        self.mitglieder = mitglieder
        self.schichten = nn.ModuleList([_TeamLinear(4 * merkmale, breite, mitglieder)] +
                                       [_TeamLinear(breite, breite, mitglieder) for _ in range(tiefe - 1)])
        self.ausgang = _Ausgang(breite, bewertet, mitglieder)

    def forward(self, x: Tensor, da: Tensor, zu: Tensor, fehler: Tensor | None = None) -> tuple[Tensor, Tensor, Tensor]:
        h = _eingang(x, da, zu)[:, None].expand(-1, self.mitglieder, -1)
        for s in self.schichten:
            h = nn.functional.gelu(s(h))
        return self.ausgang(h, fehler)


MODELLE = {"mlp": EinfachesMLP, "resmlp": ResMLP, "tabm": TabMTeam}


def baue(art: str, merkmale: int, bewertet: int) -> nn.Module:
    return MODELLE[art](merkmale, bewertet)
