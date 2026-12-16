"""Eine DR4-Kachel in kleinen Schritten laden statt mit einer Riesen-Abfrage.

Anlass (15.12.2026): Die bisherige Abfrage verknüpfte sieben große Tabellen und brauchte ~20 Minuten je Kachel, der ganze
Himmel also 2½ Tage. Einzeln abgefragt antwortet jede Tabelle in 10–60 Sekunden. Schritte:
  1. gaia_source: alle Gaia-Werte der Kachel
  2. Doppelsterne, deren Parallaxe in gaia_source FEHLT (bekannter DR4-Fehler, ~3 Mio.): aus den nss-Tabellen
  3. WISE + 2MASS: über Ort und Eigenbewegung aus DR4 im Original-Infrarotarchiv (infrarot_abgleich.py)
  4. dr3_neighbourhood: alte Nummer desselben Sterns – nur zum Nachschlagen in Katalogen, die DR4 noch nicht kennen
     (SIMBAD, Planeten, APOGEE/GALAH). Fällt dieser Schritt aus, fehlt nur das.
  5. Bahnen und Begleitermassen aus nss_two_body_orbit, nss_acceleration_astro und nss_masses
Verbunden wird hier mit pandas, immer über ganze Zahlen (19-stellige Nummern!).
"""

from __future__ import annotations

import logging
from concurrent.futures import ThreadPoolExecutor
from typing import Callable

import numpy as np
import pandas as pd

from . import archiv, infrarot_abgleich

log = logging.getLogger(__name__)

Lader = Callable[..., pd.DataFrame]      # lade(adql, hochladen=None | Tabelle "nummern") -> Tabelle

AP_SPALTEN = ["g.teff", "g.logg", "g.mh", "g.ap_origin"]
# Spalten der Doppelstern-Ergebnisse im Katalog
NSS_SPALTEN = ["nss_typ", "nss_periode", "nss_exzentrizitaet", "nss_signifikanz", "nss_gof", "nss_beschleunigung", "nss_a0_mas",
               "m1", "m1_lo", "m1_hi", "m2", "m2_lo", "m2_hi", "begleiter_licht", "masse_methode"]


def _bereich(kuerzel: str, von: int, bis: int) -> str:
    return f"{kuerzel}.source_id BETWEEN {int(von)} AND {int(bis)}"


def gaia_spalten(konfig_abfrage: dict) -> list[str]:
    return ["g.source_id", "g.ra", "g.dec", "g.l", "g.b", "g.parallax", "g.parallax_error", "g.parallax_over_error",
            "g.pmra", "g.pmdec", "g.radial_velocity", "g.phot_g_mean_mag", "g.bp_rp", "g.ruwe",
            *archiv.fehler_spalten(konfig_abfrage), *AP_SPALTEN]


def baue_gaia(schicht: dict, konfig_abfrage: dict, von: int, bis: int) -> str:
    return (f"SELECT {', '.join(gaia_spalten(konfig_abfrage))}\nFROM {konfig_abfrage['gaia_tabelle']} AS g\n"
            f"WHERE {_bereich('g', von, bis)}\n  AND ({schicht['bedingung']})\n  AND ({konfig_abfrage['zusatz_bedingung']})")


def baue_fehlende_doppelsterne(schicht: dict, konfig_abfrage: dict, von: int, bis: int, tabelle: str) -> str:
    """Sterne ohne Parallaxe in gaia_source, die laut Doppelstern-Tabelle die Bedingung der Schicht erfüllen.
    Parallaxe und Eigenbewegung kommen aus der Doppelstern-Lösung, alles andere aus gaia_source."""
    aus_nss = {"parallax", "parallax_error", "pmra", "pmdec", "pmra_error", "pmdec_error"}
    spalten = []
    for s in gaia_spalten(konfig_abfrage):
        name = archiv.spalten_name(s)
        spalten.append(f"o.{name}" if name in aus_nss else
                       "o.parallax / o.parallax_error AS parallax_over_error" if name == "parallax_over_error" else s)
    bedingung = schicht["bedingung"].replace("g.parallax_over_error", "o.parallax / o.parallax_error").replace("g.parallax", "o.parallax")
    return (f"SELECT {', '.join(spalten)}, o.significance AS nss_signifikanz\nFROM {tabelle} AS o\n"
            f"JOIN {konfig_abfrage['gaia_tabelle']} AS g ON g.source_id = o.source_id\n"
            f"WHERE {_bereich('o', von, bis)}\n  AND ({bedingung})\n  AND g.parallax IS NULL")


