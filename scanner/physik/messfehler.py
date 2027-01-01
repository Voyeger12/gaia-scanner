"""Messfehler: viele mögliche wahre Werte ziehen (Monte-Carlo) und jede Ziehung durchrechnen."""

from __future__ import annotations

from functools import lru_cache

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

@lru_cache(maxsize=8)
def stuetzpunkte(n: int, gruppen: int = 1) -> np.ndarray:
    """Gleichmäßig verteilte Standardnormal-Punkte, Form (gruppen, n, 4): Parallaxe, zwei Eigenbewegungen, Radialgeschwindigkeit.

    Für Wahrscheinlichkeiten ersetzen sie Zufallszahlen (Quasi-Monte-Carlo, verwürfelte Sobol-Folge; Owen 1997, scipy.stats.qmc).
    Jeder Stern bekommt dieselben Punkte: Sein Ergebnis hängt nur von ihm ab, nicht von seiner Zeile oder seinen Nachbarn in der Tabelle.
    Anlass: Mit je 1000 Zufallszahlen schwankte p_schnell von Auswertung zu Auswertung, bei 10 303 Sternen um bis zu 0,08.
    gruppen=2: für Paare. Beide Sterne brauchen voneinander unabhängige Fehler, also eigene Achsen derselben Folge.
    n wird auf die nächste Zweierpotenz aufgerundet, sonst verliert die Folge ihre Gleichmäßigkeit."""
    from scipy.special import ndtri
    from scipy.stats import qmc
    u = qmc.Sobol(4 * gruppen, scramble=True, seed=20270101).random_base2(max(int(np.ceil(np.log2(max(n, 2)))), 1))
    z = ndtri(np.clip(u, 1e-12, 1 - 1e-12)).reshape(len(u), gruppen, 4).transpose(1, 0, 2)
    z.setflags(write=False)                    # wird geteilt
    return z


def korrelations_wurzel(r_ab, r_ac, r_bc) -> np.ndarray:
    """Untere Dreiecksmatrix L je Stern mit L·Lᵀ = Korrelationsmatrix, Form (Sterne, 3, 3).

    Widersprechen sich die drei Angaben eines Sterns (es gibt keine Verteilung mit diesen Korrelationen), gilt für IHN die nächstliegende
    zulässige Matrix: negative Eigenwerte auf 0, danach die Diagonale wieder auf 1. Alle anderen Sterne bleiben unberührt. Vorher schaltete
    ein einziger solcher Stern die Korrelationen der ganzen Portion (bis zu 2000 Sterne) ab."""
    r_ab, r_ac, r_bc = (np.clip(np.nan_to_num(np.asarray(r, float)), -1.0, 1.0) for r in (r_ab, r_ac, r_bc))
    korr = np.tile(np.eye(3), (len(r_ab), 1, 1))
    korr[:, 0, 1] = korr[:, 1, 0] = r_ab
    korr[:, 0, 2] = korr[:, 2, 0] = r_ac
    korr[:, 1, 2] = korr[:, 2, 1] = r_bc
    klein = 1e-10                              # hält den Grenzfall einer Korrelation von genau ±1 rechenbar
    for i in np.flatnonzero(np.linalg.eigvalsh(korr)[:, 0] < klein):
        werte, achsen = np.linalg.eigh(korr[i])
        k = (achsen * np.maximum(werte, klein)) @ achsen.T
        s = np.sqrt(np.diag(k))
        korr[i] = k / np.outer(s, s)
    return np.linalg.cholesky(korr)


