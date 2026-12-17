"""Argus in der App: fertige Urteile nachschlagen, ähnliche Sterne suchen, Vorhersagen begründen. Nur NumPy, kein PyTorch.

Die Urteile stehen fest im Datenpaket (paket.py). Zur Begründung rechnet das Netzpaar, das den Stern nicht gelernt hat, noch
einmal: Was hätte es für diesen Messwert erwartet, und wie genau? tests/test_argus_app.py vergleicht die Rechnung mit PyTorch.
"""

from __future__ import annotations

import json
import math
from functools import lru_cache
from pathlib import Path
from typing import TYPE_CHECKING, Any

import numpy as np
from scipy.special import erf, log_ndtr, logsumexp, ndtr

from argus.merkmale import BEWERTET, FREMDLICHT, GRUPPEN, INFRAROT, MERKMALE, PAARE, berechne, messfehler
from argus.merkmale import FRAGEN as GEMESSENE_FRAGEN

if TYPE_CHECKING:
    import pandas as pd

FRAGEN = ("Staub", "Infrarot", "Licht", "Bewegung", "Seltenheit")          # Reihenfolge = Bit, wie in paket.py
KOEPFE, GLOCKEN = 8, 6                                                      # wie in netz.py
EINGABE = MERKMALE[:len(MERKMALE) - len(FREMDLICHT)]


# ---------------------------------------------------------------- Das Netz (gleiche Rechnung wie netz.py)
def _gelu(x: np.ndarray) -> np.ndarray:
    return 0.5 * x * (1 + erf(x / math.sqrt(2)))


def _norm(x: np.ndarray, g: dict, name: str) -> np.ndarray:
    v = x.var(-1, keepdims=True)
    return (x - x.mean(-1, keepdims=True)) / np.sqrt(v + 1e-5) * g[f"{name}.weight"] + g[f"{name}.bias"]


def _linear(x: np.ndarray, g: dict, name: str) -> np.ndarray:
    return x @ g[f"{name}.weight"].T + g[f"{name}.bias"]


