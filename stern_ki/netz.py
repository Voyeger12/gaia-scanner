"""Das Netz: ein kleiner Transformer, der verdeckte Messwerte aus den sichtbaren vorhersagt (braucht PyTorch, .venv-ki)."""

import math

import torch
from torch import Tensor, nn

BREITE, SCHICHTEN, KOEPFE, GLOCKEN = 128, 4, 8, 6
WELLEN = 8   # feine Wellen je Wert: ohne sie sähe das Netz Unterschiede von 0,02 mag kaum


class SternNetz(nn.Module):
    """Jeder Messwert ist ein Baustein (welche Größe, welcher Wert). Fehlende und verdeckte Werte haben eigene Zeichen."""

    def __init__(self, merkmale: int) -> None:
        super().__init__()
        self.name = nn.Parameter(torch.randn(merkmale, BREITE) * 0.02)
        self.fehlt = nn.Parameter(torch.randn(merkmale, BREITE) * 0.02)
        self.verdeckt = nn.Parameter(torch.randn(merkmale, BREITE) * 0.02)
        self.register_buffer("wellen", math.pi * 2.0 ** torch.arange(-2, WELLEN - 2))
        self.wert = nn.Sequential(nn.Linear(1 + 2 * WELLEN, BREITE), nn.GELU(), nn.Linear(BREITE, BREITE))
        schicht = nn.TransformerEncoderLayer(BREITE, KOEPFE, 4 * BREITE, dropout=0.0, activation="gelu", batch_first=True, norm_first=True)
        self.schichten = nn.TransformerEncoder(schicht, SCHICHTEN, enable_nested_tensor=False)
        self.norm = nn.LayerNorm(BREITE)
        # Je Merkmal ein eigener Ausgang: Gewicht, Mitte und Breite mehrerer Glockenkurven
        self.aus = nn.Parameter(torch.randn(merkmale, BREITE, 3 * GLOCKEN) * 0.01)
        self.grund = nn.Parameter(torch.zeros(merkmale, 3 * GLOCKEN))
        with torch.no_grad():
            self.grund[:, GLOCKEN:2 * GLOCKEN] = torch.linspace(-1, 1, GLOCKEN)

    def forward(self, x: Tensor, da: Tensor, zu: Tensor) -> tuple[Tensor, Tensor, Tensor]:
        """x: genormte Werte, da: gemessen?, zu: verdeckt? -> (log Gewicht, Mitte, log Breite) je Stern und Merkmal."""
        sichtbar = da & ~zu
        w = torch.where(sichtbar, x, 0.0)[..., None]
        phase = w * self.wellen
        e = self.wert(torch.cat([w, phase.sin(), phase.cos()], -1))
        e = torch.where(sichtbar[..., None], e, torch.where(da[..., None], self.verdeckt, self.fehlt)) + self.name
        h = self.norm(self.schichten(e))
        o = (torch.einsum("bmd,mdk->bmk", h, self.aus) + self.grund).float()
        gewicht, mitte, breite = o.split(GLOCKEN, -1)
        return gewicht.log_softmax(-1), mitte, breite.clamp(-7, 3)


def log_dichte(x: Tensor, gewicht: Tensor, mitte: Tensor, breite: Tensor) -> Tensor:
    z = (x[..., None] - mitte) * (-breite).exp()
    return torch.logsumexp(gewicht - breite - 0.5 * z * z - 0.5 * math.log(2 * math.pi), -1)


def auffaelligkeit(x: Tensor, gewicht: Tensor, mitte: Tensor, breite: Tensor) -> Tensor:
    """-ln der Wahrscheinlichkeit, so weit außen (oder weiter) zu liegen; die kleinere Seite zählt."""
    z = (x[..., None] - mitte) * (-breite).exp()
    unten = torch.logsumexp(gewicht + torch.special.log_ndtr(z), -1)
    oben = torch.logsumexp(gewicht + torch.special.log_ndtr(-z), -1)
    return -torch.minimum(unten, oben)


def quantil(anteil: float, gewicht: Tensor, mitte: Tensor, breite: Tensor) -> Tensor:
    """Der Wert, unter dem dieser Anteil der Vorhersage liegt (Halbierungsverfahren)."""
    rand = 12 * breite.exp().amax(-1)
    a, b = mitte.amin(-1) - rand, mitte.amax(-1) + rand
    for _ in range(40):
        m = (a + b) / 2
        p = (gewicht.exp() * torch.special.ndtr((m[..., None] - mitte) * (-breite).exp())).sum(-1)
        a, b = torch.where(p < anteil, m, a), torch.where(p < anteil, b, m)
    return (a + b) / 2


def abstand(x: Tensor, gewicht: Tensor, mitte: Tensor, breite: Tensor) -> tuple[Tensor, Tensor]:
    """Abstand zur Mitte der Vorhersage: roh und gemessen in ihrer halben 68-%-Spanne auf derselben Seite."""
    unten, halb, oben = (quantil(q, gewicht, mitte, breite) for q in (0.16, 0.5, 0.84))
    spanne = torch.where(x > halb, oben - halb, halb - unten).clamp(min=1e-4)
    return (x - halb).abs(), (x - halb).abs() / spanne
