"""Ω1: Läufe eines Arms trainieren und bewerten (.venv-ki: python -m omega.omega1_lauf ARMORDNER [probe]).

Trainiert wird ausschließlich mit argus.training.trainiere, dem eingefrorenen Code von Argus 1.0. Für die MLP-Modelle wird nur
der Baustein argus.training.baue durch omega.modelle.baue ersetzt; Schleife, Verdecken, Verlust, Optimierer und Bewertung bleiben
unverändert. Merkmale und Maskengruppen kommen aus ARMORDNER/plan.json (darum wird ARGUS_ORDNER vor dem Import gesetzt).

Ablauf je Arm: bei MLP-Modellen zuerst drei Kurzläufe (Lernrate 0,001 / 0,003 / 0,01, 5 Durchgänge, 500 000 Sterne), Auswahl nach
der negativen Log-Likelihood auf dem Validierungsteil des Trainings; dann die regulären Läufe. Jeder Lauf: Netz speichern, alle
Sätze aus saetze.json bewerten, Aufwandssteckbrief. Fertige Läufe werden nach einem Abbruch übersprungen.
"""

from __future__ import annotations

import json
import math
import os
import sys
import time
from pathlib import Path

ARM = Path(sys.argv[1]).resolve() if len(sys.argv) > 1 else None
if ARM is not None:
    os.environ["ARGUS_ORDNER"] = str(ARM)

import numpy as np  # noqa: E402
import torch  # noqa: E402

from argus import training as T  # noqa: E402
from argus.netz import log_dichte, quantil  # noqa: E402
from omega import modelle  # noqa: E402
from omega.aufwand import Steckbrief  # noqa: E402

PROBE = "probe" in sys.argv
GRUND = {"durchgaenge": 30, "stapel": 2048, "lernrate": 0.003, "muon": True, "buendeln": 3}       # Rezept von Argus 1.0
LERNRATEN = (0.001, 0.003, 0.01)
LEISTUNG_SAETZE = ("eingriff_basis", "eingriff_tempo_3", "eingriff_schaerfe_2", "eingriff_g_0.2", "rausch_dr4", "rausch_dr3")


class OmegaDaten(T.Daten):
    """Lernsterne aus dem vorbereiteten Ordner; Maßstab aus den ersten 500 000 (wie argus.endgueltig.GruppenDaten)."""

    def __init__(self, r: T.Rezept, geraet: torch.device, arm: dict) -> None:
        self.rezept, self.geraet, self.arm = r, geraet, arm
        d = Path(arm["daten"])
        self.e2 = arm["plan"] == "e2"
        self.m, self.f = (np.load(d / f"{a}_lernen.npy", mmap_mode="r") for a in "mf")
        self.x = np.load(d / "x_lernen.npy", mmap_mode="r") if self.e2 else None
        self.norme(self.voll(self.m[:500_000], None if self.x is None else self.x[:500_000]))

    def voll(self, m: np.ndarray, x: np.ndarray | None) -> np.ndarray:
        return np.asarray(m) if x is None else np.concatenate([np.asarray(m), np.asarray(x)], 1)

    def lade(self, name: str, grenze: int | None = None) -> tuple[torch.Tensor, torch.Tensor, torch.Tensor]:
        assert name == "lernen"
        return self.genormt(self.voll(self.m[:grenze], None if self.x is None else self.x[:grenze]), np.asarray(self.f[:grenze]))

    def satz(self, m: np.ndarray, f: np.ndarray, x: np.ndarray | None) -> tuple[torch.Tensor, torch.Tensor, torch.Tensor]:
        return self.genormt(self.voll(m, x if self.e2 else None), f)


def rezept(arm: dict, name: str, samen: int, **anders) -> T.Rezept:
    werte = {**GRUND, **{k: arm[k] for k in ("breite",) if k in arm}, **anders}
    r = T.Rezept(name, samen=samen, **werte)
    if PROBE:
        r.durchgaenge, r.sterne = 1, 20_000
    return r


