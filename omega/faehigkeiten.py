"""Fähigkeitsprüfung F1 bis F9 (Forschungsplan, Abschnitt 4). ENTWURF: wird erst verbindlich, wenn Duncan und Lexy zugestimmt haben.

Jede Fähigkeit steht hier VOR dem ersten Omega-Training mit Aufgabe, stetigem Maß, Vergleichsverfahren und Datenrolle.
Messfunktionen gibt es nur, wo Argus 1.0 die Fähigkeit schon messbar macht (F1, F5, F7). Die übrigen bekommen ihr Programm, wenn
ihre Stufe beginnt (Plan 6.5: kein Platzhalter-Code); bis dahin ist ihre Beschreibung hier die Festlegung.

"Neue Fähigkeit" heißt es nur unter den vier Bedingungen aus Plan 11.3. Hauptskala für Trefferquoten ist die logarithmierte
Chance (Plan 11.2), Prozentpunkte stehen daneben.
"""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np

STATUS = "Entwurf vom 18.12.2026, nicht verbindlich"


@dataclass(frozen=True)
class Faehigkeit:
    nr: str
    name: str
    aufgabe: str              # wie die Prüfaufgabe entsteht
    mass: str                 # stetiges Maß
    vergleich: tuple[str, ...]  # wogegen gemessen wird
    daten: str                # Datenrolle
    ab: str                   # Stufe, ab der Omega sie können soll


FAEHIGKEITEN = (
    Faehigkeit("F1", "den einen falschen Messwert finden",
               "Aufgabe vertauscht (argus/pruefaufgaben.py): je Stern stammt ein bewerteter Wert von einem anderen Stern",
               "Anteil Platz 1 des vertauschten Merkmals unter den gemessenen; daneben mittlerer Kehrwert des Platzes",
               ("Zufall: Mittel von 1/(Zahl gemessener Merkmale)", "Argus 1.0: Rangfolge der Einzelverdeckung (S0)"),
               "Entwicklung (Grundsterne der Aufgabe), Eichung für Ränge", "Ω2"),
    Faehigkeit("F2", "gleiche Abweichung, verschiedene Ursache trennen",
               "Herkunftsgraph: gleicher W3/W4-Überschuss erzeugt durch Staubscheibe, Nachbarlicht (möglicher Nachbar) oder zu klein "
               "angegebenen Fehler; Ursache bekannt",
               "Log-Score der Wahrscheinlichkeiten über die drei Ursachen; daneben Trefferquote der wahrscheinlichsten",
               ("Zufall: log 3", "Entscheidungsbäume mit denselben Eingaben", "beste feste Regel aus Nachbarabstand und Versatz"),
               "Training für Lernen, Entwicklung für Prüfen", "Ω5"),
    Faehigkeit("F3", "die nächste lohnende Messung wählen",
               "Sterne mit allen angebotenen Messungen; einige werden versteckt, Omega wählt eine zum Aufdecken (Plan 6.4)",
               "gewonnene Information: Abnahme der negativen Log-Likelihood der verdeckten Prüfgröße nach dem Aufdecken",
               ("zufällige Wahl", "beste feste Reihenfolge über alle Sterne", "Argus 1.0: Wahl nach Breite der Vorhersage"),
               "Entwicklung", "Ω6"),
    Faehigkeit("F4", "denselben Stern unter anderen Bedingungen vorhersagen",
               "DR3/DR4-Paare: aus den DR4-Messungen die DR3-Messung desselben Sterns vorhersagen und umgekehrt",
               "mittlere Log-Likelihood der anderen Messung je Merkmal",
               ("einfache Fehlerfaltung: DR4-Wert mit DR3-Fehler verbreitert", "Argus 1.0 mit DR3-Eingaben"),
               "Paare aus Training (lernen) und Entwicklung (prüfen)", "Ω3"),
    Faehigkeit("F5", "zwei kleine Abweichungen gemeinsam erkennen",
               "Herkunftsgraph: zwei Merkmale je höchstens 2 σ verschoben, aber gegen ihren üblichen Zusammenhang (zum Beispiel W1 heller, "
               "W2 schwächer); daneben Fälle mit gemeinsamem Rauschen, die nicht melden sollen",
               "ROC-Fläche gegen unveränderte Sterne; daneben Treffer bei gleicher Meldequote",
               ("Argus 1.0 Einzelbetrachtung (S0)", "Kettenregel aus den 1.0-Netzen (S2)"),
               "Entwicklung, Eichung für Grenzen", "Ω2"),
    Faehigkeit("F6", "eigene Wissensgrenzen kennen",
               "eine Population (Weiße Zwerge oder Riesen) beim Lernen weglassen, danach dort prüfen",
               "Zusammenhang von Fehler und angegebener Sicherheit: Kalibrierung der Randwahrscheinlichkeiten in der weggelassenen Population",
               ("Argus 1.0: Uneinigkeit der beiden Netze", "Modell mit Population (obere Referenz)"),
               "Training ohne die Population, Entwicklung zum Prüfen", "Ω2"),
    Faehigkeit("F7", "zu schwache Sterne ohne Umweg erkennen",
               "Verdunkelung um 0,2, 0,5 und 1 mag mit stimmiger Messschärfe (Herkunftsgraph, Fehlermodelle nachgeführt)",
               "Trefferquote der Frage Licht und der Aufgabe insgesamt bei 0,1 % Meldequote; Hauptskala logarithmierte Chance",
               ("Argus 1.0 bei stimmiger Messschärfe", "Argus 1.0 bei festgehaltener Messschärfe (zeigt den Umweg)"),
               "Entwicklung (Grundsterne), Eichung für Grenzen", "Ω3"),
    Faehigkeit("F8", "eine Datenart aus einer anderen vorhersagen",
               "BP/RP-Spektrum verdecken und aus Photometrie und Astrometrie vorhersagen (Spektren-Pilot, Plan 16)",
               "mittlere Log-Likelihood der Spektralkoeffizienten",
               ("Mittel der Sterne gleicher Farbe und Helligkeit", "lineare Regression auf die Photometrie"),
               "Pilotpopulation aus Training und Entwicklung", "Ω4"),
    Faehigkeit("F9", "begründet weiterarbeiten, nachfragen oder abschließen",
               "Schleife mit variabler Schrittzahl gegen dieselbe Schleife mit fester Schrittzahl bei gleichem Gesamtaufwand",
               "Güte (Hauptmaß aus E0) über dem gemessenen Aufwand; dazu Fehlerquote unter den vorzeitig abgeschlossenen Sternen",
               ("feste Schrittzahl gleichen Aufwands", "Argus 1.0: festes 5-%-Tor (mehrstufiges Verfahren)"),
               "Entwicklung", "Ω6"),
)


