"""Erklärende Texte zu Objekttypen, Detektoren und Katalog-Codes (reine Daten, zweisprachig).

SIMBAD verwendet Kurzcodes wie 'PM*' oder 'BY*'. Die vollständige Liste:
https://simbad.cds.unistra.fr/guide/otypes.htx
Unbekannte Codes werden einfach unverändert angezeigt. Die Sprache wählt scanner.sprache.
"""

from . import sprache


def _z(de: str, en: str) -> dict:
    return {"de": de, "en": en}


OBJEKTTYPEN = {
    "*": _z("Stern", "star"),
    "**": _z("Doppel- oder Mehrfachstern", "double or multiple star"),
    "PM*": _z("Stern mit hoher Eigenbewegung", "high proper-motion star"),
    "HV*": _z("Schnellläufer-Stern", "high-velocity star"),
    "LM*": _z("massearmer Stern (Roter Zwerg)", "low-mass star (red dwarf)"),
    "BD*": _z("Brauner Zwerg", "brown dwarf"),
    "WD*": _z("Weißer Zwerg", "white dwarf"),
    "RG*": _z("Roter Riese", "red giant"),
    "HB*": _z("Horizontalaststern", "horizontal-branch star"),
    "SB*": _z("spektroskopischer Doppelstern", "spectroscopic binary"),
    "EB*": _z("Bedeckungsveränderlicher Doppelstern", "eclipsing binary"),
    "V*": _z("veränderlicher Stern", "variable star"),
    "Er*": _z("eruptiver veränderlicher Stern", "eruptive variable"),
    "Fl*": _z("Flare-Stern (Strahlungsausbrüche)", "flare star"),
    "BY*": _z("BY-Draconis-Veränderlicher (Sternflecken)", "BY Draconis variable (starspots)"),
    "RS*": _z("RS-Canum-Venaticorum-Veränderlicher", "RS Canum Venaticorum variable"),
    "Ro*": _z("rotationsveränderlicher Stern", "rotational variable"),
    "Em*": _z("Stern mit Emissionslinien", "emission-line star"),
    "YSO": _z("junges stellares Objekt", "young stellar object"),
    "TT*": _z("T-Tauri-Stern (sehr junger Stern)", "T Tauri star (very young)"),
    "Y*O": _z("junges stellares Objekt", "young stellar object"),
    "dS*": _z("Delta-Scuti-Veränderlicher", "Delta Scuti variable"),
    "gD*": _z("Gamma-Doradus-Veränderlicher", "Gamma Doradus variable"),
    "a2*": _z("Alpha²-CVn-Veränderlicher", "Alpha² CVn variable"),
    "RR*": _z("RR-Lyrae-Veränderlicher", "RR Lyrae variable"),
    "Ce*": _z("Cepheide", "Cepheid"),
    "PN": _z("Planetarischer Nebel", "planetary nebula"),
    "OpC": _z("Offener Sternhaufen", "open cluster"),
    "MGr": _z("Bewegungsgruppe", "moving group"),
    "Pl": _z("Exoplanet", "exoplanet"),
    "G": _z("Galaxie", "galaxy"),
    "IR": _z("Infrarotquelle", "infrared source"),
}

