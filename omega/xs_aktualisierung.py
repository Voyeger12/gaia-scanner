"""Kontrollierter CPU-Vergleich der Zustandsaktualisierung von Operator F (.venv-ki: python -m omega.xs_aktualisierung).

Anlass (21.12.2026): Mit der additiven Aktualisierung z + a·Δ wächst ‖Z‖ linear, aufeinanderfolgende Änderungen zeigen in
dieselbe Richtung, und der normierte Zustand ist für alle Sterne fast gleich. Eine begrenzte Norm allein beweist nichts; darum
misst dieser Versuch, was der Zustand leisten soll:

  Behalten     Information nur im ersten Schritt, danach nur Rauschbausteine. Ist sie am Ende noch da?
  Revidieren   Erst eine unzuverlässige, falsche Einschätzung, ab Schritt 2 zuverlässige Belege. Wird sie korrigiert?
  Sammeln      In jedem Schritt eine verrauschte Beobachtung; bestmöglich ist das Mittel (Fehler σ²/T).

Jeder Baustein trägt ein Merkmal „Zuverlässigkeit“; welche Aufgabe vorliegt, sieht das Netz nur daran. Trainiert wird mit
T = 4 Schritten, geprüft mit 4 und 16 (Verhalten über die trainierte Tiefe hinaus). Gemessen je Variante und Samen:
Fehler je Aufgabe (relativ zur Streuung des Ziels, 1 = nichts gelernt), Norm von Z, Ähnlichkeit des normierten Zustands
zwischen Sternen (individuelle Entwicklung), relative Änderung je Schritt und Gradient des Verlusts nach Z je Schritt.

Gerechnet wird mit dem echten OperatorF aus omega/xs.py, Breite und Köpfe wie Omega-XS; Lesen wie die Vorhersage über eine
LayerNorm. Zwei Prozessorkerne, damit die Ω1-Kette auf der Grafikkarte nicht gebremst wird.
"""

from __future__ import annotations

import json
import sys
import time
from pathlib import Path

import torch
from torch import nn

from omega.xs import OperatorF

ORDNER = Path("daten/omega/arbeit/omegaA/aktualisierung")
D, KOEPFE, PLAETZE, BAUSTEINE, Y = 32, 4, 13, 6, 4
AUFGABEN = ("behalten", "revidieren", "sammeln")


class Versuch(nn.Module):
    def __init__(self, art: str) -> None:
        super().__init__()
        self.plaetze = nn.Parameter(torch.randn(PLAETZE, D) * 0.02)
        self.f = OperatorF(D, KOEPFE, PLAETZE, "attention", art)
        self.ein = nn.Linear(Y + 2, D)                   # Wert (Y), Zuverlässigkeit, Signal da
        self.name = nn.Parameter(torch.randn(BAUSTEINE, D) * 0.02)
        self.norm = nn.LayerNorm(D)
        self.aus = nn.Linear(D, Y)

    def forward(self, bausteine: list[torch.Tensor], diagnose: bool = False) -> tuple[torch.Tensor, list[torch.Tensor]]:
        z = self.plaetze.expand(bausteine[0].shape[0], -1, -1)
        zs = []
        for kv in bausteine:
            z = self.f(z, {"belege": self.ein(kv) + self.name}, {})
            if diagnose:
                z.retain_grad()
            zs.append(z)
        return self.aus(self.norm(z).mean(1)), zs


def aufgabe(art: str, b: int, t: int, g: torch.Generator) -> tuple[list[torch.Tensor], torch.Tensor]:
    """Bausteine je Schritt (B, BAUSTEINE, Y+2) und Ziel y (B, Y). Ein Baustein trägt die Information, die anderen Rauschen."""
    y = torch.randn(b, Y, generator=g)
    schritte = []
    for s in range(t):
        rausch = torch.cat([torch.randn(b, BAUSTEINE, Y, generator=g), torch.zeros(b, BAUSTEINE, 2)], -1)
        if art == "behalten":
            wert, zuv, da = (y, 1.0, 1.0) if s == 0 else (None, 0.0, 0.0)
        elif art == "revidieren":
            wert, zuv, da = (y + 2.0 * torch.randn(b, Y, generator=g), 0.2, 1.0) if s == 0 else (y, 1.0, 1.0)
        else:
            wert, zuv, da = (y + torch.randn(b, Y, generator=g), 0.5, 1.0)
        if wert is not None:
            rausch[:, 0] = torch.cat([wert, torch.full((b, 1), zuv), torch.full((b, 1), da)], -1)
        schritte.append(rausch)
    return schritte, y


