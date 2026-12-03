"""Automatische Prüfung von Kandidaten (reine Logik, kein Netzwerk).

Jeder Treffer – vor allem Infrarot-Überschuss – hat meist eine natürliche Erklärung
oder ist ein Messartefakt. Diese Prüfungen klopfen die häufigsten Ursachen ab:

  Art "artefakt"   : Die Messung selbst ist zweifelhaft (Verwechslung, Galaxie, schwaches Signal …)
  Art "natuerlich" : Der Stern ist echt auffällig, aber aus bekanntem Grund (junger Stern, Staub …)
  Art "info"       : Hinweis, der die Einordnung erleichtert, aber nichts entscheidet

Jede Prüfung liefert eine Stufe:  ok | hinweis | warnung | unbekannt (konnte nicht prüfen)
Die Daten dafür holt archiv.py (lade_pruef_infos, frage_sesame) – hier wird nur bewertet.
"""

from __future__ import annotations

# SIMBAD-Objekttypen, die Infrarot-Überschuss von sich aus erklären
# (Typenliste: https://simbad.cds.unistra.fr/guide/otypes.htx)
NATUERLICHE_IR_TYPEN = {
    "YSO": "junges stellares Objekt – Staubscheibe aus der Entstehung",
    "Y*O": "junges stellares Objekt – Staubscheibe aus der Entstehung",
    "Y*?": "möglicherweise junges Objekt – Staubscheibe wahrscheinlich",
    "TT*": "T-Tauri-Stern – sehr jung, mit Staubscheibe",
    "TT?": "möglicher T-Tauri-Stern",
    "Or*": "Orion-Veränderlicher – sehr jung, eingebettet in Gas und Staub",
    "FU*": "FU-Orionis-Stern – junger Stern mit Akkretionsausbruch",
    "Ae*": "Herbig-Ae/Be-Stern – junger Stern mit Scheibe",
    "Ae?": "möglicher Herbig-Ae/Be-Stern",
    "Be*": "Be-Stern – Gasscheibe strahlt im Infrarot",
    "Em*": "Emissionslinienstern – oft mit Hülle oder Scheibe",
    "pA*": "Post-AGB-Stern – stößt gerade Staub ab",
    "AB*": "AGB-Stern – produziert selbst viel Staub",
    "AB?": "möglicher AGB-Stern",
    "C*": "Kohlenstoffstern – staubreiche Hülle",
    "S*": "S-Stern – Spätstadium mit Staub",
    "Mi*": "Mira-Veränderlicher – pulsierender Riese mit Staubhülle",
    "OH*": "OH/IR-Stern – dicke Staubhülle",
    "LP*": "langperiodisch Veränderlicher – oft staubige Hülle",
    "PN": "Planetarischer Nebel",
    "HII": "HII-Region (Gaswolke)",
    "IR": "als Infrarotquelle katalogisiert",
    "G": "Galaxie (Hintergrund)", "GiG": "Galaxie in Gruppe", "GiC": "Galaxie in Haufen",
    "AGN": "aktiver Galaxienkern", "QSO": "Quasar", "Sy1": "Seyfert-Galaxie", "Sy2": "Seyfert-Galaxie",
    "LIN": "LINER-Galaxie", "BLL": "BL-Lac-Objekt", "rG": "Radiogalaxie", "IG": "wechselwirkende Galaxien",
}
# Davon sind diese eigentlich KEINE Sterne -> Artefakt (falsch zugeordnet), nicht "natürlicher Stern"
NICHT_STERNE = {"G", "GiG", "GiC", "AGN", "QSO", "Sy1", "Sy2", "LIN", "BLL", "rG", "IG", "HII", "PN"}


def _check(id_: str, titel: str, art: str, stufe: str, text: str) -> dict:
    return {"id": id_, "titel": titel, "art": art, "stufe": stufe, "text": text}


