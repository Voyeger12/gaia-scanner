"""Sternhaufen und Bewegungsgruppen finden – ohne vorher zu wissen, wo sie sind.

Idee: Sterne, die zusammen entstanden sind, stehen nah beieinander UND bewegen sich fast gleich.
Die Suche läuft in zwei Stufen:

1. Kandidaten: HDBSCAN (Campello et al. 2013; Umsetzung aus scikit-learn) sucht Häufungen in einem
   6-dimensionalen Raum aus Ort (x, y, z) und Querbewegung (Bewegung ohne den Anteil entlang der
   Sichtlinie – die Radialgeschwindigkeit fehlt den meisten Sternen). Dasselbe Verfahren nutzt die große
   Haufen-Durchmusterung von Hunt & Reffert (2021, 2023), mit der wir die Ergebnisse vergleichen.
2. Mitglieder: Für jeden Kandidaten wird die gemeinsame 3D-Bewegung bestimmt (Konvergenzpunkt-Methode)
   und damit perspektivisch richtig nachgesehen, welche Sterne wirklich dazugehören. Wichtig für nahe,
   über den Himmel ausgedehnte Haufen wie die Hyaden: Dieselbe Bewegung sieht dort je nach Blickrichtung
   verschieden aus (bis zu 7 km/s Unterschied), Stufe 1 allein verschmiert sie.

Ehrlichkeit – drei Kontrollen:
- Signifikanz je Gruppe (Standard): der Cluster-Signifikanztest (CST) von Hunt & Reffert (2021, A&A 646,
  A104, Abschn. 4.2), mit dem auch ihr Katalog arbeitet. Sind die Abstände zum 9. Nachbarn innerhalb der
  Gruppe signifikant kleiner als bei 100–500 Feldsternen daneben (einseitiger Mann-Whitney-U-Test)?
  Ergebnis in σ; ab 3σ zählt die Gruppe.
- Kontrast je Gruppe (Zusatzangabe): Wie viel mehr Sterne mit gleicher Bewegung stehen dort, als bei der Sterndichte
  zufällig zu erwarten wären? (Erwartung aus den Sternen AUSSERHALB der Gruppe.)
- Kontrollprobe: Die ganze Suche läuft ein zweites Mal mit vertauschten Bewegungen (Ort und Bewegung
  passen dann nicht mehr zusammen). Was dort als Gruppe durchgeht, ist die Zahl der Zufallstreffer,
  mit der man rechnen muss.

Reine Rechnung, kein Netzwerk -> ohne Internet testbar.
"""

from __future__ import annotations

import numpy as np
import pandas as pd

from .physik import _querkomponente, raumgeschwindigkeit_galaktisch


# ---------------------------------------------------------------- Bausteine
def _richtungen(pos: np.ndarray) -> np.ndarray:
    return pos / np.maximum(np.linalg.norm(pos, axis=1, keepdims=True), 1e-12)


def quer_geschwindigkeit(pos: np.ndarray, vel: np.ndarray) -> np.ndarray:
    """Geschwindigkeit ohne den Anteil entlang der Sichtlinie (km/s), je Stern ein 3D-Vektor."""
    pos = np.atleast_2d(np.asarray(pos, float))
    return _querkomponente(np.nan_to_num(np.atleast_2d(np.asarray(vel, float))), _richtungen(pos))


def merkmale(pos: np.ndarray, quer: np.ndarray, skala_ort_pc: float, skala_tempo_kms: float) -> np.ndarray:
    """6D-Merkmale. Die Skalen legen fest, was "gleich nah" ist: skala_ort_pc Parsec Abstand
    zählen so viel wie skala_tempo_kms km/s Geschwindigkeitsunterschied."""
    return np.hstack([np.asarray(pos, float) / float(skala_ort_pc), np.asarray(quer, float) / float(skala_tempo_kms)])


KMS_PRO_MAS_KPC = 4.74047          # 1 mas/Jahr bei 1 kpc = 4,74 km/s


