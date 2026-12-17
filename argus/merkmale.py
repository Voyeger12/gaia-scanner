"""Welche Messwerte die KI sieht, und welche sie beim Bewerten verdeckt. Einzige Quelle für alle Verfahren.

Absichtlich NICHT dabei: Himmelsposition (sonst lernt sie das Teleskop statt der Sterne), Ergebnisse unserer Detektoren
(sonst schreibt sie ab) und Temperatur/Metallgehalt aus Gaia (selbst schon geschätzt).
"""

import numpy as np
import pandas as pd

# Farben immer gegen G: So ändert ein verdeckter Infrarotwert nicht mehrere Merkmale zugleich.
INFRAROT = {"g_j": "j_m", "g_h": "h_m", "g_ks": "ks_m", "g_w1": "w1mpro", "g_w2": "w2mpro", "g_w3": "w3mpro", "g_w4": "w4mpro"}
BEWERTET = ["abs_g", "bp_rp", *INFRAROT, "lg_ruwe", "lg_rauschen", "lg_tempo", "farbguete"]
# Nur Begleitwissen: sagt, wie genau gemessen wurde, kann selbst aber nicht "auffällig" sein
UMGEBUNG = {"nachbar": "ir_nachbar_abstand", "wise_versatz": "wise_abstand", "ausgedehnt": "ext_flag", "wise_gruppe": "wise_mates",
            "doppelbild": "ipd_frac_multi_peak", "schiefes_bild": "ipd_gof_harmonic_amplitude"}   # erklärt fremdes Licht
# Aus Versatz und Nachbarabstand berechnet (fremdlicht); immer am Ende, damit die Nummern der übrigen gleich bleiben
FREMDLICHT = ["fremdlicht_mag", "lg_fremdlicht", "ueberlapp_w4"]
BILDSCHAERFE_W4 = 12.0   # Bogensekunden (volle Halbwertsbreite; W1 bis W3: 6,1 bis 6,5; Wright et al. 2010)
KONTEXT = ["g_mag", "lg_schaerfe_g", "lg_schaerfe_parallaxe", *UMGEBUNG, *FREMDLICHT]
MERKMALE = BEWERTET + KONTEXT

# Was gemeinsam verdeckt wird. Ohne Gruppen verrät ein zu helles W4, dass auch W3 hell ist: Der Überschuss
# sähe dann "passend" aus und bliebe unentdeckt.
GRUPPEN = [[m] for m in BEWERTET] + [["g_w3", "g_w4"], ["g_w1", "g_w2", "g_w3", "g_w4"], list(INFRAROT)]
# Vier getrennte Fragen mit je eigener Fehlalarmquote. Teilten sich alle Merkmale eine Quote, nähmen Ausreißer bei RUWE
# oder Tempo dem Staub die Plätze weg.
FRAGEN = {"Staub": ["g_w3", "g_w4"], "Infrarot": ["g_j", "g_h", "g_ks", "g_w1", "g_w2"],
          "Licht": ["abs_g", "bp_rp", "farbguete"], "Bewegung": ["lg_ruwe", "lg_rauschen", "lg_tempo"]}
PAARE = [(g, m) for g, namen in enumerate(GRUPPEN) for m in namen]   # (Nummer der Gruppe, geprüftes Merkmal)

SPALTEN = ["source_id", "abs_g", "phot_g_mean_mag", "bp_rp", *INFRAROT.values(), "ph_qual", "ruwe", "astrometric_excess_noise",
           "v_tan_kms", "farbguete_c_stern", "phot_g_mean_flux_over_error", "parallax_over_error", *UMGEBUNG.values(),
           "phot_bp_mean_flux_over_error", "phot_rp_mean_flux_over_error", "ks_msigcom", "w1mpro_error", "w3mpro_error", "w4mpro_error"]