# ---------------------------------------------------------------- Prüfungen ohne Internet
def lokale_pruefungen(w: dict, k: dict) -> list[dict]:
    """w = gespeicherte Werte des Sterns (Momentaufnahme), k = Abschnitt [pruefung]."""
    ergebnis = []
    b = w.get("b")
    if b is None:
        ergebnis.append(_check("ebene", "Lage zur Milchstraßen-Ebene", "info", "unbekannt", "Galaktische Breite unbekannt."))
    elif abs(b) < k["ebene_b_grad"]:
        ergebnis.append(_check("ebene", "Lage zur Milchstraßen-Ebene", "artefakt", "hinweis",
                               f"|b| = {abs(b):.1f}° – dichte Milchstraßen-Ebene: mehr Hintergrundquellen und Staub, "
                               "Verwechslungen im unscharfen WISE-Bild sind wahrscheinlicher."))
    else:
        ergebnis.append(_check("ebene", "Lage zur Milchstraßen-Ebene", "artefakt", "ok",
                               f"|b| = {abs(b):.1f}° – außerhalb der dichten Ebene."))

    hr_z, haupt = w.get("hr_z"), w.get("auf_hauptreihe")
    if hr_z is not None and hr_z < -1.5:
        ergebnis.append(_check("entwicklung", "Entwicklungsstand", "natuerlich", "hinweis",
                               f"Liegt {abs(hr_z):.1f} σ ÜBER der Hauptreihe – könnte ein junger, noch "
                               "kontrahierender Stern sein (die haben oft Staubscheiben) oder ein Doppelstern."))
    elif haupt is False:
        ergebnis.append(_check("entwicklung", "Entwicklungsstand", "natuerlich", "hinweis",
                               "Nicht auf der Hauptreihe (Riese oder Weißer Zwerg). Späte Riesen erzeugen oft "
                               "selbst Staub; bei Weißen Zwergen deuten Infrarot-Überschüsse auf Trümmerscheiben."))
    else:
        ergebnis.append(_check("entwicklung", "Entwicklungsstand", "natuerlich", "ok",
                               "Normaler Hauptreihenstern – hier ist ein Infrarot-Überschuss am ungewöhnlichsten."))

    ruwe = w.get("ruwe")
    if ruwe is not None and ruwe > 1.4:
        ergebnis.append(_check("doppelstern", "Doppelstern", "natuerlich", "hinweis",
                               f"RUWE = {ruwe:.2f}: wahrscheinlich ein Doppelstern. Ein kühler Begleiter "
                               "kann einen Teil des Infrarot-Lichts liefern."))
    elif ruwe is not None:
        ergebnis.append(_check("doppelstern", "Doppelstern", "natuerlich", "ok", f"RUWE = {ruwe:.2f}: kein Hinweis auf einen Begleiter."))

    qual = w.get("ph_qual")
    if isinstance(qual, str) and len(qual) == 4:
        w3, w4 = qual[2], qual[3]
        if "B" in (w3, w4) and "A" not in (w3, w4):
            ergebnis.append(_check("wise_qualitaet", "WISE-Messqualität", "artefakt", "hinweis",
                                   f"Qualität W3/W4 = {w3}/{w4} (B = Signal/Rauschen nur 3–10) – Messung eher unsicher."))
        else:
            ergebnis.append(_check("wise_qualitaet", "WISE-Messqualität", "artefakt", "ok", f"Qualität W3/W4 = {w3}/{w4}."))
    ergebnis.append(pruefe_ks_gegenprobe(w, k))
    vertrauen = w.get("fidelity")
    if vertrauen is not None and "min_vertrauen" in k:
        if vertrauen < float(k["min_vertrauen"]):
            ergebnis.append(_check("vertrauen", "Messung glaubwürdig?", "artefakt", "warnung",
                                   f"Vertrauenswert {vertrauen:.2f} (Rybizki et al. 2022): Parallaxe vermutlich falsch – "
                                   "der Stern ist wahrscheinlich nicht dort, wo er erscheint."))
        else:
            ergebnis.append(_check("vertrauen", "Messung glaubwürdig?", "artefakt", "ok", f"Vertrauenswert {vertrauen:.2f}."))
    return ergebnis


