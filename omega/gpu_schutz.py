"""Schutz bei GPU-Experimenten mit Omega (dauerhafte Anforderung seit dem Absturz am 21.12.2026, Argus Research/GPU_Schutzregeln.md).

- begrenze: harte Grenze für den Speicher, den PyTorch auf der Karte belegt. Auf dem AMD-Backend (ROCm unter Windows) geprüft am
  21.12.2026: Eine Anforderung über der Grenze endet mit torch.OutOfMemoryError statt mit Überlauf in den gemeinsamen Speicher.
  Die Grenze gilt nur für PyTorch selbst, nicht für Speicher, den der Treiber belegt; dafür gibt es omega/gpu_waechter.ps1.
- aufraeumen: Gradientengraphen, Tensoren und Zwischenspeicher nach jeder Messung freigeben.
- stand: belegter, reservierter und höchster Speicher seit dem letzten Zurücksetzen, in MB.
- teil / stapelweise: Eingaben in Stapel teilen und Ausgaben zusammensetzen. Die Sterne sind im Netz voneinander unabhängig
  (Aufmerksamkeit nur innerhalb eines Sterns, keine Stapelnormierung), darum ändert die Stapelgröße die Ergebnisse nicht.
"""

from __future__ import annotations

import gc

import torch

from omega.xs import Ausgabe, Eingabe

ANTEIL = 0.6          # höchstens 60 % des dedizierten Speichers der Karte


def begrenze(geraet: torch.device, anteil: float = ANTEIL) -> float | None:
    if geraet.type != "cuda":
        return None
    torch.cuda.set_per_process_memory_fraction(anteil, geraet)
    return anteil * torch.cuda.get_device_properties(geraet).total_memory / 2 ** 20


def aufraeumen(geraet: torch.device) -> None:
    gc.collect()
    if geraet.type == "cuda":
        torch.cuda.synchronize(geraet)
        torch.cuda.empty_cache()


def stand(geraet: torch.device, zuruecksetzen: bool = False) -> dict | None:
    if geraet.type != "cuda":
        return None
    aus = {"belegt_mb": torch.cuda.memory_allocated(geraet) / 2 ** 20, "reserviert_mb": torch.cuda.memory_reserved(geraet) / 2 ** 20,
           "hoechster_mb": torch.cuda.max_memory_allocated(geraet) / 2 ** 20}
    if zuruecksetzen:
        torch.cuda.reset_peak_memory_stats(geraet)
    return aus


def teil(e: Eingabe, a: int, b: int) -> Eingabe:
    s = slice(a, b)
    return Eingabe(*(t[s] if isinstance(t, torch.Tensor) else t for t in
                     (e.x, e.da, e.zu, e.lg_fehler, e.spektrum, e.spektrum_zu, e.bedingung, e.nicht_abgefragt, e.roh_g)))


def stapelweise(m: torch.nn.Module, e: Eingabe, schritte: int, stapel: int) -> Ausgabe:
    """Vorwärts ohne Gradient in Stapeln; setzt alle Felder der Ausgabe zusammen, die die Auswertung braucht."""
    teile = []
    with torch.no_grad():
        for a in range(0, len(e.x), stapel):
            teile.append(m(teil(e, a, a + stapel), schritte=schritte))
    cat = lambda xs: torch.cat(xs) if xs and xs[0] is not None else None  # noqa: E731
    aus = Ausgabe(cat([t.gewicht for t in teile]), cat([t.mitte for t in teile]), cat([t.breite for t in teile]))
    aus.schritte = [tuple(torch.cat([t.schritte[s][j] for t in teile]) for j in range(3)) for s in range(len(teile[0].schritte))]  # type: ignore[misc]
    aus.anteile = [torch.cat([t.anteile[s] for t in teile]) for s in range(len(teile[0].anteile))]
    aus.abschluss = cat([t.abschluss for t in teile])
    aus.hypothesen = cat([t.hypothesen for t in teile])
    aus.entfernungsmodul = cat([t.entfernungsmodul for t in teile])
    if teile[0].spur:
        aus.spur = [{k: (torch.cat([t.spur[i][k] for t in teile]) if isinstance(v, torch.Tensor) else v) for k, v in eintrag.items()
                     if k != "gewichte"} for i, eintrag in enumerate(teile[0].spur)]
    return aus
