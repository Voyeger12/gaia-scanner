"""Gegenprobe des Infrarot-Detektors mit veröffentlichten Katalogen.

1. Cotten & Song (2016, ApJS 225, 15): rund 1750 helle Sterne (Tycho-2) mit Infrarot-Überschuss durch Staubscheiben,
   einzeln geprüft. Wie viele davon finden wir (Trefferquote), und woran scheitert es beim Rest?
2. Project Hephaistos (Suazo et al. 2024, MNRAS 531, 695): sieben M-Zwerge, die als Kandidaten für
   Dyson-Sphären vorgeschlagen wurden. Würde unser Detektor sie melden?

Wichtig: Beides sind keine "Wahrheiten". Für Cotten & Song zählt auch Überschuss bei längeren Wellenlängen
(Spitzer, Herschel), den WISE gar nicht sehen kann. Und für drei Hephaistos-Kandidaten (A, B, G) fanden Ren, Garrett
& Siemion (2024) Radioquellen daneben – vermutlich staubige Hintergrundgalaxien im selben WISE-Bildpunkt.
"""

from __future__ import annotations

from pathlib import Path

import numpy as np
import pandas as pd

from . import detektoren
from .konfiguration import fehler_faktor

COTTEN_SONG = "J/ApJS/225/15"

# D und E hat das James-Webb-Teleskop aufgelöst (Zackrisson et al. 2026, arXiv:2607.09460): staubige Galaxien etwa 1″ neben
# dem Stern. Ein wiedergefundener Kandidat zeigt also nur, dass der Detektor anschlägt – nicht, dass etwas Besonderes da ist.
# Suazo et al. (2024), Tabelle 5; Entfernung (pc, Bailer-Jones), Temperatur (K) und Anteil des aufgefangenen Lichts γ
HEPHAISTOS = [
    {"name": "A", "dr3": 3496509309189181184, "distanz_pc": 142.9, "t_k": 138, "gamma": 0.08, "radioquelle": True},
    {"name": "B", "dr3": 4843191593270342656, "distanz_pc": 211.6, "t_k": 275, "gamma": 0.06, "radioquelle": True},
    {"name": "C", "dr3": 4649396037451459712, "distanz_pc": 219.4, "t_k": 187, "gamma": 0.14, "radioquelle": False},
    {"name": "D", "dr3": 2660349163149053824, "distanz_pc": 211.5, "t_k": 178, "gamma": 0.16, "radioquelle": False,
     "geklaert": "Hintergrundgalaxie, z = 0,92 (JWST)"},
    {"name": "E", "dr3": 3190232820489766656, "distanz_pc": 274.7, "t_k": 180, "gamma": 0.08, "radioquelle": False,
     "geklaert": "Hintergrundgalaxie, z = 0,41 (JWST)"},
    {"name": "F", "dr3": 2956570141274256512, "distanz_pc": 265.0, "t_k": 137, "gamma": 0.03, "radioquelle": False},
    {"name": "G", "dr3": 2644370304260053376, "distanz_pc": 249.9, "t_k": 100, "gamma": 0.13, "radioquelle": True},
]


def lade_cotten_song(spiegel: list[str], cache: Path) -> pd.DataFrame:
    """Beide Tabellen (geprüft = "prime", zweite Wahl = "reserve") mit Ort in Grad (J2000). Einmal laden, dann lokal."""
    from . import archiv
    if cache.is_file():
        return pd.read_parquet(cache)
    teile = []
    for tabelle, klasse in (("table3", "prime"), ("table4", "reserve")):
        t = archiv.lade_vizier_spalten(f"{COTTEN_SONG}/{tabelle}", ["Name", "RAJ2000", "DEJ2000", "Dist"], spiegel, timeout_s=300)
        teile.append(pd.DataFrame({"name": t["Name"], "klasse": klasse, "ra": _grad(t["RAJ2000"], 15.0),
                                   "dec": _grad(t["DEJ2000"], 1.0), "distanz_pc": pd.to_numeric(t["Dist"], errors="coerce")}))
    df = pd.concat(teile, ignore_index=True).dropna(subset=["ra", "dec"])
    cache.parent.mkdir(parents=True, exist_ok=True)
    df.to_parquet(cache, index=False)
    return df


