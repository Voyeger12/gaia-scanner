"""Der fünfte Blick: Wie selten ist ein Sterntyp? Gemessen auf der inneren Sternkarte eines Netzes (braucht PyTorch).

Jedes Netz hat seine eigene Karte mit eigenem Maßstab. Abstände zweier Karten sind darum nicht vergleichbar, nur Ränge.
"""

import torch
from torch import Tensor


RICHTUNGEN, NACHBAR = 32, 20   # ausgewählt an Entwicklungssternen: 8 Richtungen verlieren viel, 128 bringen kaum mehr


def hauptrichtungen(karte: Tensor, anzahl: int = RICHTUNGEN, neue: Tensor | None = None) -> Tensor:
    """Karte auf ihre wichtigsten Richtungen verkleinern (jede Koordinate vorher auf Streuung 1).
    neue: andere Sterne auf dieselbe Weise; Mitte, Streuung und Richtungen stammen immer von der Vergleichskarte."""
    mitte, streuung = karte.mean(0), karte.std(0).clamp(min=1e-6)
    k = (karte - mitte) / streuung
    _, v = torch.linalg.eigh(k.T @ k / len(k))
    return (k if neue is None else (neue - mitte) / streuung) @ v[:, -anzahl:].flip(1)


def nachbarn(frage: Tensor, karte: Tensor, gruppe_frage: Tensor, gruppe: Tensor, anzahl: int, reserve: int = 8, stapel: int = 512) -> tuple[Tensor, Tensor]:
    """(Abstand, Zeile) der nächsten Sterne. Der Stern selbst und alle mit derselben Infrarotquelle zählen nicht mit:
    Zwei verschmolzene Nachbarn hätten sonst immer einander und wären nie einsam."""
    quadrat = (karte ** 2).sum(1)
    abstaende, zeilen = [], []
    for i in range(0, len(frage), stapel):
        q = frage[i:i + stapel]
        d = (q ** 2).sum(1, keepdim=True) + quadrat - 2 * q @ karte.T
        wert, zeile = d.topk(anzahl + reserve, largest=False)
        wert = torch.where(gruppe[zeile] == gruppe_frage[i:i + stapel, None], torch.inf, wert)
        wert, ordnung = wert.sort(1)
        abstaende.append(wert[:, :anzahl].clamp(min=0).sqrt())
        zeilen.append(zeile.gather(1, ordnung)[:, :anzahl])
    return torch.cat(abstaende), torch.cat(zeilen)


def lof(abstand: Tensor, zeile: Tensor, k: int = 20) -> Tensor:
    """Local Outlier Factor (Breunig et al. 2000): Wie viel dünner ist es hier als bei den eigenen Nachbarn?"""
    a, z = abstand[:, :k], zeile[:, :k]
    erreichbar = torch.maximum(a, a[:, -1][z])
    dichte = 1 / erreichbar.mean(1).clamp(min=1e-9)
    return dichte[z].mean(1) / dichte


def rang(werte: Tensor) -> Tensor:
    """Anteil der Sterne, die mindestens so einsam sind (klein = selten)."""
    sortiert = werte.sort().values
    return (len(werte) - torch.searchsorted(sortiert, werte)).double() / len(werte)