def merkmale_astrometrie(pos: np.ndarray, vel: np.ndarray) -> np.ndarray:
    """5D-Suchraum wie bei Hunt & Reffert (2021, Abschn. 2.3; 2023): Ort am Himmel, Eigenbewegung (2) und Parallaxe,
    jede Größe mit RobustScaler skaliert (Median 0, Interquartilsabstand 1).

    Aus Kartenkoordinaten (pos, pc) und Bewegung (vel, km/s) zurückgerechnet: Parallaxe = 1000/d, Eigenbewegung =
    Querbewegung / (4,74 · d[kpc]). Der Ort am Himmel wird azimutal-abstandstreu um die Feldmitte projiziert (statt
    gnomonisch wie dort): Unsere Suchfelder um einen nahen Stern sind am Himmel oft sehr groß, und dabei bleiben
    die Winkelabstände zur Mitte richtig. Eigenbewegung in derselben Projektionsebene (e1, e2 an der Feldmitte)."""
    from sklearn.preprocessing import RobustScaler

    pos = np.asarray(pos, float)
    d = np.maximum(np.linalg.norm(pos, axis=1), 1e-9)
    r = pos / d[:, None]
    mitte = np.median(r, axis=0)
    mitte /= max(np.linalg.norm(mitte), 1e-12)
    hilfs = np.array([1.0, 0.0, 0.0]) if abs(mitte[2]) > 0.99 else np.array([0.0, 0.0, 1.0])
    e1 = np.cross(hilfs, mitte); e1 /= np.linalg.norm(e1)
    e2 = np.cross(mitte, e1)
    winkel = np.arccos(np.clip(r @ mitte, -1.0, 1.0))                     # Abstand zur Feldmitte (rad)
    x1, x2 = r @ e1, r @ e2
    norm = np.maximum(np.hypot(x1, x2), 1e-12)
    ort = np.column_stack([winkel * x1 / norm, winkel * x2 / norm])        # azimutal abstandstreu
    quer = quer_geschwindigkeit(pos, vel)
    pm = np.column_stack([quer @ e1, quer @ e2]) / (KMS_PRO_MAS_KPC * d[:, None] / 1000.0)
    werte = np.column_stack([ort, pm, 1000.0 / d])
    return RobustScaler().fit_transform(werte)


def gruppiere(werte: np.ndarray, min_groesse: int, min_dichte: int, max_anteil: float = 1.0) -> np.ndarray:
    """HDBSCAN -> Gruppennummer je Stern (-1 = Hintergrund).

    max_anteil: größte erlaubte Gruppe als Anteil aller Sterne. HDBSCAN wählt sonst manchmal den ganzen
    dichten Vordergrund als EINE Riesengruppe (um die Hyaden: 4400 Sterne mit 20 km/s Streuung) statt der
    Haufen darin – mit der Grenze muss es die Untergruppen nehmen.
    """
    from sklearn.cluster import HDBSCAN

    if len(werte) <= max(int(min_groesse), int(min_dichte)):
        return np.full(len(werte), -1)
    max_groesse = max(int(max_anteil * len(werte)), int(min_groesse) + 1) if max_anteil < 1.0 else None
    return HDBSCAN(min_cluster_size=int(min_groesse), min_samples=int(min_dichte), max_cluster_size=max_groesse,
                   copy=True).fit(werte).labels_.astype(int)


def _gewichte(pos: np.ndarray, mit_rv: np.ndarray) -> np.ndarray:
    """Je Stern die 3×3-Matrix, die zeigt, was von einer Bewegung messbar ist:
    ohne Radialgeschwindigkeit nur der Teil quer zur Blickrichtung, mit Radialgeschwindigkeit alles."""
    r = _richtungen(pos)
    w = np.eye(3)[None, :, :] - r[:, :, None] * r[:, None, :]
    w[np.asarray(mit_rv, bool)] = np.eye(3)
    return w


def raumbewegung(pos: np.ndarray, vel: np.ndarray, mit_rv: np.ndarray | None = None) -> dict:
    """Gemeinsame 3D-Bewegung einer Gruppe – Konvergenzpunkt-Methode (klassisch, z. B. für die Hyaden).

    Jeder Stern ohne Radialgeschwindigkeit zeigt nur den Teil P_i·V der gemeinsamen Bewegung V, der quer zu
    SEINER Blickrichtung liegt. Weil die Blickrichtungen in einer ausgedehnten Gruppe verschieden sind, lässt
    sich daraus V selbst bestimmen – auch der Anteil entlang der Sichtlinie. Kleinste Quadrate:
    (Σ W_i) V = Σ W_i v_i  mit W_i aus _gewichte.

    Rückgabe: v (3D, km/s) und bestimmt (ist auch der Anteil entlang der Sichtlinie festgelegt? Dafür braucht
    es etwa 6° Ausdehnung am Himmel oder ein paar Sterne mit Radialgeschwindigkeit).
    """
    pos, vel = np.atleast_2d(np.asarray(pos, float)), np.nan_to_num(np.atleast_2d(np.asarray(vel, float)))
    w = _gewichte(pos, np.zeros(len(pos), bool) if mit_rv is None else mit_rv)
    a = w.sum(axis=0)
    v, *_ = np.linalg.lstsq(a, np.einsum("nij,nj->i", w, vel), rcond=1e-6)
    return {"v": v, "bestimmt": bool(np.linalg.eigvalsh(a)[0] >= min(3.0, 0.01 * len(pos)))}


