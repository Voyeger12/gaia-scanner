"""ΩA: Stabilisierung der Rekursion in der Modellwelt (.venv-ki: python -m omega.xs_stabil [probe] [cpu]).

Anlass (21.12.2026, volles ΩA-Training mit gesteuerter Interpolation): Über die trainierte Tiefe von 4 Schritten hinaus wird
die Vorhersage schlechter, und im vollen Modell wächst der Gradient nach frühen Zuständen bis auf das 1 847-Fache; ohne
Residuen nicht. Freigabe Duncan: kleine kontrollierte Trainingsläufe zur Ursachenanalyse und zum Lösungsvergleich.

Arme: Verarbeitungstiefe (fest 4 = Referenz, variabel 2–8 je Stapel) × Residuen-Stabilisierung (keine = Referenz, gewicht,
begrenzt, unterbrochen), je drei Samen. Daraus ergeben sich der Vergleich der Stabilisierungen und der 2×2-Vergleich
(Tiefe × gewählte Stabilisierung). Alle Arme: volles Omega-XS, gleiche Lernsterne, gleiche Prüfsterne, gleiche Schrittzahl.

Gemessen je Lauf (Prüfsterne, nie im Training):
  - Vorhersagequalität je Schritt (NLL der Hauptmerkmale, Schritte 1–16), innerhalb und außerhalb der trainierten Tiefe.
  - Gradient des Verlusts nach Z je Schritt, absolut und relativ zum letzten, bei 4, 8 und 16 Schritten; Gradientennorm der
    Parameter gesamt und des Residuen-Moduls (Lernfähigkeit der Rückkopplung).
  - Stabilität: Norm von Z und relative Änderung je Schritt.
  - Informationserhalt: lineare Sonde der Wahrheit (Entfernungsmodul, Metallgehalt) aus Z nach Schritt 4 und 16.
  - Korrekturfähigkeit: Zustand nach Schritt 1 halb durch den eines anderen Sterns ersetzt; wie viel des Schadens ist nach
    Schritt 2, 4, 8 behoben, mit und ohne Residuenweg? (Korrektur, die nur mit Residuen gelingt, ist Selbstkorrektur.)
  - Beitrag der Residuen: NLL mit geschlossenem Residuenweg minus NLL mit offenem, bei 4 und 8 Schritten.
  - Gewicht des Residuenwegs je Schritt (Koordinator), Parameterzahl, Spitzenspeicher, Trainingszeit.
"""

from __future__ import annotations

import json
import sys
import time
from pathlib import Path

import numpy as np
import torch

from argus.netz import log_dichte
from omega.schnittstellen import neutral
from omega.xs import OmegaXS
from omega.xs_lauf import KONTROLLMERKMALE, VOLL, Welt, _r2_linear, training

ORDNER = Path("daten/omega/arbeit/omegaA/stabil")
STABIL = ("keine", "gewicht", "begrenzt", "unterbrochen")
TIEFEN = {"fest4": None, "variabel2_8": (2, 8), "variabel1_6": (1, 6), "variabel2_12": (2, 12)}
# Ergänzende Untersuchung (Freigabe 21.12.2026): weitere Tiefenbereiche nur ohne zusätzliche Stabilisierung
NUR_KEINE = ("variabel1_6", "variabel2_12")
SAMEN = (20261222, 20261223, 20261224)
LERNSTERNE, PRUEFSTERNE, DURCHGAENGE = 120_000, 4096, 6


def _geraet() -> torch.device:
    if "cpu" in sys.argv or not torch.cuda.is_available():
        return torch.device("cpu")
    return torch.device("cuda", max(range(torch.cuda.device_count()), key=lambda i: torch.cuda.get_device_properties(i).multi_processor_count))


