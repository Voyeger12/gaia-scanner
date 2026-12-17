"""3D-Staubkarte für die Sonnenumgebung: einmal erzeugen (Internet), danach nur lokal lesen.

Erzeugen:  python -m scanner.staubkarte          (lädt ~1,6 GB, speichert ~200 MB in daten/staubkarte.npz)

Quelle: Edenhofer et al. (2024, A&A 685, A82), "A parsec-scale Galactic 3D dust map out to 1.25 kpc",
Datensatz https://doi.org/10.5281/zenodo.8187943 (Datei mean_and_std_healpix.fits, Mittelwert der Dichte).
Warum statt Gaias GSP-Phot-Werten: Gaias Einzelschätzungen je Stern sind für nahe, kaum verstaubte Sterne
systematisch zu hoch (Andrae et al. 2023); die Karte nutzt alle Sterne einer Gegend gemeinsam.
"""

from __future__ import annotations

import argparse
from functools import lru_cache
from pathlib import Path

import numpy as np

URL = "https://zenodo.org/records/8187943/files/mean_and_std_healpix.fits?download=1"


def erstelle(ziel: str | Path, max_pc: float = 1250.0, nside: int = 128, url: str = URL) -> dict:
    """Ganze Reichweite der Karte (bis 1,25 kpc). Gespeichert als 16-bit-Gleitkommazahlen: Genauigkeit 0,1 % –
    weit unter der Unsicherheit der Karte selbst – bei halbem Speicher (~200 MB statt ~400 MB)."""
    from . import archiv, physik

    karte = physik.baue_staubkarte(archiv.lade_staubkarte_teile(url, max_pc), nside)
    ziel = Path(ziel)
    ziel.parent.mkdir(parents=True, exist_ok=True)
    np.savez_compressed(ziel, grenzen=karte["grenzen"], kumuliert=karte["kumuliert"].astype(np.float16),
                        nside=karte["nside"])
    return {"schichten": int(len(karte["grenzen"])), "bis_pc": float(karte["grenzen"][-1]), "nside": karte["nside"],
            "megabyte": round(ziel.stat().st_size / 1e6, 1)}


def erstelle_unsicherheit(ziel: str | Path, max_pc: float = 1250.0, nside: int = 128, url: str = URL) -> dict:
    """Unsicherheit der aufsummierten Staubmenge je Richtung und Entfernung (Teil "STD." der Datei, ~1,6 GB).

    Die Unsicherheiten benachbarter Zellen hängen zusammen (die Karte ist ein Gauß-Prozess); ohne die Stichproben der
    Karte lässt sich die Summe nicht exakt angeben. Genommen wird die OBERE Grenze (vollständig zusammenhängend):
    σ_E(d) = Σ σ_Zelle · Δr. Beim Verkleinern auf nside 128 wird der Mittelwert der σ genommen (≥ σ des Mittelwerts,
    also ebenfalls vorsichtig)."""
    from . import archiv, physik

    karte = physik.baue_staubkarte(archiv.lade_staubkarte_teile(url, max_pc, "STD."), nside)
    ziel = Path(ziel)
    ziel.parent.mkdir(parents=True, exist_ok=True)
    np.savez_compressed(ziel, grenzen=karte["grenzen"], kumuliert=karte["kumuliert"].astype(np.float16), nside=karte["nside"])
    return {"schichten": int(len(karte["grenzen"])), "bis_pc": float(karte["grenzen"][-1]), "nside": karte["nside"],
            "megabyte": round(ziel.stat().st_size / 1e6, 1)}


@lru_cache(maxsize=2)
def lade(pfad: str) -> dict | None:
    """Gespeicherte Karte (oder None, wenn noch keine erzeugt wurde)."""
    if not Path(pfad).is_file():
        return None
    with np.load(pfad) as d:
        return {"grenzen": d["grenzen"], "kumuliert": d["kumuliert"], "nside": int(d["nside"])}


def main() -> None:
    from .konfiguration import STANDARD_KONFIG, lade_konfiguration

    p = argparse.ArgumentParser(description="3D-Staubkarte (Edenhofer et al. 2024) für die Sonnenumgebung erzeugen")
    p.add_argument("--konfig", default=str(STANDARD_KONFIG))
    p.add_argument("--max-pc", type=float, default=1250.0)
    p.add_argument("--nside", type=int, default=128, help="Himmelsauflösung (128 ≈ 0,46°; Original 256)")
    p.add_argument("--unsicherheit", action="store_true", help="zusätzlich die Unsicherheit erzeugen (weitere ~1,6 GB)")
    p.add_argument("--nur-unsicherheit", action="store_true", help="nur die Unsicherheit (die Karte gibt es schon)")
    a = p.parse_args()
    k = lade_konfiguration(a.konfig)
    if not a.nur_unsicherheit:
        print(erstelle(k["hr_diagramm"]["staubkarte"], a.max_pc, a.nside))
    if a.unsicherheit or a.nur_unsicherheit:
        print(erstelle_unsicherheit(k["hr_diagramm"]["staubkarte_unsicherheit"], a.max_pc, a.nside))


if __name__ == "__main__":
    main()