def baue_bruecke(schicht: dict, konfig_abfrage: dict, von: int, bis: int) -> str:
    return (f"SELECT n.source_id, n.dr3_source_id, n.angular_distance AS dr3_abstand\nFROM {konfig_abfrage['gaia_tabelle']} AS g\n"
            f"JOIN {konfig_abfrage['dr3_bruecke']} AS n ON n.source_id = g.source_id\n"
            f"WHERE {_bereich('g', von, bis)}\n  AND ({schicht['bedingung']})\n  AND n.probable_match = 'True'")


def baue_nss(konfig_abfrage: dict, von: int, bis: int) -> dict[str, str]:
    """Bahnen, Beschleunigungen und Massen aller Doppelsterne im Nummernbereich (wenige Tausend)."""
    n = konfig_abfrage["nss_dr4"]
    return {
        "bahnen": "SELECT o.source_id, o.solution_type AS nss_typ, o.period AS nss_periode, o.eccentricity AS nss_exzentrizitaet, "
                  f"o.significance AS nss_signifikanz, o.gof AS nss_gof, o.semi_major_axis AS nss_a0_mas\nFROM {n['bahnen']} AS o\n"
                  f"WHERE {_bereich('o', von, bis)} AND (o.parallax > 2.0 OR o.parallax IS NULL)",
        "beschleunigung": "SELECT o.source_id, o.solution_type AS nss_typ, o.acceleration_ra, o.acceleration_dec, "
                          f"o.significance AS nss_signifikanz, o.gof AS nss_gof\nFROM {n['beschleunigung']} AS o\n"
                          f"WHERE {_bereich('o', von, bis)} AND o.parallax > 2.0",
        "massen": "SELECT m.source_id, m.m1, m.m1_lower AS m1_lo, m.m1_upper AS m1_hi, m.m2, m.m2_lower AS m2_lo, m.m2_upper AS m2_hi, "
                  f"m.fluxratio AS begleiter_licht, m.combination_method AS masse_methode\nFROM {n['massen']} AS m\n"
                  f"WHERE {_bereich('m', von, bis)}"}


def fasse_nss(bahnen: pd.DataFrame, beschleunigung: pd.DataFrame, massen: pd.DataFrame) -> pd.DataFrame:
    """Eine Zeile je Stern. Mehrere Lösungen: echte Bahn vor Beschleunigung, schlecht bestimmte Bahnen zuletzt, dann die
    mit der höchsten Signifikanz. Massen: bei mehreren Bahnen (enges + weites Paar) die größte Untergrenze der Begleitermasse."""
    b = beschleunigung.copy()
    if len(b):
        b["nss_beschleunigung"] = np.hypot(pd.to_numeric(b["acceleration_ra"], errors="coerce"), pd.to_numeric(b["acceleration_dec"], errors="coerce"))
    alle = pd.concat([bahnen.assign(_rang=0), b.assign(_rang=1)], ignore_index=True)
    if len(alle):
        alle.loc[alle["nss_typ"].astype("string").str.contains("PoorlyConstrained", na=False), "_rang"] = 2
        alle["nss_signifikanz"] = pd.to_numeric(alle["nss_signifikanz"], errors="coerce")
        alle = alle.sort_values(["_rang", "nss_signifikanz"], ascending=[True, False], kind="stable").drop_duplicates("source_id")
    m = massen.copy()
    if len(m):
        m["_m2"] = pd.to_numeric(m["m2_lo"], errors="coerce").fillna(-1.0)
        m = m.sort_values("_m2", ascending=False, kind="stable").drop_duplicates("source_id").drop(columns="_m2")
    ergebnis = alle.merge(m, on="source_id", how="outer") if len(alle) and len(m) else (alle if len(alle) else m)
    return ergebnis.reindex(columns=["source_id", *NSS_SPALTEN])


