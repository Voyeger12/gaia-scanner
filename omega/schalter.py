"""Schalterprinzip (Forschungsplan 6.5 und 6.6): Jeder Mechanismus von Omega hat einen Schalter mit neutraler Stellung.

Neutral heißt: Das Ergebnis ist bitgleich mit Argus 1.0. So lässt sich jeder Gewinn genau einem Mechanismus zuordnen.

Regeln:
  - Ein Schalter kommt erst ins Register, wenn seine Stellungen programmiert sind (kein Platzhalter-Code).
  - Zu jedem Schalter gehört ein Test, der die neutrale Stellung gegen Argus 1.0 prüft (tests/test_omega_schalter.py
    bricht ab, wenn einer fehlt).
  - Eine unbekannte Stellung ist ein Fehler, keine stille Voreinstellung.
"""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class Schalter:
    name: str
    neutral: str
    stellungen: tuple[str, ...]
    wirkung: str
    ort: str                  # Modul, das ihn liest


REGISTER: dict[str, Schalter] = {s.name: s for s in (
    Schalter("messfehler_unbekannt", "wie_null", ("wie_null", "eigener_zustand"),
             "Unbekannter Messfehler: wie Argus 1.0 als 0 oder als eigener Zustand (NaN)", "omega/belege.py"),
    Schalter("messschaerfe_bei_eingriff", "festhalten", ("festhalten", "nachfuehren"),
             "Künstliche Anomalien: Messschärfe wie in Argus 1.0 festhalten oder über das Fehlermodell nachführen", "omega/herkunft.py"),
    Schalter("obergrenzen_2mass", "als_messung", ("als_messung", "keine_messung"),
             "2MASS-Gütezeichen U (nur Obergrenze): wie Argus 1.0 als Messwert oder als Lücke", "omega/belege.py"),
    Schalter("score", "S0", ("S0", "S1", "S2"),
             "Bewertung: S0 Argus 1.0, S1 negative Log-Likelihood, S2 Kettenregel über Paare", "omega/bewertung.py"),
)}


def stellung(konfig: dict | None, name: str) -> str:
    """Stellung eines Schalters aus einer Konfiguration; fehlt sie, gilt die neutrale."""
    if name not in REGISTER:
        raise KeyError(f"Unbekannter Schalter {name!r}")
    s = REGISTER[name]
    wert = (konfig or {}).get(name, s.neutral)
    if wert not in s.stellungen:
        raise ValueError(f"Schalter {name!r}: Stellung {wert!r} gibt es nicht ({s.stellungen})")
    return wert


def pruefe_konfiguration(konfig: dict) -> None:
    """Jeder Eintrag muss ein bekannter Schalter mit gültiger Stellung sein."""
    for name in konfig:
        stellung(konfig, name)


def neutral() -> dict[str, str]:
    return {n: s.neutral for n, s in REGISTER.items()}
