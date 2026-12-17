"""Verträge für die Datenübergaben: was eine Tabelle erfüllen muss, wenn ein Programmteil sie an den nächsten weitergibt.

    Archiv ──KACHEL_ROH──> katalog.bereite_kachel_auf ──KACHEL──> Katalog (Parquet)
    Katalog ──> detektoren.bereite_vor ──DETEKTOR_EINGANG──> jeder Detektor ──DETEKTOR_ERGEBNIS──> Auswertung
    Auswertung ──FLAGS──> Katalog (flags.parquet) ──STERNE_BINAER──> Oberfläche (frontend/src/api.ts)

Geprüft wird beim Übergeben, nicht erst beim Benutzen: Ein falscher Wert hält dort an, wo er entsteht, statt als falscher Treffer in der
Karte zu landen. Der häufigste stille Fehler: Gaia-Nummern haben 19 Stellen, Kommazahlen nur 15–16 – als float wären sie unbemerkt falsch.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Callable

import numpy as np
import pandas as pd


class VertragsFehler(ValueError):
    """Eine Tabelle erfüllt ihren Vertrag nicht. Die Meldung nennt die Übergabe, die Spalte und ein Beispiel."""


@dataclass(frozen=True)
class Spalte:
    """art: 'nummer' (ganze Zahl, nie Kommazahl) | 'zahl' | 'ja_nein' | 'egal'. von/bis: erlaubter Bereich (Grenzen eingeschlossen)."""
    art: str = "zahl"
    von: float = -np.inf
    bis: float = np.inf
    leer: bool = True                 # dürfen Werte fehlen?


Regel = Callable[[pd.DataFrame], "str | None"]        # Rückgabe: None = erfüllt, sonst was nicht stimmt


@dataclass(frozen=True)
class Vertrag:
    name: str
    pflicht: dict[str, Spalte]                         # muss da sein
    wahlweise: dict[str, Spalte] = field(default_factory=dict)      # wenn da, dann so
    eindeutig: str | None = None                       # jeder Wert dieser Spalte höchstens einmal
    regeln: tuple[Regel, ...] = ()

    def pruefe(self, df: pd.DataFrame) -> pd.DataFrame:
        """Gibt die Tabelle unverändert zurück oder wirft VertragsFehler."""
        def fehler(text: str) -> VertragsFehler:
            return VertragsFehler(f"Übergabe „{self.name}“: {text}")

        fehlt = [s for s in self.pflicht if s not in df.columns]
        if fehlt:
            raise fehler(f"Spalten fehlen: {', '.join(fehlt)}")
        if not df.columns.is_unique:
            raise fehler(f"Spalten doppelt: {', '.join(sorted(set(df.columns[df.columns.duplicated()])))}")
        if df.empty:
            return df
        for name, s in {**self.pflicht, **{k: v for k, v in self.wahlweise.items() if k in df.columns}}.items():
            if grund := _spalte_verletzt(df[name], s):
                raise fehler(f"Spalte {name} {grund}")
        if self.eindeutig and (doppelt := df[self.eindeutig][df[self.eindeutig].duplicated()]).size:
            raise fehler(f"{self.eindeutig} {doppelt.iloc[0]} kommt mehrfach vor ({doppelt.size} Doppelte)")
        for regel in self.regeln:
            if grund := regel(df):
                raise fehler(grund)
        return df


def _spalte_verletzt(werte: pd.Series, s: Spalte) -> str | None:
    if s.art == "nummer" and not pd.api.types.is_integer_dtype(werte.dtype):
        return f"muss ganze Zahlen enthalten, ist aber {werte.dtype}"
    if s.art == "ja_nein" and not pd.api.types.is_bool_dtype(werte.dtype):
        return f"muss Ja/Nein enthalten, ist aber {werte.dtype}"
    leer = werte.isna()
    if not s.leer and leer.any():
        return f"hat {int(leer.sum())} leere Werte"
    if s.art in ("ja_nein", "egal") or (np.isinf(s.von) and np.isinf(s.bis) and s.art == "nummer"):
        return None
    if not pd.api.types.is_numeric_dtype(werte.dtype) and not leer.all():
        return f"muss Zahlen enthalten, ist aber {werte.dtype}"
    zahlen = werte[~leer].to_numpy(dtype=float)
    schlecht = ~((zahlen >= s.von) & (zahlen <= s.bis)) | np.isinf(zahlen)
    if schlecht.any():
        return f"enthält {zahlen[schlecht][0]:g} (erlaubt: {s.von:g} bis {s.bis:g}; {int(schlecht.sum())} Fälle)"
    return None


# ---------------------------------------------------------------- Regeln über mehrere Spalten
def _entfernung_geordnet(df: pd.DataFrame) -> str | None:
    if not {"distanz_lo", "distanz_hi"} <= set(df.columns):
        return None
    falsch = (df["distanz_lo"] > df["distanz_pc"] * (1 + 1e-9)) | (df["distanz_hi"] < df["distanz_pc"] * (1 - 1e-9))
    return f"distanz_lo ≤ distanz_pc ≤ distanz_hi gilt bei {int(falsch.sum())} Sternen nicht" if falsch.any() else None


def _ort_passt_zur_entfernung(df: pd.DataFrame) -> str | None:
    r = np.sqrt(sum(df[a].to_numpy(float) ** 2 for a in "xyz"))
    d = df["distanz_pc"].to_numpy(float)
    falsch = np.abs(r - d) > 1e-5 * d                  # x, y, z sind float32 (7 Stellen)
    return f"der Ort (x, y, z) passt bei {int(falsch.sum())} Sternen nicht zur Entfernung" if falsch.any() else None


# ---------------------------------------------------------------- Die Übergaben
_GAIA_NUMMER = Spalte("nummer", 1, 2**63 - 1, leer=False)
_HIMMEL = {"ra": Spalte(von=0, bis=360, leer=False), "dec": Spalte(von=-90, bis=90, leer=False),
           "l": Spalte(von=0, bis=360, leer=False), "b": Spalte(von=-90, bis=90, leer=False)}
_GEMESSEN = {"parallax": Spalte(), "parallax_error": Spalte(von=0), "pmra": Spalte(), "pmdec": Spalte(), "radial_velocity": Spalte(),
             "phot_g_mean_mag": Spalte(von=-2, bis=25), "bp_rp": Spalte(von=-10, bis=15)}
_ANTEIL = Spalte(von=0, bis=1)

KACHEL_ROH = Vertrag("Archiv → Aufbereitung", {"source_id": _GAIA_NUMMER, **_HIMMEL, **_GEMESSEN})

KACHEL = Vertrag(
    "Aufbereitung → Katalog",
    {"source_id": _GAIA_NUMMER, "schicht": Spalte("egal", leer=False), "distanz_pc": Spalte(von=1e-6, leer=False),
     "x": Spalte(leer=False), "y": Spalte(leer=False), "z": Spalte(leer=False), "zufall": Spalte(von=0, bis=1, leer=False)},
    {**_HIMMEL, **_GEMESSEN, "dr3_source_id": Spalte("nummer", 0), "distanz_lo": Spalte(von=0), "distanz_hi": Spalte(von=0),
     "vx": Spalte(), "vy": Spalte(), "vz": Spalte(), "abs_g": Spalte(), "fidelity": _ANTEIL, "r_gc_pc": Spalte(von=0), "v_tan_kms": Spalte(von=0),
     "parallaxe_nullpunkt": Spalte(von=-1, bis=1)},
    eindeutig="source_id", regeln=(_entfernung_geordnet, _ort_passt_zur_entfernung))

DETEKTOR_EINGANG = Vertrag(
    "Vorbereitung → Detektoren",
    {"source_id": Spalte("nummer", leer=False), "bp_rp": Spalte(), "abs_g": Spalte(), "distanz_pc": Spalte(von=0), "v_tan_kms": Spalte(von=0),
     "vx": Spalte(), "vy": Spalte(), "vz": Spalte(), "bp_rp0": Spalte(), "abs_g0": Spalte(), "staub_e": Spalte(von=0),
     "staub_e_sigma": Spalte(von=0), "ist_weisser_zwerg": Spalte("ja_nein", leer=False), "hr_z": Spalte()},
    {"parallax_error_echt": Spalte(von=0), "rv_fehlmessung": _ANTEIL}, eindeutig="source_id")

DETEKTOR_ERGEBNIS = Vertrag(
    "Detektor → Auswertung", {"source_id": Spalte("nummer", leer=False)},
    {**{s: _ANTEIL for s in ("p_wert_infrarot", "p_wert_ruwe", "p_wert_schnell", "p_wert_hr", "p_infrarot", "p_schnell", "p_hr", "p_hintergrund", "p_fremd",
                             "fdr_infrarot", "q_infrarot", "fdr_ruwe", "q_ruwe", "rv_fehlmessung")}},
    eindeutig="source_id")

ALLE_FLAGS = 63                        # vier Detektoren (1, 2, 4, 8) + „unzuverlässig“ (16) + „Infrarot, Herkunft offen“ (32)
FLAGS = Vertrag(
    "Auswertung → Katalog", {"source_id": Spalte("nummer", leer=False), "flags": Spalte("nummer", 0, ALLE_FLAGS, leer=False)},
    {"hr_z": Spalte(), "q_gesamt": _ANTEIL, "p_kombiniert": _ANTEIL, "anzahl_detektoren": Spalte(von=1, bis=4),
     **DETEKTOR_ERGEBNIS.wahlweise}, eindeutig="source_id")


def pruefe_ergebnis(tabelle: pd.DataFrame, eingang: pd.DataFrame) -> pd.DataFrame:
    """Ergebnis eines Detektors: erfüllt DETEKTOR_ERGEBNIS und enthält nur Sterne, die er bekommen hat."""
    if tabelle.empty:
        return tabelle
    DETEKTOR_ERGEBNIS.pruefe(tabelle)
    fremd = ~tabelle["source_id"].isin(eingang["source_id"])
    if fremd.any():
        raise VertragsFehler(f"Übergabe „{DETEKTOR_ERGEBNIS.name}“: Stern {tabelle['source_id'][fremd].iloc[0]} war nicht im Eingang")
    return tabelle


# Sterne für die Karte: Name -> Datentyp im Binärformat (webapp/binaer.py). Dieselbe Liste steht in frontend/src/api.ts (STERN_SPALTEN);
# tests/test_vertraege.py vergleicht beide. Die Online-Demo (webapp/statisch.py) liefert diese Spalten und weitere für die Infotafel.
STERNE_BINAER = {"id": "i8", **{s: "f4" for s in ("x", "y", "z", "vx", "vy", "vz", "bp_rp", "abs_g", "distanz_pc", "ruwe", "ir_farbe", "fidelity")},
                 "flags": "u1", "rv_bekannt": "u1", "planeten": "u1", "argus": "u1"}


def pruefe_sterne_binaer(spalten: dict[str, tuple[str, np.ndarray]]) -> dict[str, tuple[str, np.ndarray]]:
    """Alle Spalten da, richtiger Typ, alle gleich lang."""
    falsch = [n for n, typ in STERNE_BINAER.items() if n not in spalten or spalten[n][0] != typ]
    if falsch:
        raise VertragsFehler(f"Übergabe „Katalog → Oberfläche“: fehlt oder hat den falschen Typ: {', '.join(falsch)}")
    if len({len(w) for _, w in spalten.values()}) > 1:
        raise VertragsFehler("Übergabe „Katalog → Oberfläche“: Spalten sind verschieden lang")
    return spalten
