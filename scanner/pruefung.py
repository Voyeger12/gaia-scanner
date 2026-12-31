"""Automatische Prüfung von Kandidaten (reine Logik, kein Netzwerk).

Jeder Treffer – vor allem Infrarot-Überschuss – hat meist eine natürliche Erklärung
oder ist ein Messartefakt. Diese Prüfungen klopfen die häufigsten Ursachen ab:

  Art "artefakt"   : Die Messung selbst ist zweifelhaft (Verwechslung, Galaxie, schwaches Signal …)
  Art "natuerlich" : Der Stern ist echt auffällig, aber aus bekanntem Grund (junger Stern, Staub …)
  Art "info"       : Hinweis, der die Einordnung erleichtert, aber nichts entscheidet

Jede Prüfung liefert eine Stufe:  ok | hinweis | warnung | unbekannt (konnte nicht prüfen)
Die Daten dafür holt archiv.py (lade_pruef_infos, frage_sesame) – hier wird nur bewertet.

Texte sind zweisprachig ({"de": …, "en": …}) und werden so gespeichert; lokalisiere() wählt beim
Anzeigen die Sprache der Anfrage. So wechseln auch früher gespeicherte Prüfungen die Sprache.
"""

from __future__ import annotations

import math

from . import sprache


def _z(de: str, en: str) -> dict:
    return {"de": de, "en": en}


# SIMBAD-Objekttypen, die Infrarot-Überschuss von sich aus erklären
# (Typenliste: https://simbad.cds.unistra.fr/guide/otypes.htx)
NATUERLICHE_IR_TYPEN = {
    "YSO": _z("junges stellares Objekt – Staubscheibe aus der Entstehung", "young stellar object – dust disc left from its formation"),
    "Y*O": _z("junges stellares Objekt – Staubscheibe aus der Entstehung", "young stellar object – dust disc left from its formation"),
    "Y*?": _z("möglicherweise junges Objekt – Staubscheibe wahrscheinlich", "possibly young object – dust disc likely"),
    "TT*": _z("T-Tauri-Stern – sehr jung, mit Staubscheibe", "T Tauri star – very young, with a dust disc"),
    "TT?": _z("möglicher T-Tauri-Stern", "possible T Tauri star"),
    "Or*": _z("Orion-Veränderlicher – sehr jung, eingebettet in Gas und Staub", "Orion variable – very young, embedded in gas and dust"),
    "FU*": _z("FU-Orionis-Stern – junger Stern mit Akkretionsausbruch", "FU Orionis star – young star with an accretion outburst"),
    "Ae*": _z("Herbig-Ae/Be-Stern – junger Stern mit Scheibe", "Herbig Ae/Be star – young star with a disc"),
    "Ae?": _z("möglicher Herbig-Ae/Be-Stern", "possible Herbig Ae/Be star"),
    "Be*": _z("Be-Stern – Gasscheibe strahlt im Infrarot", "Be star – gas disc radiates in the infrared"),
    "Em*": _z("Emissionslinienstern – oft mit Hülle oder Scheibe", "emission-line star – often with an envelope or disc"),
    "pA*": _z("Post-AGB-Stern – stößt gerade Staub ab", "post-AGB star – currently shedding dust"),
    "AB*": _z("AGB-Stern – produziert selbst viel Staub", "AGB star – produces a lot of dust itself"),
    "AB?": _z("möglicher AGB-Stern", "possible AGB star"),
    "C*": _z("Kohlenstoffstern – staubreiche Hülle", "carbon star – dusty envelope"),
    "S*": _z("S-Stern – Spätstadium mit Staub", "S star – late stage with dust"),
    "Mi*": _z("Mira-Veränderlicher – pulsierender Riese mit Staubhülle", "Mira variable – pulsating giant with a dust shell"),
    "OH*": _z("OH/IR-Stern – dicke Staubhülle", "OH/IR star – thick dust shell"),
    "LP*": _z("langperiodisch Veränderlicher – oft staubige Hülle", "long-period variable – often a dusty envelope"),
    "PN": _z("Planetarischer Nebel", "planetary nebula"),
    "HII": _z("HII-Region (Gaswolke)", "HII region (gas cloud)"),
    "IR": _z("als Infrarotquelle katalogisiert", "catalogued as an infrared source"),
    "G": _z("Galaxie (Hintergrund)", "galaxy (background)"), "GiG": _z("Galaxie in Gruppe", "galaxy in a group"),
    "GiC": _z("Galaxie in Haufen", "galaxy in a cluster"), "AGN": _z("aktiver Galaxienkern", "active galactic nucleus"),
    "QSO": _z("Quasar", "quasar"), "Sy1": _z("Seyfert-Galaxie", "Seyfert galaxy"), "Sy2": _z("Seyfert-Galaxie", "Seyfert galaxy"),
    "LIN": _z("LINER-Galaxie", "LINER galaxy"), "BLL": _z("BL-Lac-Objekt", "BL Lac object"), "rG": _z("Radiogalaxie", "radio galaxy"),
    "IG": _z("wechselwirkende Galaxien", "interacting galaxies"),
}
# Davon sind diese eigentlich KEINE Sterne -> Artefakt (falsch zugeordnet), nicht "natürlicher Stern"
NICHT_STERNE = {"G", "GiG", "GiC", "AGN", "QSO", "Sy1", "Sy2", "LIN", "BLL", "rG", "IG", "HII", "PN"}