def abweichung(pos: np.ndarray, vel: np.ndarray, mit_rv: np.ndarray, v: np.ndarray) -> np.ndarray:
    """Wie stark weicht jeder Stern von der Bewegung v ab (km/s)? Perspektivisch richtig: Verglichen wird nur,
    was beim jeweiligen Stern messbar ist – die gleiche 3D-Bewegung ergibt überall 0."""
    w = _gewichte(pos, mit_rv)
    return np.linalg.norm(np.einsum("nij,nj->ni", w, np.nan_to_num(vel) - np.asarray(v, float)[None, :]), axis=1)


# ---------------------------------------------------------------- Stufe 2: Mitglieder und Kontrast
def verfeinere(pos, vel, mit_rv, start: np.ndarray, max_abw_kms: float, radius_faktor: float, min_groesse: int,
               runden: int = 5) -> dict | None:
    """Mitglieder eines Kandidaten perspektivisch richtig bestimmen.

    Wiederholt: gemeinsame Bewegung V und Mitte aus den bisherigen Mitgliedern -> neue Mitglieder sind alle
    Sterne im Umkreis (radius_faktor · r50 des Kandidaten, fest – sonst könnte die Gruppe ins Feld
    "auslaufen") mit Abweichung von V ≤ max_abw_kms. None, wenn weniger als min_groesse übrig bleiben.
    """
    mitglieder = np.asarray(start, bool)
    p0 = pos[mitglieder]
    radius = float(radius_faktor * max(np.median(np.linalg.norm(p0 - np.median(p0, axis=0), axis=1)), 1.0))
    abw = np.zeros(len(pos))
    for _ in range(runden):
        if mitglieder.sum() < min_groesse:
            return None
        v = raumbewegung(pos[mitglieder], vel[mitglieder], mit_rv[mitglieder])["v"]
        mitte = np.median(pos[mitglieder], axis=0)
        abw = abweichung(pos, vel, mit_rv, v)
        neu = (abw <= max_abw_kms) & (np.linalg.norm(pos - mitte, axis=1) <= radius)
        if np.array_equal(neu, mitglieder):
            break
        mitglieder = neu
    if mitglieder.sum() < min_groesse:
        return None
    return {"mitglieder": mitglieder, "abweichung": abw, "radius_pc": radius}


def kontrast(pos: np.ndarray, abw: np.ndarray, mitglieder: np.ndarray, radius_pc: float, max_abw_kms: float) -> tuple[float, float]:
    """(erwartet, Kontrast): Wie viele Sterne mit dieser Bewegung wären im Gebiet der Gruppe bei
    zufälliger Mischung zu erwarten – und wie viel mal mehr sind es wirklich?

    Anteil "passende Bewegung" aus einer SCHALE direkt um das Gebiet (Radius bis 2·Radius; +1-Glättung, damit
    nie durch 0 geteilt wird), mal Zahl aller Sterne im Gebiet. Früher: alle Sterne außerhalb des Gebiets –
    bei großen, lockeren Gruppen, die fast das ganze Suchgebiet füllen, blieben dafür kaum Sterne übrig, und der
    Kontrast wurde unsinnig (gemessen an bekannten Haufen: 0,0 für Alessi 84). Die Schale ist außerdem
    der faire Vergleich: dieselbe Gegend, dieselbe Sterndichte, dieselbe Messgüte."""
    mitte = np.median(pos[mitglieder], axis=0)
    abstand = np.linalg.norm(pos - mitte, axis=1)
    drinnen = abstand <= radius_pc
    draussen = (abstand > radius_pc) & (abstand <= 2.0 * radius_pc)
    if draussen.sum() < 50:                          # Schale ragt aus dem Suchgebiet: alles außerhalb nehmen
        draussen = ~drinnen
    anteil = (np.sum((abw <= max_abw_kms) & draussen) + 1.0) / (draussen.sum() + 1.0)
    erwartet = float(anteil * drinnen.sum())
    return erwartet, float(mitglieder.sum() / max(erwartet, 1e-9))


