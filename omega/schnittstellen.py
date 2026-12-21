"""Verbindliche Schnittstellen von Omega (Forschungsplan Fassung 5, 2.8 bis 2.10). Ohne PyTorch, damit die CI sie prüft.

Omega-XS (omega/xs.py) und jede spätere Größe halten sich an diese Formen. Formen in Klammern: B Sterne, K Kanäle, S Plätze,
D Breite, G Glockenkurven je Kanal, H Ursachen, W Wege.

Neutralität: Jeder optionale Weg trägt über eine EIGENE Cross-Attention zum Zustand bei, sein Beitrag wird mit dem Gewicht des
Koordinators multipliziert und addiert. Ein Weg mit Gewicht null oder ausgeschaltetem Schalter ändert darum nichts, Bit für Bit.
Gemeinsame Attention über alle Tokens ginge nicht: Schon die Anwesenheit neuer Tokens verschiebt die Softmax-Gewichte aller anderen.
Zusätzliche Plätze (Hypothesen) gibt es nur bei eingeschaltetem Schalter, aus demselben Grund.
"""

from __future__ import annotations

from dataclasses import dataclass, field


@dataclass(frozen=True)
class Zustandslayout:
    """Ausgangshypothese (Plan 2.2); Anzahl und Aufgabe der Plätze sind Konfiguration, nicht Programm."""
    stern: int = 8
    beobachtung: int = 4
    hypothesen: int = 3
    steuerung: int = 1

    def plaetze(self, mit_hypothesen: bool) -> int:
        return self.stern + self.beobachtung + self.steuerung + (self.hypothesen if mit_hypothesen else 0)

    def bereich(self, name: str, mit_hypothesen: bool = True) -> slice:
        """Reihenfolge im Zustand: Stern, Beobachtung, Steuerung, Hypothesen (zuletzt, damit sie wegfallen können)."""
        start = {"stern": 0, "beobachtung": self.stern, "steuerung": self.stern + self.beobachtung,
                 "hypothesen": self.stern + self.beobachtung + self.steuerung}[name]
        laenge = {"stern": self.stern, "beobachtung": self.beobachtung, "steuerung": self.steuerung, "hypothesen": self.hypothesen}[name]
        if name == "hypothesen" and not mit_hypothesen:
            raise ValueError("Hypothesenplätze gibt es nur mit eingeschaltetem Schalter")
        return slice(start, start + laenge)


# Schalter von Omega: Name -> (neutral, Stellungen, Wirkung). Neutral heißt: wie die einfachste Form des Kerns.
SCHALTER: dict[str, tuple[str, tuple[str, ...], str]] = {
    "residuen": ("aus", ("aus", "an"), "Residuen der sichtbaren Belege gehen in den nächsten Schritt (Selbstkorrektur); die geprüfte Gruppe nie (6.1)"),
    "physik": ("aus", ("aus", "an"), "Physik-Pfad: abs_g = G − µ ohne freien Rest; bei sichtbarem G gibt die abs_g-Frage die Verteilung von µ (Entfernungsmodul des Katalogs)"),
    "beobachtungsmodell": ("aus", ("aus", "an"), "Bedingung (Release) als Eingabe der Vorhersage; Ziel L3"),
    "gedaechtnis": ("aus", ("aus", "an"), "Lesezugriff auf das versionierte Gedächtnis M (gespeichert als Belege, kodiert mit dem aktuellen Encoder)"),
    "hypothesen": ("aus", ("aus", "an"), "Hypothesenplätze und Bewertung der Ursachen; Ziel L5"),
    "spektrum": ("aus", ("aus", "an"), "Kanal-Encoder für das Spektrum"),
    "latent": ("aus", ("aus", "an"), "Ziel L4: verdecktes Spektrum im latenten Raum vorhersagen; nie Score (6.2)"),
    "anfragen": ("aus", ("aus", "an"), "Informationsbeschaffung: nicht abgefragte Kanäle anfordern, über das Datentor; Angefordertes wird dauerhaft Beleg"),
    "residuen_stabil": ("keine", ("keine", "gewicht", "begrenzt", "unterbrochen"),
                        "Stabilisierung der Residuen-Rückkopplung: keine (Referenz), lernbare Gewichtung je Kanal, begrenzte Transformation "
                        "3·tanh(r/3), Gradientenunterbrechung (Residuen aus der Vorhersage ohne Gradient)"),
    "koordination": ("fest", ("fest", "regel", "gelernt"), "Koordinator im Steuerplatz (2.8)"),
    "spur": ("aus", ("aus", "an"), "passive Aufzeichnung (2.9), bitgleich"),
    "operator": ("attention", ("attention", "mixer"), "Inhalt von F; Ergebnis aus R09 entscheidet"),
    "aktualisierung": ("interpolation", ("interpolation", "additiv", "postnorm", "gru"),
                       "Zustandsaktualisierung in F: gesteuerte Interpolation (Fundament ab 21.12.2026, Vergleich in xs_aktualisierung.py); "
                       "additiv = Referenz bis dahin; Post-Normalisierung und GRU-artig als Vergleich"),
}

