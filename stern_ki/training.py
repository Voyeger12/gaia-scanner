"""Trainiert das Netz und bewertet die Prüfsterne (.venv-ki: python -m stern_ki.training NAME [Zusätze]).

Zusätze: durchgaenge=30 stapel=4096 stutzen=0.01 ohne=umgebung,fehler muon sterne=500000 pruefung=probe nur_bewerten cpu
"""

import json
import sys
import time
from dataclasses import dataclass, field
from pathlib import Path

import numpy as np
import torch
from torch import Tensor

from stern_ki.netz import SternNetz, abstand, auffaelligkeit, log_dichte

ORDNER = Path("daten/stern_ki")   # wie in pruefaufgaben.py
PLAN = json.loads((ORDNER / "plan.json").read_text(encoding="utf-8"))   # merkmale.py braucht pandas, das hier fehlt
PAARE: list[tuple[int, int]] = [tuple(p) for p in PLAN["paare"]]
BEWERTET: int = PLAN["bewertet"]


@dataclass
class Rezept:
    name: str
    durchgaenge: int = 30
    stapel: int = 4096
    lernrate: float = 1e-3
    stutzen: float = 0.0          # dieser Anteil der unwahrscheinlichsten Werte zählt je Schritt nicht mit
    ohne: list[str] = field(default_factory=list)
    muon: bool = False
    sterne: int | None = None

    @classmethod
    def lies(cls, name: str, zusaetze: list[str]) -> "Rezept":
        r = cls(name, muon="muon" in zusaetze)
        for z in zusaetze:
            schluessel, _, wert = z.partition("=")
            if schluessel == "ohne":
                r.ohne = wert.split(",")
            elif schluessel in ("durchgaenge", "stapel", "sterne"):
                setattr(r, schluessel, int(wert))
            elif schluessel in ("stutzen", "lernrate"):
                setattr(r, schluessel, float(wert))
        return r


def groesste_karte() -> torch.device:
    """Die Grafikkarte mit den meisten Recheneinheiten. Nummer 0 ist oft der kleine Grafikchip im Prozessor."""
    karten = range(torch.cuda.device_count())
    if not karten:
        raise SystemExit("Keine nutzbare Grafikkarte gefunden. Mit 'cpu' als Zusatz rechnet der Prozessor.")
    return torch.device("cuda", max(karten, key=lambda i: torch.cuda.get_device_properties(i).multi_processor_count))


class Daten:
    """Lädt Sterne genormt auf die Grafikkarte. Die Norm stammt immer von den Lernsternen."""

    def __init__(self, rezept: Rezept, geraet: torch.device) -> None:
        self.rezept, self.geraet = rezept, geraet
        roh = np.load(ORDNER / "m_lernen.npy", mmap_mode="r")[:500_000]
        q = np.nanquantile(roh, [0.16, 0.5, 0.84], axis=0)
        # Halbe 68-%-Spanne statt Standardabweichung: wenige Ausreißer sollen den Maßstab nicht bestimmen
        breit = (q[2] - q[0]) / 2
        self.mitte, self.breite = q[1], np.where(breit > 0.01, breit, np.nanstd(roh, axis=0))

    def lade(self, name: str, grenze: int | None = None) -> tuple[Tensor, Tensor, Tensor]:
        m = np.load(ORDNER / f"m_{name}.npy")[:grenze]
        f = np.zeros_like(m)
        if "fehler" not in self.rezept.ohne:
            f[:, :BEWERTET] = np.load(ORDNER / f"f_{name}.npy")[:grenze]
        x = torch.from_numpy(((m - self.mitte) / self.breite).astype(np.float32)).to(self.geraet)
        da = torch.isfinite(x)
        if "umgebung" in self.rezept.ohne:
            da[:, PLAN["merkmale"].index("nachbar"):] = False
        # Weit draußen genügt "sehr weit": sonst sprengt ein einzelner Riesenwert die feinen Wellen
        return torch.where(da, x, 0.0).clamp(-50, 50), da, torch.from_numpy((f / self.breite).astype(np.float32)).to(self.geraet)


def gruppen(geraet: torch.device) -> Tensor:
    g = torch.zeros(len(PLAN["gruppen"]), len(PLAN["merkmale"]), dtype=torch.bool, device=geraet)
    for i, nummern in enumerate(PLAN["gruppen"]):
        g[i, nummern] = True
    return g


def verdecke(n: int, gruppen: Tensor) -> Tensor:
    """Was im Training verdeckt wird: bei der Hälfte genau eine Prüfgruppe, sonst zufällig viel."""
    g, m = gruppen.device, gruppen.shape[1]
    zufall = torch.rand(n, m, device=g) < torch.rand(n, 1, device=g) * 0.6
    zufall[:, BEWERTET:] = False
    return torch.where(torch.rand(n, 1, device=g) < 0.5, gruppen[torch.randint(len(gruppen), (n,), device=g)], zufall)


def stutze(dichte: Tensor, ziel: Tensor, anteil: float) -> Tensor:
    """Lässt je Merkmal die unwahrscheinlichsten Werte weg. Sonst lernt das Netz Störungen als normal mit."""
    k = (ziel.sum(0) * anteil).long()
    sortiert = torch.where(ziel, dichte.detach(), torch.inf).sort(0).values
    return ziel & (dichte.detach() >= sortiert.gather(0, k.clamp(max=len(dichte) - 1)[None]))