def _grad(spalte: pd.Series, faktor: float) -> np.ndarray:
    """"12 30 45.6" oder "-00 10 20" (oder schon Dezimalgrad) -> Grad. faktor 15 für Stunden."""
    def eins(text) -> float:
        teile = str(text).replace(":", " ").split() or ["-"]               # leer -> keine Zahl -> NaN
        try:
            if len(teile) == 1:
                return float(teile[0])
            wert = sum(abs(float(t)) / 60.0 ** i for i, t in enumerate(teile))
        except ValueError:
            return float("nan")
        return faktor * (-wert if teile[0].startswith("-") else wert)      # "-00": Vorzeichen steht nur im Text
    return np.array([eins(t) for t in spalte], dtype=float)


def _einheitsvektor(ra, dec) -> np.ndarray:
    a, d = np.radians(np.asarray(ra, float)), np.radians(np.asarray(dec, float))
    return np.column_stack([np.cos(d) * np.cos(a), np.cos(d) * np.sin(a), np.sin(d)])


def ordne_zu(sterne: pd.DataFrame, liste: pd.DataFrame, epoche: float, max_bogensek: float = 3.0, max_g: float = 13.0) -> np.ndarray:
    """Zeilennummer in 'sterne' je Listeneintrag (-1 = nicht da). Gaia misst für 'epoche' (DR4: 2017,5), die Liste gilt für
    2000,0: Darum werden die Gaia-Orte erst um diese Jahre Eigenbewegung zurückgerechnet (nahe Sterne laufen bis zu
    mehreren Bogensekunden). Nur Sterne heller als max_g – die Liste stammt aus Tycho-2."""
    from scipy.spatial import cKDTree
    hell = np.flatnonzero(sterne["phot_g_mean_mag"].to_numpy(float) < max_g)
    if not len(hell) or not len(liste):
        return np.full(len(liste), -1)
    s = sterne.iloc[hell]
    dec, jahre = s["dec"].to_numpy(float), float(epoche) - 2000.0
    ra0 = s["ra"].to_numpy(float) - jahre * np.nan_to_num(s["pmra"].to_numpy(float)) / np.cos(np.radians(dec)) / 3.6e6
    dec0 = dec - jahre * np.nan_to_num(s["pmdec"].to_numpy(float)) / 3.6e6
    abstand, i = cKDTree(_einheitsvektor(ra0, dec0)).query(_einheitsvektor(liste["ra"], liste["dec"]))
    return np.where(abstand < np.radians(max_bogensek / 3600.0), hell[i], -1)


# Gründe, aus denen die Herkunft eines klar gemessenen Überschusses offen bleibt (detektoren.infrarot.vorbehalte)
OFFEN = {"nachbar": "offen: Nachbarstern", "bild": "offen: Bild passt nicht zu einem Punkt", "unter_nachweisgrenze": "offen: ohne Überschuss wäre der Stern für WISE unsichtbar",
         "fremdes_licht": "offen: Umgebung leuchtet selbst"}


def infrarot_bewertung(vorbereitet: pd.DataFrame, konfig_ir: dict) -> pd.DataFrame:
    """z-Wert und Grund für JEDEN Stern (nicht nur Treffer), in der Reihenfolge der Eingabe. Alles kommt vom echten Detektor mit den echten
    Einstellungen: "belegt" | "offen: …" (Überschuss klar gemessen, Herkunft nicht gesichert) | "unter der Schwelle" | "nicht bewertet" (keine
    saubere Messung, oder kein Überschuss und für WISE zu schwach)."""
    from .detektoren import infrarot
    offen_liste: list[pd.DataFrame] = []
    belegt = detektoren.finde_infrarot_ueberschuss(vorbereitet, konfig_ir, offen_aus=offen_liste)
    offen = offen_liste[0].set_index("source_id")["ir_vorbehalt"]
    staerke = infrarot.bewerte_infrarotfarben(vorbereitet, konfig_ir)[infrarot.Z_SPALTEN].max(axis=1).to_numpy(float)
    nummer = vorbereitet["source_id"]
    vorbehalt = nummer.map(offen[~offen.index.duplicated()]).map(OFFEN)
    grund = np.select([nummer.isin(belegt["source_id"]), vorbehalt.notna(), np.isfinite(staerke)], ["belegt", vorbehalt.fillna(""), "unter der Schwelle"], "nicht bewertet")
    return pd.DataFrame({"source_id": nummer.to_numpy(), "z": staerke, "grund": grund})


