"""Reine Rechenfunktionen (keine Ein-/Ausgabe) – dadurch leicht zu testen.

Einheiten in Gaia:
  parallax       -> Millibogensekunden (mas)
  pmra / pmdec   -> Millibogensekunden pro Jahr (mas/yr)
  Helligkeiten   -> Magnituden (mag); KLEINERE Zahl = HELLER

Teile dieses Pakets (jeder darf nur die vor ihm stehenden benutzen):
  grundlagen     Einheiten, Koordinaten und Geschwindigkeiten – braucht nichts aus den anderen Teilen.
  statistik      Robuste Statistik, Zufallstreffer und Fehlalarmraten.
  photometrie    Helligkeit und Farbe.
  bewegung       Raumbewegung: Vergleich mit der Scheibe, Sternpopulationen, Mitbeweger.
  entfernung     Entfernung aus der Parallaxe: Vorwissen, Nullpunkt, Ziehungen innerhalb der Fehler.
  staub          3D-Staubkarte (Edenhofer et al. 2024) verkleinern und entlang einer Blickrichtung aufsummieren.
  position       Himmelspositionen: Bewegung zwischen Epochen, Abstände, Partnersuche.
  bahn           Bahn eines Sterns im Milchstraßen-Potential (galpy).
  massen         Sternmassen und Prüfung, ob zwei Sterne aneinander gebunden sind.
  messfehler     Messfehler: viele mögliche wahre Werte ziehen (Monte-Carlo) und jede Ziehung durchrechnen.
"""

from __future__ import annotations

from . import bahn, bewegung, entfernung, grundlagen, massen, messfehler, photometrie, position, statistik, staub
from .grundlagen import (
    KM_PRO_AE, SEKUNDEN_PRO_JAHR, AE_PRO_PC, KMS_PRO_AE_PRO_JAHR, distanz_pc, tangentialgeschwindigkeit, ICRS_ZU_GALAKTISCH,
    galaktisch_kartesisch, raumgeschwindigkeit_galaktisch, galaktozentrischer_radius, sektor_volumen, PC_PRO_MYR_PRO_KMS)
from .statistik import (
    MAD_ZU_SIGMA, robuste_statistik, z_werte_in_farbklassen, normal_verteilung, wahrscheinlichkeit_ueber_schwelle, gespiegelte_fehlalarme,
    empirische_fdr, bh_q_werte, fisher_kombiniert, z_werte_gleitend, robuste_schwelle_je_klasse)
from .photometrie import absolute_helligkeit, hoehe_ueber_hauptreihe, farbguete_c_stern
from .bewegung import (
    querkomponente, himmelsebene, p_scheibenstern, geschwindigkeitsabstand, zufalls_mitbeweger, POPULATIONEN, geschwindigkeit_lsr, populations_wahrscheinlichkeit,
    populations_wahrscheinlichkeit_quer, tempo_gegen_lsr)
from .entfernung import ENTFERNUNG_SKALENLAENGE_PC, entfernung_posterior, wirksame_parallaxe, ziehe_entfernungen, nullpunkt_je_stern
from .staub import verkleinere_nest, baue_staubkarte, staub_entlang
from .position import MAS_PRO_GRAD, position_zur_epoche, winkelabstand_bogensek, partner_im_umkreis
from .bahn import galpy_c_vorbereiten, galpy_mit_c, integriere_bahn
from .massen import (
    G_PC_KMS2_PRO_MSONNE, HAUPTREIHE_M_G, HAUPTREIHE_MASSE, MASSE_WEISSER_ZWERG, MANN_BEREICH, ROTER_ZWERG_MIN_M_G, ROTER_ZWERG_MIN_BP_RP,
    masse_aus_ks, masse_aus_helligkeit, gebunden_pruefung)
from .messfehler import ziehe_messwerte, stuetzpunkte, korrelations_wurzel, bewegung_aus_ziehungen, mitbewegung_wahrscheinlichkeit, bindung_wahrscheinlichkeit

__all__ = [
    "galpy_c_vorbereiten", "querkomponente", "himmelsebene", "AE_PRO_PC", "ENTFERNUNG_SKALENLAENGE_PC", "G_PC_KMS2_PRO_MSONNE", "HAUPTREIHE_MASSE", "HAUPTREIHE_M_G", "ICRS_ZU_GALAKTISCH",
    "KMS_PRO_AE_PRO_JAHR", "KM_PRO_AE", "MAD_ZU_SIGMA", "MANN_BEREICH", "MASSE_WEISSER_ZWERG", "MAS_PRO_GRAD", "PC_PRO_MYR_PRO_KMS",
    "POPULATIONEN", "ROTER_ZWERG_MIN_BP_RP", "ROTER_ZWERG_MIN_M_G", "SEKUNDEN_PRO_JAHR", "absolute_helligkeit", "bahn", "baue_staubkarte",
    "bewegung", "bewegung_aus_ziehungen", "bh_q_werte", "bindung_wahrscheinlichkeit", "distanz_pc", "empirische_fdr", "entfernung",
    "entfernung_posterior", "farbguete_c_stern", "fisher_kombiniert", "galaktisch_kartesisch", "galaktozentrischer_radius", "galpy_mit_c",
    "gebunden_pruefung", "geschwindigkeit_lsr", "geschwindigkeitsabstand", "gespiegelte_fehlalarme", "grundlagen", "hoehe_ueber_hauptreihe",
    "integriere_bahn", "korrelations_wurzel", "masse_aus_helligkeit", "masse_aus_ks", "massen", "messfehler", "mitbewegung_wahrscheinlichkeit", "normal_verteilung",
    "nullpunkt_je_stern", "p_scheibenstern", "partner_im_umkreis", "photometrie", "populations_wahrscheinlichkeit",
    "populations_wahrscheinlichkeit_quer", "position", "position_zur_epoche", "raumgeschwindigkeit_galaktisch", "robuste_schwelle_je_klasse",
    "robuste_statistik", "sektor_volumen", "statistik", "staub", "staub_entlang", "stuetzpunkte", "tangentialgeschwindigkeit", "tempo_gegen_lsr",
    "verkleinere_nest", "wahrscheinlichkeit_ueber_schwelle", "winkelabstand_bogensek", "wirksame_parallaxe", "z_werte_gleitend",
    "z_werte_in_farbklassen", "ziehe_entfernungen", "ziehe_messwerte", "zufalls_mitbeweger",
]