def pruefe_ks_gegenprobe(w: dict, k: dict) -> dict:
    """2MASS-Gegenprobe: Zeigt sich der Überschuss auch gegenüber dem Ks-Band?

    Der Detektor vergleicht W1 − W3. Ist W1 selbst falsch (gesättigt, verschmiert), sieht das
    wie ein Überschuss aus. Ks (2MASS, 2,2 µm) ist eine unabhängige Messung der Sternoberfläche:
    Bei echten Staubscheiben ist auch Ks − W3 deutlich größer als bei einer reinen Oberfläche.
    """
    titel = "2MASS-Gegenprobe (Ks − W3)"
    ks, w3, qual = w.get("ks_m"), w.get("w3mpro"), w.get("tmass_ph_qual")
    if ks is None or w3 is None:
        return _check("ks_gegenprobe", titel, "artefakt", "unbekannt", "Kein 2MASS-Ks oder kein W3-Wert vorhanden.")
    if isinstance(qual, str) and len(qual) == 3 and qual[2] not in k["tmass_erlaubte_qualitaet"]:
        return _check("ks_gegenprobe", titel, "artefakt", "unbekannt",
                      f"2MASS-Ks-Qualität „{qual[2]}“ zu unsicher für die Gegenprobe.")
    farbe = float(ks) - float(w3)
    if farbe < float(k["ks_w3_ueberschuss_mag"]):
        return _check("ks_gegenprobe", titel, "artefakt", "hinweis",
                      f"Ks − W3 = {farbe:.2f} mag – wie bei einer reinen Sternoberfläche. Der Überschuss zeigt "
                      "sich nur gegenüber W1; eher ein Problem der W1-Messung als echtes Infrarot-Licht.")
    return _check("ks_gegenprobe", titel, "artefakt", "ok",
                  f"Ks − W3 = {farbe:.2f} mag – Überschuss auch gegenüber 2MASS bestätigt (unabhängige Messung).")