def _aufmerksam(frage: np.ndarray, wissen: np.ndarray, g: dict, name: str) -> np.ndarray:
    """Attention mit mehreren Köpfen; frage und wissen: (Sterne, Bausteine, Breite)."""
    d = frage.shape[-1]
    w, b = g[f"{name}.in_proj_weight"], g[f"{name}.in_proj_bias"]
    q, k, v = (x @ w[i * d:(i + 1) * d].T + b[i * d:(i + 1) * d] for i, x in enumerate((frage, wissen, wissen)))
    q, k, v = (x.reshape(*x.shape[:2], KOEPFE, d // KOEPFE).transpose(0, 2, 1, 3) for x in (q, k, v))
    a = q @ k.transpose(0, 1, 3, 2) / math.sqrt(d // KOEPFE)
    a = np.exp(a - a.max(-1, keepdims=True))
    aus = (a / a.sum(-1, keepdims=True) @ v).transpose(0, 2, 1, 3).reshape(frage.shape)
    return _linear(aus, g, f"{name}.out_proj")


def vorhersage(g: dict, x: np.ndarray, da: np.ndarray, zu: np.ndarray, fehler: np.ndarray) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """(log Gewicht, Mitte, log Breite) der Glockenkurven je Zeile und bewertetem Merkmal. Eingaben wie ArgusNetz.forward."""
    bewertet = len(g["grund"])
    sichtbar = da & ~zu
    w = np.where(sichtbar, x, 0.0)[..., None]
    phase = w * g["wellen"]
    e = _linear(_gelu(_linear(np.concatenate([w, np.sin(phase), np.cos(phase)], -1), g, "wert.0")), g, "wert.2")
    e = np.where(sichtbar[..., None], e, np.where(zu[..., None], g["verdeckt"], g["fehlt"])) + g["name"]
    if "fragen" in g:
        umfeld, fragen = _norm(e[:, bewertet:], g, "vorher"), np.broadcast_to(g["fragen"], (len(e), *g["fragen"].shape))
        e = np.concatenate([e[:, :bewertet], fragen + _aufmerksam(fragen, umfeld, g, "holen")], 1)
    i = 0
    while f"schichten.layers.{i}.linear1.weight" in g:
        s = f"schichten.layers.{i}"
        n = _norm(e, g, f"{s}.norm1")
        e = e + _aufmerksam(n, n, g, f"{s}.self_attn")
        e = e + _linear(_gelu(_linear(_norm(e, g, f"{s}.norm2"), g, f"{s}.linear1")), g, f"{s}.linear2")
        i += 1
    h = _norm(e, g, "norm")[:, :bewertet]
    gewicht, mitte, breite = np.split(np.einsum("bmd,mdk->bmk", h, g["aus"]) + g["grund"], 3, axis=-1)
    breite = 0.5 * np.log(np.exp(2 * np.clip(breite, -7, 3)) + fehler[:, :bewertet, None] ** 2)
    return gewicht - logsumexp(gewicht, axis=-1, keepdims=True), mitte, breite


def auffaelligkeit(x: np.ndarray, gewicht: np.ndarray, mitte: np.ndarray, breite: np.ndarray) -> np.ndarray:
    z = (x[..., None] - mitte) * np.exp(-breite)
    return -np.minimum(logsumexp(gewicht + log_ndtr(z), axis=-1), logsumexp(gewicht + log_ndtr(-z), axis=-1))


def quantil(anteil: float, gewicht: np.ndarray, mitte: np.ndarray, breite: np.ndarray) -> np.ndarray:
    rand = 12 * np.exp(breite).max(-1)
    a, b = mitte.min(-1) - rand, mitte.max(-1) + rand
    for _ in range(50):
        m = (a + b) / 2
        unter = (np.exp(gewicht) * ndtr((m[..., None] - mitte) * np.exp(-breite))).sum(-1) < anteil
        a, b = np.where(unter, m, a), np.where(unter, b, m)
    return (a + b) / 2


# ---------------------------------------------------------------- Von den Merkmalen zurück zu Messwerten
def in_messwert(merkmal: str, wert: np.ndarray | float, g_mag: float):
    """Merkmal des Netzes -> was man kennt: Helligkeit im Band (mag), RUWE, km/s, mas. Abweichungen dürfen dadurch die Richtung wechseln."""
    if merkmal in INFRAROT:
        return g_mag - wert
    if merkmal in ("lg_ruwe", "lg_tempo"):
        return 10.0 ** wert
    if merkmal == "lg_rauschen":
        return 10.0 ** wert - 1
    return wert


class ArgusPaket:
    """Das Datenpaket. Wird erst beim ersten Zugriff gelesen; fehlt es, ist vorhanden = False."""

    def __init__(self, ordner: str | Path) -> None:
        self.ordner = Path(ordner)
        self.vorhanden = all((self.ordner / n).is_file() for n in ("meta.json", "urteile.parquet", "karte.npy", "modelle.npz"))
        self.meta: dict = json.loads((self.ordner / "meta.json").read_text(encoding="utf-8")) if self.vorhanden else {}

    def _frage(self, sql: str, parameter: list | None = None):
        import duckdb
        con = duckdb.connect()
        try:
            return con.execute(sql.replace("URTEILE", "read_parquet('" + (self.ordner / "urteile.parquet").as_posix().replace("'", "''") + "')"), parameter or []).df()
        finally:
            con.close()

    # ---- Urteile
    def urteil(self, source_id: int) -> dict | None:
        d = self._frage("SELECT *, file_row_number AS zeile FROM read_parquet('" + (self.ordner / "urteile.parquet").as_posix().replace("'", "''") + "', file_row_number=true) WHERE source_id = ?",
                        [int(source_id)])
        return None if d.empty else d.to_dict("records")[0]          # nicht iloc: das machte aus der 19-stelligen Nummer eine Kommazahl

    @lru_cache(maxsize=1)
    def gemeldete(self) -> tuple[np.ndarray, np.ndarray]:
        """(Sternnummern, Bits der Fragen) aller gemeldeten Sterne, nach Nummer sortiert."""
        d = self._frage("SELECT source_id, gemeldet FROM URTEILE WHERE gemeldet > 0 ORDER BY source_id")
        return d["source_id"].to_numpy(np.int64), d["gemeldet"].to_numpy(np.uint8)

    def bits(self, ids: np.ndarray) -> np.ndarray:
        """Je Stern: welche Fragen melden ihn (0 = keine)."""
        nummern, bits = self.gemeldete()
        if not len(nummern) or not len(ids):
            return np.zeros(len(ids), np.uint8)
        i = np.minimum(np.searchsorted(nummern, ids), len(nummern) - 1)
        return np.where(nummern[i] == ids, bits[i], 0).astype(np.uint8)

    def rangliste(self, frage: str, plaetze: int) -> pd.DataFrame:
        """Die ersten Plätze einer Frage (nur beurteilbare Sterne)."""
        if frage not in FRAGEN:
            raise ValueError(frage)
        f = frage.lower()
        merkmal, abweichung = (f"merkmal_{f}", f"abweichung_{f}") if frage in GEMESSENE_FRAGEN else ("255", "NULL::FLOAT")
        return self._frage(f"SELECT source_id, platz_{f} AS platz, anteil_{f} AS anteil, {merkmal} AS merkmal, {abweichung} AS abweichung, gemeldet FROM URTEILE WHERE platz_{f} BETWEEN 1 AND ? ORDER BY platz_{f}", [int(plaetze)])

    # ---- Ähnliche Sterne
    @lru_cache(maxsize=1)
    def _karte(self) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
        d = self._frage("SELECT source_id, gruppe FROM URTEILE")
        return np.load(self.ordner / "karte.npy"), d["source_id"].to_numpy(np.int64), d["gruppe"].to_numpy(np.int32)

    def aehnliche(self, source_id: int, anzahl: int = 20, stapel: int = 400_000) -> tuple[np.ndarray, np.ndarray, int] | None:
        """(Sternnummern, Abstände auf der inneren Karte, Zahl der verglichenen Sterne), der ähnlichste zuerst. Verwandte zählen nicht."""
        karte, nummern, gruppe = self._karte()
        zeile = np.flatnonzero(nummern == int(source_id))
        if not len(zeile):
            return None
        z, kandidaten, abstaende = int(zeile[0]), [], []
        q = karte[z].astype(np.float32)
        for a in range(0, len(karte), stapel):              # exakte Suche in Stücken, damit nie die ganze Karte als Kommazahl im Speicher liegt
            t = karte[a:a + stapel].astype(np.float32)
            d = np.einsum("ij,ij->i", t - q, t - q)
            wahl = np.argpartition(d, min(anzahl + 12, len(d) - 1))[:anzahl + 12]
            kandidaten.append(wahl + a)
            abstaende.append(d[wahl])
        k, d = np.concatenate(kandidaten), np.concatenate(abstaende)
        ok = gruppe[k] != gruppe[z]
        k, d = k[ok], d[ok]
        r = np.argsort(d, kind="stable")[:anzahl]
        return nummern[k[r]], np.sqrt(d[r]) * float(self.meta["karte"]["stufe"]), len(karte) - 1

    # ---- Begründung
    @lru_cache(maxsize=10)
    def _netz(self, name: str) -> dict[str, np.ndarray]:
        with np.load(self.ordner / "modelle.npz") as z:
            return {k.split("/", 1)[1]: z[k].astype(np.float64) for k in z.files if k.startswith(f"{name}/")}

    def rechne(self, paar: int, m: np.ndarray, f: np.ndarray) -> tuple[Any, ...]:
        """Beide Netze des Paares zu einer Vorhersage gemischt, für jede Prüfgruppe: (Werte, log Gewicht, Mitte, log Breite, Maßstab).
        m, f: Merkmale und Messfehler EINES Sterns (berechne, messfehler)."""
        teile, bewertet = [], len(BEWERTET)
        zu = np.zeros((len(GRUPPEN), len(EINGABE)), dtype=bool)
        for i, namen in enumerate(GRUPPEN):
            zu[i, [EINGABE.index(name) for name in namen]] = True
        for n in "ab":
            g = self._netz(f"g{paar}{n}")
            x = (m[:len(EINGABE)].astype(np.float64) - g["norm_mitte"]) / g["norm_breite"]
            da = np.isfinite(x)
            x = np.clip(np.where(da, x, 0.0).astype(np.float32), -50, 50).astype(np.float64)      # gerundet wie die Eingaben auf der Grafikkarte
            fehler = np.zeros(len(EINGABE))
            fehler[:bewertet] = (f[:bewertet] / g["norm_breite"][:bewertet]).astype(np.float32)
            z = len(GRUPPEN)
            teile.append(vorhersage(g, np.tile(x, (z, 1)), np.tile(da, (z, 1)), zu, np.tile(fehler, (z, 1))))
        gewicht, mitte, breite = (np.concatenate([t[i] for t in teile], -1) for i in range(3))
        return x[:bewertet], gewicht - math.log(2), mitte, breite, (g["norm_mitte"][:bewertet], g["norm_breite"][:bewertet])

    def abweichung(self, paar: int, m: np.ndarray, f: np.ndarray, merkmal: np.ndarray, stapel: int = 256) -> np.ndarray:
        """Gemessen minus erwartet für viele Sterne, je Stern ein Merkmal (Nummer in BEWERTET), in mag, km/s, mas oder RUWE.
        Gleiche Regel wie begruende: Von allen Prüfungen dieses Merkmals zählt die auffälligste."""
        aus, bewertet = np.full(len(m), np.nan), len(BEWERTET)
        for j in np.unique(merkmal[merkmal < bewertet]):
            pruefungen = [g for g, ziel in PAARE if ziel == BEWERTET[j]]
            zeilen = np.flatnonzero(merkmal == j)
            for a in range(0, len(zeilen), stapel):
                z = zeilen[a:a + stapel]
                bester, mitte_hier = np.full(len(z), -np.inf), np.full(len(z), np.nan)
                for p in pruefungen:
                    teile, zu = [], np.zeros((len(z), len(EINGABE)), dtype=bool)
                    zu[:, [EINGABE.index(x) for x in GRUPPEN[p]]] = True
                    for n in "ab":
                        g = self._netz(f"g{paar}{n}")
                        x = (m[z][:, :len(EINGABE)].astype(np.float64) - g["norm_mitte"]) / g["norm_breite"]
                        da = np.isfinite(x)
                        x = np.clip(np.where(da, x, 0.0).astype(np.float32), -50, 50).astype(np.float64)
                        fehler = np.zeros_like(x)
                        fehler[:, :bewertet] = (f[z][:, :bewertet] / g["norm_breite"][:bewertet]).astype(np.float32)
                        teile.append([t[:, j] for t in vorhersage(g, x, da, zu, fehler)])
                    gewicht, mitte, breite = (np.concatenate([t[i] for t in teile], -1) for i in range(3))
                    v = (gewicht - math.log(2), mitte, breite)
                    stark, halb = auffaelligkeit(x[:, j], *v), quantil(0.5, *v)
                    mitte_hier = np.where(stark > bester, halb, mitte_hier)
                    bester = np.maximum(bester, stark)
                g_mag, name = m[z, MERKMALE.index("g_mag")], BEWERTET[j]
                aus[z] = in_messwert(name, m[z, j].astype(np.float64), g_mag) - in_messwert(name, mitte_hier * g["norm_breite"][j] + g["norm_mitte"][j], g_mag)
        return aus

    def begruende(self, zeile: pd.DataFrame, urteil: dict) -> dict[str, dict]:
        """Je gemessener Frage: der auffälligste Wert, was Argus erwartet hätte (Mitte und 68-%-Bereich) und was gemessen wurde."""
        m, f = berechne(zeile)[0], messfehler(zeile)[0]
        x, gewicht, mitte, breite, (n_mitte, n_breite) = self.rechne(int(urteil["paar"]), m, f)
        g_mag, aus = float(m[MERKMALE.index("g_mag")]), {}
        for frage in GEMESSENE_FRAGEN:
            j = int(urteil[f"merkmal_{frage.lower()}"])
            if j >= len(BEWERTET):
                continue
            name = BEWERTET[j]
            # Von allen Prüfungen dieses Wertes (allein verdeckt oder mit seiner Gruppe) zählt die auffälligste
            g = max((g for g, ziel in PAARE if ziel == name), key=lambda i: auffaelligkeit(x[j], gewicht[i, j], mitte[i, j], breite[i, j]))
            unten, halb, oben = (float(quantil(q, gewicht[g, j], mitte[g, j], breite[g, j]) * n_breite[j] + n_mitte[j]) for q in (0.16, 0.5, 0.84))
            grenzen = sorted(float(in_messwert(name, w, g_mag)) for w in (unten, oben))
            aus[frage] = {"merkmal": name, "gemessen": float(in_messwert(name, float(m[j]), g_mag)), "erwartet": float(in_messwert(name, halb, g_mag)), "von": grenzen[0], "bis": grenzen[1],
                          "hoeher": bool(m[j] > halb), "verdeckt": [BEWERTET[BEWERTET.index(v)] for v in GRUPPEN[g]]}
        return aus
