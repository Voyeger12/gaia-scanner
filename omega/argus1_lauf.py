"""Bewertet vorbereitete Sätze mit den eingefrorenen Netzen von Argus 1.0 (nur Inferenz, kein Training). Läuft in .venv-ki:

    python -m omega.argus1_lauf ORDNER GRUPPE

ORDNER enthält m_NAME.npy und f_NAME.npy, vorbereitet in .venv über das Datentor (omega/e0.py). Dieses Programm liest keine
Sterndaten aus dem Datenstand, nur die geprüften Netze und plan.json. Jeder Satz darf nur Sterne der Gruppe GRUPPE enthalten;
das stellt die Vorbereitung sicher und schreibt es in ORDNER/gruppe.json, das hier geprüft wird.

Ausgaben je Satz und Netz (a, b, Paar "team"):
  p_NAME_WER_wahrsch.npy, p_NAME_WER_abstand.npy   unverändert argus.training.bewerte (S0)
  p_NAME_WER_nll.npy                               −log p des verdeckten Werts je Prüfpaar (S1), gleiche Verdeckung wie S0
  p_NAME_team_kette.npy                            −log p(A) − log p(B | A) je Paar aus omega.bewertung.KETTEN (S2)
  p_NAME_team_mitte_absg.npy                       Median der Vorhersage für abs_g bei verdecktem abs_g (Leckproben)
"""

from __future__ import annotations

import hashlib
import json
import math
import os
import sys
from pathlib import Path

import numpy as np

from omega import datenstand

STAND = datenstand.ZIEL
os.environ["ARGUS_ORDNER"] = str(STAND / "argus1")      # vor dem Laden von argus.training: plan.json aus dem Datenstand

import torch  # noqa: E402

from argus import training as T  # noqa: E402
from argus.aufteilung_pruefen import lernzeilen  # noqa: E402
from argus.netz import log_dichte, quantil  # noqa: E402
from omega.aufwand import Steckbrief  # noqa: E402
from omega.bewertung import KETTEN  # noqa: E402

STAPEL = 16384          # wie argus.training.bewerte


def lade_paar(gruppe: int, geraet: torch.device) -> tuple[list[T.ArgusNetz], T.Daten]:
    """Beide Netze einer Gruppe, geprüft gegen das Manifest. Mitte und Breite stammen aus der Netzdatei (beim Training gespeichert)."""
    from argus.endgueltig import rezept           # nur das Rezept; endgueltig.lade würde Lernsterne lesen
    m = datenstand.lies_manifest(STAND)
    teil = np.load(datenstand.pruefe_datei(STAND, "argus1/teil.npy", m))
    netze, mitte, breite = [], None, None
    for nr in range(2):
        r = rezept(gruppe, nr)
        stand = torch.load(datenstand.pruefe_datei(STAND, f"argus1/netz_{r.name}.pt", m), map_location=geraet)
        if stand["herkunft"]["lernzeilen_sha256"] != hashlib.sha256(lernzeilen(teil, gruppe)[:r.sterne].tobytes()).hexdigest():
            raise RuntimeError(f"{r.name} gehört zu einer anderen Aufteilung")
        netz = T.baue(r).to(geraet)
        netz.load_state_dict(stand["netz"])
        netze.append(netz.eval())
        if mitte is not None and (mitte != stand["mitte"] or breite != stand["breite"]):
            raise RuntimeError("Die beiden Netze einer Gruppe haben verschiedene Maßstäbe")
        mitte, breite = stand["mitte"], stand["breite"]
    daten = T.Daten.__new__(T.Daten)
    daten.rezept, daten.geraet = rezept(gruppe, 0), geraet
    daten.mitte, daten.breite = np.array(mitte), np.array(breite)
    return netze, daten