TITEL = {
    "ebene": _z("Lage zur Milchstraßen-Ebene", "Position relative to the Galactic plane"),
    "entwicklung": _z("Entwicklungsstand", "Evolutionary stage"),
    "doppelstern": _z("Doppelstern", "Binarity"),
    "wise_qualitaet": _z("WISE-Messqualität", "WISE photometric quality"),
    "vertrauen": _z("Messung glaubwürdig?", "Measurement plausible?"),
    "ks_gegenprobe": _z("2MASS-Gegenprobe (Ks − W3)", "2MASS cross-check (Ks − W3)"),
    "simbad": _z("Bekannt in SIMBAD?", "Known in SIMBAD?"),
    "wise_ausgedehnt": _z("WISE-Quelle punktförmig?", "WISE source point-like?"),
    "wise_zuordnung": _z("WISE eindeutig zugeordnet?", "WISE match unique?"),
    "wise_signal": _z("Infrarot-Signal stark genug?", "Infrared signal strong enough?"),
    "nachbarn": _z("Helle Nachbarn im WISE-Bild?", "Bright neighbours in the WISE image?"),
    "gaia_klasse": _z("Gaia: wirklich ein Stern?", "Gaia: really a star?"),
    "variabel": _z("Veränderlich?", "Variable?"),
}


def _check(id_: str, art: str, stufe: str, text: dict) -> dict:
    return {"id": id_, "titel": TITEL[id_], "art": art, "stufe": stufe, "text": text}


