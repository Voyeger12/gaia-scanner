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

Ehrlichkeit – zwei Kontrollen:
- Kontrast je Gruppe: Wie viel mehr Sterne mit gleicher Bewegung stehen dort, als bei der Sterndichte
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

    Anteil "passende Bewegung" aus den Sternen AUSSERHALB des Gebiets (+1-Glättung, damit nie durch 0
    geteilt wird), mal Zahl aller Sterne im Gebiet."""
    mitte = np.median(pos[mitglieder], axis=0)
    drinnen = np.linalg.norm(pos - mitte, axis=1) <= radius_pc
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


def ist_kompakt(gruppe: dict, r_gebiet_pc: float, min_kontrast: float, max_ausdehnung_anteil: float) -> bool:
    """Zählt eine Gruppe als Haufen/Bewegungsgruppe?

    - Kontrast: deutlich mehr Sterne mit gleicher Bewegung als bei der Dichte dort zu erwarten.
    - räumlich gebündelt: Eine Gruppe, die so weit verteilt ist wie das ganze Suchgebiet, ist nur eine
      Häufung in der Bewegung – die entsteht auch, wenn Ort und Bewegung nichts miteinander zu tun haben.
    r_gebiet_pc: typischer Abstand im Suchgebiet (Median der Abstände aller Sterne von ihrer Mitte).
    """
    return bool(gruppe["kontrast"] >= min_kontrast and gruppe["r50_pc"] <= max_ausdehnung_anteil * r_gebiet_pc)


# ---------------------------------------------------------------- Ganze Suche
def _suche(pos, vel, mit_rv, e: dict, r_gebiet: float) -> tuple[np.ndarray, list[dict]]:
    quer = quer_geschwindigkeit(pos, vel)
    kandidaten = gruppiere(merkmale(pos, quer, e["skala_ort_pc"], e["skala_tempo_kms"]),
                           e["min_groesse"], e["min_dichte"], e["max_anteil_gruppe"])
    verfeinert = []
    for nr in np.unique(kandidaten[kandidaten >= 0]):
        v = verfeinere(pos, vel, mit_rv, kandidaten == nr, e["mitglied_max_abw_kms"], e["mitglied_radius_faktor"], e["min_groesse"])
        if v is not None:
            verfeinert.append(v)
    # Mehrere Kandidaten können zur selben Gruppe führen (z. B. Kern und Rand eines Haufens): größte zuerst,
    # eine weitere zählt nur, wenn sie zu weniger als der Hälfte aus schon vergebenen Sternen besteht.
    # Jeder Stern gehört höchstens zu EINER Gruppe (der ersten, die ihn aufnimmt).
    labels, gruppen = np.full(len(pos), -1), []
    for v in sorted(verfeinert, key=lambda v: -v["mitglieder"].sum()):
        m = v["mitglieder"]
        eigene = m & (labels < 0)
        if eigene.sum() < 0.5 * m.sum() or eigene.sum() < e["min_groesse"]:
            continue
        g = beschreibe(pos, vel, mit_rv, eigene, v["abweichung"], v["radius_pc"], e["mitglied_max_abw_kms"])
        g["nr"] = len(gruppen)
        g["kompakt"] = ist_kompakt(g, r_gebiet, e["min_kontrast"], e["max_ausdehnung_anteil"])
        labels[eigene] = g["nr"]
        gruppen.append(g)
    return labels, gruppen


STANDARD = {"skala_ort_pc": 5.0, "skala_tempo_kms": 1.0, "min_groesse": 12, "min_dichte": 8, "max_anteil_gruppe": 0.25,
            "mitglied_max_abw_kms": 2.0, "mitglied_radius_faktor": 2.5, "min_kontrast": 5.0, "max_ausdehnung_anteil": 0.5}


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
            v = quer_geschwindigkeit_bekannt(*[np.array([w]) for w in werte], np.array([o["distanz_pc"]]))[0]
        r50 = e.get("r50pc")
        zeilen.append({"name": o["name"], "x": o["x"], "y": o["y"], "z": o["z"],
                       "r50_pc": float(r50) if isinstance(r50, (int, float)) else np.nan, "v_quer": v})
    return pd.DataFrame(zeilen, columns=["name", "x", "y", "z", "r50_pc", "v_quer"])