class Messung:
    def __init__(self, m: OmegaXS, welt: Welt, geraet: torch.device) -> None:
        self.m, self.welt, self.geraet = m, welt, geraet
        self.idx = welt.pruefen[:PRUEFSTERNE]
        self.e, self.ziel, maske = welt.stapel(self.idx, m.cfg, np.random.default_rng(5), geraet, bedingung_zufall=False)
        haupt = torch.tensor([k not in KONTROLLMERKMALE for k in welt.kanaele[:m.bewertet]], device=geraet)
        self.mh = maske[:, :m.bewertet] & haupt

    def nll(self, v) -> float:
        k = self.m.bewertet
        return float(-(log_dichte(self.ziel[:, :k], *v) * self.mh).sum() / self.mh.sum())

    def lauf(self, schritte: int, ohne_residuen: bool = False, stoerung: bool = False, gradient: bool = False):
        m = self.m
        alt_gewichte, haken = m._gewichte, None
        if ohne_residuen:
            def gewichte(z, r, wege, o=alt_gewichte):
                g, a = o(z, r, wege)
                if "residuen" in g:
                    g["residuen"] = torch.zeros_like(g["residuen"])
                return g, a
            m._gewichte = gewichte  # type: ignore[method-assign]
        if stoerung:                 # Zustand nach Schritt 1 halb durch den eines anderen Sterns ersetzen
            zaehler = [0]
            perm = torch.as_tensor(np.random.default_rng(9).permutation(len(self.idx)), device=self.geraet)

            def stoere(_mod, _inp, out, z=zaehler, p=perm):
                z[0] += 1
                return 0.5 * out + 0.5 * out[p] if z[0] == 1 else out
            haken = m.f.register_forward_hook(stoere)
        m.diagnose_zustaende = [] if gradient else None
        try:
            if gradient:
                a = m(self.e, schritte=schritte)
            else:
                with torch.no_grad():
                    a = m(self.e, schritte=schritte)
            zs = m.diagnose_zustaende
        finally:
            m._gewichte = alt_gewichte  # type: ignore[method-assign]
            m.diagnose_zustaende = None
            if haken is not None:
                haken.remove()
        return a, zs

    def gradienten(self, schritte: int) -> dict:
        self.m.zero_grad(set_to_none=True)
        a, zs = self.lauf(schritte, gradient=True)
        k = self.m.bewertet
        (-(log_dichte(self.ziel[:, :k], *a.schritte[-1]) * self.mh).sum() / self.mh.sum()).backward()
        absolut = [float(z.grad.norm(dim=-1).mean()) for z in zs]
        par = [p.grad for p in self.m.parameters() if p.grad is not None]
        res = [p.grad for p in self.m.residuum.parameters() if p.grad is not None]
        aus = {"z_absolut": absolut, "z_relativ_zum_letzten": [g / absolut[-1] for g in absolut],
               "z_groesstes_verhaeltnis": max(absolut) / absolut[-1],
               "parameter_norm": float(torch.cat([g.flatten() for g in par]).norm()),
               "residuum_norm": float(torch.cat([g.flatten() for g in res]).norm()) if res else 0.0}
        self.m.zero_grad(set_to_none=True)
        return aus

    def alles(self) -> dict:
        m = self.m
        m.eval()
        a16, _ = self.lauf(16)
        nll = [self.nll(v) for v in a16.schritte]
        ohne16, _ = self.lauf(16, ohne_residuen=True)
        nll_ohne = [self.nll(v) for v in ohne16.schritte]
        gestoert, _ = self.lauf(16, stoerung=True)
        gestoert_ohne, _ = self.lauf(16, stoerung=True, ohne_residuen=True)
        n_st = [self.nll(v) for v in gestoert.schritte]
        n_st_ohne = [self.nll(v) for v in gestoert_ohne.schritte]

        def behoben(gest: list[float], normal: list[float], t: int) -> float:
            """Anteil des Schadens nach Schritt 1, der bis Schritt t behoben ist (1 = ganz, 0 = gar nicht)."""
            schaden = gest[0] - normal[0]
            return float(1 - (gest[t - 1] - normal[t - 1]) / schaden) if schaden > 1e-6 else float("nan")
        # Zustände für Stabilität und Sonden (Spur an)
        alt = m.cfg
        m.cfg = alt.mit(spur="an")
        with torch.no_grad():
            spur = m(self.e, schritte=16).spur
        m.cfg = alt
        zs = [s["z"] for s in spur if "z" in s]
        wege = [s["gewichte"].get("residuen") for s in spur if "gewichte" in s]
        lay, mit_h = alt.layout, alt.an("hypothesen")

        def lesbar(z: torch.Tensor) -> np.ndarray:
            return torch.cat([z[:, lay.bereich("stern", mit_h)].mean(1), z[:, lay.bereich("beobachtung", mit_h)].mean(1)], -1).numpy()
        sonden = {name: {f"schritt_{t}": _r2_linear(lesbar(zs[t - 1]), self.welt.wahrheit(name, self.idx).astype(float)) for t in (4, 16)}
                  for name in ("wahr_entfernungsmodul", "wahr_mh")}
        return {
            "nll_je_schritt": nll, "nll_je_schritt_ohne_residuen": nll_ohne,
            "beitrag_residuen": {f"schritt_{t}": nll_ohne[t - 1] - nll[t - 1] for t in (4, 8, 16)},
            "nll_gemischt": {t: self.nll((lambda a: (a.gewicht, a.mitte, a.breite))(self.lauf(t)[0])) for t in (4, 8, 16)},
            "korrektur": {"mit_residuen": {f"schritt_{t}": behoben(n_st, nll, t) for t in (2, 4, 8)},
                          "ohne_residuen": {f"schritt_{t}": behoben(n_st_ohne, nll_ohne, t) for t in (2, 4, 8)},
                          "schaden_schritt_1": n_st[0] - nll[0]},
            "gradient": {f"T{t}": self.gradienten(t) for t in (4, 8, 16)},
            "z_norm": [float(z.norm(dim=-1).mean()) for z in zs],
            "relative_aenderung": [float(((zs[t] - zs[t - 1]).norm(dim=-1) / zs[t - 1].norm(dim=-1).clamp(min=1e-6)).mean()) for t in range(1, 16)],
            "residuenweg_gewicht": [float(w.mean()) if w is not None else None for w in wege],
            "sonden": sonden}