# ---------------------------------------------------------------- Prüfungen ohne Internet
def lokale_pruefungen(w: dict, k: dict) -> list[dict]:
    """w = gespeicherte Werte des Sterns (Momentaufnahme), k = Abschnitt [pruefung]."""
    ergebnis = []
    b = w.get("b")
    if b is None:
        ergebnis.append(_check("ebene", "info", "unbekannt", _z("Galaktische Breite unbekannt.", "Galactic latitude unknown.")))
    elif abs(b) < k["ebene_b_grad"]:
        ergebnis.append(_check("ebene", "artefakt", "hinweis", _z(
            f"|b| = {abs(b):.1f}° – dichte Milchstraßen-Ebene: mehr Hintergrundquellen und Staub, "
            "Verwechslungen im unscharfen WISE-Bild sind wahrscheinlicher.",
            f"|b| = {abs(b):.1f}° – crowded Galactic plane: more background sources and dust, "
            "confusion in the blurry WISE image is more likely.")))
    else:
        ergebnis.append(_check("ebene", "artefakt", "ok", _z(f"|b| = {abs(b):.1f}° – außerhalb der dichten Ebene.",
                                                             f"|b| = {abs(b):.1f}° – outside the crowded plane.")))

    hr_z, haupt = w.get("hr_z"), w.get("auf_hauptreihe")
    if hr_z is not None and hr_z < -1.5:
        ergebnis.append(_check("entwicklung", "natuerlich", "hinweis", _z(
            f"Liegt {abs(hr_z):.1f} σ ÜBER der Hauptreihe – könnte ein junger, noch kontrahierender Stern sein "
            "(die haben oft Staubscheiben) oder ein Doppelstern.",
            f"Lies {abs(hr_z):.1f} σ ABOVE the main sequence – could be a young, still contracting star "
            "(these often have dust discs) or a binary.")))
    elif haupt is False:
        ergebnis.append(_check("entwicklung", "natuerlich", "hinweis", _z(
            "Nicht auf der Hauptreihe (Riese oder Weißer Zwerg). Späte Riesen erzeugen oft selbst Staub; "
            "bei Weißen Zwergen deuten Infrarot-Überschüsse auf Trümmerscheiben.",
            "Not on the main sequence (giant or white dwarf). Evolved giants often produce dust themselves; "
            "for white dwarfs an infrared excess points to debris discs.")))
    else:
        ergebnis.append(_check("entwicklung", "natuerlich", "ok", _z(
            "Normaler Hauptreihenstern – hier ist ein Infrarot-Überschuss am ungewöhnlichsten.",
            "Normal main-sequence star – this is where an infrared excess is most unusual.")))

    ruwe = w.get("ruwe")
    if ruwe is not None and ruwe > 1.4:
        ergebnis.append(_check("doppelstern", "natuerlich", "hinweis", _z(
            f"RUWE = {ruwe:.2f}: wahrscheinlich ein Doppelstern. Ein kühler Begleiter kann einen Teil des Infrarot-Lichts liefern.",
            f"RUWE = {ruwe:.2f}: probably a binary. A cool companion can supply part of the infrared light.")))
    elif ruwe is not None:
        ergebnis.append(_check("doppelstern", "natuerlich", "ok", _z(f"RUWE = {ruwe:.2f}: kein Hinweis auf einen Begleiter.",
                                                                     f"RUWE = {ruwe:.2f}: no sign of a companion.")))

    qual = w.get("ph_qual")
    if isinstance(qual, str) and len(qual) == 4:
        w3, w4 = qual[2], qual[3]
        if "B" in (w3, w4) and "A" not in (w3, w4):
            ergebnis.append(_check("wise_qualitaet", "artefakt", "hinweis", _z(
                f"Qualität W3/W4 = {w3}/{w4} (B = Signal/Rauschen nur 3–10) – Messung eher unsicher.",
                f"Quality W3/W4 = {w3}/{w4} (B = signal-to-noise only 3–10) – measurement rather uncertain.")))
        else:
            ergebnis.append(_check("wise_qualitaet", "artefakt", "ok", _z(f"Qualität W3/W4 = {w3}/{w4}.", f"Quality W3/W4 = {w3}/{w4}.")))
    ergebnis.append(pruefe_ks_gegenprobe(w, k))
    vertrauen = w.get("fidelity")
    if vertrauen is not None and "min_vertrauen" in k:
        if vertrauen < float(k["min_vertrauen"]):
            ergebnis.append(_check("vertrauen", "artefakt", "warnung", _z(
                f"Vertrauenswert {vertrauen:.2f} (Rybizki et al. 2022): Parallaxe vermutlich falsch – "
                "der Stern ist wahrscheinlich nicht dort, wo er erscheint.",
                f"Fidelity {vertrauen:.2f} (Rybizki et al. 2022): parallax probably wrong – "
                "the star is likely not where it appears to be.")))
        else:
            ergebnis.append(_check("vertrauen", "artefakt", "ok", _z(f"Vertrauenswert {vertrauen:.2f}.", f"Fidelity {vertrauen:.2f}.")))
    return ergebnis