def optimierer(netz: SternNetz, r: Rezept) -> list[torch.optim.Optimizer]:
    if not r.muon:
        return [torch.optim.AdamW(netz.parameters(), lr=r.lernrate, weight_decay=1e-4, fused=True)]
    # Muon nur für die Gewichtsmatrizen in den Schichten, alles andere weiter mit AdamW
    innen = {id(p) for p in netz.schichten.parameters() if p.ndim == 2}
    return [torch.optim.Muon([p for p in netz.parameters() if id(p) in innen], lr=r.lernrate, weight_decay=1e-4),
            torch.optim.AdamW([p for p in netz.parameters() if id(p) not in innen], lr=r.lernrate, weight_decay=1e-4, fused=True)]


def trainiere(daten: Daten, r: Rezept) -> SternNetz:
    x, da, f = daten.lade("lernen", r.sterne)
    netz, gr = SternNetz(x.shape[1]).to(x.device), gruppen(x.device)
    je = len(x) // r.stapel
    opts = optimierer(netz, r)
    plaene = [torch.optim.lr_scheduler.OneCycleLR(o, r.lernrate, total_steps=r.durchgaenge * je, pct_start=0.05) for o in opts]
    start = time.time()
    for d in range(r.durchgaenge):
        reihe, summe = torch.randperm(len(x), device=x.device), torch.zeros((), device=x.device)
        for i in range(je):
            k = reihe[i * r.stapel:(i + 1) * r.stapel]
            zu = verdecke(r.stapel, gr)
            ziel = zu & da[k]
            with torch.autocast(x.device.type, dtype=torch.bfloat16):
                aus = netz(x[k], da[k], zu, f[k])
            dichte = log_dichte(x[k], *aus)
            if r.stutzen and d >= r.durchgaenge // 5:   # erst grob lernen, was normal ist, dann stutzen
                ziel = stutze(dichte, ziel, r.stutzen)
            verlust = -torch.where(ziel, dichte, 0.0).sum() / ziel.sum().clamp(min=1)
            for o in opts:
                o.zero_grad(set_to_none=True)
            verlust.backward()
            torch.nn.utils.clip_grad_norm_(netz.parameters(), 1.0)
            for o, p in zip(opts, plaene):
                o.step()
                p.step()
            summe += verlust.detach()
        wert, sek = float(summe) / je, time.time() - start
        if d % 5 == 4 or d + 1 == r.durchgaenge:
            print(f"Durchgang {d + 1}/{r.durchgaenge}: Verlust {wert:.4f}, {(d + 1) * je * r.stapel / sek:,.0f} Sterne/s, {sek:.0f} s", flush=True)
        if not np.isfinite(wert):
            raise RuntimeError("Training entgleist (Verlust nicht endlich)")
    return netz


@torch.no_grad()
def bewerte(netz: SternNetz, x: Tensor, da: Tensor, f: Tensor) -> dict[str, np.ndarray]:
    """Jede Prüfgruppe einmal verdecken und messen, wie weit die echten Werte danebenliegen."""
    netz.eval()
    gr = gruppen(x.device)
    aus = {n: torch.full((len(x), len(PAARE)), torch.nan) for n in ("wahrsch", "abstand", "fehler")}
    for a in range(0, len(x), 16384):
        t, d, u = x[a:a + 16384], da[a:a + 16384], f[a:a + 16384]
        for g in range(len(gr)):
            spalten = [(p, z) for p, (gp, z) in enumerate(PAARE) if gp == g]
            nr, z = [p for p, _ in spalten], [z for _, z in spalten]
            v = [k[:, z] for k in netz(t, d, gr[g].expand(len(t), -1), u)]
            roh, relativ = abstand(t[:, z], *v)
            for n, w in (("wahrsch", auffaelligkeit(t[:, z], *v)), ("abstand", relativ), ("fehler", roh)):
                aus[n][a:a + 16384, nr] = torch.where(d[:, z], w, torch.nan).cpu()
    return {n: w.numpy() for n, w in aus.items()}


def main() -> None:
    name, zusaetze = sys.argv[1], sys.argv[2:]
    r = Rezept.lies(name, zusaetze)
    pruefung = next((z.partition("=")[2] for z in zusaetze if z.startswith("pruefung=")), "probe")
    geraet = torch.device("cpu") if "cpu" in zusaetze else groesste_karte()
    torch.manual_seed(20261216)
    daten = Daten(r, geraet)
    if "nur_bewerten" in zusaetze:
        netz = SternNetz(len(PLAN["merkmale"])).to(geraet)
        netz.load_state_dict(torch.load(ORDNER / f"netz_{name}.pt", map_location=geraet)["netz"])
    else:
        netz = trainiere(daten, r)
        torch.save({"netz": netz.state_dict(), "mitte": daten.mitte.tolist(), "breite": daten.breite.tolist()}, ORDNER / f"netz_{name}.pt")
    start, anzahl = time.time(), 0
    for n in ["eichen", pruefung, *sorted(p.stem[2:] for p in ORDNER.glob(f"m_{pruefung}_*.npy"))]:
        sterne = daten.lade(n)
        punkte = bewerte(netz, *sterne)
        fehler = punkte.pop("fehler")
        for v, w in punkte.items():
            np.save(ORDNER / f"p_{name}-{v}_{n}.npy", w)
        if n == pruefung:   # mittlerer Fehler in den echten Einheiten (mag, lg)
            np.save(ORDNER / f"fehler_{name}.npy", np.nanmedian(fehler, 0) * daten.breite[[z for _, z in PAARE]])
        anzahl += len(sterne[0])
    print(f"Bewertung: {anzahl / (time.time() - start):,.0f} Sterne/s", flush=True)


if __name__ == "__main__":
    main()