def lauf(welt: Welt, tiefe: str, stabil: str, samen: int, geraet: torch.device, probe: bool) -> dict:
    cfg = neutral().mit(**VOLL, residuen_stabil=stabil)
    ziel = ORDNER / ("probe" if probe else "") / f"{tiefe}_{stabil}_{samen}"
    ziel.mkdir(parents=True, exist_ok=True)
    lernsterne = welt.lernen[:(5_000 if probe else LERNSTERNE)]
    if geraet.type == "cuda":
        torch.cuda.reset_peak_memory_stats(geraet)
    t0 = time.perf_counter()
    t = training(cfg, welt, geraet, 1 if probe else DURCHGAENGE, ziel, tiefen=TIEFEN[tiefe], lernsterne=lernsterne, samen=samen)
    sekunden = time.perf_counter() - t0
    m = t.pop("modell")
    speicher = float(torch.cuda.max_memory_allocated(geraet) / 2 ** 20) if geraet.type == "cuda" else None
    return {"tiefe": tiefe, "stabil": stabil, "samen": samen, "parameter": t["parameter"], "sekunden_training": sekunden,
            "spitzenspeicher_mb": speicher, "verlauf": t["verlauf"], **Messung(m, welt, geraet).alles()}


def main() -> None:
    probe = "probe" in sys.argv
    geraet = _geraet()
    torch.set_num_threads(4)
    welt = Welt()
    ORDNER.mkdir(parents=True, exist_ok=True)
    datei = ORDNER / ("probe.json" if probe else "ergebnis.json")
    erg = json.loads(datei.read_text(encoding="utf-8")) if datei.exists() else []
    fertig = {(r["tiefe"], r["stabil"], r["samen"]) for r in erg}
    for samen in (SAMEN[:1] if probe else SAMEN):
        for tiefe in TIEFEN:
            for stabil in STABIL:
                if (tiefe, stabil, samen) in fertig or (tiefe in NUR_KEINE and stabil != "keine"):
                    continue
                r = lauf(welt, tiefe, stabil, samen, geraet, probe)
                erg.append(r)
                datei.write_text(json.dumps(erg, indent=1), encoding="utf-8")
                n = r["nll_je_schritt"]
                print(f"{tiefe:12s} {stabil:12s} {samen}: NLL Schritt 4 {n[3]:.3f}, 8 {n[7]:.3f}, 16 {n[15]:.3f} | Gradient max/letzter T16 "
                      f"{r['gradient']['T16']['z_groesstes_verhaeltnis']:.1f} | Korrektur bis 4 {r['korrektur']['mit_residuen']['schritt_4']:.2f} "
                      f"| Beitrag Residuen 4 {r['beitrag_residuen']['schritt_4']:.3f} | {r['sekunden_training']:.0f} s", flush=True)


if __name__ == "__main__":
    main()