def vergleiche_cotten_song(vorbereitet: pd.DataFrame, bewertung: pd.DataFrame, liste: pd.DataFrame, epoche: float) -> dict:
    """Trefferquote je Klasse (mit Gründen) und der umgekehrte Blick: Wie viele unserer HELLEN Treffer sind schon bekannt?"""
    zeile = ordne_zu(vorbereitet, liste, epoche)
    da = zeile >= 0
    ergebnis: dict = {"liste": int(len(liste)), "im_katalog": int(da.sum()), "klassen": {}}
    grund, z = bewertung["grund"].to_numpy(), bewertung["z"].to_numpy(float)
    for klasse in ("prime", "reserve"):
        i = zeile[da & (liste["klasse"].to_numpy() == klasse)]
        g = pd.Series(grund[i]).value_counts()
        bewertet = int(len(i) - g.get("nicht bewertet", 0))
        gefunden = int(g.get("belegt", 0))
        offen = int(sum(n for k, n in g.items() if str(k).startswith("offen")))
        zi = z[i][np.isfinite(z[i])]
        ergebnis["klassen"][klasse] = {
            "im_katalog": int(len(i)), "bewertet": bewertet, "gefunden": gefunden, "offen": offen,
            # Höchstens findbar: Bei den übrigen misst WISE keinen Überschuss über der Schwelle (er liegt bei längeren Wellenlängen oder ist knapper)
            "mit_ueberschuss": gefunden + offen, "ohne_ueberschuss_in_wise": int(g.get("unter der Schwelle", 0)),
            "quote_bewertet": round(gefunden / bewertet, 3) if bewertet else None,
            "gruende": {str(k): int(v) for k, v in g.items()},
            "median_z": round(float(np.median(zi)), 2) if len(zi) else None,
            "anteil_ueber_3_sigma": round(float(np.mean(zi > 3)), 3) if len(zi) else None}
    # Umgekehrt: nur im Helligkeitsbereich der Liste (Tycho-2 ist bis V ~ 11 weitgehend vollständig)
    hell = vorbereitet["phot_g_mean_mag"].to_numpy(float) < 11.0
    unsere = np.flatnonzero(hell & (grund == "belegt"))
    bekannt = np.isin(unsere, zeile[da])
    ergebnis["unsere_hellen_treffer"] = {"g_max": 11.0, "bewertet": int((hell & (grund != "nicht bewertet")).sum()),
                                         "treffer": int(len(unsere)), "in_der_liste": int(bekannt.sum()),
                                         "anteil_bekannt": round(float(bekannt.mean()), 3) if len(unsere) else None}
    return ergebnis


def bewerte_hephaistos(vorbereitet: pd.DataFrame, bewertung: pd.DataFrame) -> list[dict]:
    """Je Kandidat: unser z-Wert und ob er gemeldet würde (vorbereitet muss die Kandidaten schon enthalten)."""
    nummer = vorbereitet["dr3_source_id" if "dr3_source_id" in vorbereitet.columns else "source_id"].astype("int64").to_numpy()
    aus = []
    for k in HEPHAISTOS:
        i = np.flatnonzero(nummer == k["dr3"])
        eintrag = {**k, "dr3": str(k["dr3"])}                  # als Text: 19 Stellen sind für JavaScript zu lang
        if not len(i):
            aus.append({**eintrag, "grund": "nicht geladen", "z": None})
            continue
        b = bewertung.iloc[i[0]]
        aus.append({**eintrag, "grund": str(b["grund"]), "z": round(float(b["z"]), 2) if np.isfinite(b["z"]) else None,
                    "unsere_distanz_pc": round(float(vorbereitet["distanz_pc"].iloc[i[0]]), 1)})
    return aus


