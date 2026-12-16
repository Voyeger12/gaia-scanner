"""Messfehler: viele mögliche wahre Werte ziehen (Monte-Carlo) und jede Ziehung durchrechnen."""

from __future__ import annotations

import numpy as np

from .bewegung import geschwindigkeitsabstand
from .entfernung import ziehe_entfernungen
from .grundlagen import raumgeschwindigkeit_galaktisch
from .massen import gebunden_pruefung


# ---------------------------------------------------------------- Messfehler: Monte-Carlo
# Jede Gaia-Messung hat einen Fehler, und Parallaxe und Eigenbewegung hängen zusammen (sie werden
# gemeinsam aus denselben Beobachtungen bestimmt – Gaia liefert dazu Korrelationskoeffizienten).
# Statt so zu rechnen, als wären die Werte exakt, ziehen wir viele mögliche "wahre" Werte innerhalb der
# Fehler (mehrdimensionale Normalverteilung) und rechnen jede Ziehung durch. Ergebnis: Wahrscheinlichkeiten
# ("94 % Mitbeweger") und Spannweiten statt einer einzigen Zahl.

def ziehe_messwerte(w: dict, n: int, seed: int = 0) -> dict:
    """n mögliche wahre Werte je Stern.

    w: Arrays je Stern – parallax, parallax_error, parallaxe_nullpunkt, pmra, pmdec, pmra_error, pmdec_error,
       pmra_pmdec_corr, parallax_pmra_corr, parallax_pmdec_corr, radial_velocity, rv_fehler,
       distanz_pc, distanz_lo, distanz_hi, distanz_quelle. Fehlende Fehler (NaN) -> keine Streuung.
    Entfernung: bei "parallaxe" aus der A-posteriori-Verteilung (entfernung_posterior). Die Eigenbewegung wird
    dazu passend gezogen: Bei bekannter wahrer Parallaxe hängt sie nur noch über die Messfehler-Korrelation
    an ihr, das Vorwissen über die Entfernung ändert daran nichts. Bei Bailer-Jones aus einer zweiseitigen
    Normalverteilung: nach oben mit der Breite hi − Median, nach unten mit Median − lo (ohne Korrelation zur Eigenbewegung).
    Rückgabe: d_pc, pmra, pmdec, rv – Form (Sterne, n); rv NaN, wo keine Radialgeschwindigkeit bekannt ist;
    fehler_bekannt (je Stern: Eigenbewegungsfehler vorhanden).
    """
    def spalte(name, standard=np.nan):
        return np.asarray(w.get(name, np.full(len(np.atleast_1d(w["pmra"])), standard)), float).reshape(-1)

    plx = spalte("parallax") - np.nan_to_num(spalte("parallaxe_nullpunkt", 0.0))
    s = np.column_stack([np.nan_to_num(spalte("parallax_error")), np.nan_to_num(spalte("pmra_error")),
                         np.nan_to_num(spalte("pmdec_error"))])
    r_ab, r_ac, r_bc = (np.nan_to_num(spalte(k)) for k in ("parallax_pmra_corr", "parallax_pmdec_corr", "pmra_pmdec_corr"))
    m = len(plx)
    korr = np.tile(np.eye(3), (m, 1, 1))
    korr[:, 0, 1] = korr[:, 1, 0] = r_ab
    korr[:, 0, 2] = korr[:, 2, 0] = r_ac
    korr[:, 1, 2] = korr[:, 2, 1] = r_bc
    kov = korr * s[:, :, None] * s[:, None, :] + 1e-12 * np.eye(3)
    try:
        l_mat = np.linalg.cholesky(kov)
    except np.linalg.LinAlgError:              # widersprüchliche Korrelationen (sehr selten): ohne Korrelation
        l_mat = np.sqrt(np.clip(kov * np.eye(3), 0, None))
    rng = np.random.default_rng(seed)
    z = rng.standard_normal((m, n, 3))
    quelle = np.asarray(w.get("distanz_quelle", np.full(m, "parallaxe")), dtype=object).reshape(-1)
    z_bj = z[:, :, 0].copy()
    d_plx = np.full((m, n), np.nan)
    aus_plx = np.flatnonzero(quelle == "parallaxe")
    if len(aus_plx):
        d_plx[aus_plx] = ziehe_entfernungen(plx[aus_plx], s[aus_plx, 0], z[aus_plx, :, 0])
        # Abweichung der gezogenen von der gemessenen Parallaxe in Fehlerbreiten -> steuert die Eigenbewegung mit
        mit_fehler = aus_plx[s[aus_plx, 0] > 0]
        z[mit_fehler, :, 0] = (1000.0 / d_plx[mit_fehler] - plx[mit_fehler, None]) / s[mit_fehler, 0][:, None]
    zug = np.stack([plx, spalte("pmra"), spalte("pmdec")], axis=1)[:, None, :] + np.einsum("mij,mnj->mni", l_mat, z)
    d0 = spalte("distanz_pc")
    oben, unten = np.nan_to_num(spalte("distanz_hi") - d0), np.nan_to_num(d0 - spalte("distanz_lo"))
    d_bj = np.maximum(d0[:, None] + np.where(z_bj > 0, oben[:, None], unten[:, None]) * z_bj, 1.0)
    d = np.where((quelle == "parallaxe")[:, None], d_plx, d_bj)
    rv0, rv_s = spalte("radial_velocity"), np.nan_to_num(spalte("rv_fehler"))
    rv = rv0[:, None] + rv_s[:, None] * rng.standard_normal((m, n))
    return {"d_pc": d, "pmra": zug[:, :, 1], "pmdec": zug[:, :, 2], "rv": rv,
            "fehler_bekannt": np.isfinite(spalte("pmra_error")) & np.isfinite(spalte("pmdec_error"))}


