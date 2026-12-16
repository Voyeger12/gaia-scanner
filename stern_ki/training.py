"""Trainiert das Netz und bewertet die Prüfsterne (.venv-ki: python -m stern_ki.training [Durchgänge] [cpu])."""

import json
import sys
import time
from pathlib import Path

import numpy as np
import torch

from stern_ki.netz import SternNetz, abstand, auffaelligkeit, log_dichte

ORDNER = Path("daten/stern_ki")   # wie in pruefaufgaben.py
STAPEL = 4096
LERNRATE = 1e-3


def lies_plan() -> tuple[list[list[int]], list[tuple[int, int]], int]:
    """Gruppen und Paare als Nummern. merkmale.py braucht pandas, das die KI-Umgebung nicht hat: daher die Plandatei."""
    plan = json.loads((ORDNER / "plan.json").read_text(encoding="utf-8"))
    return plan["gruppen"], [tuple(p) for p in plan["paare"]], plan["bewertet"]


def groesste_karte() -> torch.device:
    """Die Grafikkarte mit den meisten Recheneinheiten. Nummer 0 ist oft der kleine Grafikchip im Prozessor."""
    karten = range(torch.cuda.device_count())
    if not karten:
        raise SystemExit("Keine nutzbare Grafikkarte gefunden. Mit 'cpu' als Zusatz rechnet der Prozessor.")
    beste = max(karten, key=lambda i: torch.cuda.get_device_properties(i).multi_processor_count)
    print("Grafikkarte:", torch.cuda.get_device_name(beste), flush=True)
    return torch.device("cuda", beste)


def verdecke(n: int, m: int, bewertet: int, gruppen: torch.Tensor) -> torch.Tensor:
    """Was im Training verdeckt wird: bei der Hälfte genau eine Prüfgruppe, sonst zufällig viel."""
    g = gruppen.device
    zufall = torch.rand(n, m, device=g) < torch.rand(n, 1, device=g) * 0.6
    zufall[:, bewertet:] = False
    gruppe = gruppen[torch.randint(len(gruppen), (n,), device=g)]
    return torch.where(torch.rand(n, 1, device=g) < 0.5, gruppe, zufall)


def trainiere(x: torch.Tensor, da: torch.Tensor, gruppen: torch.Tensor, bewertet: int, durchgaenge: int) -> SternNetz:
    netz = SternNetz(x.shape[1]).to(x.device)
    print(f"{sum(p.numel() for p in netz.parameters()) / 1e6:.2f} Mio. Parameter auf {x.device}", flush=True)
    schritte = durchgaenge * (len(x) // STAPEL)
    opt = torch.optim.AdamW(netz.parameters(), lr=LERNRATE, weight_decay=1e-4)
    plan = torch.optim.lr_scheduler.OneCycleLR(opt, LERNRATE, total_steps=schritte, pct_start=0.05)
    start = time.time()
    for d in range(durchgaenge):
        reihe = torch.randperm(len(x), device=x.device)
        summe = torch.zeros((), device=x.device)
        for i in range(len(x) // STAPEL):
            k = reihe[i * STAPEL:(i + 1) * STAPEL]
            zu = verdecke(STAPEL, x.shape[1], bewertet, gruppen)
            ziel = zu & da[k]
            with torch.autocast(x.device.type, dtype=torch.bfloat16):
                aus = netz(x[k], da[k], zu)
            verlust = -(log_dichte(x[k], *aus) * ziel).sum() / ziel.sum().clamp(min=1)
            opt.zero_grad(set_to_none=True)
            verlust.backward()
            torch.nn.utils.clip_grad_norm_(netz.parameters(), 1.0)
            opt.step()
            plan.step()
            summe += verlust.detach()
        wert, sek = float(summe) / (len(x) // STAPEL), time.time() - start
        print(f"Durchgang {d + 1}/{durchgaenge}: Verlust {wert:.4f}, {(d + 1) * len(x) / sek:,.0f} Sterne/s", flush=True)
        if not np.isfinite(wert):
            raise RuntimeError("Training entgleist (Verlust nicht endlich)")
    return netz


@torch.no_grad()
def bewerte(netz: SternNetz, x: torch.Tensor, da: torch.Tensor, gruppen: torch.Tensor, paare: list[tuple[int, int]]) -> dict[str, np.ndarray]:
    """Jede Prüfgruppe einmal verdecken und messen, wie weit die echten Werte danebenliegen."""
    netz.eval()
    aus = {n: torch.full((len(x), len(paare)), torch.nan) for n in ("netz", "netzabstand", "fehler")}
    for a in range(0, len(x), 16384):
        t, d = x[a:a + 16384], da[a:a + 16384]
        for g, gruppe in enumerate(gruppen):
            vorhersage = netz(t, d, gruppe.expand(len(t), -1))
            for p, (gp, z) in enumerate(paare):
                if gp == g:
                    v = [k[:, z] for k in vorhersage]
                    roh, relativ = abstand(t[:, z], *v)
                    for n, w in (("netz", auffaelligkeit(t[:, z], *v)), ("netzabstand", relativ), ("fehler", roh)):
                        aus[n][a:a + 16384, p] = torch.where(d[:, z], w, torch.nan).cpu()
    return {n: w.numpy() for n, w in aus.items()}


def main() -> None:
    durchgaenge = int(sys.argv[1]) if len(sys.argv) > 1 else 30   # 0 = fertiges Netz nur neu bewerten
    geraet = torch.device("cpu") if "cpu" in sys.argv else groesste_karte()
    torch.manual_seed(20261216)
    gruppen_nr, paare, bewertet = lies_plan()
    roh = np.load(ORDNER / "lernen.npy")
    mitte, breite = np.nanmedian(roh, 0), np.nanstd(roh, 0)

    def lade(t: np.ndarray) -> tuple[torch.Tensor, torch.Tensor]:
        z = torch.from_numpy(((t - mitte) / breite).astype(np.float32)).to(geraet)
        return torch.nan_to_num(z), torch.isfinite(z)

    x, da = lade(roh)
    gruppen = torch.zeros(len(gruppen_nr), x.shape[1], dtype=torch.bool, device=geraet)
    for g, nummern in enumerate(gruppen_nr):
        gruppen[g, nummern] = True
    start = time.time()
    if durchgaenge == 0:
        netz = SternNetz(x.shape[1]).to(geraet)
        netz.load_state_dict(torch.load(ORDNER / "netz.pt", map_location=geraet)["netz"])
    else:
        netz = trainiere(x, da, gruppen, bewertet, durchgaenge)
    print(f"Training: {time.time() - start:.0f} s", flush=True)
    torch.save({"netz": netz.state_dict(), "mitte": mitte.tolist(), "breite": breite.tolist()}, ORDNER / "netz.pt")
    start, anzahl = time.time(), 0
    for n in ["eichen", "normal", *sorted(p.stem for p in ORDNER.glob("fall_*.npy"))]:
        t = np.load(ORDNER / f"{n}.npy")
        punkte = bewerte(netz, *lade(t), gruppen, paare)
        fehler = punkte.pop("fehler")
        for v, w in punkte.items():
            np.save(ORDNER / f"punkte_{v}_{n}.npy", w)
        if n == "normal":   # mittlerer Fehler in den echten Einheiten (mag, lg)
            np.save(ORDNER / "fehler_netz.npy", np.nanmedian(fehler, 0) * breite[[z for _, z in paare]])
        anzahl += len(t)
    print(f"Bewertung: {anzahl / (time.time() - start):,.0f} Sterne/s", flush=True)


if __name__ == "__main__":
    main()