def lade_wackeln(schicht: dict, konfig_abfrage: dict, von: int, bis: int, kachel: pd.DataFrame, lader: Lader) -> pd.DataFrame:
    """Für Kacheln von früher: gemessenes Wackeln je Einzelmessung und Bahngröße. Die Bahngröße gilt nur für dieselbe Bahn, die schon
    in der Kachel steht (gleiche Periode)."""
    rauschen, bahnen = _gleichzeitig([
        lambda: _im_bereich(lader, lambda a, b: (f"SELECT g.source_id, g.astrometric_excess_noise\nFROM {konfig_abfrage['gaia_tabelle']} AS g\n"
                                                 f"WHERE {_bereich('g', a, b)}\n  AND ({schicht['bedingung']})"), von, bis),
        lambda: _im_bereich(lader, lambda a, b: baue_nss(konfig_abfrage, a, b)["bahnen"], von, bis)])
    for t in (rauschen, bahnen):
        t["source_id"] = archiv.als_ganzzahl(t["source_id"]).astype("int64")
    gleich = bahnen.merge(kachel[["source_id", "nss_periode"]], on="source_id", suffixes=("", "_kachel"))
    periode, soll = (pd.to_numeric(gleich[s], errors="coerce").to_numpy(float) for s in ("nss_periode", "nss_periode_kachel"))
    gleich = gleich[np.abs(periode - soll) <= 1e-6 * np.abs(soll)].drop_duplicates("source_id")
    return (kachel[["source_id"]].merge(rauschen.drop_duplicates("source_id"), on="source_id", how="left")
            .merge(gleich[["source_id", "nss_a0_mas"]], on="source_id", how="left"))


def _gleichzeitig(auftraege: list[Callable[..., pd.DataFrame]]) -> list[pd.DataFrame]:
    """Unabhängige Abfragen nebeneinander (höchstens 3 – die Warteschlange des Archivs ist für alle da)."""
    import contextvars
    with ThreadPoolExecutor(max_workers=3, thread_name_prefix="dr4-schritt") as arbeiter:
        laeufe = [arbeiter.submit(contextvars.copy_context().run, a) for a in auftraege]
        return [lauf.result() for lauf in laeufe]


def _zu_langsam(fehler: Exception) -> bool:
    """Zeit- oder Speichergrenze des Archivs (ohne Anmeldung: 60 s je Auftrag) -> kleinere Portion versuchen."""
    return "Maximum execution time" in str(fehler) or archiv.ist_zu_gross(str(fehler))


def _im_bereich(lader: Lader, baue: Callable[[int, int], str], von: int, bis: int, tiefe: int = 0) -> pd.DataFrame:
    """Abfrage über einen Nummernbereich; reicht die Zeit nicht, zwei halbe Bereiche (bis zu 4-mal)."""
    try:
        return lader(baue(von, bis))
    except RuntimeError as fehler:
        if tiefe >= 4 or not _zu_langsam(fehler):
            raise
        mitte = (von + bis) // 2
        return _verbinde([_im_bereich(lader, baue, von, mitte, tiefe + 1), _im_bereich(lader, baue, mitte + 1, bis, tiefe + 1)])


def _verbinde(teile: list[pd.DataFrame]) -> pd.DataFrame:
    """Aneinanderhängen ohne leere Teile (die machten aus Ganzzahlen sonst Kommazahlen)."""
    voll = [t for t in teile if len(t)]
    return pd.concat(voll, ignore_index=True) if voll else teile[0]


def lade_alte_nummern(schicht: dict, konfig_abfrage: dict, von: int, bis: int, lader: Lader) -> pd.DataFrame:
    """Je Stern der nächste DR3-Partner: source_id, dr3_source_id (Ganzzahl mit Lücken), dr3_abstand."""
    partner = _im_bereich(lader, lambda a, b: baue_bruecke(schicht, konfig_abfrage, a, b), von, bis)
    partner["source_id"] = archiv.als_ganzzahl(partner["source_id"]).astype("int64")
    # "Int64" (Ganzzahl mit Lücken): Sterne ohne alte Nummer machten die 19-stellige Spalte sonst zur Kommazahl
    partner["dr3_source_id"] = archiv.als_ganzzahl(partner["dr3_source_id"])
    return partner.sort_values("dr3_abstand", kind="stable").drop_duplicates("source_id").reset_index(drop=True)