def f1_platz(auffaellig: np.ndarray, vertauscht: np.ndarray) -> dict[str, float]:
    """F1. auffaellig: Sterne x bewertete Merkmale, größer = auffälliger, NaN = nicht gemessen; vertauscht: Spalte des falschen Werts.

    Platz 1 = das auffälligste gemessene Merkmal. Gleichstände zählen zugunsten des Zufalls (der vertauschte Wert steht hinter allen
    gleich auffälligen)."""
    n = len(auffaellig)
    zeilen = np.arange(n)
    gemessen = np.isfinite(auffaellig)
    if not gemessen[zeilen, vertauscht].all():
        raise ValueError("Der vertauschte Wert muss gemessen sein")
    ziel = auffaellig[zeilen, vertauscht]
    platz = (np.where(gemessen, auffaellig, -np.inf) >= ziel[:, None]).sum(1)      # zählt sich selbst mit
    zahl = gemessen.sum(1)
    return {"platz1": float((platz == 1).mean()), "kehrwert": float((1 / platz).mean()), "zufall_platz1": float((1 / zahl).mean()),
            "zufall_kehrwert": float(np.mean([np.mean(1 / np.arange(1, k + 1)) for k in zahl])), "sterne": n}


def logit(p: np.ndarray | float) -> np.ndarray:
    """Logarithmierte Chance, Hauptskala für Trefferquoten (Plan 11.2)."""
    q = np.clip(np.asarray(p, float), 1e-6, 1 - 1e-6)
    return np.log(q / (1 - q))