# ---------------------------------------------------------------- Prüfungen mit Archivdaten
def archiv_pruefungen(info: dict | None, simbad: dict | None, k: dict) -> list[dict]:
    """info = Ergebnis von archiv.lade_pruef_infos für diesen Stern, simbad = archiv.frage_sesame."""
    ergebnis = []

    # SIMBAD: ist der Stern als natürliche Infrarotquelle bekannt?
    if simbad is None:
        ergebnis.append(_check("simbad", "Bekannt in SIMBAD?", "natuerlich", "unbekannt", "SIMBAD wurde nicht abgefragt."))
    elif simbad.get("unbekannt"):
        ergebnis.append(_check("simbad", "Bekannt in SIMBAD?", "natuerlich", "hinweis",
                               "SIMBAD kennt den Stern unter seiner Gaia-Nummer nicht – wenig erforscht."))
    else:
        typ = simbad.get("objekttyp") or ""
        name = simbad.get("hauptname", "")
        if typ in NICHT_STERNE:
            ergebnis.append(_check("simbad", "Bekannt in SIMBAD?", "artefakt", "warnung",
                                   f"SIMBAD: {name} ist ein „{typ}“ ({NATUERLICHE_IR_TYPEN[typ]}) – kein normaler Stern."))
        elif typ in NATUERLICHE_IR_TYPEN:
            ergebnis.append(_check("simbad", "Bekannt in SIMBAD?", "natuerlich", "warnung",
                                   f"SIMBAD: {name} ist als „{typ}“ bekannt: {NATUERLICHE_IR_TYPEN[typ]}."))
        else:
            ergebnis.append(_check("simbad", "Bekannt in SIMBAD?", "natuerlich", "ok",
                                   f"SIMBAD: {name} („{typ}“) – kein Typ, der Infrarot-Überschuss von sich aus erklärt."))

    if info is None:
        for id_, titel in (("wise_ausgedehnt", "WISE-Quelle punktförmig?"), ("wise_zuordnung", "WISE eindeutig zugeordnet?"),
                           ("wise_signal", "Infrarot-Signal stark genug?"), ("nachbarn", "Helle Nachbarn im WISE-Bild?"),
                           ("gaia_klasse", "Gaia: wirklich ein Stern?"), ("variabel", "Veränderlich?")):
            ergebnis.append(_check(id_, titel, "artefakt", "unbekannt", "Archivdaten nicht verfügbar."))
        return ergebnis

    # WISE: ausgedehnte Quelle -> Galaxie, Nebel oder zwei verschmolzene Quellen
    ext = info.get("ext_flag")
    if ext is None:
        ergebnis.append(_check("wise_ausgedehnt", "WISE-Quelle punktförmig?", "artefakt", "unbekannt", "Keine WISE-Zuordnung gefunden."))
    elif ext > 0:
        ergebnis.append(_check("wise_ausgedehnt", "WISE-Quelle punktförmig?", "artefakt", "warnung",
                               f"ext_flag = {ext}: Die WISE-Quelle ist AUSGEDEHNT – typisch für eine Hintergrundgalaxie, "
                               "einen Nebel oder zwei verschmolzene Quellen."))
    else:
        ergebnis.append(_check("wise_ausgedehnt", "WISE-Quelle punktförmig?", "artefakt", "ok", "Punktförmig (ext_flag = 0)."))

    # Zuordnung Gaia <-> WISE
    nachbarn, abstand = info.get("number_of_neighbours"), info.get("angular_distance")
    probleme = []
    if nachbarn is not None and nachbarn > 1:
        probleme.append(f"{nachbarn} Gaia-Quellen kommen für diese WISE-Quelle in Frage")
    if abstand is not None and abstand > k["wise_abstand_max_bogensek"]:
        probleme.append(f"Positionen liegen {abstand:.2f}″ auseinander")
    if abstand is None and nachbarn is None:
        ergebnis.append(_check("wise_zuordnung", "WISE eindeutig zugeordnet?", "artefakt", "unbekannt", "Keine Zuordnungsdaten."))
    elif probleme:
        ergebnis.append(_check("wise_zuordnung", "WISE eindeutig zugeordnet?", "artefakt", "warnung",
                               "; ".join(probleme) + " – das Infrarot-Licht könnte von einer anderen Quelle stammen."))
    else:
        ergebnis.append(_check("wise_zuordnung", "WISE eindeutig zugeordnet?", "artefakt", "ok",
                               f"Eindeutig, Abstand {abstand:.2f}″." if abstand is not None else "Eindeutig."))

    # Signal/Rauschen in W3/W4 (aus dem Messfehler: S/N ≈ 1,0857 / Fehler in mag)
    snr = []
    for band in ("w3", "w4"):
        fehler = info.get(f"{band}mpro_error")
        if fehler is not None and fehler > 0:
            snr.append((band.upper(), 1.0857 / fehler))
    if not snr:
        ergebnis.append(_check("wise_signal", "Infrarot-Signal stark genug?", "artefakt", "unbekannt", "Keine W3/W4-Messfehler verfügbar."))
    else:
        bestes = max(s for _, s in snr)
        text = ", ".join(f"{b}: S/N {s:.0f}" for b, s in snr)
        if bestes < k["snr_min"]:
            ergebnis.append(_check("wise_signal", "Infrarot-Signal stark genug?", "artefakt", "warnung",
                                   f"{text} – zu schwach, der Überschuss kann Rauschen sein."))
        else:
            ergebnis.append(_check("wise_signal", "Infrarot-Signal stark genug?", "artefakt", "ok", text))

    # Helle Nachbarn innerhalb der WISE-Auflösung
    hell = info.get("helle_nachbarn") or []
    if hell:
        liste = ", ".join(f"G = {n['g']:.1f} in {n['abstand']:.1f}″" for n in hell[:3])
        ergebnis.append(_check("nachbarn", "Helle Nachbarn im WISE-Bild?", "artefakt", "warnung",
                               f"{len(hell)} vergleichbar helle(r) Nachbar(n) innerhalb {k['nachbar_radius_bogensek']:.0f}″ ({liste}) – "
                               "deren Licht kann im unscharfen WISE-Bild mitgemessen werden."))
    else:
        ergebnis.append(_check("nachbarn", "Helle Nachbarn im WISE-Bild?", "artefakt", "ok",
                               f"Keine störenden Nachbarn innerhalb {k['nachbar_radius_bogensek']:.0f}″."))

    # Gaia-eigene Klassifikation
    p_gal = (info.get("classprob_dsc_combmod_galaxy") or 0) + (info.get("classprob_dsc_combmod_quasar") or 0)
    if info.get("in_galaxy_candidates") or p_gal > k["galaxie_wahrscheinlichkeit"]:
        ergebnis.append(_check("gaia_klasse", "Gaia: wirklich ein Stern?", "artefakt", "warnung",
                               f"Gaia hält die Quelle eher für eine Galaxie/einen Quasar (Wahrscheinlichkeit {p_gal:.0%})."))
    else:
        ergebnis.append(_check("gaia_klasse", "Gaia: wirklich ein Stern?", "artefakt", "ok",
                               f"Als Stern klassifiziert (Galaxie/Quasar: {p_gal:.0%})."))

    # Veränderlichkeit: WISE und Gaia haben zu verschiedenen Zeiten gemessen
    var_gaia = str(info.get("phot_variable_flag") or "").upper() == "VARIABLE"
    var_wise = str(info.get("var_flag") or "")
    wise_var = any(ch.isdigit() and int(ch) >= 6 for ch in var_wise[2:4]) if len(var_wise) == 4 else False
    if var_gaia or wise_var:
        quellen = " und ".join(q for q, an in (("Gaia", var_gaia), ("WISE (W3/W4)", wise_var)) if an)
        ergebnis.append(_check("variabel", "Veränderlich?", "natuerlich", "hinweis",
                               f"Laut {quellen} veränderlich – Gaia und WISE haben zu verschiedenen Zeiten gemessen, "
                               "Farben aus beiden können dadurch verfälscht sein."))
    else:
        ergebnis.append(_check("variabel", "Veränderlich?", "natuerlich", "ok", "Keine Anzeichen für Veränderlichkeit."))
    return ergebnis