def bewegung_aus_ziehungen(ra, dec, richtung: np.ndarray, z: dict) -> tuple[np.ndarray, np.ndarray]:
    """Ziehungen -> Ort (Sterne, n, 3) in pc und Bewegung (Sterne, n, 3) in km/s, galaktisch, sonnenzentriert.
    richtung: Einheitsvektor je Stern (galaktisch, aus x, y, z). Ohne Radialgeschwindigkeit nur Querbewegung."""
    m, n = z["d_pc"].shape
    flach = lambda a: np.repeat(np.asarray(a, float).reshape(-1), n)       # noqa: E731
    vx, vy, vz = raumgeschwindigkeit_galaktisch(flach(ra), flach(dec), z["pmra"].reshape(-1), z["pmdec"].reshape(-1),
                                                z["rv"].reshape(-1), 1000.0 / z["d_pc"].reshape(-1))
    vel = np.stack([vx, vy, vz], axis=-1).reshape(m, n, 3)
    pos = np.asarray(richtung, float)[:, None, :] * z["d_pc"][:, :, None]
    return pos, vel


def mitbewegung_wahrscheinlichkeit(ref: dict, nachbarn: dict, max_dv: float, n: int, seed: int = 0) -> np.ndarray:
    """Wie wahrscheinlich bewegt sich jeder Nachbar mit dem Bezugsstern (Unterschied ≤ max_dv), wenn man die
    Messfehler BEIDER Sterne berücksichtigt? Anteil der Ziehungen, in denen geschwindigkeitsabstand passt.

    ref/nachbarn: wie ziehe_messwerte, zusätzlich ra, dec, richtung (Einheitsvektor) und rv_bekannt.
    """
    z_r = ziehe_messwerte({k: np.atleast_1d(v) for k, v in ref.items() if k != "richtung"}, n, seed)
    z_n = ziehe_messwerte(nachbarn, n, seed + 1)
    pos_r, vel_r = bewegung_aus_ziehungen(np.atleast_1d(ref["ra"]), np.atleast_1d(ref["dec"]),
                                          np.atleast_2d(ref["richtung"]), z_r)
    pos_n, vel_n = bewegung_aus_ziehungen(nachbarn["ra"], nachbarn["dec"], nachbarn["richtung"], z_n)
    rv_n = np.asarray(nachbarn["rv_bekannt"], bool)
    treffer = np.zeros(len(rv_n))
    gueltig = np.zeros(len(rv_n))
    for j in range(n):
        ok = np.isfinite(pos_n[:, j]).all(axis=1) & np.isfinite(vel_r[0, j]).all()
        abstand, _ = geschwindigkeitsabstand(pos_n[:, j], vel_n[:, j], rv_n, vel_r[0, j], bool(ref["rv_bekannt"]))
        treffer += ok & (abstand <= max_dv)
        gueltig += ok
    return np.where(gueltig > 0, treffer / np.maximum(gueltig, 1), np.nan)


def bindung_wahrscheinlichkeit(ref: dict, nachbarn: dict, masse_ref: float, masse_nachbarn, n: int, seed: int = 0) -> np.ndarray:
    """Anteil der Ziehungen, in denen gebunden_pruefung "gebunden" ergibt (Eigenbewegungen und Entfernung
    gezogen; die Parallaxen-Gleichheit bleibt ein fester 3σ-Test, er enthält die Fehler schon)."""
    z_r = ziehe_messwerte({k: np.atleast_1d(v) for k, v in ref.items()}, n, seed)
    z_n = ziehe_messwerte(nachbarn, n, seed + 1)
    einzeln = {k: (np.atleast_1d(v)[0] if np.size(v) == 1 else v) for k, v in ref.items()}    # Bezugsstern als Zahlen
    zaehler = np.zeros(len(np.atleast_1d(nachbarn["pmra"])))
    for j in range(n):
        if not np.isfinite(z_r["d_pc"][0, j]):
            continue
        r = {**einzeln, "distanz_pc": z_r["d_pc"][0, j], "pmra": z_r["pmra"][0, j], "pmdec": z_r["pmdec"][0, j]}
        nb = {**nachbarn, "pmra": z_n["pmra"][:, j], "pmdec": z_n["pmdec"][:, j]}
        zaehler += gebunden_pruefung(r, nb, masse_ref, masse_nachbarn)["gebunden"]
    return zaehler / n
