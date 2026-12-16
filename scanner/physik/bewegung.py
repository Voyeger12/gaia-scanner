"""Raumbewegung: Vergleich mit der Scheibe, Sternpopulationen, Mitbeweger."""

from __future__ import annotations

import numpy as np


def _gauss_ueber(x: np.ndarray) -> np.ndarray:
    """Anteil einer Standard-Normalverteilung über x (genau auch weit draußen)."""
    from scipy.special import ndtr
    return ndtr(-x)


def _scheiben_anteile() -> list[tuple[float, float, float, float, float, float]]:
    """(Anteil, σU, σV, σW, mittleres U, mittleres V) der Scheiben-Populationen, Anteile auf 1 gebracht. Ohne Halo – er ist ja die Alternative."""
    p = [POPULATIONEN[n] for n in POPULATIONEN if n != "halo"]
    summe = sum(x[0] for x in p)
    return [(x[0] / summe, *x[1:]) for x in p]  # type: ignore[misc]


def p_scheibenstern(tempo_lsr, voll_3d, richtung) -> np.ndarray:
    """p-Wert: Wie wahrscheinlich ist ein Scheibenstern (Bensby et al. 2014) mindestens so schnell?

    Mit Radialgeschwindigkeit zählt das 3D-Tempo, sonst nur das Tempo quer zur Blickrichtung DIESES Sterns (richtung: galaktischer
    Einheitsvektor). Gerechnet wird das Integral der Gauß-Verteilungen außerhalb einer Kugel bzw. eines Kreises vom Radius s: über
    den Abstand r geschlossen, über die Winkel numerisch (Gauß-Legendre bzw. Trapezregel, auf 10 Stellen genau).
    Früher kam der Wert aus 400 000 gezogenen Sternen mit gemittelter Blickrichtung: nie unter 2,5 · 10⁻⁶, also für jeden Stern über
    ~250 km/s gleich, und für die Querbewegung ohne Rücksicht darauf, dass die Scheibe je nach Richtung anders streut."""
    s = np.atleast_1d(np.asarray(tempo_lsr, float))
    voll = np.broadcast_to(np.asarray(voll_3d, bool), s.shape)
    r = np.atleast_2d(np.asarray(richtung, float))
    p = np.full(s.shape, np.nan)
    wurzel = np.sqrt(2.0 * np.pi)
    # 3D: wegen der Spiegelung in W genügt die halbe Kugel; Polachse = V (dort liegt der Nachlauf)
    i3 = np.flatnonzero(voll & np.isfinite(s))
    if len(i3):
        x, gx = np.polynomial.legendre.leggauss(64)                               # cos(Winkel zur V-Achse)
        f, gf = np.polynomial.legendre.leggauss(48)
        f, gf = (f + 1.0) * np.pi / 2.0, gf * np.pi / 2.0                          # 0 … π
        sin = np.sqrt(1.0 - x ** 2)
        eu, ev, ew = (sin[:, None] * np.cos(f)).ravel(), np.repeat(x, len(f)), (sin[:, None] * np.sin(f)).ravel()
        gewicht = 2.0 * np.outer(gx, gf).ravel()
        for teil in np.array_split(i3, max(1, len(i3) // 2000)):
            summe = np.zeros(len(teil))
            for anteil, su, sv, sw, u0, v0 in _scheiben_anteile():
                a = (eu / su) ** 2 + (ev / sv) ** 2 + (ew / sw) ** 2
                m, tau = (eu * u0 / su ** 2 + ev * v0 / sv ** 2) / a, 1.0 / np.sqrt(a)
                z = (s[teil][:, None] - m) / tau
                radial = tau * wurzel * (m ** 2 + tau ** 2) * _gauss_ueber(z) + tau ** 2 * (s[teil][:, None] + m) * np.exp(-0.5 * z ** 2)
                summe += anteil * (np.exp(0.5 * (m ** 2 * a - (u0 / su) ** 2 - (v0 / sv) ** 2)) * radial) @ gewicht / (wurzel ** 3 * su * sv * sw)
            p[teil] = summe
    # 2D: Verteilung auf die Himmelsebene des Sterns projiziert
    i2 = np.flatnonzero(~voll & np.isfinite(s) & np.isfinite(r).all(axis=1))
    winkel = np.linspace(0.0, 2.0 * np.pi, 128, endpoint=False)
    c, sn = np.cos(winkel), np.sin(winkel)
    for teil in np.array_split(i2, max(1, len(i2) // 5000)) if len(i2) else []:
        e1, e2 = himmelsebene(r[teil])
        summe = np.zeros(len(teil))
        for anteil, su, sv, sw, u0, v0 in _scheiben_anteile():
            var = np.array([su ** 2, sv ** 2, sw ** 2])
            s11, s22, s12 = (e1 ** 2 @ var), (e2 ** 2 @ var), ((e1 * e2) @ var)
            det = s11 * s22 - s12 ** 2
            m1, m2 = e1[:, 0] * u0 + e1[:, 1] * v0, e2[:, 0] * u0 + e2[:, 1] * v0
            i11, i22, i12 = s22 / det, s11 / det, -s12 / det                          # inverse Kovarianz
            a = i11[:, None] * c ** 2 + i22[:, None] * sn ** 2 + 2.0 * i12[:, None] * c * sn
            b = (i11 * m1 + i12 * m2)[:, None] * c + (i12 * m1 + i22 * m2)[:, None] * sn
            rest = i11 * m1 ** 2 + i22 * m2 ** 2 + 2.0 * i12 * m1 * m2
            m, tau = b / a, 1.0 / np.sqrt(a)
            z = (s[teil][:, None] - m) / tau
            radial = tau ** 2 * np.exp(-0.5 * z ** 2) + m * tau * wurzel * _gauss_ueber(z)
            summe += anteil * np.sum(np.exp(0.5 * (m ** 2 * a - rest[:, None])) * radial, axis=1) * (2.0 * np.pi / len(winkel)) / (2.0 * np.pi * np.sqrt(det))
        p[teil] = summe
    return p


# ---------------------------------------------------------------- Mitbeweger
def himmelsebene(richtung: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    """Zwei Einheitsvektoren senkrecht zur Blickrichtung: e1 = z × r (normiert; am Pol x × r), e2 = r × e1."""
    r = np.atleast_2d(np.asarray(richtung, float))
    hilfs = np.where(np.abs(r[:, 2:3]) > 0.99, np.array([[1.0, 0.0, 0.0]]), np.array([[0.0, 0.0, 1.0]]))
    e1 = np.cross(hilfs, r)
    e1 /= np.linalg.norm(e1, axis=1, keepdims=True)
    return e1, np.cross(r, e1)


def querkomponente(v: np.ndarray, richtung: np.ndarray) -> np.ndarray:
    """Anteil der Geschwindigkeit quer zur Blickrichtung (Radialanteil abziehen)."""
    return v - np.sum(v * richtung, axis=-1, keepdims=True) * richtung


def geschwindigkeitsabstand(pos: np.ndarray, vel: np.ndarray, rv_bekannt: np.ndarray,
                            v_ref: np.ndarray, ref_rv_bekannt: bool) -> tuple[np.ndarray, np.ndarray]:
    """Wie stark weicht jeder Stern von der Bewegung eines Bezugssterns ab (km/s)?

    pos, vel : (n, 3) sonnenzentriert; vel enthält ohne Radialgeschwindigkeit nur die Querbewegung
    v_ref    : Geschwindigkeit des Bezugssterns
    Rückgabe : (Abstand, sicher) – sicher = beide Radialgeschwindigkeiten bekannt, voller 3D-Vergleich.

    Fehlt eine Radialgeschwindigkeit, wird nur quer zur Blickrichtung verglichen: Man legt die
    Bezugsbewegung auf die Himmelsebene des anderen Sterns (Perspektive!) und vergleicht dort.
    """
    pos = np.atleast_2d(np.asarray(pos, float))
    vel = np.nan_to_num(np.atleast_2d(np.asarray(vel, float)))
    v_ref = np.nan_to_num(np.asarray(v_ref, float))
    richtung = pos / np.maximum(np.linalg.norm(pos, axis=1, keepdims=True), 1e-12)
    sicher = np.asarray(rv_bekannt, bool) & bool(ref_rv_bekannt)
    voll = np.linalg.norm(vel - v_ref, axis=1)
    quer = np.linalg.norm(querkomponente(vel, richtung) - querkomponente(np.broadcast_to(v_ref, vel.shape), richtung), axis=1)
    return np.where(sicher, voll, quer), sicher


def zufalls_mitbeweger(pos, vel, rv_bekannt, v_ref, ref_rv_bekannt: bool, max_dv: float) -> float:
    """Kontrollprobe: Wie viele Sterne träfen eine ERFUNDENE Bewegung zufällig?

    Dieselbe Suche mit einer um 4·max_dv verschobenen Bezugsgeschwindigkeit (sechs Richtungen),
    Mittelwert. Sind die echten Treffer nicht deutlich mehr, ist die "Gruppe" wahrscheinlich Zufall.
    """
    zahlen = []
    for achse in range(3):
        for vorzeichen in (-1.0, 1.0):
            verschoben = np.nan_to_num(np.asarray(v_ref, float)).copy()
            verschoben[achse] += vorzeichen * 4.0 * max_dv
            abstand, _ = geschwindigkeitsabstand(pos, vel, rv_bekannt, verschoben, ref_rv_bekannt)
            zahlen.append(int((abstand <= max_dv).sum()))
    return float(np.mean(zahlen))


# Kinematische Einordnung nach Bensby, Feltzing & Oey (2014, A&A 562, A71, Tabelle A.1):
# Anteil X der Sterne in der Sonnenumgebung, Streuungen σU, σV, σW und mittlere Bewegung U_asym, V_asym (km/s, gegen LSR)
POPULATIONEN = {
    "duenne_scheibe": (0.85, 35.0, 20.0, 16.0, 0.0, -15.0),
    "dicke_scheibe": (0.09, 67.0, 38.0, 35.0, 0.0, -46.0),
    "halo": (0.0015, 160.0, 90.0, 90.0, 0.0, -220.0),
    "hercules_strom": (0.06, 26.0, 9.0, 17.0, -40.0, -50.0),
}


def geschwindigkeit_lsr(vx, vy, vz, sonne_pekuliar_kms) -> tuple:
    """Geschwindigkeit relativ zum lokalen Ruhestandard (LSR): relativ zur Sonne + Eigenbewegung der Sonne."""
    U, V, W = (float(v) for v in sonne_pekuliar_kms)
    return np.asarray(vx, float) + U, np.asarray(vy, float) + V, np.asarray(vz, float) + W


def populations_wahrscheinlichkeit(u_lsr, v_lsr, w_lsr) -> dict[str, np.ndarray]:
    """Wahrscheinlichkeit je Population (summiert 1) aus der 3D-Geschwindigkeit gegen den LSR.

    Jede Population ist eine Gauß-Verteilung der Geschwindigkeiten (Bensby et al. 2014); gewichtet
    mit ihrem Anteil in der Sonnenumgebung. Braucht die VOLLE 3D-Geschwindigkeit (mit Radialgeschw.).
    """
    u_, v_, w_ = (np.asarray(a, float) for a in (u_lsr, v_lsr, w_lsr))
    dichte = {}
    for name, (anteil, su, sv, sw, u0, v0) in POPULATIONEN.items():
        k = 1.0 / ((2 * np.pi) ** 1.5 * su * sv * sw)
        dichte[name] = anteil * k * np.exp(-(u_ - u0) ** 2 / (2 * su ** 2) - (v_ - v0) ** 2 / (2 * sv ** 2) - w_ ** 2 / (2 * sw ** 2))
    summe = sum(dichte.values())
    with np.errstate(invalid="ignore", divide="ignore"):
        return {n: d / summe for n, d in dichte.items()}


def populations_wahrscheinlichkeit_quer(v_lsr, richtung, rv_bekannt) -> dict[str, np.ndarray]:
    """Wie populations_wahrscheinlichkeit, aber auch für Sterne OHNE Radialgeschwindigkeit.

    v_lsr: (n, 3) Geschwindigkeit gegen den LSR (bei fehlender RV mit Radialanteil 0 gerechnet);
    richtung: (n, 3) Einheitsvektor zum Stern; rv_bekannt: (n,) bool.
    Ohne RV ist nur die Bewegung QUER zur Sichtlinie gemessen. Statt den fehlenden Anteil zu raten, wird jede
    Population auf dieselbe Himmelsebene projiziert: Mittelwert Eᵀμ und Streuung EᵀΣE mit E = zwei Einheitsvektoren
    senkrecht zur Sichtlinie – und dort mit der gemessenen Querbewegung verglichen (2D-Gauß). Mit RV: volles 3D."""
    v = np.asarray(v_lsr, float)
    r = np.asarray(richtung, float)
    rv = np.asarray(rv_bekannt, bool)
    voll = populations_wahrscheinlichkeit(v[:, 0], v[:, 1], v[:, 2])
    e1, e2 = himmelsebene(r)
    E = np.stack([e1, e2], axis=2)                                   # (n, 3, 2)
    y = np.einsum("nij,ni->nj", E, v)                                # gemessene Querbewegung (n, 2)
    dichte = {}
    for name, (anteil, su, sv, sw, u0, v0) in POPULATIONEN.items():
        mu = np.einsum("nij,i->nj", E, np.array([u0, v0, 0.0]))
        sigma = np.einsum("nia,ij,njb->nab", E, np.diag([su ** 2, sv ** 2, sw ** 2]), E)   # (n, 2, 2)
        d = y - mu
        inv = np.linalg.inv(sigma)
        q = np.einsum("na,nab,nb->n", d, inv, d)
        dichte[name] = anteil * np.exp(-0.5 * q) / (2 * np.pi * np.sqrt(np.linalg.det(sigma)))
    summe = sum(dichte.values())
    with np.errstate(invalid="ignore", divide="ignore"):
        quer = {n: dk / summe for n, dk in dichte.items()}
    return {n: np.where(rv, voll[n], quer[n]) for n in POPULATIONEN}


def tempo_gegen_lsr(l_grad, b_grad, vx, vy, vz, rv_bekannt, sonne_pekuliar_kms) -> tuple[np.ndarray, np.ndarray]:
    """Geschwindigkeit gegen den lokalen Ruhestandard (km/s) und ob sie VOLL (3D) ist.

    vx, vy, vz: relativ zur Sonne (galaktisch); ohne Radialgeschwindigkeit nur die Querbewegung.
    Dann wird auch nach Addieren der Sonnenbewegung nur der Teil QUER zur Blickrichtung genommen –
    eine Untergrenze der wahren Geschwindigkeit.
    """
    u_, v_, w_ = geschwindigkeit_lsr(np.nan_to_num(np.asarray(vx, float)), np.nan_to_num(np.asarray(vy, float)),
                                     np.nan_to_num(np.asarray(vz, float)), sonne_pekuliar_kms)
    voll = np.asarray(rv_bekannt, bool)
    v = np.stack([u_, v_, w_], axis=-1)
    lr, br = np.radians(np.asarray(l_grad, float)), np.radians(np.asarray(b_grad, float))
    r = np.stack([np.cos(br) * np.cos(lr), np.cos(br) * np.sin(lr), np.sin(br)], axis=-1)
    quer = v - np.sum(v * r, axis=-1, keepdims=True) * r
    return np.where(voll, np.linalg.norm(v, axis=-1), np.linalg.norm(quer, axis=-1)), voll