def _lg(werte: pd.Series) -> np.ndarray:
    """Zehnerlogarithmus; was nicht positiv ist, gilt als nicht gemessen."""
    a = werte.to_numpy(float)
    return np.log10(np.where(a > 0, a, np.nan))


def fremdlicht(versatz: np.ndarray, nachbar: np.ndarray) -> dict[str, np.ndarray]:
    """Schätzt, wie viel WISE-Licht vom nächsten Nachbarn stammt, obwohl dessen Helligkeit unbekannt ist.

    Verschmelzen zwei Sterne im WISE-Bild, liegt der gemessene Ort im Schwerpunkt ihres Lichts. Mit dem Lichtanteil f des
    Nachbarn im Abstand d ist der Versatz f * d, also f = Versatz / d. Geprüft an 55 000 Sternen mit Nachbarn in 2 bis 5
    Bogensekunden: zusätzliches W1-Licht 0,178 mag gemessen, 0,165 mag aus f erwartet (f = 0,1 bis 0,2)."""
    with np.errstate(divide="ignore", invalid="ignore"):
        f = np.clip(versatz / nachbar, 0, 0.9)
        return {"fremdlicht_mag": -2.5 * np.log10(1 - f), "lg_fremdlicht": np.log10(np.maximum(f, 1e-4)),
                "ueberlapp_w4": np.exp(-4 * np.log(2) * (nachbar / BILDSCHAERFE_W4) ** 2)}


def berechne(df: pd.DataFrame) -> np.ndarray:
    """Sterne -> Tabelle (Sterne x Merkmale). NaN = nicht gemessen; es wird nichts geraten."""
    g = df["phot_g_mean_mag"].to_numpy(float)
    m = {"abs_g": df["abs_g"], "bp_rp": df["bp_rp"], "lg_ruwe": _lg(df["ruwe"]),
         "lg_rauschen": np.log10(1 + df["astrometric_excess_noise"].to_numpy(float)), "lg_tempo": _lg(df["v_tan_kms"]),
         "farbguete": df["farbguete_c_stern"], "g_mag": g, "lg_schaerfe_g": _lg(df["phot_g_mean_flux_over_error"]),
         "lg_schaerfe_parallaxe": _lg(df["parallax_over_error"])} | {n: df[s] for n, s in UMGEBUNG.items()}
    m |= fremdlicht(df["wise_abstand"].to_numpy(float), df["ir_nachbar_abstand"].to_numpy(float))
    guete = df["ph_qual"].fillna("").astype(str).str.ljust(4)
    for name, band in INFRAROT.items():
        farbe = g - df[band].to_numpy(float)
        if band.startswith("w"):   # WISE: "U" und "X" sind nur Obergrenzen, keine Messungen
            farbe = np.where(guete.str[int(band[1]) - 1].isin(["A", "B", "C"]), farbe, np.nan)
        m[name] = farbe
    return np.column_stack([np.asarray(m[n], dtype=np.float32) for n in MERKMALE])


def messfehler(df: pd.DataFrame) -> np.ndarray:
    """Bekannte Messfehler der bewerteten Merkmale (Sterne x BEWERTET); 0, wo der Katalog keinen nennt."""
    aus = np.zeros((len(df), len(BEWERTET)), dtype=np.float32)
    s_bp, s_rp = (df[f"phot_{b}_mean_flux_over_error"].to_numpy(float) for b in ("bp", "rp"))
    mag_je_anteil = 2.5 / np.log(10)   # relativer Fehler des Lichtstroms -> Größenklassen
    aus[:, BEWERTET.index("bp_rp")] = np.nan_to_num(mag_je_anteil * np.hypot(1 / s_bp, 1 / s_rp))
    for name, spalte in (("g_ks", "ks_msigcom"), ("g_w1", "w1mpro_error"), ("g_w3", "w3mpro_error"), ("g_w4", "w4mpro_error")):
        aus[:, BEWERTET.index(name)] = np.nan_to_num(df[spalte].to_numpy(float))
    return aus