def beschreibe(pos, vel, mit_rv, mitglieder: np.ndarray, abw: np.ndarray, radius_pc: float, max_abw_kms: float) -> dict:
    """Kennzahlen einer Gruppe. Mitte = Median (robust gegen Ausreißer)."""
    p = pos[mitglieder]
    mitte = np.median(p, axis=0)
    bewegung = raumbewegung(p, vel[mitglieder], mit_rv[mitglieder])
    erwartet, faktor = kontrast(pos, abw, mitglieder, radius_pc, max_abw_kms)
    return {
        "anzahl": int(mitglieder.sum()),
        "mitte": [float(x) for x in mitte],
        "entfernung_pc": float(np.linalg.norm(mitte)),
        "r50_pc": float(np.median(np.linalg.norm(p - mitte, axis=1))),          # halbe Sterne liegen innerhalb
        # Querbewegung an der Gruppenmitte (für den Vergleich mit Katalogen, die nur Eigenbewegungen haben)
        "v_quer": [float(x) for x in _querkomponente(bewegung["v"][None, :], mitte / max(np.linalg.norm(mitte), 1e-12))[0]],
        "v_raum": [float(x) for x in bewegung["v"]] if bewegung["bestimmt"] else None,
        "streuung_kms": float(np.median(abw[mitglieder])),
        "mit_rv": int(np.asarray(mit_rv, bool)[mitglieder].sum()),
        "erwartet": erwartet, "kontrast": faktor,
    }


def mitglied_wahrscheinlichkeit(pos, vel, mitglieder: np.ndarray, v_gruppe, radius_pc: float) -> np.ndarray:
    """Wahrscheinlichkeit je Stern, zur Gruppe zu gehören – Methode von Sanders (1971, A&A 14, 226): Im Umkreis
    gibt es zwei Bevölkerungen, die Gruppe (enge Verteilung der Bewegung) und das Feld (breite Verteilung).
    p = n_G·f_G / (n_G·f_G + n_F·f_F) mit Gauß-Verteilungen der Bewegung relativ zur Gruppe.

    Verglichen wird für JEDEN Stern nur die Bewegung quer zur Sichtlinie (2D, in seiner eigenen Himmelsebene) – die
    meisten Sterne haben keine Radialgeschwindigkeit, und so wird jeder gleich behandelt. Gruppe: Mittel 0,
    Streuung aus den Mitgliedern (robust, 1,4826 · MAD); Feld: Mittel und Kovarianz der übrigen Sterne im Umkreis.
    Außerhalb des Umkreises: 0. Zu wenige Feldsterne (< 10): Mitglieder 1, übrige 0."""
    pos, vel = np.asarray(pos, float), np.asarray(vel, float)
    m = np.asarray(mitglieder, bool)
    mitte = np.median(pos[m], axis=0)
    im_umkreis = np.linalg.norm(pos - mitte, axis=1) <= float(radius_pc)
    p = np.zeros(len(pos))
    r = _richtungen(pos)
    hilfs = np.where(np.abs(r[:, 2:3]) > 0.99, np.array([[1.0, 0.0, 0.0]]), np.array([[0.0, 0.0, 1.0]]))
    e1 = np.cross(hilfs, r); e1 /= np.linalg.norm(e1, axis=1, keepdims=True)
    e2 = np.cross(r, e1)
    dv = np.nan_to_num(vel) - np.asarray(v_gruppe, float)[None, :]
    d = np.column_stack([np.sum(dv * e1, axis=1), np.sum(dv * e2, axis=1)])        # (n, 2) quer zur Sichtlinie
    feld = im_umkreis & ~m
    if feld.sum() < 10 or m.sum() < 3:
        p[m] = 1.0
        return p
    s_g = max(float(1.4826 * np.median(np.abs(d[m]))), 0.05)                       # km/s je Achse
    f_g = np.exp(-0.5 * np.sum(d ** 2, axis=1) / s_g ** 2) / (2 * np.pi * s_g ** 2)
    mu_f = d[feld].mean(axis=0)
    cov_f = np.cov(d[feld].T) + np.eye(2) * 1e-6
    rest = d - mu_f
    f_f = np.exp(-0.5 * np.einsum("ni,ij,nj->n", rest, np.linalg.inv(cov_f), rest)) / (2 * np.pi * np.sqrt(np.linalg.det(cov_f)))
    n_g, n_f = float(m.sum()), float(feld.sum())
    with np.errstate(invalid="ignore", divide="ignore"):
        post = n_g * f_g / (n_g * f_g + n_f * f_f)
    p[im_umkreis] = np.nan_to_num(post[im_umkreis])
    return p


