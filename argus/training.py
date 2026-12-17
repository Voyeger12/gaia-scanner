"""Trainiert das Netz und bewertet die Prüfsterne (.venv-ki: python -m argus.training NAME [Zusätze]).

Zusätze: durchgaenge=30 stapel=4096 lernrate=0.001 breite=128 schichten=4 buendeln=3 mittel staende steigern lehrer=NAME,NAME team=NAME,NAME ohne=umgebung,fehler muon sterne=500000 samen=1 pruefung=probe datei=echt nur_bewerten cpu
"""

import json
import os
import sys
import time
from dataclasses import asdict, dataclass, field
from pathlib import Path

import numpy as np
import torch
from torch import Tensor

from argus.netz import ArgusNetz, abstand, auffaelligkeit, log_dichte, ziehe

ORDNER = Path(os.environ.get("ARGUS_ORDNER", "daten/argus"))   # wie in pruefaufgaben.py
PLAN = json.loads((ORDNER / "plan.json").read_text(encoding="utf-8"))   # merkmale.py braucht pandas, das hier fehlt
PAARE: list[tuple[int, int]] = [tuple(p) for p in PLAN["paare"]]
BEWERTET: int = PLAN["bewertet"]


@dataclass
class Rezept:
    name: str
    durchgaenge: int = 30
    stapel: int = 4096
    lernrate: float = 1e-3
    ohne: list[str] = field(default_factory=list)
    muon: bool = False
    samen: int = 20261216         # anderer Wert = gleiche Einstellung, anderer Zufall (zeigt, wie stark Ergebnisse schwanken)
    breite: int = 128
    schichten: int = 4
    buendeln: int = 0
    steigern: bool = False        # erst wenig verdecken, dann immer mehr und öfter ganze Prüfgruppen (Curriculum)
    staende: bool = False         # alle 5 Durchgänge einen Zwischenstand speichern
    mittel: bool = False          # am Ende zählt das laufende Mittel der Gewichte (ruhiger als der letzte Stand)
    sterne: int | None = None
    lehrer: list[str] = field(default_factory=list)   # fertige Netze, deren Vorhersagen mitgelernt werden (Distillation)

    @classmethod
    def lies(cls, name: str, zusaetze: list[str]) -> "Rezept":
        r = cls(name, muon="muon" in zusaetze, mittel="mittel" in zusaetze, staende="staende" in zusaetze, steigern="steigern" in zusaetze)
        for z in zusaetze:
            schluessel, _, wert = z.partition("=")
            if schluessel in ("ohne", "lehrer"):
                setattr(r, schluessel, wert.split(","))
            elif schluessel in ("durchgaenge", "stapel", "sterne", "breite", "schichten", "samen", "buendeln"):
                setattr(r, schluessel, int(wert))
            elif schluessel == "lernrate":
                r.lernrate = float(wert)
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
        self.norme(np.load(ORDNER / "m_lernen.npy", mmap_mode="r")[:500_000])

    def norme(self, lernsterne: np.ndarray) -> None:
        q = np.nanquantile(lernsterne, [0.16, 0.5, 0.84], axis=0)
        # Halbe 68-%-Spanne statt Standardabweichung: wenige Ausreißer sollen den Maßstab nicht bestimmen
        breit = (q[2] - q[0]) / 2
        self.mitte, self.breite = q[1], np.where(breit > 0.01, breit, np.nanstd(lernsterne, axis=0))

    def lade(self, name: str, grenze: int | None = None) -> tuple[Tensor, Tensor, Tensor]:
        return self.genormt(np.load(ORDNER / f"m_{name}.npy")[:grenze], np.load(ORDNER / f"f_{name}.npy")[:grenze])

    def genormt(self, m: np.ndarray, messfehler: np.ndarray) -> tuple[Tensor, Tensor, Tensor]:
        """(Werte, gemessen?, Messfehler) auf der Grafikkarte."""
        f = np.zeros_like(m)
        if "fehler" not in self.rezept.ohne:
            f[:, :BEWERTET] = messfehler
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


def verdecke(n: int, gruppen: Tensor, anteil_gruppe: float = 0.5, hoechstens: float = 0.6) -> Tensor:
    """Was im Training verdeckt wird: bei diesem Anteil genau eine Prüfgruppe, sonst zufällig viel (je Stern verschieden)."""
    g, m = gruppen.device, gruppen.shape[1]
    zufall = torch.rand(n, m, device=g) < torch.rand(n, 1, device=g) * hoechstens
    zufall[:, BEWERTET:] = False
    return torch.where(torch.rand(n, 1, device=g) < anteil_gruppe, gruppen[torch.randint(len(gruppen), (n,), device=g)], zufall)