# Wege des Koordinators. "belege" ist der Grundweg und immer offen; die anderen gehören zu einem Schalter.
WEGE: dict[str, str | None] = {"belege": None, "residuen": "residuen", "gedaechtnis": "gedaechtnis", "spektrum": "spektrum",
                               "hypothesen": "hypothesen", "anfragen": "anfragen"}

# Schnittstellen (2.10): Name -> (liest, schreibt, Form)
SCHNITTSTELLEN: dict[str, tuple[str, str, str]] = {
    "belege": ("Datentor", "Wert, Fehler, Zustand je Kanal", "Wert (B,K), Fehler (B,K; NaN = unbekannt), Zustand (B,K)"),
    "kanal_encoder": ("Belege einer Datenart", "Bausteine", "(B,K,D); Spektrum (B,1,D)"),
    "zustand": ("–", "Plätze nach Layout", "Z (B,S,D)"),
    "operator_f": ("Z, Bausteine, Wege", "neues Z", "(B,S,D) -> (B,S,D); Änderung durch Tor alpha je Platz begrenzt"),
    "vorhersage": ("Z, Bedingung", "Gauß-Mischung je bewertetem Kanal", "Gewicht, Mitte, Breite je (B,K_bewertet,G)"),
    "beobachtungsmodell": ("Beobachtungsplätze, Bedingung", "Vorhersage unter anderer Bedingung", "wie vorhersage"),
    "gedaechtnis": ("Anfrage aus Z", "Einträge, nur lesen, versioniert", "Belege M (E,K), kodiert (E,D), Version"),
    "hypothesen": ("Hypothesenplätze", "Bewertung je Ursache", "Logits (B,H)"),
    "koordinator": ("Steuerplatz nach dem Schritt", "Gewichte je Weg (nächster Schritt), Abschluss (dieser Schritt)", "Gewichte (B,W), Abschluss (B)"),
    "anfragen": ("Z", "Wahl eines Kanals; danach dauerhaft Beleg, Neuigkeit im Anfrageweg", "Punkte (B,K), Baustein (B,1,D)"),
    "spur": ("alles", "Aufzeichnung je Schritt", "Liste von Wörterbüchern; imaginierte Werte getrennt"),
    "bewertung": ("verdeckte Gruppe, Vorhersage", "S0, S1, S2", "omega/bewertung.py"),
}


# Modellwelt: einzige Felder, die als Eingabe in ein Netz dürfen. Alles andere (wahr_, umgebung_, prozess_, ursache_, spektrum_wahr)
# ist Wahrheit und nur für Ziele, Sonden und Bewertung da.
MODELLWELT_EINGABEN = ("m_dr4", "f_dr4", "m_dr3", "f_dr3", "spektrum")


@dataclass(frozen=True)
class Konfiguration:
    breite: int = 32
    koepfe: int = 4
    schritte: int = 4
    layout: Zustandslayout = field(default_factory=Zustandslayout)
    schalter: tuple[tuple[str, str], ...] = ()          # nur Abweichungen von neutral, als Paare (für Unveränderlichkeit)

    def __post_init__(self) -> None:
        for name, wert in self.schalter:
            if name not in SCHALTER:
                raise KeyError(f"Unbekannter Schalter {name!r}")
            if wert not in SCHALTER[name][1]:
                raise ValueError(f"Schalter {name!r}: Stellung {wert!r} gibt es nicht")
        if self.breite % self.koepfe:
            raise ValueError("Breite muss durch die Zahl der Köpfe teilbar sein")
        if self.schritte < 1:
            raise ValueError("Mindestens ein Schritt")

    def stellung(self, name: str) -> str:
        return dict(self.schalter).get(name, SCHALTER[name][0])

    def an(self, name: str) -> bool:
        return self.stellung(name) not in ("aus", "fest", "attention")

    def mit(self, **stellungen: str) -> Konfiguration:
        neu = dict(self.schalter) | stellungen
        return Konfiguration(self.breite, self.koepfe, self.schritte, self.layout, tuple(sorted(neu.items())))

    def offene_wege(self) -> list[str]:
        return [w for w, s in WEGE.items() if s is None or self.an(s)]


def neutral(breite: int = 32, schritte: int = 4) -> Konfiguration:
    return Konfiguration(breite=breite, schritte=schritte)