def signifikanz_cst(werte: np.ndarray, mitglieder: np.ndarray, nachbarn_alle: np.ndarray, k: int = 9,
                    min_feld: int = 100, max_feld: int = 500) -> float:
    """Cluster-Signifikanztest (CST) nach Hunt & Reffert (2021, A&A 646, A104, Abschn. 4.2), in σ.

    werte: Merkmale aller Sterne im Suchraum (derselbe Raum wie bei HDBSCAN); mitglieder: Maske der Gruppe;
    nachbarn_alle: je Stern die Nummern seiner k nächsten Nachbarn unter ALLEN Sternen (ohne ihn selbst).
    - Gruppe: Abstand jedes Mitglieds zu seinem k-ten Nachbarn UNTER DEN MITGLIEDERN (Dichte in der Gruppe).
    - Feld: Sterne, unter deren k nächsten Nachbarn kein Mitglied ist, die der Gruppe am nächsten (100–500);
      ihr Abstand zum k-ten Nachbarn unter den Nicht-Mitgliedern.
    - Einseitiger Mann-Whitney-U-Test (Gegenhypothese: Gruppe dichter), p in σ umgerechnet (einseitige
      Normalverteilung), nie unter 0. k = 9 wie dort (vermeidet, dass Doppelsterne die Dichte vortäuschen).
    Zu wenige Feldsterne (< 30): NaN – der Test ist dann nicht durchführbar.
    """
    from scipy.spatial import cKDTree
    from scipy.stats import mannwhitneyu, norm

    m = np.asarray(mitglieder, bool)
    if m.sum() <= k:
        return float("nan")
    innen, _ = cKDTree(werte[m]).query(werte[m], k=k + 1)
    nnd_gruppe = innen[:, k]
    feld_ok = ~m & ~m[nachbarn_alle].any(axis=1)
    kandidaten = np.flatnonzero(feld_ok)
    if len(kandidaten) < 30:
        return float("nan")
    mitte = np.median(werte[m], axis=0)
    kandidaten = kandidaten[np.argsort(np.linalg.norm(werte[kandidaten] - mitte, axis=1), kind="stable")]
    feld = kandidaten[:max_feld] if len(kandidaten) >= min_feld else kandidaten
    aussen, _ = cKDTree(werte[~m]).query(werte[feld], k=k + 1)      # Feldstern selbst ist Nicht-Mitglied: Abstand 0
    nnd_feld = aussen[:, k]
    p = mannwhitneyu(nnd_gruppe, nnd_feld, alternative="less").pvalue
    return float(max(0.0, min(norm.isf(max(p, 1e-300)), 40.0)))


def ist_kompakt(gruppe: dict, r_gebiet_pc: float, min_kontrast: float, max_ausdehnung_anteil: float,
                min_sigma: float | None = None) -> bool:
    """Zählt eine Gruppe als Haufen/Bewegungsgruppe?

    - Kontrast: deutlich mehr Sterne mit gleicher Bewegung als bei der Dichte dort zu erwarten.
    - räumlich gebündelt: Eine Gruppe, die so weit verteilt ist wie das ganze Suchgebiet, ist nur eine
      Häufung in der Bewegung – die entsteht auch, wenn Ort und Bewegung nichts miteinander zu tun haben.
    r_gebiet_pc: typischer Abstand im Suchgebiet (Median der Abstände aller Sterne von ihrer Mitte).
    min_sigma: Mit Wert entscheidet statt des Kontrasts der Signifikanztest (CST, Hunt & Reffert 2021).
    """
    if min_sigma is not None:
        signifikant = bool(np.isfinite(gruppe.get("cst_sigma", np.nan)) and gruppe["cst_sigma"] >= min_sigma)
    else:
        signifikant = gruppe["kontrast"] >= min_kontrast
    return bool(signifikant and gruppe["r50_pc"] <= max_ausdehnung_anteil * r_gebiet_pc)