def baue(r: Rezept) -> ArgusNetz:
    return ArgusNetz(len(PLAN["merkmale"]), BEWERTET, r.breite, r.schichten, r.buendeln)


def lade_netz(name: str, geraet: torch.device) -> ArgusNetz:
    stand = torch.load(ORDNER / f"netz_{name}.pt", map_location=geraet)
    netz = baue(Rezept(**stand.get("rezept", {"name": name}))).to(geraet)
    # Ältere Stände hatten auch für das Begleitwissen einen Ausgang; nur die bewerteten Merkmale zählen
    netz.load_state_dict({k: v[:BEWERTET] if k in ("aus", "grund") else v for k, v in stand["netz"].items()})
    return netz.eval()


def speichere(name: str, netz: ArgusNetz, r: Rezept, daten: Daten) -> None:
    torch.save({"rezept": asdict(r), "netz": netz.state_dict(), "mitte": daten.mitte.tolist(), "breite": daten.breite.tolist()}, ORDNER / f"netz_{name}.pt")


def optimierer(netz: ArgusNetz, r: Rezept) -> list[torch.optim.Optimizer]:
    if not r.muon:
        return [torch.optim.AdamW(netz.parameters(), lr=r.lernrate, weight_decay=1e-4, fused=True)]
    # Muon nur für die Gewichtsmatrizen in den Schichten, alles andere weiter mit AdamW
    innen = {id(p) for p in netz.schichten.parameters() if p.ndim == 2}
    return [torch.optim.Muon([p for p in netz.parameters() if id(p) in innen], lr=r.lernrate, weight_decay=1e-4),
            torch.optim.AdamW([p for p in netz.parameters() if id(p) not in innen], lr=r.lernrate, weight_decay=1e-4, fused=True)]


def trainiere(daten: Daten, r: Rezept) -> ArgusNetz:
    x, da, f = daten.lade("lernen", r.sterne)
    netz, gr = baue(r).to(x.device), gruppen(x.device)
    ruhig = torch.optim.swa_utils.AveragedModel(netz, multi_avg_fn=torch.optim.swa_utils.get_ema_multi_avg_fn(0.999)) if r.mittel else None
    lehrer = [lade_netz(n, x.device).requires_grad_(False) for n in r.lehrer]
    je = len(x) // r.stapel
    opts = optimierer(netz, r)
    plaene = [torch.optim.lr_scheduler.OneCycleLR(o, r.lernrate, total_steps=r.durchgaenge * je, pct_start=0.05) for o in opts]
    start = time.time()
    for d in range(r.durchgaenge):
        reihe, summe = torch.randperm(len(x), device=x.device), torch.zeros((), device=x.device)
        for i in range(je):
            k = reihe[i * r.stapel:(i + 1) * r.stapel]
            # Im Mittel über das ganze Training genauso schwer wie ohne Steigern (0,5 und 0,6), nur anders verteilt
            weit = (d * je + i) / (r.durchgaenge * je)
            zu = verdecke(r.stapel, gr, 0.2 + 0.6 * weit, 0.3 + 0.6 * weit) if r.steigern else verdecke(r.stapel, gr)
            ziel = (zu & da[k])[:, :BEWERTET]
            with torch.autocast(x.device.type, dtype=torch.bfloat16):
                aus = netz(x[k], da[k], zu, f[k])
            dichte = log_dichte(x[k][:, :BEWERTET], *aus)
            if lehrer:   # halb aus der Messung lernen, halb aus der Vorhersage eines Lehrers
                with torch.no_grad(), torch.autocast(x.device.type, dtype=torch.bfloat16):
                    gelehrt = ziehe(*lehrer[i % len(lehrer)](x[k], da[k], zu, f[k]))
                dichte = (dichte + log_dichte(gelehrt, *aus)) / 2
            verlust = -torch.where(ziel, dichte, 0.0).sum() / ziel.sum().clamp(min=1)
            for o in opts:
                o.zero_grad(set_to_none=True)
            verlust.backward()
            torch.nn.utils.clip_grad_norm_(netz.parameters(), 1.0)
            for o, p in zip(opts, plaene):
                o.step()
                p.step()
            if ruhig is not None:
                ruhig.update_parameters(netz)
            summe += verlust.detach()
        wert, sek = float(summe) / je, time.time() - start
        if r.staende and d % 5 == 4 and d + 1 < r.durchgaenge:
            speichere(f"{r.name}_d{d + 1:02d}", netz, r, daten)
        if d % 5 == 4 or d + 1 == r.durchgaenge:
            print(f"Durchgang {d + 1}/{r.durchgaenge}: Verlust {wert:.4f}, {(d + 1) * je * r.stapel / sek:,.0f} Sterne/s, {sek:.0f} s", flush=True)
        if not np.isfinite(wert):
            raise RuntimeError("Training entgleist (Verlust nicht endlich)")
    return netz if ruhig is None else ruhig.module