@torch.no_grad()
def nll_und_kette(netze: list[T.ArgusNetz], x: torch.Tensor, da: torch.Tensor, f: torch.Tensor, mit_kette: bool) -> dict[str, np.ndarray]:
    gr, merkmale = T.gruppen(x.device), T.PLAN["merkmale"]
    aus = {"nll": torch.full((len(x), len(T.PAARE)), torch.nan)}
    if mit_kette:
        aus["kette"] = torch.full((len(x), len(KETTEN)), torch.nan)
        aus["mitte_absg"] = torch.full((len(x),), torch.nan)

    def vorhersage(t, d, zu, u, spalten):
        einzeln = [netz(t, d, zu, u) for netz in netze]
        gewicht, mitte, breite = (torch.cat(k, -1)[:, spalten] for k in zip(*einzeln))
        return gewicht - math.log(len(netze)), mitte, breite

    for a in range(0, len(x), STAPEL):
        t, d, u = x[a:a + STAPEL], da[a:a + STAPEL], f[a:a + STAPEL]
        for g in range(len(gr)):
            spalten = [(p, z) for p, (gp, z) in enumerate(T.PAARE) if gp == g]
            nr, z = [p for p, _ in spalten], [z for _, z in spalten]
            v = vorhersage(t, d, gr[g].expand(len(t), -1), u, z)
            aus["nll"][a:a + STAPEL, nr] = torch.where(d[:, z], -log_dichte(t[:, z], *v), torch.nan).cpu()
        if mit_kette:
            for k, (na, nb) in enumerate(KETTEN.values()):
                ia, ib = merkmale.index(na), merkmale.index(nb)
                beide = torch.zeros_like(d)
                beide[:, [ia, ib]] = True
                nur_b = torch.zeros_like(d)
                nur_b[:, ib] = True
                lp_a = log_dichte(t[:, [ia]], *vorhersage(t, d, beide, u, [ia]))[:, 0]
                lp_b = log_dichte(t[:, [ib]], *vorhersage(t, d, nur_b, u, [ib]))[:, 0]
                aus["kette"][a:a + STAPEL, k] = torch.where(d[:, ia] & d[:, ib], -(lp_a + lp_b), torch.nan).cpu()
            ia = merkmale.index("abs_g")
            nur_a = torch.zeros_like(d)
            nur_a[:, ia] = True
            v = vorhersage(t, d, nur_a, u, [ia])
            aus["mitte_absg"][a:a + STAPEL] = quantil(0.5, *v)[:, 0].cpu()
    return {n: w.numpy() for n, w in aus.items()}


@torch.no_grad()
def mitte_und_rueckkette(netze: list[T.ArgusNetz], x: torch.Tensor, da: torch.Tensor, f: torch.Tensor) -> dict[str, np.ndarray]:
    """Median der Vorhersage je Prüfpaar (für Restfehler mit Vorzeichen, E0.3 und E0.4) und die Kettenregel in umgekehrter
    Reihenfolge −log p(B) − log p(A | B) (innere Stimmigkeit, Plan 15.2). Gleiche Verdeckung wie argus.training.bewerte."""
    gr, merkmale = T.gruppen(x.device), T.PLAN["merkmale"]
    aus = {"mitte": torch.full((len(x), len(T.PAARE)), torch.nan), "kette_rueck": torch.full((len(x), len(KETTEN)), torch.nan)}

    def vorhersage(t, d, zu, u, spalten):
        einzeln = [netz(t, d, zu, u) for netz in netze]
        gewicht, mitte, breite = (torch.cat(k, -1)[:, spalten] for k in zip(*einzeln))
        return gewicht - math.log(len(netze)), mitte, breite

    for a in range(0, len(x), STAPEL):
        t, d, u = x[a:a + STAPEL], da[a:a + STAPEL], f[a:a + STAPEL]
        for g in range(len(gr)):
            spalten = [(p, z) for p, (gp, z) in enumerate(T.PAARE) if gp == g]
            nr, z = [p for p, _ in spalten], [z for _, z in spalten]
            aus["mitte"][a:a + STAPEL, nr] = quantil(0.5, *vorhersage(t, d, gr[g].expand(len(t), -1), u, z)).cpu()
        for k, (na, nb) in enumerate(KETTEN.values()):
            ia, ib = merkmale.index(na), merkmale.index(nb)
            beide = torch.zeros_like(d)
            beide[:, [ia, ib]] = True
            nur_a = torch.zeros_like(d)
            nur_a[:, ia] = True
            lp_b = log_dichte(t[:, [ib]], *vorhersage(t, d, beide, u, [ib]))[:, 0]
            lp_a = log_dichte(t[:, [ia]], *vorhersage(t, d, nur_a, u, [ia]))[:, 0]
            aus["kette_rueck"][a:a + STAPEL, k] = torch.where(d[:, ia] & d[:, ib], -(lp_a + lp_b), torch.nan).cpu()
    return {n: w.numpy() for n, w in aus.items()}