def setze_modell(arm: dict) -> None:
    if arm["modell"] != "argus":
        T.baue = lambda r: modelle.baue(arm["modell"], len(T.PLAN["merkmale"]), T.BEWERTET)  # type: ignore[assignment]


@torch.no_grad()
def validierung(netz: torch.nn.Module, daten: OmegaDaten) -> float:
    """Mittlere negative Log-Likelihood der einzeln verdeckten bewerteten Merkmale auf dem Validierungsteil."""
    d = Path(daten.arm["daten"])
    m, f = np.load(d / "m_valid.npy"), np.load(d / "f_valid.npy")
    x = np.load(d / "x_valid.npy") if daten.e2 else None
    t_, da_, u_ = daten.satz(m[:20_000] if PROBE else m, f[:20_000] if PROBE else f, None if x is None else (x[:20_000] if PROBE else x))
    gr = T.gruppen(t_.device)
    summe, anzahl = 0.0, 0
    netz.eval()
    for a in range(0, len(t_), 16384):
        t, d_, u = t_[a:a + 16384], da_[a:a + 16384], u_[a:a + 16384]
        for g, z in T.PAARE[:T.BEWERTET]:
            g_, mi, br = netz(t, d_, gr[g].expand(len(t), -1), u)
            w = d_[:, z]
            ld = log_dichte(t[:, [z]], g_[:, [z]], mi[:, [z]], br[:, [z]])[:, 0]
            summe += float(-ld[w].sum())
            anzahl += int(w.sum())
    netz.train()
    return summe / max(anzahl, 1)


@torch.no_grad()
def mitte_absg(netz: torch.nn.Module, x: torch.Tensor, da: torch.Tensor, f: torch.Tensor) -> np.ndarray:
    """Median der Vorhersage für abs_g, wenn die Prüfgruppe von abs_g verdeckt ist (bei leckgerechten Masken samt Umwegen)."""
    gr = T.gruppen(x.device)
    g = next(g for g, z in T.PAARE if z == T.PLAN["merkmale"].index("abs_g"))
    z = T.PLAN["merkmale"].index("abs_g")
    aus = []
    for a in range(0, len(x), 16384):
        t, d, u = x[a:a + 16384], da[a:a + 16384], f[a:a + 16384]
        gw, mi, br = netz(t, d, gr[g].expand(len(t), -1), u)
        aus.append(quantil(0.5, gw[:, [z]], mi[:, [z]], br[:, [z]])[:, 0].cpu())
    return torch.cat(aus).numpy()


def bewerte(netz: torch.nn.Module, daten: OmegaDaten, saetze: dict, ziel: Path) -> float:
    """Alle Sätze bewerten (S0-Rohwerte); Leckproben zusätzlich mit dem Median für abs_g. Rückgabe: Sekunden je 1000 Sterne."""
    netz.eval()
    sek, sterne = 0.0, 0
    for name, s in saetze.items():
        m, f = np.load(s["m"]), np.load(s["f"])
        x = np.load(s["x"]) if daten.e2 else None
        if PROBE:
            m, f, x = m[:3000], f[:3000], None if x is None else x[:3000]
        sterne_satz = daten.satz(m, f, x)
        start = time.perf_counter()
        for mass, w in T.bewerte([netz], *sterne_satz).items():
            if mass != "fehler":
                np.save(ziel / f"p_{name}_{mass}.npy", w.astype(np.float32))
        if torch.cuda.is_available():
            torch.cuda.synchronize()
        sek += time.perf_counter() - start
        sterne += len(m)
        if name in LEISTUNG_SAETZE:
            np.save(ziel / f"p_{name}_mitte_absg.npy", mitte_absg(netz, *sterne_satz))
    return 1000 * sek / max(sterne, 1)


