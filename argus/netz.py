"""Das Netz: ein kleiner Transformer, der verdeckte Messwerte aus den sichtbaren vorhersagt (braucht PyTorch, .venv-ki)."""

import math

import torch
from torch import Tensor, nn

KOEPFE, GLOCKEN = 8, 6
WELLEN = 8   # feine Wellen je Wert: ohne sie sähe das Netz Unterschiede von 0,02 mag kaum


class ArgusNetz(nn.Module):
    """Jeder Messwert ist ein Baustein (welche Größe, welcher Wert). Fehlende und verdeckte Werte haben eigene Zeichen."""

    def __init__(self, merkmale: int, bewertet: int, breite: int = 128, schichten: int = 4, buendeln: int = 0) -> None:
        """bewertet: so viele Merkmale sagt das Netz voraus, der Rest ist Begleitwissen.
        buendeln: das Begleitwissen in so viele Bausteine zusammenfassen (schneller; 0 = einzeln lassen). Gelernte Fragen
        holen sich heraus, was wichtig ist (Attention Pooling, Lee et al. 2019). Ein einfacher Mittelwert verwischte zu viel."""
        super().__init__()
        self.bewertet, self.buendeln = bewertet, buendeln
        self.name = nn.Parameter(torch.randn(merkmale, breite) * 0.02)
        self.fehlt = nn.Parameter(torch.randn(merkmale, breite) * 0.02)
        self.verdeckt = nn.Parameter(torch.randn(merkmale, breite) * 0.02)
        self.register_buffer("wellen", math.pi * 2.0 ** torch.arange(-2, WELLEN - 2))
        self.wert = nn.Sequential(nn.Linear(1 + 2 * WELLEN, breite), nn.GELU(), nn.Linear(breite, breite))
        if buendeln:
            self.fragen = nn.Parameter(torch.randn(buendeln, breite) * 0.02)
            self.holen = nn.MultiheadAttention(breite, KOEPFE, batch_first=True)
            self.vorher = nn.LayerNorm(breite)
        schicht = nn.TransformerEncoderLayer(breite, KOEPFE, 4 * breite, dropout=0.0, activation="gelu", batch_first=True, norm_first=True)
        self.schichten = nn.TransformerEncoder(schicht, schichten, enable_nested_tensor=False)
        self.norm = nn.LayerNorm(breite)
        # Je Merkmal ein eigener Ausgang: Gewicht, Mitte und Breite mehrerer Glockenkurven
        self.aus = nn.Parameter(torch.randn(bewertet, breite, 3 * GLOCKEN) * 0.01)
        self.grund = nn.Parameter(torch.zeros(bewertet, 3 * GLOCKEN))
        with torch.no_grad():
            self.grund[:, GLOCKEN:2 * GLOCKEN] = torch.linspace(-1, 1, GLOCKEN)

    def forward(self, x: Tensor, da: Tensor, zu: Tensor, fehler: Tensor | None = None) -> tuple[Tensor, Tensor, Tensor]:
        """x: genormte Werte, da: gemessen?, zu: verdeckt? -> (log Gewicht, Mitte, log Breite) je Stern und bewertetem Merkmal.

        Mit fehler (genormte Messfehler) lernt das Netz die wahre Streuung der Sterne; der Messfehler des einzelnen Sterns
        kommt erst danach dazu (Extreme Deconvolution, Bovy et al. 2011). So ist Rauschen nicht auffällig."""
        sichtbar = da & ~zu
        w = torch.where(sichtbar, x, 0.0)[..., None]
        phase = w * self.wellen
        e = self.wert(torch.cat([w, phase.sin(), phase.cos()], -1))
        # Verdeckt geht vor: Dass ein verdeckter Wert überhaupt gemessen wurde, verriete schon, dass der Stern dort hell ist
        leer = torch.where(zu[..., None], self.verdeckt, self.fehlt)
        e = torch.where(sichtbar[..., None], e, leer) + self.name
        if self.buendeln:
            umfeld, fragen = self.vorher(e[:, self.bewertet:]), self.fragen.expand(len(e), -1, -1)
            e = torch.cat([e[:, :self.bewertet], fragen + self.holen(fragen, umfeld, umfeld, need_weights=False)[0]], 1)
        h = self.norm(self.schichten(e))[:, :self.bewertet]
        o = (torch.einsum("bmd,mdk->bmk", h, self.aus) + self.grund).float()
        gewicht, mitte, breite = o.split(GLOCKEN, -1)
        breite = breite.clamp(-7, 3)
        if fehler is not None:
            breite = 0.5 * torch.log((2 * breite).exp() + fehler[:, :self.bewertet, None] ** 2)
        return gewicht.log_softmax(-1), mitte, breite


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


def ziehe(gewicht: Tensor, mitte: Tensor, breite: Tensor) -> Tensor:
    """Zufällige Werte aus der Vorhersage (für den Schüler, der von einem Lehrer lernt)."""
    wahl = torch.distributions.Categorical(logits=gewicht).sample()[..., None]
    return (mitte.gather(-1, wahl) + breite.gather(-1, wahl).exp() * torch.randn_like(wahl, dtype=mitte.dtype))[..., 0]