def _infrarot(df: pd.DataFrame, konfig_abfrage: dict, irsa: Lader) -> pd.DataFrame:
    """WISE- und 2MASS-Werte aller Sterne, in Portionen nebeneinander abgefragt."""
    epoche, n = float(konfig_abfrage["referenzepoche"]), int(konfig_abfrage["irsa_portion"])
    auftraege, zuordnung = [], []
    for katalog in ("wise", "tmass"):
        liste = infrarot_abgleich.suchliste(df, katalog, epoche)
        for i in range(0, len(liste), n):
            teil = liste.iloc[i:i + n].reset_index(drop=True)
            auftraege.append(lambda k=katalog, t=teil: irsa(infrarot_abgleich.baue_abfrage(k), hochladen=t))
            zuordnung.append(katalog)
    antworten = _gleichzeitig(auftraege)
    wise, tmass = (infrarot_abgleich.ordne_zu(df, _verbinde([a for a, k in zip(antworten, zuordnung) if k == katalog]), katalog, epoche,
                                              float(konfig_abfrage["ir_max_abstand_bogensek"])) for katalog in ("wise", "tmass"))
    return infrarot_abgleich.verbinde(wise, tmass)


def lade(schicht: dict, konfig_abfrage: dict, von: int, bis: int, lader: Lader, irsa: Lader,
         melde: Callable[[str, str], None] = lambda de, en: None) -> pd.DataFrame:
    """Eine Kachel der Schicht mit WISE, 2MASS, Bahnen und Massen. lader fragt das Gaia-Archiv, irsa das Infrarotarchiv."""
    melde("Gaia-Werte", "Gaia values")
    n = konfig_abfrage["nss_dr4"]
    haupt, *zusaetze = _gleichzeitig([
        lambda: _im_bereich(lader, lambda a, b: baue_gaia(schicht, konfig_abfrage, a, b), von, bis),
        *(lambda t=t: _im_bereich(lader, lambda a, b: baue_fehlende_doppelsterne(schicht, konfig_abfrage, a, b, n[t]), von, bis)  # type: ignore[misc]
          for t in ("bahnen", "beschleunigung"))])
    teile = [haupt]
    for zusatz in zusaetze:
        if len(zusatz):
            teile.append(zusatz.sort_values("nss_signifikanz", ascending=False, kind="stable").drop(columns="nss_signifikanz"))
    df = _verbinde(teile).drop_duplicates("source_id").reset_index(drop=True)
    if not len(df):
        return df
    df["source_id"] = archiv.als_ganzzahl(df["source_id"]).astype("int64")

    melde("Infrarot, Bahnen und Massen", "infrared, orbits and masses")
    arten = ("bahnen", "beschleunigung", "massen")

    def bruecke() -> pd.DataFrame:
        try:
            return lade_alte_nummern(schicht, konfig_abfrage, von, bis, lader)
        except archiv.DownloadAbgebrochen:
            raise
        except RuntimeError as fehler:            # nur Nachschlage-Nummern – dafür keine Kachel verwerfen; der Download
            log.warning("Alte Sternnummern nicht geladen (werden nachgetragen): %s", str(fehler)[:300])      # holt sie nach
            return pd.DataFrame({"source_id": pd.Series(dtype="int64"), "dr3_source_id": pd.Series(dtype="Int64"), "dr3_abstand": pd.Series(dtype=float)})
    with ThreadPoolExecutor(max_workers=1) as ir_arbeiter:         # das Infrarotarchiv arbeitet neben dem Gaia-Archiv her
        ir_lauf = ir_arbeiter.submit(_infrarot, df, konfig_abfrage, irsa)
        bahnen, beschleunigung, massen, partner = _gleichzeitig([
            *(lambda a=a: _im_bereich(lader, lambda x, y: baue_nss(konfig_abfrage, x, y)[a], von, bis) for a in arten), bruecke])  # type: ignore[misc]
        ir = ir_lauf.result()
    for t in (bahnen, beschleunigung, massen):
        t["source_id"] = archiv.als_ganzzahl(t["source_id"]).astype("int64")
    return (df.merge(partner, on="source_id", how="left").merge(ir, on="source_id", how="left")
            .merge(fasse_nss(bahnen, beschleunigung, massen), on="source_id", how="left"))
