"""ADQL-Abfragen zusammenbauen – reiner Text, kein Netzzugriff."""

from __future__ import annotations



# Zusatzspalten, die nur bei einer DR4-Abfrage (mit DR3-Brücke) entstehen.
#   dr3_source_id : Nummer desselben Sterns in Gaia DR3
#   dr3_abstand   : Winkelabstand DR4 <-> DR3-Position (zum Aussortieren von Mehrfachtreffern)

# 2MASS-Spalten (Nahinfrarot): j_m, h_m, ks_m; ph_qual heißt bei uns tmass_ph_qual (WISE hat auch eine ph_qual)


def tmass_verbindung(konfig_abfrage: dict, dr3_schluessel: str) -> tuple[list[str], str]:
    """Spalten + JOIN-Text für 2MASS (über die DR3-Nummer). Leer, wenn nicht konfiguriert.

    LEFT OUTER JOIN: Sterne ohne 2MASS-Gegenstück (z. B. sehr lichtschwache) bleiben erhalten.
    """
    xm = str(konfig_abfrage.get("tmass_crossmatch", "")).strip()
    if not xm:
        return [], ""
    spalten = ["t.j_m", "t.h_m", "t.ks_m", "t.ph_qual AS tmass_ph_qual"]
    join = (f"\nLEFT OUTER JOIN {xm} AS tx ON {dr3_schluessel} = tx.source_id"
            f"\nLEFT OUTER JOIN {konfig_abfrage['tmass_join']} AS tj ON tx.clean_tmass_psc_xsc_oid = tj.clean_tmass_psc_xsc_oid"
            f"\nLEFT OUTER JOIN {konfig_abfrage['tmass_katalog']} AS t ON tj.original_psc_source_id = t.designation")
    return spalten, join


def fidelity_verbindung(konfig_abfrage: dict, dr3_schluessel: str) -> tuple[list[str], str]:
    """Spalte + JOIN-Text für den Vertrauenswert der Messung. Leer, wenn nicht konfiguriert."""
    tabelle = str(konfig_abfrage.get("fidelity_tabelle", "")).strip()
    if not tabelle:
        return [], ""
    return (["q.fidelity_v2 AS fidelity"],
            f"\nLEFT OUTER JOIN {tabelle} AS q ON {dr3_schluessel} = q.source_id")


def baue_fidelity_abfrage(schicht: dict, konfig_abfrage: dict, von_id: int, bis_id: int) -> str:
    """Nur die Vertrauenswerte EINER schon geladenen Kachel (zum Nachtragen, nur DR3)."""
    zusatz = str(konfig_abfrage.get("zusatz_bedingung", "")).strip()
    return (f"SELECT g.source_id, q.fidelity_v2 AS fidelity\nFROM {konfig_abfrage['gaia_tabelle']} AS g\n"
            f"JOIN {konfig_abfrage['fidelity_tabelle']} AS q ON g.source_id = q.source_id\n"
            f"WHERE g.source_id BETWEEN {int(von_id)} AND {int(bis_id)}\n  AND ({schicht['bedingung']})"
            + (f"\n  AND ({zusatz})" if zusatz else ""))


# Staubwerte aus Gaias eigener Sternanalyse (GSP-Phot) – bei uns mit kurzen Namen
STAUB_SPALTEN = ["g.ag_gspphot AS a_g", "g.ebpminrp_gspphot AS e_bp_rp"]


def _nachtrag_abfrage(spalten: list[str], schicht: dict, konfig_abfrage: dict, von_id: int, bis_id: int) -> str:
    zusatz = str(konfig_abfrage.get("zusatz_bedingung", "")).strip()
    return (f"SELECT g.source_id, {', '.join(spalten)}\nFROM {konfig_abfrage['gaia_tabelle']} AS g\n"
            f"WHERE g.source_id BETWEEN {int(von_id)} AND {int(bis_id)}\n  AND ({schicht['bedingung']})"
            + (f"\n  AND ({zusatz})" if zusatz else ""))


def baue_staub_abfrage(schicht: dict, konfig_abfrage: dict, von_id: int, bis_id: int) -> str:
    """Nur die Staubwerte EINER schon geladenen Kachel (zum Nachtragen)."""
    return _nachtrag_abfrage(STAUB_SPALTEN, schicht, konfig_abfrage, von_id, bis_id)