def ziehe_messwerte(w: dict, n: int, seed: int = 0, punkte: np.ndarray | None = None) -> dict:
    """n mögliche wahre Werte je Stern.

    punkte: (n, 4) aus stuetzpunkte – für Wahrscheinlichkeiten. Ohne Angabe Zufallszahlen (seed), für jeden Stern andere.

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
    l_mat = korrelations_wurzel(r_ab, r_ac, r_bc) * s[:, :, None]
    if punkte is None:
        rng = np.random.default_rng(seed)
        z, z_rv = rng.standard_normal((m, n, 3)), rng.standard_normal((m, n))
    else:
        n = len(punkte)
        z, z_rv = np.broadcast_to(punkte[:, :3], (m, n, 3)).copy(), np.broadcast_to(punkte[:, 3], (m, n))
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
    rv = rv0[:, None] + rv_s[:, None] * z_rv
    return {"d_pc": d, "pmra": zug[:, :, 1], "pmdec": zug[:, :, 2], "rv": rv,
            "fehler_bekannt": np.isfinite(spalte("pmra_error")) & np.isfinite(spalte("pmdec_error"))}


def bewegung_aus_ziehungen(ra, dec, richtung: np.ndarray, z: dict) -> tuple[np.ndarray, np.ndarray]:
    """Ziehungen -> Ort (Sterne, n, 3) in pc und Bewegung (Sterne, n, 3) in km/s, galaktisch, sonnenzentriert.
    richtung: Einheitsvektor je Stern (galaktisch, aus x, y, z). Ohne Radialgeschwindigkeit nur Querbewegung."""
    m, n = z["d_pc"].shape
    flach = lambda a: np.repeat(np.asarray(a, float).reshape(-1), n)
    vx, vy, vz = raumgeschwindigkeit_galaktisch(flach(ra), flach(dec), z["pmra"].reshape(-1), z["pmdec"].reshape(-1),
                                                z["rv"].reshape(-1), 1000.0 / z["d_pc"].reshape(-1))
    vel = np.stack([vx, vy, vz], axis=-1).reshape(m, n, 3)
    pos = np.asarray(richtung, float)[:, None, :] * z["d_pc"][:, :, None]
    return pos, vel


def mitbewegung_wahrscheinlichkeit(ref: dict, nachbarn: dict, max_dv: float, n: int) -> np.ndarray:
    """Wie wahrscheinlich bewegt sich jeder Nachbar mit dem Bezugsstern (Unterschied ≤ max_dv), wenn man die
    Messfehler BEIDER Sterne berücksichtigt? Anteil der Ziehungen, in denen geschwindigkeitsabstand passt.

    ref/nachbarn: wie ziehe_messwerte, zusätzlich ra, dec, richtung (Einheitsvektor) und rv_bekannt.
    """
    p_r, p_n = stuetzpunkte(n, 2)
    n = len(p_r)
    z_r = ziehe_messwerte({k: np.atleast_1d(v) for k, v in ref.items() if k != "richtung"}, n, punkte=p_r)
    z_n = ziehe_messwerte(nachbarn, n, punkte=p_n)
    _, vel_r = bewegung_aus_ziehungen(np.atleast_1d(ref["ra"]), np.atleast_1d(ref["dec"]),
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


def bindung_wahrscheinlichkeit(ref: dict, nachbarn: dict, masse_ref: float, masse_nachbarn, n: int) -> np.ndarray:
    """Anteil der Ziehungen, in denen gebunden_pruefung "gebunden" ergibt (Eigenbewegungen und Entfernung
    gezogen; die Parallaxen-Gleichheit bleibt ein fester 3σ-Test, er enthält die Fehler schon)."""
    p_r, p_n = stuetzpunkte(n, 2)
    n = len(p_r)
    z_r = ziehe_messwerte({k: np.atleast_1d(v) for k, v in ref.items()}, n, punkte=p_r)
    z_n = ziehe_messwerte(nachbarn, n, punkte=p_n)
    einzeln = {k: (np.atleast_1d(v)[0] if np.size(v) == 1 else v) for k, v in ref.items()}    # Bezugsstern als Zahlen
    zaehler = np.zeros(len(np.atleast_1d(nachbarn["pmra"])))
    for j in range(n):
        if not np.isfinite(z_r["d_pc"][0, j]):
            continue
        r = {**einzeln, "distanz_pc": z_r["d_pc"][0, j], "pmra": z_r["pmra"][0, j], "pmdec": z_r["pmdec"][0, j]}
        nb = {**nachbarn, "pmra": z_n["pmra"][:, j], "pmdec": z_n["pmdec"][:, j]}
        zaehler += gebunden_pruefung(r, nb, masse_ref, masse_nachbarn)["gebunden"]
    return zaehler / n