def zusatz_ordner(ordner: Path, gruppe: int, saetze: list[str]) -> None:
    """Nur Median je Prüfpaar und umgekehrte Kette, für das Netzpaar, für die genannten Sätze."""
    info = json.loads((ordner / "gruppe.json").read_text(encoding="utf-8"))
    if info["gruppe"] != gruppe:
        raise SystemExit(f"Die Sätze in {ordner} gehören zu Gruppe {info['gruppe']}, nicht {gruppe}")
    netze, daten = lade_paar(gruppe, T.groesste_karte())
    # Normierung der Netze (Wert = Mitte + Breite · genormter Wert): damit lassen sich Mediane in Magnituden zurückrechnen
    (ordner / f"norm_g{gruppe}.json").write_text(json.dumps({"merkmale": T.PLAN["merkmale"], "mitte": daten.mitte.tolist(),
                                                             "breite": daten.breite.tolist()}), encoding="utf-8")
    with Steckbrief(f"argus1_zusatz_g{gruppe}", ordner) as brief:
        n = 0
        for name in saetze:
            if (ordner / f"p_{name}_team_mitte.npy").exists():
                continue
            sterne = daten.genormt(np.load(ordner / f"m_{name}.npy"), np.load(ordner / f"f_{name}.npy"))
            n += len(sterne[0])
            for mass, w in mitte_und_rueckkette(netze, *sterne).items():
                np.save(ordner / f"p_{name}_team_{mass}.npy", w)
            print(name, "Zusatz", len(sterne[0]), flush=True)
        brief.melde(gesehene_sterne=n)


def bewerte_ordner(ordner: Path, gruppe: int) -> None:
    info = json.loads((ordner / "gruppe.json").read_text(encoding="utf-8"))
    if info["gruppe"] != gruppe:
        raise SystemExit(f"Die Sätze in {ordner} gehören zu Gruppe {info['gruppe']}, nicht {gruppe}")
    geraet = T.groesste_karte()
    netze, daten = lade_paar(gruppe, geraet)
    with Steckbrief(f"argus1_lauf_g{gruppe}", ordner) as brief:
        n = 0
        for datei in sorted(ordner.glob("m_*.npy")):
            name = datei.stem[2:]
            if (ordner / f"p_{name}_team_wahrsch.npy").exists():
                continue
            sterne = daten.genormt(np.load(datei), np.load(ordner / f"f_{name}.npy"))
            n += len(sterne[0])
            for wer, team in (("a", netze[:1]), ("b", netze[1:]), ("team", netze)):
                for mass, w in T.bewerte(team, *sterne).items():
                    if mass != "fehler":
                        np.save(ordner / f"p_{name}_{wer}_{mass}.npy", w)
                for mass, w in nll_und_kette(team, *sterne, mit_kette=wer == "team").items():
                    np.save(ordner / f"p_{name}_{wer}_{mass}.npy", w)
            print(name, len(sterne[0]), flush=True)
        brief.melde(gesehene_sterne=n, parameter=sum(p.numel() for p in netze[0].parameters()))


if __name__ == "__main__":
    if len(sys.argv) > 3 and sys.argv[3] == "zusatz":       # ORDNER GRUPPE zusatz SATZ ...
        zusatz_ordner(Path(sys.argv[1]), int(sys.argv[2]), sys.argv[4:])
    else:
        bewerte_ordner(Path(sys.argv[1]), int(sys.argv[2]))