# Messfehler und Korrelationen der Gaia-Astrometrie (für die Monte-Carlo-Rechnung). Die Korrelationen
# sind wichtig: Parallaxe und Eigenbewegung werden gemeinsam aus denselben Messungen bestimmt.
FEHLER_SPALTEN = ["g.pmra_error", "g.pmdec_error", "g.radial_velocity_error",
                  "g.pmra_pmdec_corr", "g.parallax_pmra_corr", "g.parallax_pmdec_corr",
                  # Güte der BP/RP-Farbe (Riello et al. 2021): bei lichtschwachen roten Sternen oft durch
                  # Nachbarlicht verfälscht -> Stern rutscht scheinbar unter die Hauptreihe (HR-Detektor)
                  "g.phot_bp_rp_excess_factor",
                  # Parallaxen-Nullpunkt JE STERN (Lindegren et al. 2021, Paket gaiadr3-zeropoint)
                  "g.astrometric_params_solved", "g.nu_eff_used_in_astrometry", "g.pseudocolour", "g.ecl_lat",
                  # Bildanalyse: Hinweise auf zwei dicht beieinander stehende Quellen (RUWE richtig deuten)
                  "g.ipd_gof_harmonic_amplitude", "g.ipd_frac_multi_peak", "g.ipd_frac_odd_win",
                  # Saubere HR-Stichprobe nach Gaia Collaboration, Babusiaux et al. (2018): Signal/Rauschen der
                  # Helligkeiten (lichtschwache rote Sterne: BP-Fluss zu hoch -> scheinbar unter der Hauptreihe)
                  # und Zahl der Sichtbarkeitsperioden
                  "g.phot_g_mean_flux_over_error", "g.phot_bp_mean_flux_over_error", "g.phot_rp_mean_flux_over_error",
                  "g.visibility_periods_used"]
# Zuletzt hinzugekommene Fehlerspalte: Kacheln ohne sie bekommen den ganzen Messfehler-Nachtrag
NEUESTE_FEHLER_SPALTE = "phot_bp_mean_flux_over_error"


def spalten_name(ausdruck: str) -> str:
    """Name, unter dem ein Abfrage-Ausdruck ankommt: "x.number_of_mates AS wise_mates" -> "wise_mates"."""
    return ausdruck.split(" AS ")[-1].split(".")[-1]


def fehler_spalten(konfig_abfrage: dict) -> list[str]:
    """FEHLER_SPALTEN, angepasst an das Release. DR4 hat zwei dieser Spalten nicht mehr (spalten_entfallen) und
    liefert dafür Neues (zusatz_spalten: offizielle Farbgüte, Parallaxen-Nullpunkt je Stern, Herkunft der Astrometrie)."""
    entfallen = set(konfig_abfrage.get("spalten_entfallen", []))
    return [s for s in FEHLER_SPALTEN if spalten_name(s) not in entfallen] + list(konfig_abfrage.get("zusatz_spalten", []))


def baue_adql_abfrage(konfig_abfrage: dict) -> str:
    """Erzeugt die ADQL-Abfrage (SQL-Dialekt der Astronomie).

    - Distanzgrenze über die Parallaxe: d < D  <=>  parallax > 1000/D
    - LEFT OUTER JOIN: Sterne OHNE WISE-Gegenstück bleiben erhalten
      (für Dichte, RUWE, Geschwindigkeit brauchen wir kein WISE).

    DR4-Sonderfall: Für Gaia DR4 gibt es (noch) keine eigene AllWISE-Crossmatch-
    Tabelle. Ist in der Konfiguration 'dr3_bruecke' gesetzt, gehen wir einen
    Umweg:  DR4-Stern -> gleicher Stern in DR3 (Brückentabelle) -> AllWISE.
    Ist 'dr3_bruecke' leer, wird direkt über source_id verbunden (DR3-Weg).
    """
    min_parallaxe = 1000.0 / float(konfig_abfrage["max_distanz_pc"])
    bruecke = str(konfig_abfrage.get("dr3_bruecke", "")).strip()

    if bruecke:
        # Nur Paare, die laut Gaia "wahrscheinlich dasselbe Objekt" sind.
        # probable_match ist eine Wahr/Falsch-Spalte; das Gaia-Archiv vergleicht
        # solche Spalten mit dem Text 'True'.
        zusatz_spalten = ",\n       n.dr3_source_id, n.angular_distance AS dr3_abstand"
        verbindung = f"""LEFT OUTER JOIN {bruecke} AS n
     ON g.source_id = n.source_id AND n.probable_match = 'True'
LEFT OUTER JOIN {konfig_abfrage['wise_crossmatch']} AS x
     ON n.dr3_source_id = x.source_id"""
    else:
        zusatz_spalten = ""
        verbindung = f"""LEFT OUTER JOIN {konfig_abfrage['wise_crossmatch']} AS x
     ON g.source_id = x.source_id"""

    tmass_spalten, tmass_join = tmass_verbindung(konfig_abfrage, "n.dr3_source_id" if bruecke else "g.source_id")
    if tmass_spalten:
        zusatz_spalten += ",\n       " + ", ".join(tmass_spalten)

    q_spalten, q_join = fidelity_verbindung(konfig_abfrage, "n.dr3_source_id" if bruecke else "g.source_id")
    if q_spalten:
        zusatz_spalten += ",\n       " + ", ".join(q_spalten)
    tmass_join += q_join

    # Zusätzliche Qualitätsbedingung aus der Konfiguration (config.toml, zusatz_bedingung)
    extra = str(konfig_abfrage.get("zusatz_bedingung", "")).strip()
    zusatz = f"\n  AND ({extra})" if extra else ""

    # Achtung: In ADQL immer Kommazahlen schreiben (20.0 statt 20),
    # sonst drohen Ganzzahl-Divisionen.
    return f"""
SELECT g.source_id, g.ra, g.dec, g.l, g.b,
       g.parallax, g.parallax_over_error, g.pmra, g.pmdec, g.radial_velocity,
       g.phot_g_mean_mag, g.bp_rp, g.ruwe,
       w.w1mpro, w.w2mpro, w.w3mpro, w.w4mpro, w.ph_qual, w.cc_flags{zusatz_spalten}
FROM {konfig_abfrage['gaia_tabelle']} AS g
{verbindung}
LEFT OUTER JOIN {konfig_abfrage['wise_katalog']} AS w
     ON x.allwise_oid = w.allwise_oid{tmass_join}
WHERE g.parallax > {min_parallaxe:.6f}
  AND g.parallax_over_error > {float(konfig_abfrage['min_parallaxe_snr']):.1f}{zusatz}
""".strip()