def pruefe_ks_gegenprobe(w: dict, k: dict) -> dict:
    """2MASS-Gegenprobe: Zeigt sich der Überschuss auch gegenüber dem Ks-Band?

    Der Detektor vergleicht W1 − W3. Ist W1 selbst falsch (gesättigt, verschmiert), sieht das
    wie ein Überschuss aus. Ks (2MASS, 2,2 µm) ist eine unabhängige Messung der Sternoberfläche:
    Bei echten Staubscheiben ist auch Ks − W3 deutlich größer als bei einer reinen Oberfläche.
    """
    ks, w3, qual = w.get("ks_m"), w.get("w3mpro"), w.get("tmass_ph_qual")
    if ks is None or w3 is None:
        return _check("ks_gegenprobe", "artefakt", "unbekannt", _z("Kein 2MASS-Ks oder kein W3-Wert vorhanden.",
                                                                    "No 2MASS Ks or no W3 value available."))
    if isinstance(qual, str) and len(qual) == 3 and qual[2] not in k["tmass_erlaubte_qualitaet"]:
        return _check("ks_gegenprobe", "artefakt", "unbekannt", _z(f"2MASS-Ks-Qualität „{qual[2]}“ zu unsicher für die Gegenprobe.",
                                                                    f"2MASS Ks quality “{qual[2]}” too uncertain for the cross-check."))
    farbe = float(ks) - float(w3)
    if farbe < float(k["ks_w3_ueberschuss_mag"]):
        return _check("ks_gegenprobe", "artefakt", "hinweis", _z(
            f"Ks − W3 = {farbe:.2f} mag – wie bei einer reinen Sternoberfläche. Der Überschuss zeigt sich nur gegenüber W1; "
            "eher ein Problem der W1-Messung als echtes Infrarot-Licht.",
            f"Ks − W3 = {farbe:.2f} mag – like a bare stellar surface. The excess only shows relative to W1; "
            "more likely a W1 measurement problem than real infrared light."))
    return _check("ks_gegenprobe", "artefakt", "ok", _z(
        f"Ks − W3 = {farbe:.2f} mag – Überschuss auch gegenüber 2MASS bestätigt (unabhängige Messung).",
        f"Ks − W3 = {farbe:.2f} mag – excess confirmed against 2MASS as well (independent measurement)."))


