"""Bahn eines Sterns im Milchstraßen-Potential (galpy)."""

from __future__ import annotations

import functools
import os
import sys
from pathlib import Path

import numpy as np



# ---------------------------------------------------------------- Bahnen im Milchstraßen-Potential (galpy)
# Genaue Bahn EINES Sterns: numerische Integration in einem veröffentlichten Massenmodell der
# Milchstraße. Dafür nutzen wir das etablierte Paket galpy (Bovy 2015, ApJS 216, 29) – keine eigene
# Physik. Standardmodell: McMillan (2017, MNRAS 465, 76): Scheiben, Bulge, Gas und dunkle Materie.
# McMillan17 bringt eigene Grundwerte mit (R0 = 8,21 kpc, v0 = 233,1 km/s); galpy verlangt, dass die
# Bahn dieselben benutzt. Die Kartenkoordinaten (sonnenzentriert) hängen davon praktisch nicht ab.

@functools.cache
def galpy_c_vorbereiten() -> bool:
    """Windows: galpys mitgelieferte GSL-Bibliothek leitet ihre 108 Rechenfunktionen (cblas_*) an Intels
    mkl_rt.3.dll weiter, die das galpy-Paket NICHT mitbringt -> Windows-Fehler 126, galpy fällt auf den
    langsamen Python-Integrator zurück. Das Paket „mkl“ (requirements.txt) liefert die Datei nach
    <venv>/Library/bin; galpy lädt aber mit einer alten Suchregel, die diesen Ordner nicht kennt. Deshalb hier
    EINMAL vorab laden – danach findet Windows sie beim Laden von galpy. Muss vor dem ersten galpy-Import laufen.
    Rückgabe: True, wenn vorgeladen wurde."""
    if sys.platform != "win32":
        return False
    import ctypes
    datei = Path(sys.prefix) / "Library" / "bin" / "mkl_rt.3.dll"
    if not datei.is_file():
        return False
    try:
        os.add_dll_directory(str(datei.parent))
        if (ob := datei.with_name("gsopenblas.dll")).is_file(): ctypes.CDLL(str(ob))
        ctypes.CDLL(str(datei))
        return True
    except OSError:
        return False


def galpy_mit_c() -> bool:
    """Ist galpys schneller C-Teil verfügbar? (Ohne ihn rechnet galpy mit odeint – ~30-mal langsamer.)"""
    galpy_c_vorbereiten()
    try:
        from galpy.util._load_extension_libs import load_libgalpy
        return bool(load_libgalpy()[1])
    except Exception:                       # noqa: BLE001
        return False


def hoechster_wert(g: np.ndarray) -> float:
    """Größter Wert einer gleichmäßig abgetasteten Kurve, auch zwischen den Punkten: Durch jeden Gipfel und seine zwei Nachbarn geht eine Parabel.
    Der größte abgetastete Wert allein ist immer zu klein; am zentrumsnächsten Punkt einer Halo-Bahn fehlten so bis zu 0,04 kpc."""
    a, m, b = g[:-2], g[1:-1], g[2:]
    k = np.flatnonzero((m >= a) & (m >= b) & (2 * m - a - b > 0))
    scheitel = m[k] + (b[k] - a[k]) ** 2 / (8 * (2 * m[k] - a[k] - b[k]))
    return float(max(g.max(), scheitel.max(initial=-np.inf)))


def integriere_bahn(ra_grad: float, dec_grad: float, distanz_pc: float, pmra: float, pmdec: float,
                    radialgeschw: float | None, zeitraum_myr: float, schritte: int, potential: str,
                    sonne_pekuliar_kms, z_sonne_pc: float) -> dict:
    """Bahn eines Sterns über ±zeitraum_myr mit galpy integrieren.

    Rückgabe: Zeiten (Myr) und Positionen in KARTENKOORDINATEN (pc, sonnenzentriert, Ruhesystem der
    Milchstraße – wie die kosmische Zeitachse), dazu Perizentrum, Apozentrum, maximale Höhe,
    Exzentrizität und Umlaufzeit. Fehlt die Radialgeschwindigkeit, wird 0 angenommen (Hinweis!).
    """
    import astropy.units as u
    galpy_c_vorbereiten()
    from galpy.orbit import Orbit
    from galpy.potential import mwpotentials
    from galpy.util.conversion import get_physical

    pot = getattr(mwpotentials, potential)
    einheiten = get_physical(pot)
    U, V, W = (float(v) for v in sonne_pekuliar_kms)
    vlos = 0.0 if radialgeschw is None or not np.isfinite(radialgeschw) else float(radialgeschw)
    start = [float(ra_grad), float(dec_grad), float(distanz_pc) / 1000.0, float(pmra), float(pmdec), vlos]
    methode = "dop853_c" if galpy_mit_c() else "odeint"
    n = max(3, int(schritte) // 2 + 1)
    teile = []
    for richtung in (-1.0, 1.0):                         # erst rückwärts, dann vorwärts in der Zeit
        o = Orbit(start, radec=True, zo=z_sonne_pc / 1000.0, solarmotion=[-U, V, W], **einheiten)
        zeiten = np.linspace(0.0, richtung * zeitraum_myr, n)
        o.integrate(zeiten * u.Myr, pot, method=methode)
        teile.append((zeiten, o))
    (t_r, o_r), (t_v, o_v) = teile
    zeiten = np.concatenate([t_r[::-1], t_v[1:]])
    def spur(o, t):
        return [1000.0 * np.atleast_1d(f(t * u.Myr)) for f in (o.helioX, o.helioY, o.helioZ)]
    xr, yr, zr = spur(o_r, t_r)
    xv, yv, zv = spur(o_v, t_v)
    x = np.concatenate([xr[::-1], xv[1:]])
    y = np.concatenate([yr[::-1], yv[1:]])
    z = np.concatenate([zr[::-1], zv[1:]])
    # Wendepunkte aus r² statt r: Nahe am Zentrum läuft der Stern fast geradeaus, r² ist dort genau eine Parabel
    r2, hoehe = (np.concatenate([np.atleast_1d(f(t_r * u.Myr))[::-1], np.atleast_1d(g(t_v * u.Myr))[1:]]) for f, g in ((o_r.r, o_v.r), (o_r.z, o_v.z)))
    r2 = r2 ** 2
    rperi, rapo = float(np.sqrt(max(-hoechster_wert(-r2), 0.0))), float(np.sqrt(hoechster_wert(r2)))
    zmax = max(hoechster_wert(hoehe), hoechster_wert(-hoehe))
    # Umlaufzeit aus dem überstrichenen Winkel um das Zentrum
    phi = np.unwrap(np.concatenate([np.atleast_1d(o_r.phi(t_r[::-1] * u.Myr)), np.atleast_1d(o_v.phi(t_v[1:] * u.Myr))]))
    winkel = abs(phi[-1] - phi[0])
    return {
        "t_myr": zeiten, "x": x, "y": y, "z": z,
        "rperi_kpc": rperi, "rapo_kpc": rapo, "zmax_kpc": zmax,
        "exzentrizitaet": (rapo - rperi) / (rapo + rperi) if rapo + rperi > 0 else float("nan"),
        "umlauf_myr": 2 * np.pi * (zeiten[-1] - zeiten[0]) / winkel if winkel > 0 else float("nan"),
        "ohne_radialgeschwindigkeit": radialgeschw is None or not np.isfinite(radialgeschw),
        "methode": methode, "potential": potential, "ro_kpc": einheiten["ro"], "vo_kms": einheiten["vo"],
    }