def _lade_sterne_schrittweise(nummern: list[int], konfig_abfrage: dict) -> pd.DataFrame:
    """Wenige Sterne mit allen Spalten einer Kachel. Die Verknüpfung mit WISE und 2MASS läuft im Archiv für einzelne
    Sterne in das Zeitlimit (60 s). Darum Tabelle für Tabelle mit festen Nummern abfragen und hier verbinden."""
    from . import archiv

    def hole(spalten: list[str], tabelle: str, schluessel: str, werte, kuerzel: str) -> pd.DataFrame:
        liste = ", ".join(f"'{w}'" if isinstance(w, str) else str(int(w)) for w in werte)
        df = archiv.lade_kachel(f"SELECT {', '.join(spalten)} FROM {tabelle} AS {kuerzel} WHERE {kuerzel}.{schluessel} IN ({liste})")
        df.columns = [str(c).lower() for c in df.columns]
        return df

    def nur(kuerzel: str, spalten: list[str]) -> list[str]:
        return [s for s in spalten if s.startswith(kuerzel + ".")]

    grund = ["source_id", "ra", "dec", "l", "b", "parallax", "parallax_error", "parallax_over_error", "pmra", "pmdec",
             "radial_velocity", "phot_g_mean_mag", "bp_rp", "ruwe"]
    df = hole([f"g.{s}" for s in grund] + archiv.FEHLER_SPALTEN + archiv.STAUB_SPALTEN,
              konfig_abfrage["gaia_tabelle"], "source_id", nummern, "g")
    x = hole(["x.source_id", "x.allwise_oid", *nur("x", archiv.WISE_FEHLER_SPALTEN)],
             konfig_abfrage["wise_crossmatch"], "source_id", nummern, "x")
    w = hole(["w.allwise_oid", "w.w1mpro", "w.w2mpro", "w.w3mpro", "w.w4mpro", "w.ph_qual", "w.cc_flags",
              *nur("w", archiv.WISE_FEHLER_SPALTEN)], konfig_abfrage["wise_katalog"], "allwise_oid", x["allwise_oid"], "w")
    tx = hole(["tx.source_id", "tx.clean_tmass_psc_xsc_oid"], konfig_abfrage["tmass_crossmatch"], "source_id", nummern, "tx")
    tj = hole(["tj.clean_tmass_psc_xsc_oid", "tj.original_psc_source_id"], konfig_abfrage["tmass_join"],
              "clean_tmass_psc_xsc_oid", tx["clean_tmass_psc_xsc_oid"], "tj")
    tj["original_psc_source_id"] = archiv.bytes_zu_text(tj["original_psc_source_id"])
    t = hole(["t.designation", "t.j_m", "t.h_m", "t.ks_m", "t.ph_qual AS tmass_ph_qual", *archiv.TMASS_FEHLER_SPALTEN],
             konfig_abfrage["tmass_katalog"], "designation", list(tj["original_psc_source_id"]), "t")
    q = hole(["q.source_id", "q.fidelity_v2 AS fidelity"], konfig_abfrage["fidelity_tabelle"], "source_id", nummern, "q")
    t["designation"] = archiv.bytes_zu_text(t["designation"])              # Text kommt je nach Weg als Bytes
    tmass = tx.merge(tj, on="clean_tmass_psc_xsc_oid").merge(t, left_on="original_psc_source_id", right_on="designation")
    for teil in (x.merge(w, on="allwise_oid", how="left"), tmass, q):
        df = df.merge(teil, on="source_id", how="left")
    return archiv.normalisiere(df)