# Für jeden Detektor: was er bedeutet und die WAHRSCHEINLICHSTE natürliche Erklärung.
# Wird in der Web-App bei jedem Treffer angezeigt, damit nichts übertrieben wird.
DETEKTOR_INFO = {
    "infrarot_ueberschuss": {
        "titel": _z("Infrarot-Überschuss", "Infrared excess"),
        "bedeutung": _z("Leuchtet bei 12/22 µm (WISE W3/W4) deutlich stärker als Sterne gleicher Farbe. "
                        "So würde auch die Abwärme einer Dyson-Sphäre aussehen.",
                        "Shines clearly brighter at 12/22 µm (WISE W3/W4) than stars of the same colour. "
                        "This is also what the waste heat of a Dyson sphere would look like."),
        "natuerlich": _z("Meist eine Staub- oder Trümmerscheibe, ein junger Stern oder eine "
                         "Hintergrundgalaxie im selben WISE-Bildpunkt (WISE ist unscharf, 6–12″).",
                         "Usually a dust or debris disc, a young star or a background galaxy "
                         "in the same WISE pixel (WISE is blurry, 6–12″)."),
    },
    "infrarot_offen": {
        "titel": _z("Infrarot, Herkunft offen", "Infrared, origin open"),
        "bedeutung": _z("Der Überschuss bei 12/22 µm ist klar gemessen. Offen ist, ob er vom Stern kommt oder von einer Quelle im selben "
                        "unscharfen Bildpunkt. Entscheiden kann das nur ein schärferes Bild.",
                        "The excess at 12/22 µm is clearly measured. It is open whether it comes from the star or from a source in the same "
                        "blurry pixel. Only a sharper image can decide this."),
        "natuerlich": _z("Meist eine Galaxie, ein Nebel oder ein Nachbarstern im selben WISE-Bildpunkt; ein Teil sind echte Staubscheiben.",
                         "Usually a galaxy, a nebula or a neighbouring star in the same WISE pixel; some are real dust discs."),
    },
    "unsichtbare_begleiter": {
        "titel": _z("Unsichtbarer Begleiter (RUWE)", "Invisible companion (RUWE)"),
        "bedeutung": _z("Die Position 'wackelt' stärker als bei einem Einzelstern (RUWE > Schwelle), der Stern ist aber "
                        "nicht heller als ein Einzelstern seiner Farbe – der Begleiter leuchtet also kaum mit. Auch Sterne, deren "
                        "Spektrum regelmäßig hin- und herpendelt, zählen dazu.",
                        "The position 'wobbles' more than for a single star (RUWE > threshold), yet the star is no "
                        "brighter than a single star of its colour – so the companion contributes little light. Stars whose "
                        "spectrum shifts back and forth periodically are included as well."),
        "natuerlich": _z("Meist ein lichtschwacher Stern (roter Zwerg) oder Weißer Zwerg als Begleiter, seltener ein "
                         "Brauner Zwerg oder großer Planet. Auch Messstörungen durch nahe helle Nachbarn sind möglich.",
                         "Usually a faint star (red dwarf) or white dwarf as companion, less often a brown dwarf or "
                         "giant planet. Measurement disturbances by bright neighbours are also possible."),
    },
    "schnelllaeufer": {
        "titel": _z("Schnellläufer", "High-velocity star"),
        "bedeutung": _z("Ungewöhnlich hohe Geschwindigkeit gegenüber den Sternen in unserer Umgebung.",
                        "Unusually high velocity relative to the stars around us."),
        "natuerlich": _z("Meist ein alter Stern aus dem Halo der Milchstraße; selten ein durch eine "
                         "Supernova aus einem Doppelsystem geschleuderter Stern.",
                         "Usually an old star from the Milky Way's halo; rarely a star ejected "
                         "from a binary by a supernova."),
    },
    "hr_sonderlinge": {
        "titel": _z("HR-Diagramm-Sonderling", "HR-diagram outlier"),
        "bedeutung": _z("Steht im Farben-Helligkeits-Diagramm (fast) allein – kaum ein Stern hat dieselbe Farbe und Helligkeit.",
                        "Stands (almost) alone in the colour–magnitude diagram – hardly any star has the same colour and brightness."),
        "natuerlich": _z("'Zu lichtschwach': metallarmer Unterzwerg oder fehlerhafte Parallaxe. "
                         "'Zu hell': unaufgelöster Doppelstern oder junger, noch nicht fertiger Stern.",
                         "'Too faint': metal-poor subdwarf or a wrong parallax. "
                         "'Too bright': unresolved binary or a young, still contracting star."),
    },
}