def einstellen(arm: dict, ordner: Path, geraet: torch.device) -> float:
    """Drei Kurzläufe, gleiche Zahl für jedes MLP-Modell; gewählt wird die Lernrate mit der kleinsten Validierungs-NLL."""
    datei = ordner / "einstellung.json"
    if datei.exists():
        return json.loads(datei.read_text(encoding="utf-8"))["lernrate"]
    ergebnis = {}
    for i, lr in enumerate(LERNRATEN):
        r = rezept(arm, f"{arm['name']}_kurz{i}", 2026122190 + i, lernrate=lr, durchgaenge=5, sterne=500_000)
        if PROBE:
            r.durchgaenge, r.sterne = 1, 20_000
        torch.manual_seed(r.samen)
        with Steckbrief(f"kurz{i}", ordner) as brief:
            daten = OmegaDaten(r, geraet, arm)
            netz = T.trainiere(daten, r)
            ergebnis[str(lr)] = validierung(netz, daten)
            brief.melde(gesehene_sterne=r.durchgaenge * (r.sterne or 0), epochen=r.durchgaenge, einstellversuche=1,
                        parameter=sum(p.numel() for p in netz.parameters()))
        print(f"{arm['name']} Kurzlauf lr={lr}: NLL {ergebnis[str(lr)]:.4f}", flush=True)
    beste = float(min(ergebnis, key=ergebnis.get))  # type: ignore[arg-type]
    datei.write_text(json.dumps({"lernrate": beste, "validierung_nll": ergebnis}, indent=1), encoding="utf-8")
    return beste


def main() -> None:
    assert ARM is not None
    arm = json.loads((ARM / "arm.json").read_text(encoding="utf-8"))
    saetze = json.loads(Path(arm["saetze"]).read_text(encoding="utf-8"))
    geraet = torch.device("cpu") if "cpu" in sys.argv else T.groesste_karte()
    setze_modell(arm)
    ordner = ARM / ("probe" if PROBE else "laeufe")
    ordner.mkdir(exist_ok=True)
    lernrate = einstellen(arm, ordner, geraet) if arm.get("einstellen") else GRUND["lernrate"]
    nummer = list(json.loads((ARM.parent / "reihenfolge.json").read_text(encoding="utf-8"))).index(arm["name"]) if (ARM.parent / "reihenfolge.json").exists() else 0
    for i in range(1 if PROBE else arm["laeufe"]):
        lauf = ordner / f"lauf{i}"
        if (lauf / "fertig.json").exists():
            print(f"{arm['name']} Lauf {i}: schon fertig", flush=True)
            continue
        lauf.mkdir(exist_ok=True)
        r = rezept(arm, f"{arm['name']}_{i}", 2026122100 + 100 * nummer + i, lernrate=lernrate)
        torch.manual_seed(r.samen)
        with Steckbrief("lauf", lauf) as brief:
            daten = OmegaDaten(r, geraet, arm)
            start = time.perf_counter()
            netz = T.trainiere(daten, r)
            trainingszeit = time.perf_counter() - start
            torch.save({"netz": netz.state_dict(), "rezept": r.__dict__, "mitte": daten.mitte.tolist(), "breite": daten.breite.tolist(),
                        "modell": arm["modell"], "plan": arm["plan"]}, lauf / "netz.pt")
            je_1000 = bewerte(netz, daten, saetze, lauf)
            n = len(daten.m) if r.sterne is None else min(r.sterne, len(daten.m))
            brief.melde(gesehene_sterne=r.durchgaenge * n, epochen=r.durchgaenge, parameter=sum(p.numel() for p in netz.parameters()),
                        inferenz_s_je_1000_karte=je_1000, einstellversuche=3 if arm.get("einstellen") else 0)
        (lauf / "fertig.json").write_text(json.dumps({"trainingszeit_s": trainingszeit, "lernrate": lernrate, "samen": r.samen,
                                                      "norm": {"merkmale": T.PLAN["merkmale"], "mitte": daten.mitte.tolist(),
                                                               "breite": daten.breite.tolist()}}, indent=1), encoding="utf-8")
        print(f"{arm['name']} Lauf {i}: fertig, Training {trainingszeit:.0f} s", flush=True)
        if not math.isfinite(trainingszeit):
            raise RuntimeError("Zeitmessung fehlerhaft")


if __name__ == "__main__":
    main()