# ---------------------------------------------------------------- Ganze Suche
def _suche(pos, vel, mit_rv, e: dict, r_gebiet: float) -> tuple[np.ndarray, list[dict]]:
    # Suchraum: "hunt_reffert" = 5D-Astrometrie wie im Vergleichskatalog; "ort_bewegung" = 6D aus Ort + Querbewegung
    if e.get("merkmalsraum", "ort_bewegung") == "hunt_reffert":
        werte = merkmale_astrometrie(pos, vel)
    else:
        werte = merkmale(pos, quer_geschwindigkeit(pos, vel), e["skala_ort_pc"], e["skala_tempo_kms"])
    kandidaten = gruppiere(werte, e["min_groesse"], e["min_dichte"], e["max_anteil_gruppe"])
    masken = [(kandidaten == nr, False) for nr in np.unique(kandidaten[kandidaten >= 0])]
    # Die Obergrenze hält Riesengruppen aus dem Vordergrund fern, verbietet aber auch echte, reiche Haufen, die einen
    # großen Teil des Umkreises stellen (Praesepe: 952 von 2 815 Sternen – wurde nie gefunden). Darum ein zweiter
    # Versuch mit lockerer Grenze; was dabei ZU groß für den ersten war, zählt nur, wenn es die volle Prüfung besteht.
    # Über max_sterne_zweiter_versuch Sternen unnötig: So viele Mitglieder (> 5 000) hat kein Haufen in unserer Nähe.
    if e["max_anteil_gruppe"] < e["max_anteil_zweiter_versuch"] and len(pos) <= e["max_sterne_zweiter_versuch"]:
        locker = gruppiere(werte, e["min_groesse"], e["min_dichte"], e["max_anteil_zweiter_versuch"])
        masken += [(locker == nr, True) for nr in np.unique(locker[locker >= 0])
                   if (locker == nr).sum() > e["max_anteil_gruppe"] * len(pos)]
    mit_cst = e.get("signifikanz", "kontrast") == "cst"
    k_cst = int(e.get("cst_k", 9))
    nachbarn_alle = None
    if mit_cst and len(pos) > k_cst + 1:
        from scipy.spatial import cKDTree
        nachbarn_alle = cKDTree(werte).query(werte, k=k_cst + 1)[1][:, 1:]
    # Radius je Kandidat: mehrere Faktoren probieren und den mit der höchsten Signifikanz nehmen (wie Hunt & Reffert
    # 2023, Abschn. 3.3). Ohne CST oder mit nur einem Faktor: der eingestellte Faktor wie bisher.
    faktoren = [float(f) for f in e.get("radius_faktoren") or [e["mitglied_radius_faktor"]]]
    verfeinert = []
    for maske, unter_vorbehalt in masken:
        beste, beste_sig = None, -np.inf
        for faktor in faktoren:
            v = verfeinere(pos, vel, mit_rv, maske, e["mitglied_max_abw_kms"], faktor, e["min_groesse"])
            if v is None:
                continue
            sig = (signifikanz_cst(werte, v["mitglieder"], nachbarn_alle, k_cst, int(e.get("cst_min_feld", 100)),
                                   int(e.get("cst_max_feld", 500)))
                   if nachbarn_alle is not None and len(faktoren) > 1 else 0.0)
            if beste is None or np.nan_to_num(sig, nan=-1.0) > beste_sig:
                beste, beste_sig = v, float(np.nan_to_num(sig, nan=-1.0))
        if beste is not None and unter_vorbehalt:
            g = beschreibe(pos, vel, mit_rv, beste["mitglieder"], beste["abweichung"], beste["radius_pc"], e["mitglied_max_abw_kms"])
            # Beides verlangt: signifikant UND deutlicher Kontrast – ein Stück Vordergrund schafft höchstens eines davon
            if nachbarn_alle is not None:
                g["cst_sigma"] = signifikanz_cst(werte, beste["mitglieder"], nachbarn_alle, k_cst,
                                                 int(e.get("cst_min_feld", 100)), int(e.get("cst_max_feld", 500)))
            if g["kontrast"] < e["min_kontrast"] or not ist_kompakt(g, r_gebiet, e["min_kontrast"], e["max_ausdehnung_anteil"],
                                                                   float(e["cst_min_sigma"]) if mit_cst else None):
                continue
        if beste is not None:
            verfeinert.append(beste)
    # Mehrere Kandidaten können zur selben Gruppe führen (z. B. Kern und Rand eines Haufens): größte zuerst,
    # eine weitere zählt nur, wenn sie zu weniger als der Hälfte aus schon vergebenen Sternen besteht.
    # Jeder Stern gehört höchstens zu EINER Gruppe (der ersten, die ihn aufnimmt).
    labels, gruppen = np.full(len(pos), -1), list[dict]()
    for v in sorted(verfeinert, key=lambda v: -v["mitglieder"].sum()):
        m = v["mitglieder"]
        eigene = m & (labels < 0)
        if eigene.sum() < 0.5 * m.sum() or eigene.sum() < e["min_groesse"]:
            continue
        g = beschreibe(pos, vel, mit_rv, eigene, v["abweichung"], v["radius_pc"], e["mitglied_max_abw_kms"])
        g["nr"] = len(gruppen)
        # Wahrscheinlichkeit je Mitglied (Sanders 1971), in derselben Reihenfolge wie die Mitglieder
        bewegung = raumbewegung(pos[eigene], vel[eigene], mit_rv[eigene])["v"]
        p_alle = mitglied_wahrscheinlichkeit(pos, vel, eigene, bewegung, v["radius_pc"])
        g["p_mitglied"] = [round(float(x), 3) for x in p_alle[eigene]]
        g["sichere_mitglieder"] = int(np.sum(p_alle[eigene] >= 0.5))
        if nachbarn_alle is not None:
            g["cst_sigma"] = signifikanz_cst(werte, eigene, nachbarn_alle, k_cst,
                                             int(e.get("cst_min_feld", 100)), int(e.get("cst_max_feld", 500)))
        g["kompakt"] = ist_kompakt(g, r_gebiet, e["min_kontrast"], e["max_ausdehnung_anteil"],
                                   float(e["cst_min_sigma"]) if mit_cst else None)
        labels[eigene] = g["nr"]
        gruppen.append(g)
    return labels, gruppen