# ---------------------------------------------------------------- Prüfungen mit Archivdaten
def archiv_pruefungen(info: dict | None, simbad: dict | None, k: dict) -> list[dict]:
    """info = Ergebnis von archiv.lade_pruef_infos für diesen Stern, simbad = archiv.frage_sesame."""
    ergebnis = []

    # SIMBAD: ist der Stern als natürliche Infrarotquelle bekannt?
    if simbad is None:
        ergebnis.append(_check("simbad", "natuerlich", "unbekannt", _z("SIMBAD wurde nicht abgefragt.", "SIMBAD was not queried.")))
    elif simbad.get("unbekannt"):
        ergebnis.append(_check("simbad", "natuerlich", "hinweis", _z(
            "SIMBAD kennt den Stern unter seiner Gaia-Nummer nicht – wenig erforscht.",
            "SIMBAD does not know the star by its Gaia ID – little studied.")))
    else:
        typ = simbad.get("objekttyp") or ""
        name = simbad.get("hauptname", "")
        if typ in NICHT_STERNE:
            b = NATUERLICHE_IR_TYPEN[typ]
            ergebnis.append(_check("simbad", "artefakt", "warnung", _z(
                f"SIMBAD: {name} ist ein „{typ}“ ({b['de']}) – kein normaler Stern.",
                f"SIMBAD: {name} is a “{typ}” ({b['en']}) – not a normal star.")))
        elif typ in NATUERLICHE_IR_TYPEN:
            b = NATUERLICHE_IR_TYPEN[typ]
            ergebnis.append(_check("simbad", "natuerlich", "warnung", _z(
                f"SIMBAD: {name} ist als „{typ}“ bekannt: {b['de']}.", f"SIMBAD: {name} is known as “{typ}”: {b['en']}.")))
        else:
            ergebnis.append(_check("simbad", "natuerlich", "ok", _z(
                f"SIMBAD: {name} („{typ}“) – kein Typ, der Infrarot-Überschuss von sich aus erklärt.",
                f"SIMBAD: {name} (“{typ}”) – not a type that explains an infrared excess by itself.")))

    if info is None:
        ergebnis += [_check(id_, "artefakt", "unbekannt", _z("Archivdaten nicht verfügbar.", "Archive data not available."))
                     for id_ in ("wise_ausgedehnt", "wise_zuordnung", "wise_signal", "nachbarn", "gaia_klasse", "variabel")]
        return ergebnis

    # WISE: ausgedehnte Quelle -> Galaxie, Nebel oder zwei verschmolzene Quellen
    ext = info.get("ext_flag")
    if ext is None:
        ergebnis.append(_check("wise_ausgedehnt", "artefakt", "unbekannt", _z("Keine WISE-Zuordnung gefunden.", "No WISE match found.")))
    elif ext > 0:
        ergebnis.append(_check("wise_ausgedehnt", "artefakt", "warnung", _z(
            f"ext_flag = {ext}: Die WISE-Quelle ist AUSGEDEHNT – typisch für eine Hintergrundgalaxie, "
            "einen Nebel oder zwei verschmolzene Quellen.",
            f"ext_flag = {ext}: the WISE source is EXTENDED – typical of a background galaxy, "
            "a nebula or two blended sources.")))
    else:
        ergebnis.append(_check("wise_ausgedehnt", "artefakt", "ok", _z("Punktförmig (ext_flag = 0).", "Point-like (ext_flag = 0).")))

    # Zuordnung Gaia <-> WISE
    nachbarn, abstand = info.get("number_of_neighbours"), info.get("angular_distance")
    probleme_de, probleme_en = [], []
    if nachbarn is not None and nachbarn > 1:
        probleme_de.append(f"{nachbarn} Gaia-Quellen kommen für diese WISE-Quelle in Frage")
        probleme_en.append(f"{nachbarn} Gaia sources are candidates for this WISE source")
    if abstand is not None and abstand > k["wise_abstand_max_bogensek"]:
        probleme_de.append(f"Positionen liegen {abstand:.2f}″ auseinander")
        probleme_en.append(f"positions are {abstand:.2f}″ apart")
    if abstand is None and nachbarn is None:
        ergebnis.append(_check("wise_zuordnung", "artefakt", "unbekannt", _z("Keine Zuordnungsdaten.", "No matching data.")))
    elif probleme_de:
        ergebnis.append(_check("wise_zuordnung", "artefakt", "warnung", _z(
            "; ".join(probleme_de) + " – das Infrarot-Licht könnte von einer anderen Quelle stammen.",
            "; ".join(probleme_en) + " – the infrared light could come from another source.")))
    else:
        ergebnis.append(_check("wise_zuordnung", "artefakt", "ok",
                               _z(f"Eindeutig, Abstand {abstand:.2f}″.", f"Unique, separation {abstand:.2f}″.") if abstand is not None
                               else _z("Eindeutig.", "Unique.")))

    # Signal/Rauschen in W3/W4 (aus dem Messfehler: S/N ≈ 1,0857 / Fehler in mag)
    snr = []
    for band in ("w3", "w4"):
        fehler = info.get(f"{band}mpro_error")
        if fehler is not None and fehler > 0:
            snr.append((band.upper(), 2.5 / math.log(10.0) / fehler))
    if not snr:
        ergebnis.append(_check("wise_signal", "artefakt", "unbekannt", _z("Keine W3/W4-Messfehler verfügbar.", "No W3/W4 errors available.")))
    else:
        bestes = max(s for _, s in snr)
        text = ", ".join(f"{b}: S/N {s:.0f}" for b, s in snr)
        if bestes < k["snr_min"]:
            ergebnis.append(_check("wise_signal", "artefakt", "warnung", _z(
                f"{text} – zu schwach, der Überschuss kann Rauschen sein.", f"{text} – too weak, the excess may be noise.")))
        else:
            ergebnis.append(_check("wise_signal", "artefakt", "ok", _z(text, text)))

    # Helle Nachbarn innerhalb der WISE-Auflösung
    hell = info.get("helle_nachbarn") or []
    radius = f"{k['nachbar_radius_bogensek']:.0f}″"
    if hell:
        liste = ", ".join(f"G = {n['g']:.1f} in {n['abstand']:.1f}″" for n in hell[:3])
        ergebnis.append(_check("nachbarn", "artefakt", "warnung", _z(
            f"{len(hell)} vergleichbar helle(r) Nachbar(n) innerhalb {radius} ({liste}) – "
            "deren Licht kann im unscharfen WISE-Bild mitgemessen werden.",
            f"{len(hell)} comparably bright neighbour(s) within {radius} ({liste}) – "
            "their light can leak into the blurry WISE measurement.")))
    else:
        ergebnis.append(_check("nachbarn", "artefakt", "ok", _z(f"Keine störenden Nachbarn innerhalb {radius}.",
                                                               f"No disturbing neighbours within {radius}.")))

    # Gaia-eigene Klassifikation
    p_gal = (info.get("classprob_dsc_combmod_galaxy") or 0) + (info.get("classprob_dsc_combmod_quasar") or 0)
    if info.get("in_galaxy_candidates") or p_gal > k["galaxie_wahrscheinlichkeit"]:
        ergebnis.append(_check("gaia_klasse", "artefakt", "warnung", _z(
            f"Gaia hält die Quelle eher für eine Galaxie/einen Quasar (Wahrscheinlichkeit {p_gal:.0%}).",
            f"Gaia considers the source more likely a galaxy/quasar (probability {p_gal:.0%}).")))
    else:
        ergebnis.append(_check("gaia_klasse", "artefakt", "ok", _z(
            f"Als Stern klassifiziert (Galaxie/Quasar: {p_gal:.0%}).", f"Classified as a star (galaxy/quasar: {p_gal:.0%}).")))

    # Veränderlichkeit: WISE und Gaia haben zu verschiedenen Zeiten gemessen
    var_gaia = str(info.get("phot_variable_flag") or "").upper() == "VARIABLE"
    var_wise = str(info.get("var_flag") or "")
    wise_var = any(ch.isdigit() and int(ch) >= 6 for ch in var_wise[2:4]) if len(var_wise) == 4 else False
    if var_gaia or wise_var:
        quellen = [q for q, an in (("Gaia", var_gaia), ("WISE (W3/W4)", wise_var)) if an]
        ergebnis.append(_check("variabel", "natuerlich", "hinweis", _z(
            f"Laut {' und '.join(quellen)} veränderlich – Gaia und WISE haben zu verschiedenen Zeiten gemessen, "
            "Farben aus beiden können dadurch verfälscht sein.",
            f"Variable according to {' and '.join(quellen)} – Gaia and WISE observed at different times, "
            "so colours combining both can be distorted.")))
    else:
        ergebnis.append(_check("variabel", "natuerlich", "ok", _z("Keine Anzeichen für Veränderlichkeit.", "No signs of variability.")))
    return ergebnis