def detektor_info(name: str) -> dict:
    """Titel, Bedeutung und natürliche Erklärung eines Detektors in der aktuellen Sprache."""
    return {k: sprache.text(v) for k, v in DETEKTOR_INFO[name].items()}


def objekttyp_text(code: str | None) -> str | None:
    """'PM*' -> 'Stern mit hoher Eigenbewegung'; unbekannte Codes bleiben stehen."""
    if not code:
        return None
    return sprache.text(OBJEKTTYPEN[code]) if code in OBJEKTTYPEN else code


# Status eines TESS-Kandidaten (Spalte tfopwg_disp im NASA Exoplanet Archive)
TOI_STATUS = {
    "PC": _z("Planetenkandidat (noch nicht bestätigt)", "planet candidate (not yet confirmed)"),
    "APC": _z("mehrdeutiger Planetenkandidat", "ambiguous planet candidate"),
    "CP": _z("bestätigter Planet", "confirmed planet"),
    "KP": _z("bereits bekannter Planet", "previously known planet"),
    "FP": _z("kein Planet (False Positive, z. B. Doppelstern)", "not a planet (false positive, e.g. a binary)"),
    "FA": _z("Fehlalarm (Messartefakt)", "false alarm (measurement artefact)"),
}


def toi_status_text(code: str) -> str:
    return sprache.text(TOI_STATUS[code]) if code in TOI_STATUS else (code or sprache.text(_z("unbekannt", "unknown")))


# Art der Doppelstern-Lösung in Gaia DR3 (Spalte nss_solution_type der Tabelle nss_two_body_orbit)
NSS_TYPEN = {
    "Orbital": _z("Astrometrische Bahn – Gaia sieht den Stern um den gemeinsamen Schwerpunkt kreisen",
                  "Astrometric orbit – Gaia sees the star circling the common centre of mass"),
    "OrbitalAlternative": _z("Astrometrische Bahn (alternative Lösung)", "Astrometric orbit (alternative solution)"),
    "OrbitalAlternativeValidated": _z("Astrometrische Bahn (alternative Lösung, geprüft)", "Astrometric orbit (alternative solution, validated)"),
    "OrbitalTargetedSearch": _z("Astrometrische Bahn aus gezielter Suche (z. B. nach Braunen Zwergen, Planeten)",
                                "Astrometric orbit from a targeted search (e.g. for brown dwarfs, planets)"),
    "OrbitalTargetedSearchValidated": _z("Astrometrische Bahn aus gezielter Suche (geprüft)", "Astrometric orbit from a targeted search (validated)"),
    "AstroSpectroSB1": _z("Astrometrische und spektroskopische Bahn zugleich", "Combined astrometric and spectroscopic orbit"),
    "SB1": _z("Spektroskopisch: die Radialgeschwindigkeit schwankt periodisch (ein Stern sichtbar)",
              "Spectroscopic: the radial velocity varies periodically (one star visible)"),
    "SB1C": _z("Spektroskopisch, Kreisbahn (ein Stern sichtbar)", "Spectroscopic, circular orbit (one star visible)"),
    "SB2": _z("Spektroskopisch: beide Sterne im Spektrum sichtbar", "Spectroscopic: both stars visible in the spectrum"),
    "SB2C": _z("Spektroskopisch, Kreisbahn (beide Sterne sichtbar)", "Spectroscopic, circular orbit (both stars visible)"),
    "EclipsingBinary": _z("Bedeckungsveränderlicher: die Sterne verdecken sich gegenseitig", "Eclipsing binary: the stars eclipse each other"),
    "EclipsingSpectro": _z("Bedeckungsveränderlicher mit spektroskopischer Bahn", "Eclipsing binary with spectroscopic orbit"),
}


def nss_typ_text(code) -> str:
    return sprache.text(NSS_TYPEN[str(code)]) if str(code) in NSS_TYPEN else str(code)