def stapel(b: int, t: int, g: torch.Generator) -> tuple[list[torch.Tensor], torch.Tensor, torch.Tensor]:
    """Gemischter Stapel: jede Aufgabe ein Drittel, Kennung nur für die Auswertung."""
    teile = [aufgabe(a, b // 3, t, g) for a in AUFGABEN]
    bausteine = [torch.cat([p[0][s] for p in teile]) for s in range(t)]
    return bausteine, torch.cat([p[1] for p in teile]), torch.repeat_interleave(torch.arange(3), b // 3)


def miss(m: Versuch, t: int, g: torch.Generator) -> dict:
    bausteine, y, kennung = stapel(3000, t, g)
    vorhersage, zs = m(bausteine, diagnose=True)
    fehler = (vorhersage - y).pow(2).mean(-1)
    fehler.mean().backward()
    with torch.no_grad():
        n = nn.functional.layer_norm(zs[-1], (D,))
        v = nn.functional.normalize(n.reshape(len(y), -1), dim=-1)[:600]
        aehnlich = float((v @ v.T).fill_diagonal_(0).sum() / (len(v) * (len(v) - 1)))
        rel = [float(((zs[s] - zs[s - 1]).norm(dim=-1) / zs[s - 1].norm(dim=-1).clamp(min=1e-6)).mean()) for s in range(1, t)]
        grad = [float(z.grad.norm(dim=-1).mean()) if z.grad is not None else 0.0 for z in zs]
    return {"fehler": {a: float(fehler[kennung == i].mean()) for i, a in enumerate(AUFGABEN)},
            "z_norm": float(zs[-1].norm(dim=-1).mean()), "aehnlichkeit_zwischen_sternen": aehnlich,
            "relative_aenderung_erster_letzter": [rel[0], rel[-1]] if rel else None,
            "gradient_erster_zu_letztem_schritt": grad[0] / grad[-1] if grad[-1] > 0 else None}


def lauf(art: str, samen: int, schritte: int) -> dict:
    torch.manual_seed(samen)
    g = torch.Generator().manual_seed(samen)
    m = Versuch(art)
    opt = torch.optim.AdamW(m.parameters(), lr=2e-3, weight_decay=1e-4)
    start = time.perf_counter()
    for _ in range(schritte):
        bausteine, y, _ = stapel(384, 4, g)
        verlust = (m(bausteine)[0] - y).pow(2).mean()
        opt.zero_grad(set_to_none=True)
        verlust.backward()
        torch.nn.utils.clip_grad_norm_(m.parameters(), 1.0)
        opt.step()
    sekunden = time.perf_counter() - start
    pruef = torch.Generator().manual_seed(10_000 + samen)
    return {"art": art, "samen": samen, "parameter": sum(p.numel() for p in m.parameters()), "sekunden": sekunden,
            "T4": miss(m, 4, pruef), "T16": miss(m, 16, pruef)}


def main() -> None:
    torch.set_num_threads(2)
    probe = "probe" in sys.argv
    schritte = 50 if probe else 1500
    ORDNER.mkdir(parents=True, exist_ok=True)
    datei = ORDNER / ("probe.json" if probe else "ergebnis.json")
    erg = json.loads(datei.read_text(encoding="utf-8")) if datei.exists() else []
    fertig = {(r["art"], r["samen"]) for r in erg}
    for samen in (1, 2, 3):
        for art in OperatorF.AKTUALISIERUNGEN:
            if (art, samen) in fertig:
                continue
            r = lauf(art, samen, schritte)
            erg.append(r)
            datei.write_text(json.dumps(erg, indent=1), encoding="utf-8")
            f4, f16 = r["T4"]["fehler"], r["T16"]["fehler"]
            print(f"{art:13s} Samen {samen}: T4 " + " ".join(f"{a} {f4[a]:.3f}" for a in AUFGABEN) + " | T16 " +
                  " ".join(f"{a} {f16[a]:.3f}" for a in AUFGABEN) + f" | ähnlich {r['T16']['aehnlichkeit_zwischen_sternen']:.3f} "
                  f"| ‖z‖ {r['T16']['z_norm']:.1f} | {r['sekunden']:.0f} s", flush=True)


if __name__ == "__main__":
    main()