# ---------------------------------------------------------------- Gesamteinschätzung
URTEILE = {
    "wahrscheinlich_artefakt": _z("Wahrscheinlich Artefakt", "Probably an artefact"),
    "wahrscheinlich_natuerlich": _z("Wahrscheinlich natürlich erklärbar", "Probably naturally explained"),
    "unvollstaendig": _z("Prüfung unvollständig", "Vetting incomplete"),
    "ungeklaert": _z("Ungeklärt – genauer ansehen", "Unexplained – take a closer look"),
}
URTEIL_TEXTE = {
    "wahrscheinlich_artefakt": _z("Mindestens eine Prüfung deutet auf ein Messartefakt hin – der Überschuss ist vermutlich nicht echt.",
                                  "At least one check points to a measurement artefact – the excess is probably not real."),
    "wahrscheinlich_natuerlich": _z("Der Stern gehört zu einer Klasse, die Infrarot-Überschuss auf natürliche Weise erzeugt.",
                                    "The star belongs to a class that produces an infrared excess naturally."),
    "unvollstaendig": _z("Wichtige Prüfungen konnten nicht durchgeführt werden (z. B. Archiv nicht erreichbar oder Demo-Daten).",
                         "Important checks could not be carried out (e.g. archive not reachable or demo data)."),
    "ungeklaert": _z("Keine einfache Erklärung gefunden. Nächste Schritte: Bilder in ESASky/Aladin ansehen (WISE W3/W4), "
                     "Literatur in SIMBAD lesen, Spektrum-Fit mit 2MASS. Ungeklärt heißt NICHT außerirdisch – "
                     "meist steckt eine Staubscheibe dahinter, die noch niemand untersucht hat.",
                     "No simple explanation found. Next steps: look at images in ESASky/Aladin (WISE W3/W4), "
                     "read the literature in SIMBAD, fit the spectrum with 2MASS. Unexplained does NOT mean alien – "
                     "usually there is a dust disc nobody has studied yet."),
}