# ---------------------------------------------------------------- Gesamteinschätzung
URTEILE = {
    "wahrscheinlich_artefakt": "Wahrscheinlich Artefakt",
    "wahrscheinlich_natuerlich": "Wahrscheinlich natürlich erklärbar",
    "unvollstaendig": "Prüfung unvollständig",
    "ungeklaert": "Ungeklärt – genauer ansehen",
}


def gesamturteil(checks: list[dict]) -> dict:
    """Fasst die Einzelprüfungen zusammen. Reihenfolge der Strenge: Artefakt > natürlich > ungeklärt."""
    warn_artefakt = [c for c in checks if c["art"] == "artefakt" and c["stufe"] == "warnung"]
    warn_natur = [c for c in checks if c["art"] == "natuerlich" and c["stufe"] == "warnung"]
    offen = [c for c in checks if c["stufe"] == "unbekannt" and c["id"] in ("simbad", "wise_ausgedehnt", "wise_zuordnung", "nachbarn")]
    if warn_artefakt:
        kategorie, gruende = "wahrscheinlich_artefakt", warn_artefakt
        text = "Mindestens eine Prüfung deutet auf ein Messartefakt hin – der Überschuss ist vermutlich nicht echt."
    elif warn_natur:
        kategorie, gruende = "wahrscheinlich_natuerlich", warn_natur
        text = "Der Stern gehört zu einer Klasse, die Infrarot-Überschuss auf natürliche Weise erzeugt."
    elif offen:
        kategorie, gruende = "unvollstaendig", offen
        text = "Wichtige Prüfungen konnten nicht durchgeführt werden (z. B. Archiv nicht erreichbar oder Demo-Daten)."
    else:
        kategorie, gruende = "ungeklaert", [c for c in checks if c["stufe"] == "hinweis"]
        text = ("Keine einfache Erklärung gefunden. Nächste Schritte: Bilder in ESASky/Aladin ansehen (WISE W3/W4), "
                "Literatur in SIMBAD lesen, Spektrum-Fit mit 2MASS. Ungeklärt heißt NICHT außerirdisch – "
                "meist steckt eine Staubscheibe dahinter, die noch niemand untersucht hat.")
    return {"kategorie": kategorie, "titel": URTEILE[kategorie], "text": text,
            "gruende": [c["titel"] for c in gruende]}
