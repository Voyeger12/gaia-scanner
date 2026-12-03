"""Übersetzung der SIMBAD-Objekttypen in verständliches Deutsch (reine Daten).

SIMBAD verwendet Kurzcodes wie 'PM*' oder 'BY*'. Die vollständige Liste:
https://simbad.cds.unistra.fr/guide/otypes.htx
Unbekannte Codes werden einfach unverändert angezeigt.
"""

OBJEKTTYPEN = {
    "*": "Stern",
    "**": "Doppel- oder Mehrfachstern",
    "PM*": "Stern mit hoher Eigenbewegung",
    "HV*": "Schnellläufer-Stern",
    "LM*": "massearmer Stern (Roter Zwerg)",
    "BD*": "Brauner Zwerg",
    "WD*": "Weißer Zwerg",
    "RG*": "Roter Riese",
    "HB*": "Horizontalaststern",
    "SB*": "spektroskopischer Doppelstern",
    "EB*": "Bedeckungsveränderlicher Doppelstern",
    "V*": "veränderlicher Stern",
    "Er*": "eruptiver veränderlicher Stern",
    "Fl*": "Flare-Stern (Strahlungsausbrüche)",
    "BY*": "BY-Draconis-Veränderlicher (Sternflecken)",
    "RS*": "RS-Canum-Venaticorum-Veränderlicher",
    "Ro*": "rotationsveränderlicher Stern",
    "Em*": "Stern mit Emissionslinien",
    "YSO": "junges stellares Objekt",
    "TT*": "T-Tauri-Stern (sehr junger Stern)",
    "Y*O": "junges stellares Objekt",
    "dS*": "Delta-Scuti-Veränderlicher",
    "gD*": "Gamma-Doradus-Veränderlicher",
    "a2*": "Alpha²-CVn-Veränderlicher",
    "RR*": "RR-Lyrae-Veränderlicher",
    "Ce*": "Cepheide",
    "PN": "Planetarischer Nebel",
    "OpC": "Offener Sternhaufen",
    "MGr": "Bewegungsgruppe",
    "Pl": "Exoplanet",
    "G": "Galaxie",
    "IR": "Infrarotquelle",
}

# Für jeden Detektor: was er bedeutet und die WAHRSCHEINLICHSTE natürliche Erklärung.
# Wird in der Web-App bei jedem Treffer angezeigt, damit nichts übertrieben wird.
DETEKTOR_INFO = {
    "infrarot_ueberschuss": {
        "titel": "Infrarot-Überschuss",
        "bedeutung": "Leuchtet bei 12/22 µm (WISE W3/W4) deutlich stärker als Sterne gleicher Farbe. "
                     "So würde auch die Abwärme einer Dyson-Sphäre aussehen.",
        "natuerlich": "Meist eine Staub- oder Trümmerscheibe, ein junger Stern oder eine "
                      "Hintergrundgalaxie im selben WISE-Bildpunkt (WISE ist unscharf, 6–12″).",
    },
    "unsichtbare_begleiter": {
        "titel": "Unsichtbarer Begleiter (RUWE)",
        "bedeutung": "Die Position 'wackelt' stärker als bei einem Einzelstern (RUWE > Schwelle).",
        "natuerlich": "Fast immer ein Doppelstern, seltener ein Brauner Zwerg oder großer Planet. "
                      "Auch Messstörungen durch nahe helle Nachbarn sind möglich.",
    },
    "schnelllaeufer": {
        "titel": "Schnellläufer",
        "bedeutung": "Ungewöhnlich hohe Geschwindigkeit quer zur Sichtlinie.",
        "natuerlich": "Meist ein alter Stern aus dem Halo der Milchstraße; selten ein durch eine "
                      "Supernova aus einem Doppelsystem geschleuderter Stern.",
    },
    "hr_sonderlinge": {
        "titel": "HR-Diagramm-Sonderling",
        "bedeutung": "Für seine Farbe viel zu hell oder zu lichtschwach.",
        "natuerlich": "'Zu lichtschwach': metallarmer Unterzwerg oder fehlerhafte Parallaxe. "
                      "'Zu hell': unaufgelöster Doppelstern oder junger, noch nicht fertiger Stern.",
    },
}


def objekttyp_text(code: str | None) -> str | None:
    """'PM*' -> 'Stern mit hoher Eigenbewegung'; unbekannte Codes bleiben stehen."""
    if not code:
        return None
    return OBJEKTTYPEN.get(code, code)


# Status eines TESS-Kandidaten (Spalte tfopwg_disp im NASA Exoplanet Archive)
TOI_STATUS = {
    "PC": "Planetenkandidat (noch nicht bestätigt)",
    "APC": "mehrdeutiger Planetenkandidat",
    "CP": "bestätigter Planet",
    "KP": "bereits bekannter Planet",
    "FP": "kein Planet (False Positive, z. B. Doppelstern)",
    "FA": "Fehlalarm (Messartefakt)",
}


# Art der Doppelstern-Lösung in Gaia DR3 (Spalte nss_solution_type der Tabelle nss_two_body_orbit)
NSS_TYPEN = {
    "Orbital": "Astrometrische Bahn – Gaia sieht den Stern um den gemeinsamen Schwerpunkt kreisen",
    "OrbitalAlternative": "Astrometrische Bahn (alternative Lösung)",
    "OrbitalAlternativeValidated": "Astrometrische Bahn (alternative Lösung, geprüft)",
    "OrbitalTargetedSearch": "Astrometrische Bahn aus gezielter Suche (z. B. nach Braunen Zwergen, Planeten)",
    "OrbitalTargetedSearchValidated": "Astrometrische Bahn aus gezielter Suche (geprüft)",
    "AstroSpectroSB1": "Astrometrische und spektroskopische Bahn zugleich",
    "SB1": "Spektroskopisch: die Radialgeschwindigkeit schwankt periodisch (ein Stern sichtbar)",
    "SB1C": "Spektroskopisch, Kreisbahn (ein Stern sichtbar)",
    "SB2": "Spektroskopisch: beide Sterne im Spektrum sichtbar",
    "SB2C": "Spektroskopisch, Kreisbahn (beide Sterne sichtbar)",
    "EclipsingBinary": "Bedeckungsveränderlicher: die Sterne verdecken sich gegenseitig",
    "EclipsingSpectro": "Bedeckungsveränderlicher mit spektroskopischer Bahn",
}