def gesamturteil(checks: list[dict]) -> dict:
    """Fasst die Einzelprüfungen zusammen. Reihenfolge der Strenge: Artefakt > natürlich > ungeklärt."""
    warn_artefakt = [c for c in checks if c["art"] == "artefakt" and c["stufe"] == "warnung"]
    warn_natur = [c for c in checks if c["art"] == "natuerlich" and c["stufe"] == "warnung"]
    offen = [c for c in checks if c["stufe"] == "unbekannt" and c["id"] in ("simbad", "wise_ausgedehnt", "wise_zuordnung", "nachbarn")]
    if warn_artefakt:
        kategorie, gruende = "wahrscheinlich_artefakt", warn_artefakt
    elif warn_natur:
        kategorie, gruende = "wahrscheinlich_natuerlich", warn_natur
    elif offen:
        kategorie, gruende = "unvollstaendig", offen
    else:
        kategorie, gruende = "ungeklaert", [c for c in checks if c["stufe"] == "hinweis"]
    return {"kategorie": kategorie, "titel": URTEILE[kategorie], "text": URTEIL_TEXTE[kategorie],
            "gruende": [c["titel"] for c in gruende]}


def lokalisiere(ergebnis: dict | None) -> dict | None:
    """Gespeichertes Prüfergebnis in der Sprache der aktuellen Anfrage (ältere, nur deutsche bleiben, wie sie sind)."""
    if not ergebnis:
        return ergebnis
    neu = dict(ergebnis)
    neu["checks"] = [{**c, "titel": sprache.text(c.get("titel")), "text": sprache.text(c.get("text"))} for c in ergebnis.get("checks", [])]
    if ergebnis.get("urteil"):
        u = ergebnis["urteil"]
        neu["urteil"] = {**u, "titel": sprache.text(u.get("titel")), "text": sprache.text(u.get("text")),
                         "gruende": [sprache.text(g) for g in u.get("gruende", [])]}
    if isinstance(ergebnis.get("hinweis"), dict):
        neu["hinweis"] = sprache.text(ergebnis["hinweis"])
    return neu