STANDARD = {"skala_ort_pc": 5.0, "skala_tempo_kms": 1.0, "min_groesse": 12, "min_dichte": 8, "max_anteil_gruppe": 0.25,
            "max_anteil_zweiter_versuch": 0.8, "max_sterne_zweiter_versuch": 20000,
            "mitglied_max_abw_kms": 2.0, "mitglied_radius_faktor": 2.5, "min_kontrast": 5.0, "max_ausdehnung_anteil": 0.5,
            "signifikanz": "cst", "cst_k": 9, "cst_min_sigma": 3.0, "cst_min_feld": 100, "cst_max_feld": 500}


def finde_gruppen(pos, vel, mit_rv=None, einstellung: dict | None = None, kontrolle: bool = True, zufall_seed: int = 0) -> dict:
    """Ganze Suche: Kandidaten (HDBSCAN) -> Mitglieder (Konvergenzpunkt) -> Kontrast + Kontrollprobe.

    pos, vel: (n, 3) sonnenzentriert in pc bzw. km/s (vel ohne Radialgeschwindigkeit = nur Querbewegung).
    mit_rv  : je Stern, ob vel die volle 3D-Bewegung ist.
    einstellung: Werte wie STANDARD (config.toml [haufen]).
    Rückgabe: labels (Gruppe je Stern, -1 = keine), gruppen (größte zuerst, mit "kompakt"),
    zufall_gruppen (kompakte Gruppen in der Kontrollprobe, oder None), r_gebiet_pc.
    """
    e = {**STANDARD, **(einstellung or {})}
    pos = np.atleast_2d(np.asarray(pos, float))
    vel = np.nan_to_num(np.atleast_2d(np.asarray(vel, float)))
    mit_rv = np.zeros(len(pos), bool) if mit_rv is None else np.asarray(mit_rv, bool)
    r_gebiet = float(np.median(np.linalg.norm(pos - np.median(pos, axis=0), axis=1))) if len(pos) else 0.0
    labels, gruppen = _suche(pos, vel, mit_rv, e, r_gebiet)
    zufall = None
    if kontrolle and len(pos):
        # Ort bleibt, Bewegung gehört danach zu einem zufälligen ANDEREN Stern: Echte Haufen (Ort UND Bewegung
        # gemeinsam) verschwinden, die Dichte im Raum bleibt gleich. Vertauscht wird nur die Querbewegung
        # (eine fremde Radialgeschwindigkeit passte nicht zur Blickrichtung).
        reihenfolge = np.random.default_rng(zufall_seed).permutation(len(pos))
        z_vel = quer_geschwindigkeit(pos, quer_geschwindigkeit(pos, vel)[reihenfolge])
        zufall = sum(g["kompakt"] for g in _suche(pos, z_vel, np.zeros(len(pos), bool), e, r_gebiet)[1])
    return {"labels": labels, "gruppen": gruppen, "zufall_gruppen": zufall, "r_gebiet_pc": r_gebiet}