# Doppelstern-Bahnen (Gaia DR3 Non-Single Stars) – Spalten live geprüft am 03.12.2026
DOPPELSTERN_SPALTEN = ["o.nss_solution_type", "o.period", "o.period_error", "o.eccentricity", "o.eccentricity_error",
                       "o.inclination", "o.inclination_error", "o.mass_ratio", "o.semi_amplitude_primary",
                       "o.significance", "o.goodness_of_fit",
                       "m.m1", "m.m1_lower", "m.m1_upper", "m.m2", "m.m2_lower", "m.m2_upper", "m.fluxratio",
                       "m.combination_method"]


def baue_doppelstern_abfrage(dr3_id: int, konfig_abfrage: dict) -> str:
    """Bahnlösung(en) eines Sterns + (falls vorhanden) die daraus bestimmten Massen beider Sterne."""
    return (f"SELECT {', '.join(DOPPELSTERN_SPALTEN)}\nFROM {konfig_abfrage['nss_tabelle']} AS o\n"
            f"LEFT OUTER JOIN {konfig_abfrage['binaer_massen_tabelle']} AS m ON o.source_id = m.source_id\n"
            f"WHERE o.source_id = {int(dr3_id)}")


ASTROMETRISCHE_BAHNTYPEN = ["Orbital", "OrbitalAlternative", "OrbitalAlternativeValidated",
                            "OrbitalTargetedSearch", "OrbitalTargetedSearchValidated", "AstroSpectroSB1"]


def baue_nss_bahnen_abfrage(konfig_abfrage: dict, min_parallaxe_mas: float) -> str:
    """Alle Sterne mit einer ASTROMETRISCHEN Gaia-Bahnlösung (Wackeln nachgewiesen) in der Sonnenumgebung –
    Gegenprobe für den RUWE-Detektor (validierung.py)."""
    typen = ", ".join(f"'{t}'" for t in ASTROMETRISCHE_BAHNTYPEN)
    return (f"SELECT source_id, nss_solution_type, period, parallax\nFROM {konfig_abfrage['nss_tabelle']}\n"
            f"WHERE nss_solution_type IN ({typen}) AND parallax > {float(min_parallaxe_mas):.4f}")


