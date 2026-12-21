"""ΩA Versuch A1: Kettenschluss (.venv-ki, nur CPU: python -m omega.xs_kette [probe]). Versuchsplan vom 21.12.2026 samt Korrekturen.

Frage: Kann die Rekursion von Omega aufeinander aufbauend rechnen, und nützen zusätzliche Schritte mit wachsender Komplexität?

Aufgabe je Beispiel: 8 Symbole, zufällig aus 16 gezogen, bilden eine zufällige Permutation (jedes Symbol genau einmal Schlüssel und
einmal Wert; das Kettenende ist also nicht daran erkennbar, dass es nirgends Schlüssel ist), und zwar ein einziger Zyklus durch
alle 8: Die Kette besucht k+1 verschiedene Symbole, die Antwort ist nie der Start (Zufallsrate 1/7). Gefragt ist f^k(Start), k = 1 … 6.
Bausteine: 8 Paare (Schlüssel, Wert), ein Fragebaustein (Start, k) und ein zehnter Baustein; die Reihenfolge ist zufällig.
- Hauptarm: Der zehnte Baustein ist leer.
- Kontrolle „aufgelöst“: Der zehnte Baustein enthält (Start, Ziel). Gleiche Aufgabe, aber nur Lesen nötig.
Gerechnet wird mit dem echten OperatorF (gesteuerte Interpolation), Breite 32 und 13 Plätzen wie Omega-XS. Gelesen wird nach jedem
Schritt über LayerNorm und lineare Klassifikation (16 Symbole). Arme: variabel 2–8 (Fundament), fest 4, Tiefe 1, aufgelöst (2–8);
je 3 Samen. Prüfung auf einem festen, unabhängigen Prüfsatz (600 Beispiele je k), Schritte 1 bis 16.
"""

from __future__ import annotations

import json
import sys
import time
from pathlib import Path

import numpy as np
import torch
from torch import nn

from omega.xs import OperatorF

ORDNER = Path("daten/omega/arbeit/omegaA/tiefe_noetig/kette")
V, N, K_MAX, D, PLAETZE = 16, 8, 6, 32, 13
MERKMALE = 2 * V + 3 + (K_MAX + 1)          # Schlüssel, Wert, Art (Paar/Frage/Lösung bzw. leer), k
ARME = {"variabel2_8": ((2, 8), False), "fest4": ((4, 4), False), "tiefe1": ((1, 1), False), "aufgeloest2_8": ((2, 8), True)}
SAMEN = (1, 2, 3)
LERNSCHRITTE, STAPEL, PRUEF_JE_K = 3000, 256, 600


def beispiele(n: int, k: np.ndarray, aufgeloest: bool, rng: np.random.Generator) -> tuple[torch.Tensor, torch.Tensor]:
    """Bausteine (n, 10, MERKMALE) und Ziel (n,) als Symbolnummer."""
    x = np.zeros((n, N + 2, MERKMALE), np.float32)
    ziel = np.zeros(n, np.int64)
    for i in range(n):
        sym = rng.choice(V, N, replace=False)
        # EIN Zyklus durch alle 8 Symbole: sonst liegt der Start oft auf einem kurzen Zyklus und f^k(Start) = Start (gefunden im
        # Probelauf am 21.12.2026: bei k = 6 in der Hälfte der Fälle; das Netz lernte „Antwort = Start“)
        ordnung = rng.permutation(N)
        perm = np.empty(N, np.int64)
        perm[ordnung] = np.roll(ordnung, -1)             # f(sym[j]) = sym[perm[j]]
        start = int(rng.integers(N))
        j = start
        for _ in range(int(k[i])):
            j = int(perm[j])
        ziel[i] = sym[j]
        reihe = rng.permutation(N + 2)                   # zufällige Anordnung aller zehn Bausteine
        for p in range(N):
            b = x[i, reihe[p]]
            b[sym[p]] = 1
            b[V + sym[perm[p]]] = 1
            b[2 * V] = 1                                 # Art: Paar
        f = x[i, reihe[N]]
        f[sym[start]] = 1
        f[2 * V + 1] = 1                                 # Art: Frage
        f[2 * V + 3 + int(k[i])] = 1
        letzt = x[i, reihe[N + 1]]
        if aufgeloest:
            letzt[sym[start]] = 1
            letzt[V + sym[j]] = 1
            letzt[2 * V + 2] = 1                         # Art: Lösung
            letzt[2 * V + 3 + int(k[i])] = 1
    return torch.from_numpy(x), torch.from_numpy(ziel)