@torch.no_grad()
def bewerte(netze: list[ArgusNetz], x: Tensor, da: Tensor, f: Tensor) -> dict[str, np.ndarray]:
    """Jede Prüfgruppe einmal verdecken und messen, wie weit die echten Werte danebenliegen.

    Mehrere Netze: ihre Vorhersagen werden zu EINER Verteilung gemischt (Mittel der Wahrscheinlichkeitsdichten). Das ist etwas
    anderes, als hinterher die Punkte zu mitteln (vergleich.py, "a&b")."""
    for netz in netze:
        netz.eval()
    gr = gruppen(x.device)
    aus = {n: torch.full((len(x), len(PAARE)), torch.nan) for n in ("wahrsch", "abstand", "fehler")}
    for a in range(0, len(x), 16384):
        t, d, u = x[a:a + 16384], da[a:a + 16384], f[a:a + 16384]
        for g in range(len(gr)):
            spalten = [(p, z) for p, (gp, z) in enumerate(PAARE) if gp == g]
            nr, z = [p for p, _ in spalten], [z for _, z in spalten]
            einzeln = [netz(t, d, gr[g].expand(len(t), -1), u) for netz in netze]
            gewicht, mitte, breite = (torch.cat(k, -1)[:, z] for k in zip(*einzeln))
            v = (gewicht - np.log(len(netze)), mitte, breite)
            roh, relativ = abstand(t[:, z], *v)
            for n, w in (("wahrsch", auffaelligkeit(t[:, z], *v)), ("abstand", relativ), ("fehler", roh)):
                aus[n][a:a + 16384, nr] = torch.where(d[:, z], w, torch.nan).cpu()
    return {n: w.numpy() for n, w in aus.items()}


def main() -> None:
    name, zusaetze = sys.argv[1], sys.argv[2:]
    r = Rezept.lies(name, zusaetze)
    pruefung = next((z.partition("=")[2] for z in zusaetze if z.startswith("pruefung=")), "probe")
    geraet = torch.device("cpu") if "cpu" in zusaetze else groesste_karte()
    torch.manual_seed(r.samen)
    daten = Daten(r, geraet)
    team = next((z.partition("=")[2].split(",") for z in zusaetze if z.startswith("team=")), [name])
    if "nur_bewerten" in zusaetze or len(team) > 1:
        netze = [lade_netz(n, geraet) for n in team]
    else:
        netze = [trainiere(daten, r)]
        speichere(name, netze[0], r, daten)
    start, anzahl = time.time(), 0
    nur = next((z.partition("=")[2] for z in zusaetze if z.startswith("datei=")), None)
    for n in [nur] if nur else ["eichen", pruefung, *sorted(p.stem[2:] for m in (f"m_{pruefung}_*.npy", f"m_plus-{pruefung}_*.npy") for p in ORDNER.glob(m))]:
        sterne = daten.lade(n)
        punkte = bewerte(netze, *sterne)
        fehler = punkte.pop("fehler")
        for v, w in punkte.items():
            np.save(ORDNER / f"p_{name}-{v}_{n}.npy", w)
        if n == pruefung:   # mittlerer Fehler in den echten Einheiten (mag, lg)
            np.save(ORDNER / f"fehler_{name}.npy", np.nanmedian(fehler, 0) * daten.breite[[z for _, z in PAARE]])
        anzahl += len(sterne[0])
    print(f"Bewertung: {anzahl / (time.time() - start):,.0f} Sterne/s", flush=True)


if __name__ == "__main__":
    main()