def baue_kachel_abfrage(schicht: dict, konfig_abfrage: dict, konfig_galaxis: dict,
                        von_id: int, bis_id: int) -> str:
    """ADQL für EINE Kachel einer Schicht (Zahlenbereich der source_id, siehe kacheln.py)."""
    spalten = ["g.source_id", "g.ra", "g.dec", "g.l", "g.b", "g.parallax", "g.parallax_error",
               "g.parallax_over_error", "g.pmra", "g.pmdec", "g.radial_velocity",
               "g.phot_g_mean_mag", "g.bp_rp", "g.ruwe", *fehler_spalten(konfig_abfrage)]
    if konfig_abfrage.get("mit_staubwerten"):
        spalten += STAUB_SPALTEN
    verbindung = ""
    dr3_schluessel = "g.source_id"
    bruecke = str(konfig_abfrage.get("dr3_bruecke", "")).strip()
    if bruecke:
        # DR4: WISE-Zuordnung und Bailer-Jones-Entfernungen gibt es nur für DR3-Nummern
        # -> über die Brückentabelle zum gleichen Stern in DR3 (wie in der Kommandozeilen-Pipeline)
        spalten += ["n.dr3_source_id", "n.angular_distance AS dr3_abstand"]
        art = "JOIN" if schicht["entfernung"] == "bailer_jones" else "LEFT OUTER JOIN"
        verbindung += f"\n{art} {bruecke} AS n ON g.source_id = n.source_id AND n.probable_match = 'True'"
        dr3_schluessel = "n.dr3_source_id"
    if schicht.get("mit_wise"):
        spalten += ["w.w1mpro", "w.w2mpro", "w.w3mpro", "w.w4mpro", "w.ph_qual", "w.cc_flags", *WISE_FEHLER_SPALTEN]
        verbindung += _wise_verbindung(konfig_abfrage, dr3_schluessel)
        # 2MASS nur in den Schichten mit WISE (dort laufen die Detektoren und die Prüfung)
        tmass_spalten, tmass_join = tmass_verbindung(konfig_abfrage, dr3_schluessel)
        spalten += tmass_spalten + (TMASS_FEHLER_SPALTEN if tmass_spalten else [])
        verbindung += tmass_join
    if schicht["entfernung"] == "bailer_jones":
        # INNER JOIN: nur Sterne, für die es eine Entfernungsschätzung gibt
        spalten += ["d.r_med_geo", "d.r_lo_geo", "d.r_hi_geo"]
        verbindung += f"\nJOIN {konfig_galaxis['bailer_jones_tabelle']} AS d ON {dr3_schluessel} = d.source_id"
    q_spalten, q_join = fidelity_verbindung(konfig_abfrage, dr3_schluessel)
    spalten += q_spalten
    verbindung += q_join
    zusatz = str(konfig_abfrage.get("zusatz_bedingung", "")).strip()
    return (f"SELECT {', '.join(spalten)}\nFROM {konfig_abfrage['gaia_tabelle']} AS g{verbindung}\n"
            f"WHERE g.source_id BETWEEN {int(von_id)} AND {int(bis_id)}\n  AND ({schicht['bedingung']})"
            + (f"\n  AND ({zusatz})" if zusatz else ""))


# Messfehler der Infrarot-Helligkeiten: Ohne sie zählt ein Stern an der Nachweisgrenze (Signal/Rauschen 3)
# genauso wie ein sauber gemessener – an echten Daten stieg die Trefferquote des Infrarot-Detektors darum
# mit schwächerem W3 von 0,8 % auf 3,9 % (siehe detektoren.finde_infrarot_ueberschuss).
WISE_FEHLER_SPALTEN = ["w.w1mpro_error", "w.w3mpro_error", "w.w4mpro_error",
                       # Verschmelzung im WISE-Bildpunkt (6–12″): weitere Gaia-Sterne an derselben WISE-Quelle,
                       # Abstand der Zuordnung, ausgedehnte Quelle (Galaxie)
                       "x.number_of_mates AS wise_mates", "x.angular_distance AS wise_abstand", "w.ext_flag"]
TMASS_FEHLER_SPALTEN = ["t.ks_msigcom"]


def _wise_verbindung(konfig_abfrage: dict, dr3_schluessel: str) -> str:
    return (f"\nLEFT OUTER JOIN {konfig_abfrage['wise_crossmatch']} AS x ON {dr3_schluessel} = x.source_id"
            f"\nLEFT OUTER JOIN {konfig_abfrage['wise_katalog']} AS w ON x.allwise_oid = w.allwise_oid")