class Kette(nn.Module):
    def __init__(self) -> None:
        super().__init__()
        self.plaetze = nn.Parameter(torch.randn(PLAETZE, D) * 0.02)
        self.f = OperatorF(D, 4, PLAETZE, "attention", "interpolation")
        self.ein = nn.Sequential(nn.Linear(MERKMALE, D), nn.GELU(), nn.Linear(D, D))
        self.norm = nn.LayerNorm(D)
        self.aus = nn.Linear(D, V)

    def forward(self, x: torch.Tensor, schritte: int) -> list[torch.Tensor]:
        """Logits nach jedem Schritt."""
        z = self.plaetze.expand(len(x), -1, -1)
        kv = self.ein(x)
        aus = []
        for _ in range(schritte):
            z = self.f(z, {"belege": kv}, {})
            aus.append(self.aus(self.norm(z).mean(1)))
        return aus


def lauf(arm: str, samen: int, probe: bool) -> dict:
    (t_min, t_max), aufgeloest = ARME[arm]
    torch.manual_seed(samen)
    rng = np.random.default_rng(samen)
    m = Kette()
    opt = torch.optim.AdamW(m.parameters(), lr=2e-3, weight_decay=1e-4)
    start = time.perf_counter()
    verlauf = []
    for s in range(60 if probe else LERNSCHRITTE):
        k = rng.integers(1, K_MAX + 1, STAPEL)
        x, y = beispiele(STAPEL, k, aufgeloest, rng)
        t = int(rng.integers(t_min, t_max + 1))
        verlust = nn.functional.cross_entropy(m(x, t)[-1], y)
        opt.zero_grad(set_to_none=True)
        verlust.backward()
        torch.nn.utils.clip_grad_norm_(m.parameters(), 1.0)
        opt.step()
        if s % 250 == 0:
            verlauf.append(float(verlust))
    sekunden = time.perf_counter() - start
    # fester, unabhängiger Prüfsatz: derselbe für alle Arme mit gleicher Art (aufgelöst oder nicht)
    prng = np.random.default_rng(10_000 + int(aufgeloest))
    k_p = np.repeat(np.arange(1, K_MAX + 1), 60 if probe else PRUEF_JE_K)
    x_p, y_p = beispiele(len(k_p), k_p, aufgeloest, prng)
    m.eval()
    with torch.no_grad():
        logits = m(x_p, 16)
    richtig = np.stack([(lg.argmax(-1) == y_p).numpy() for lg in logits], 1)      # (Beispiele, Schritte)
    return {"arm": arm, "samen": samen, "sekunden": sekunden, "parameter": sum(p.numel() for p in m.parameters()), "verlust": verlauf,
            "richtig": {int(k): richtig[k_p == k].astype(np.uint8).tolist() for k in range(1, K_MAX + 1)}}


def main() -> None:
    torch.set_num_threads(3)
    probe = "probe" in sys.argv
    ORDNER.mkdir(parents=True, exist_ok=True)
    datei = ORDNER / ("probe.json" if probe else "ergebnis.json")
    erg = json.loads(datei.read_text(encoding="utf-8")) if datei.exists() else []
    fertig = {(r["arm"], r["samen"]) for r in erg}
    for samen in (SAMEN[:1] if probe else SAMEN):
        for arm in ARME:
            if (arm, samen) in fertig:
                continue
            r = lauf(arm, samen, probe)
            erg.append(r)
            datei.write_text(json.dumps(erg), encoding="utf-8")
            acc = {k: np.mean(v, 0) for k, v in r["richtig"].items()}
            print(f"{arm:14s} {samen}: " + " | ".join(f"k{k} T1 {a[0]:.2f} T{k} {a[k - 1]:.2f} T8 {a[7]:.2f} T16 {a[15]:.2f}" for k, a in acc.items())
                  + f" | {r['sekunden']:.0f} s", flush=True)


if __name__ == "__main__":
    main()