def _lade_sterne_dr4(alte_nummern: list[int], konfig_abfrage: dict, ablage: Path | None = None) -> pd.DataFrame:
    """Einzelne Sterne auf GENAU dem Weg einer DR4-Kachel (scanner/kachel_dr4.py): je Stern ein Nummernbereich der Länge 1,
    ohne die Grenzen der Schicht. Fehlt ein Stern in DR4, bricht das ab – still weggelassen fiele es nicht auf.
    ablage: Ordner für fertige Sterne; bricht das Archiv zwischendurch ab, geht es beim nächsten Aufruf dort weiter."""
    from . import archiv, kachel_dr4
    ohne_grenzen = {"name": "einzeln", "bedingung": "g.parallax IS NOT NULL", "mit_wise": True}
    teile = []
    for alt in alte_nummern:
        datei = ablage / f"stern_{alt}.parquet" if ablage else None
        if datei and datei.is_file():
            teile.append(pd.read_parquet(datei))
            continue
        nummer = archiv.finde_dr4_nummer(alt, konfig_abfrage["dr3_bruecke"])
        df = kachel_dr4.lade(ohne_grenzen, konfig_abfrage, nummer, nummer, archiv.lade_kachel, archiv.frage_irsa) if nummer else pd.DataFrame()
        if len(df) != 1:
            raise RuntimeError(f"Gaia DR3 {alt}: in DR4 nicht eindeutig gefunden (Nummer {nummer}, {len(df)} Zeilen)")
        df = df.assign(dr3_source_id=pd.array([alt], dtype="Int64"), dr3_abstand=0.0)
        if datei:
            datei.parent.mkdir(parents=True, exist_ok=True)
            df.to_parquet(datei, index=False)
        teile.append(df)
    return pd.concat(teile, ignore_index=True)


def lade_hephaistos(konfig: dict, schicht: dict, cache: Path) -> pd.DataFrame:
    """Die sieben Kandidaten mit denselben Spalten wie eine Katalog-Kachel (einige liegen knapp jenseits von 250 pc)."""
    from .katalog import bereite_kachel_auf
    if cache.is_file():
        roh = pd.read_parquet(cache)
    else:
        nummern = [int(str(k["dr3"])) for k in HEPHAISTOS]
        roh = (_lade_sterne_dr4(nummern, konfig["abfrage"], cache.with_suffix("")) if konfig["abfrage"].get("nss_dr4")
               else _lade_sterne_schrittweise(nummern, konfig["abfrage"]))
        cache.parent.mkdir(parents=True, exist_ok=True)
        roh.to_parquet(cache, index=False)
    a = konfig["abfrage"]
    return bereite_kachel_auf(roh, schicht, float(konfig["galaxis"]["r0_pc"]), float(a.get("parallaxe_nullpunkt_mas", 0.0)),
                              bool(a.get("parallaxe_nullpunkt_je_stern", False)), fehler_faktor(konfig))


def pruefe(konfig: dict, kat) -> dict:
    """Beide Vergleiche auf dem geladenen Katalog."""
    ordner = Path(konfig["galaxis"]["katalog_ordner"]).parent / "spektren"
    schicht = next(s for s in konfig["galaxis"]["schichten"] if s.get("mit_wise"))
    roh = kat.daten_fuer_detektoren()
    roh = roh[~detektoren.ist_unzuverlaessig(roh, konfig["qualitaet"]["min_vertrauen"])]
    heph = lade_hephaistos(konfig, schicht, ordner / ("hephaistos_dr4.parquet" if konfig["abfrage"].get("nss_dr4") else "hephaistos.parquet"))
    neu = heph[~heph["source_id"].isin(roh["source_id"])]
    roh = pd.concat([roh, neu[[s for s in neu.columns if s in roh.columns]]], ignore_index=True)
    d = detektoren.bereite_vor(roh, konfig["hr_diagramm"], float(konfig["abfrage"].get("parallaxe_nullpunkt_mas", 0.0)), fehler_faktor(konfig), konfig["geschwindigkeit"])
    b = infrarot_bewertung(d, konfig["infrarot"])
    liste = lade_cotten_song(konfig["galaxis"]["vizier_spiegel"], ordner / "cotten_song2016.parquet")
    return {"sterne": int(len(d)), "cotten_song": vergleiche_cotten_song(d, b, liste, float(konfig["abfrage"]["referenzepoche"])), "hephaistos": bewerte_hephaistos(d, b)}