def baue_ir_fehler_abfrage(schicht: dict, konfig_abfrage: dict, von_id: int, bis_id: int) -> str:
    """Nur die Infrarot-Messfehler (WISE, 2MASS) EINER schon geladenen Kachel (zum Nachtragen).
    Gleiche Zuordnung wie beim Laden – bei DR4 über die DR3-Brücke."""
    verbindung, dr3_schluessel = "", "g.source_id"
    bruecke = str(konfig_abfrage.get("dr3_bruecke", "")).strip()
    if bruecke:
        verbindung += f"\nLEFT OUTER JOIN {bruecke} AS n ON g.source_id = n.source_id AND n.probable_match = 'True'"
        dr3_schluessel = "n.dr3_source_id"
    verbindung += _wise_verbindung(konfig_abfrage, dr3_schluessel)
    tmass_spalten, tmass_join = tmass_verbindung(konfig_abfrage, dr3_schluessel)
    # Gaias eigene Fehler gleich mit: EINE Abfrage je Kachel statt zwei (das Nachtragen dauert ~6 min je Kachel)
    spalten = ["g.source_id", *WISE_FEHLER_SPALTEN] + (TMASS_FEHLER_SPALTEN if tmass_spalten else []) + fehler_spalten(konfig_abfrage)
    zusatz = str(konfig_abfrage.get("zusatz_bedingung", "")).strip()
    return (f"SELECT {', '.join(spalten)}\nFROM {konfig_abfrage['gaia_tabelle']} AS g{verbindung}{tmass_join}\n"
            f"WHERE g.source_id BETWEEN {int(von_id)} AND {int(bis_id)}\n  AND ({schicht['bedingung']})"
            + (f"\n  AND ({zusatz})" if zusatz else ""))


def baue_tmass_abfrage(schicht: dict, konfig_abfrage: dict, von_id: int, bis_id: int) -> str:
    """Nur die 2MASS-Helligkeiten (J, H, Ks) und ihre Güte EINER schon geladenen Kachel (zum Nachtragen)."""
    verbindung, dr3_schluessel = "", "g.source_id"
    bruecke = str(konfig_abfrage.get("dr3_bruecke", "")).strip()
    if bruecke:
        verbindung += f"\nLEFT OUTER JOIN {bruecke} AS n ON g.source_id = n.source_id AND n.probable_match = 'True'"
        dr3_schluessel = "n.dr3_source_id"
    spalten, tmass_join = tmass_verbindung(konfig_abfrage, dr3_schluessel)
    zusatz = str(konfig_abfrage.get("zusatz_bedingung", "")).strip()
    return (f"SELECT g.source_id, {', '.join(spalten)}\nFROM {konfig_abfrage['gaia_tabelle']} AS g{verbindung}{tmass_join}\n"
            f"WHERE g.source_id BETWEEN {int(von_id)} AND {int(bis_id)}\n  AND ({schicht['bedingung']})"
            + (f"\n  AND ({zusatz})" if zusatz else ""))


# =====================================================================
#  Kandidaten-Prüfung: Archivdaten für viele Kandidaten auf einmal
# =====================================================================
def baue_pruef_abfragen(dr3_ids: list[int], konfig_abfrage: dict, k: dict) -> tuple[str, str]:
    """Zwei ADQL-Abfragen für ALLE Kandidaten zusammen (schont das Archiv).

    1) Gaia-Klassifikation, Veränderlichkeit, WISE-Zuordnung und WISE-Qualität
    2) Helle Gaia-Nachbarn innerhalb der WISE-Auflösung (Positionssuche mit CONTAINS)
    Immer gegen DR3 (dafür gibt es die AllWISE-Zuordnung).
    """
    ids = ", ".join(str(int(i)) for i in dr3_ids)
    gaia = "gaiadr3.gaia_source"
    haupt = f"""SELECT g.source_id, g.ra, g.dec, g.phot_g_mean_mag, g.phot_variable_flag,
       g.classprob_dsc_combmod_galaxy, g.classprob_dsc_combmod_quasar, g.in_galaxy_candidates,
       x.angular_distance, x.number_of_neighbours, x.number_of_mates,
       w.ext_flag, w.var_flag, w.w3mpro_error, w.w4mpro_error
FROM {gaia} AS g
LEFT OUTER JOIN {konfig_abfrage['wise_crossmatch']} AS x ON g.source_id = x.source_id
LEFT OUTER JOIN {konfig_abfrage['wise_katalog']} AS w ON x.allwise_oid = w.allwise_oid
WHERE g.source_id IN ({ids})"""
    radius_grad = float(k["nachbar_radius_bogensek"]) / 3600.0
    nachbarn = f"""SELECT c.source_id AS ziel, n.source_id AS nachbar, n.phot_g_mean_mag AS g,
       DISTANCE(POINT(c.ra, c.dec), POINT(n.ra, n.dec)) * 3600.0 AS abstand
FROM {gaia} AS c
JOIN {gaia} AS n ON 1 = CONTAINS(POINT(n.ra, n.dec), CIRCLE(c.ra, c.dec, {radius_grad:.8f}))
WHERE c.source_id IN ({ids}) AND n.source_id <> c.source_id
  AND n.phot_g_mean_mag < c.phot_g_mean_mag + {float(k['nachbar_mag_differenz']):.2f}"""
    return haupt, nachbarn