# ---------------------------------------------------------------- Vergleich mit bekannten Haufen
def quer_geschwindigkeit_bekannt(ra, dec, pmra, pmdec, distanz_pc) -> np.ndarray:
    """Querbewegung eines Katalog-Haufens (aus mittlerer Eigenbewegung + Entfernung), (n, 3) km/s."""
    parallaxe = 1000.0 / np.asarray(distanz_pc, float)
    vx, vy, vz = raumgeschwindigkeit_galaktisch(ra, dec, pmra, pmdec, np.full(np.shape(parallaxe), np.nan), parallaxe)
    return np.column_stack([vx, vy, vz])


def vergleiche_mit_bekannten(gruppen: list[dict], bekannte: pd.DataFrame, faktor: float, max_dv_kms: float) -> list[dict]:
    """Ordnet jeder gefundenen Gruppe den passenden bekannten Haufen zu (oder keinen).

    bekannte: Spalten name, x, y, z, r50_pc; optional v_quer (Array, km/s, NaN = unbekannt).
    Passt, wenn  Abstand der Mitten <= faktor · (größerer der beiden r50) + 2 pc
            und  (falls bekannt) Unterschied der Querbewegung <= max_dv_kms.
    Unter mehreren passenden gewinnt der nächste. Zusätzliche Schlüssel: bekannt, bekannt_abstand_pc, bekannt_dv_kms.
    """
    if bekannte is None or bekannte.empty:
        return [{**g, "bekannt": None} for g in gruppen]
    orte = bekannte[["x", "y", "z"]].to_numpy(float)
    r50 = np.nan_to_num(bekannte["r50_pc"].to_numpy(float), nan=0.0)
    spalte = bekannte["v_quer"] if "v_quer" in bekannte else [None] * len(bekannte)
    v_bekannt = np.array([np.asarray(v, float) if v is not None else np.full(3, np.nan) for v in spalte])
    ergebnis = []
    for g in gruppen:
        mitte = np.asarray(g["mitte"], float)
        abstand = np.linalg.norm(orte - mitte, axis=1)
        grenze = faktor * np.maximum(r50, g["r50_pc"]) + 2.0
        # Querbewegung des Katalog-Haufens auf die Himmelsebene der GRUPPE legen (Perspektive)
        richtung = mitte / max(np.linalg.norm(mitte), 1e-12)
        dv = np.linalg.norm(_querkomponente(v_bekannt, richtung) - _querkomponente(np.asarray(g["v_quer"], float)[None, :], richtung), axis=1)
        passt = (abstand <= grenze) & (np.isnan(dv) | (dv <= max_dv_kms))
        if passt.any():
            j = int(np.flatnonzero(passt)[np.argmin(abstand[passt])])
            ergebnis.append({**g, "bekannt": str(bekannte["name"].iloc[j]), "bekannt_abstand_pc": float(abstand[j]),
                             "bekannt_dv_kms": None if np.isnan(dv[j]) else float(dv[j])})
        else:
            ergebnis.append({**g, "bekannt": None})
    return ergebnis


def bekannte_aus_objekten(objekte: list[dict], typ: str = "sternhaufen") -> pd.DataFrame:
    """Objektliste (wie /api/galaxis/objekte) -> Tabelle für vergleiche_mit_bekannten."""
    zeilen = []
    for o in objekte:
        if o.get("typ") != typ:
            continue
        e = o.get("extra") or {}
        v = np.full(3, np.nan)
        werte = [e.get(k) for k in ("RA_ICRS", "DE_ICRS", "pmRA", "pmDE")]
        if all(isinstance(w, (int, float)) for w in werte) and o.get("distanz_pc"):
            ra, dec, pmra, pmdec = (np.array([w]) for w in werte)
            v = quer_geschwindigkeit_bekannt(ra, dec, pmra, pmdec, np.array([o["distanz_pc"]]))[0]
        r50 = e.get("r50pc")
        zeilen.append({"name": o["name"], "x": o["x"], "y": o["y"], "z": o["z"],
                       "r50_pc": float(r50) if isinstance(r50, (int, float)) else np.nan, "v_quer": v})
    return pd.DataFrame(zeilen, columns=["name", "x", "y", "z", "r50_pc", "v_quer"])
