"""Wie gut sind die Detektoren? Eingeschleuste Testfälle (Fachbegriff: "Injection-Recovery").

Idee: In ECHTE Sterne wird eine künstliche Auffälligkeit bekannter Stärke eingebaut – etwa ein
Infrarot-Überschuss von 0,5 mag. Dann laufen die Detektoren ganz normal. Der Anteil der wiedergefundenen
Testfälle zeigt, ab welcher Stärke ein Detektor zuverlässig anschlägt (Empfindlichkeit); die Trefferquote
OHNE Einschleusung ist die Grundrate, mit der er sowieso anschlägt (echte Fälle + Fehlalarme).

Arten (staerke):
  infrarot              W3 und W4 um 'staerke' mag heller (zusätzliche Wärmestrahlung, wie bei Abwärme)
  unsichtbare_begleiter RUWE auf 'staerke' gesetzt (Bahnbewegung um einen Begleiter)
  schnelllaeufer        zusätzliche Querbewegung von 'staerke' km/s in zufälliger Richtung
  hr_sonderlinge        'staerke' mag lichtschwächer bei gleicher Farbe (unter der Hauptreihe)

Eingebaut wird nur in Sterne, die der Detektor vorher NICHT gemeldet hat, und nur in wenige (Standard
0,2 %), damit die Vergleichsstatistik der Detektoren praktisch unverändert bleibt.
Reine Rechnung, kein Netzwerk.

Aufruf: python -m scanner.validierung [--sterne 300000] [--anzahl 500]   (liest den lokalen DR4-Katalog)
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path

import numpy as np
import pandas as pd

from . import detektoren, physik
from .konfiguration import fehler_faktor
from .physik import KMS_PRO_AE_PRO_JAHR

STANDARD_STAERKEN: dict[str, list[float]] = {
    "infrarot": [0.1, 0.2, 0.3, 0.5, 0.75, 1.0, 1.5],
    "unsichtbare_begleiter": [1.2, 1.4, 1.6, 2.0, 3.0],
    "schnelllaeufer": [50, 100, 150, 200, 300, 400],
    "hr_sonderlinge": [0.5, 1.0, 1.5, 2.0, 3.0],
}
DETEKTOR_NAME = {"infrarot": "infrarot_ueberschuss", "unsichtbare_begleiter": "unsichtbare_begleiter",
                 "schnelllaeufer": "schnelllaeufer", "hr_sonderlinge": "hr_sonderlinge"}


def geeignet(roh: pd.DataFrame, art: str, konfig: dict) -> np.ndarray:
    """Wo lässt sich die Auffälligkeit sinnvoll einbauen? (Infrarot: nur saubere W3-Messungen)"""
    if art == "infrarot":
        k = konfig["infrarot"]
        return detektoren.wise_band_sauber(roh, "w3", list(k["erlaubte_qualitaet"])).to_numpy()
    if art == "schnelllaeufer":
        return (np.isfinite(roh["pmra"].to_numpy(float)) & np.isfinite(roh["distanz_pc"].to_numpy(float))
                & (roh["distanz_pc"].to_numpy(float) > 0))
    if art == "hr_sonderlinge":
        # nur Sterne, die der Detektor überhaupt bewertet (saubere Stichprobe nach Babusiaux et al. 2018)
        sauber, _ = detektoren.hr_sauber(roh, konfig["hr_diagramm"])
        return (np.isfinite(roh["phot_g_mean_mag"].to_numpy(float)) & np.isfinite(roh["bp_rp"].to_numpy(float))
                & sauber.to_numpy())
    # Unsichtbarer Begleiter: Ein dunkler Begleiter verändert die Helligkeit nicht -> nur in Sterne einbauen,
    # die nicht schon über der Hauptreihe stehen (dort meldet der Detektor bewusst nichts, siehe [ruwe])
    grenze = float(konfig["ruwe"].get("heller_begleiter_mag") or 0)
    ok = np.isfinite(roh["ruwe"].to_numpy(float)) & ~detektoren.beide_sichtbar(roh)
    if grenze:
        hell = (roh["abs_g"] if "abs_g" in roh.columns
                else physik.absolute_helligkeit(roh["phot_g_mean_mag"], 1000.0 / roh["distanz_pc"].to_numpy(float)))
        hoehe = physik.hoehe_ueber_hauptreihe(roh["bp_rp"], hell)
        ok &= np.isfinite(hoehe) & ~(hoehe < -grenze)        # wie der Detektor: Lage zur Hauptreihe muss bekannt sein
    return ok


def schleuse_ein(roh: pd.DataFrame, art: str, staerke: float, ziele: np.ndarray, seed: int = 0) -> pd.DataFrame:
    """Kopie von 'roh' mit eingebauter Auffälligkeit in den Zeilen 'ziele' (Positionen)."""
    df = roh.copy()
    rng = np.random.default_rng(seed)
    if art == "infrarot":
        for band in ("w3mpro", "w4mpro"):
            spalte = df.columns.get_loc(band)
            df.iloc[ziele, spalte] = df.iloc[ziele, spalte].to_numpy(float) - float(staerke)
    elif art == "unsichtbare_begleiter":
        df.iloc[ziele, df.columns.get_loc("ruwe")] = float(staerke)
    elif art == "schnelllaeufer":
        parallaxe = 1000.0 / df["distanz_pc"].to_numpy(float)[ziele]
        winkel = rng.uniform(0, 2 * np.pi, len(ziele))
        mas = float(staerke) * parallaxe / KMS_PRO_AE_PRO_JAHR          # km/s -> mas/Jahr bei dieser Entfernung
        for spalte, anteil in (("pmra", np.cos(winkel)), ("pmdec", np.sin(winkel))):
            i = df.columns.get_loc(spalte)
            df.iloc[ziele, i] = df.iloc[ziele, i].to_numpy(float) + mas * anteil
    elif art == "hr_sonderlinge":
        i = df.columns.get_loc("phot_g_mean_mag")
        df.iloc[ziele, i] = df.iloc[ziele, i].to_numpy(float) + float(staerke)
    else:
        raise ValueError(f"Unbekannte Art '{art}'")
    return df


def _treffer(roh: pd.DataFrame, art: str, konfig: dict, nullpunkt_mas: float) -> set[int]:
    daten = detektoren.bereite_vor(roh, konfig["hr_diagramm"], nullpunkt_mas, fehler_faktor(konfig), konfig["geschwindigkeit"])
    funktion, _ = detektoren.DETEKTOREN[DETEKTOR_NAME[art]]
    return set(funktion(daten, detektoren.einstellungen_fuer(DETEKTOR_NAME[art], konfig))["source_id"].astype("int64"))


def vermesse(roh: pd.DataFrame, konfig: dict, art: str, staerken=None, anzahl: int = 500, seed: int = 0,
             nullpunkt_mas: float = 0.0) -> dict:
    """Empfindlichkeit eines Detektors: Wiederfindungsquote je Stärke + Grundrate.

    Rückgabe: {"art", "grundrate", "geeignet", "stufen": [{"staerke", "eingeschleust", "gefunden", "quote"}],
               "einzeln": DataFrame (je Testfall: staerke, source_id, gefunden – für Aufschlüsselungen)}
    """
    roh = roh.reset_index(drop=True)
    vorher = _treffer(roh, art, konfig, nullpunkt_mas)
    ids = roh["source_id"].to_numpy(np.int64)
    kandidaten = np.flatnonzero(geeignet(roh, art, konfig) & ~np.isin(ids, list(vorher)))
    rng = np.random.default_rng(seed)
    stufen: list[dict] = []
    einzeln: list[pd.DataFrame] = []
    stufen_liste = list(staerken or STANDARD_STAERKEN[art])
    for j, staerke in enumerate(stufen_liste):
        ziele = rng.choice(kandidaten, size=min(anzahl, len(kandidaten)), replace=False)
        nachher = _treffer(schleuse_ein(roh, art, staerke, ziele, seed + j), art, konfig, nullpunkt_mas)
        gefunden = np.isin(ids[ziele], list(nachher))
        stufen.append({"staerke": float(staerke), "eingeschleust": int(len(ziele)), "gefunden": int(gefunden.sum()),
                       "quote": float(gefunden.mean()) if len(ziele) else float("nan")})
        einzeln.append(pd.DataFrame({"staerke": float(staerke), "zeile": ziele, "gefunden": gefunden}))
    return {"art": art, "grundrate": len(vorher) / max(len(roh), 1), "geeignet": int(len(kandidaten)),
            "stufen": stufen, "einzeln": pd.concat(einzeln, ignore_index=True) if einzeln else pd.DataFrame()}


# C5: feste Stärke je Detektor für die Empfindlichkeitskarte ("typischer" Fall knapp über der Schwelle)
KARTEN_STAERKE = {"infrarot": 0.5, "unsichtbare_begleiter": 2.0, "schnelllaeufer": 250.0, "hr_sonderlinge": 2.0}
ENTFERNUNG_BINS = [0, 25, 50, 100, 150, 200, 250]
FARB_BINS = [-0.5, 0.8, 1.5, 2.2, 3.0, 5.0]        # ~ A/F · G/K · frühe M · späte M · sehr rot
FARB_NAMEN = ["heiß (A/F)", "sonnenähnlich (G/K)", "frühe M-Zwerge", "späte M-Zwerge", "sehr rot"]


def empfindlichkeitskarte(roh: pd.DataFrame, konfig: dict, art: str, staerke: float | None = None, anzahl: int = 3000,
                          nullpunkt_mas: float = 0.0, seed: int = 0) -> dict:
    """Wo kann ein Detektor etwas sehen? Wiederfindungsquote bei fester Stärke je Entfernung × Farbe.
    Rückgabe: {"art", "staerke", "zeilen": Entfernungsbereiche, "spalten": Farbbereiche, "quote": [[...]], "anzahl": [[...]]}"""
    staerke = KARTEN_STAERKE[art] if staerke is None else staerke
    roh = roh.reset_index(drop=True)
    e = vermesse(roh, konfig, art, [staerke], anzahl, seed, nullpunkt_mas)
    t = e["einzeln"]
    zeilen = t["zeile"].to_numpy()
    tab = pd.DataFrame({"gefunden": t["gefunden"].to_numpy(),
                        "d": pd.cut(roh["distanz_pc"].to_numpy(float)[zeilen], ENTFERNUNG_BINS),
                        "f": pd.cut(roh["bp_rp"].to_numpy(float)[zeilen], FARB_BINS, labels=FARB_NAMEN)})
    quote = tab.pivot_table(index="d", columns="f", values="gefunden", aggfunc="mean", observed=False)
    n = tab.pivot_table(index="d", columns="f", values="gefunden", aggfunc="size", observed=False)
    def liste(df):
        return [[None if pd.isna(v) else round(float(v), 3) for v in zeile] for zeile in df.to_numpy()]
    return {"art": art, "staerke": staerke, "zeilen": [str(i) for i in quote.index], "spalten": [str(c) for c in quote.columns],
            "quote": liste(quote), "anzahl": liste(n), "gesamt": e["stufen"][0]["quote"] if e["stufen"] else None}


def schwelle_50(stufen: list[dict]) -> float | None:
    """Stärke, ab der die Hälfte der Testfälle gefunden wird (linear interpoliert), None = nie erreicht."""
    for a, b in zip(stufen, stufen[1:], strict=False):
        if a["quote"] < 0.5 <= b["quote"]:
            return a["staerke"] + (0.5 - a["quote"]) / (b["quote"] - a["quote"]) * (b["staerke"] - a["staerke"])
    return stufen[0]["staerke"] if stufen and stufen[0]["quote"] >= 0.5 else None


def _treffer_aus_flags(kat) -> tuple[set[int], dict[str, set[int]]]:
    """Alle Nummern im Katalog und je Detektor die gemeldeten (aus der letzten Auswertung, flags.parquet). Es zählt die
    eigene Nummer des Katalogs (DR4), nicht die alte: Rund 5 % der Sterne haben keine alte Nummer und fielen sonst heraus."""
    ids = set(kat._df("SELECT source_id FROM sterne")["source_id"].astype("int64"))
    flags = kat._df("SELECT source_id, flags FROM sterne WHERE flags > 0")
    bits = {"infrarot_ueberschuss": 1, "unsichtbare_begleiter": 2, "schnelllaeufer": 4, "hr_sonderlinge": 8}
    return ids, {n: set(flags.loc[(flags["flags"] & b) > 0, "source_id"].astype("int64")) for n, b in bits.items()}


def goldstandard_pruefen(konfig: dict, kat, pfad: str | Path, cache: Path) -> dict:
    """Bekannte Objekte (goldstandard.toml) + Gaia-Bahnlösungen gegen die aktuellen Detektor-Treffer."""
    from . import archiv, goldstandard

    objekte = goldstandard.lade_liste(pfad)
    namen = json.loads(cache.read_text(encoding="utf-8")) if cache.is_file() else {}
    for o in objekte:
        if o["name"] not in namen:
            try:
                info = archiv.frage_sesame(o["name"], konfig["simbad"]) or {}
                namen[o["name"]] = info.get("dr3_source_id")
            except Exception as fehler:                     # noqa: BLE001 – ein Name darf ausfallen
                print(f"   SIMBAD: {o['name']}: {fehler}")
                namen[o["name"]] = None
    cache.parent.mkdir(parents=True, exist_ok=True)
    cache.write_text(json.dumps(namen, indent=2, ensure_ascii=False), encoding="utf-8")
    # SIMBAD nennt die alte Nummer -> Nummer desselben Sterns im Katalog. Nicht geladen: 0 (gibt es als Nummer nicht)
    im_katalog = kat.zuordnung_dr3([int(v) for v in namen.values() if v is not None])
    for o in objekte:
        alt = namen[o["name"]]
        o["nummer"] = None if alt is None else im_katalog.get(int(alt), 0)
    ids, treffer = _treffer_aus_flags(kat)
    tabelle = goldstandard.bewerte(objekte, ids, treffer)
    # Gegenprobe RUWE: Gaias astrometrische Bahnlösungen in der Sonnenumgebung
    roh = kat.daten_fuer_detektoren()
    if konfig["abfrage"].get("nss_dr4"):        # DR4: Die Lösungen stehen schon im Katalog (Kacheln ohne die Spalte zählen nicht)
        bahn_da = roh["nss_typ"].isin(archiv.ASTROMETRISCHE_BAHNTYPEN)
        # Nicht jede Bahn aus den Doppelstern-Tabellen hat Gaia auch in die Hauptliste übernommen: Die übrigen sind schwach
        # (gemessen 15.12.2026: Signifikanz im Median 3,9 statt 25,6; RUWE unauffällig). Geprüft werden nur die übernommenen.
        uebernommen = roh["astrometry_origin"].astype("string").str.startswith("nss_").fillna(False).astype(bool)
        nss_ids = roh.loc[bahn_da & uebernommen, "source_id"]
        nicht_uebernommen = int((bahn_da & ~uebernommen).sum())
    else:
        nss_ids, nicht_uebernommen = archiv.lade_nss_bahnen(konfig["abfrage"], 1000.0 / 250.0)["source_id"], 0
    d = detektoren.bereite_vor(roh, konfig["hr_diagramm"], float(konfig["abfrage"].get("parallaxe_nullpunkt_mas", 0.0)), fehler_faktor(konfig), konfig["geschwindigkeit"])
    h = physik.hoehe_ueber_hauptreihe(d["bp_rp0"], d["abs_g0"], d["ist_weisser_zwerg"])
    hoehe = dict(zip(d["source_id"].astype("int64"), h, strict=True))
    bahn = goldstandard.bahn_gegenprobe(pd.to_numeric(nss_ids).astype("int64"), ids,
                                        treffer["unsichtbare_begleiter"], hoehe,
                                        float(konfig["ruwe"].get("heller_begleiter_mag") or 0))
    bahn["nicht_uebernommen"] = nicht_uebernommen
    # In DR4 meldet der Detektor Gaias Doppelstern-Lösungen selbst (astrometry_origin). Dann ist das keine unabhängige
    # Gegenprobe mehr, sondern prüft nur, dass unterwegs keine verloren geht.
    bahn["unabhaengig"] = "astrometry_origin" not in d.columns or not d["astrometry_origin"].notna().any()
    # Zweite, unabhängige Gegenprobe: Hipparcos–Gaia-Eigenbewegungsanomalie (Kervella et al. 2022), falls geladen
    pma_ergebnis = None
    pma_datei = Path(konfig["galaxis"]["katalog_ordner"]).parent / "spektren" / "pma_kervella2022.parquet"
    if pma_datei.is_file():
        from . import pma
        grenze = float(konfig["ruwe"].get("heller_begleiter_mag") or 0)
        ueber = {i for i, wert in hoehe.items() if np.isfinite(wert) and wert < -grenze}
        tabelle_pma = pd.read_parquet(pma_datei)                                    # nennt alte Nummern -> Katalognummern
        neu = kat.zuordnung_dr3([int(i) for i in tabelle_pma["source_id"]])
        tabelle_pma = tabelle_pma[tabelle_pma["source_id"].isin(neu)]
        tabelle_pma = tabelle_pma.assign(source_id=[neu[int(i)] for i in tabelle_pma["source_id"]])
        pma_ergebnis = pma.gegenprobe(tabelle_pma, ids, treffer["unsichtbare_begleiter"], ueber)
    return {"objekte": tabelle.to_dict(orient="records"), "zusammenfassung": goldstandard.zusammenfassung(tabelle),
            "bahnloesungen": bahn, "hipparcos_gaia": pma_ergebnis}


def geladener_anteil(kat, kachel_stufe: int, mitte, radius_pc: float, schicht: str = "nah") -> float:
    """Wie viel vom Himmel hinter einer Kugel (Mitte x, y, z; Radius) ist schon geladen? 0..1, aus 200 festen Richtungen.
    Anlass: Haufen in noch nicht geladenen Gegenden zählten als „nicht gefunden“ – das misst den Download, nicht die Suche."""
    import astropy.units as u
    from astropy.coordinates import SkyCoord
    from astropy_healpix import HEALPix
    rng = np.random.default_rng(0)
    r = rng.normal(size=(200, 3)); r *= radius_pc * rng.random((200, 1)) ** (1 / 3) / np.linalg.norm(r, axis=1, keepdims=True)
    p = np.asarray(mitte, float) + r
    ort = SkyCoord(u=p[:, 0] * u.pc, v=p[:, 1] * u.pc, w=p[:, 2] * u.pc, frame="galactic", representation_type="cartesian").icrs
    kacheln = HEALPix(nside=2 ** kachel_stufe, order="nested").lonlat_to_healpix(ort.spherical.lon, ort.spherical.lat)
    return float(np.isin(np.asarray(kacheln), list(kat.vorhandene_kacheln(schicht))).mean())


def gruppensuche_pruefen(konfig: dict, kat, haufen_tabelle: pd.DataFrame, max_distanz_pc: float = 250.0) -> dict:
    """B4: Für jeden bekannten Haufen (Hunt & Reffert 2023) bis max_distanz_pc die Gruppensuche um seine Mitte
    laufen lassen – wird er wiedergefunden? Aufgeschlüsselt nach Entfernung und Mitgliederzahl."""
    from . import haufen

    h = konfig["haufen"]
    bekannte = haufen.bekannte_aus_objekten(haufen_tabelle.to_dict(orient="records"))
    ziele = haufen_tabelle[haufen_tabelle["distanz_pc"] <= max_distanz_pc]
    zeilen = []
    for o in ziele.itertuples():
        r50 = (o.extra or {}).get("r50pc") if isinstance(o.extra, dict) else None
        radius = float(min(max(20.0, 6 * (r50 or 3.0)), h["max_radius_pc"]))
        nah = kat.umgebung(o.x, o.y, o.z, radius, ohne_bits=16)
        nah = nah[(nah["parallax"] / nah["parallax_error"]) >= h["min_parallaxe_snr"]].reset_index(drop=True)
        if len(nah) > h["max_sterne"]:
            abst = np.linalg.norm(nah[["x", "y", "z"]].to_numpy(float) - np.array([o.x, o.y, o.z]), axis=1)
            nah = nah.iloc[np.sort(np.argsort(abst)[: int(h["max_sterne"])])].reset_index(drop=True)
        e = haufen.finde_gruppen(nah[["x", "y", "z"]].to_numpy(float), nah[["vx", "vy", "vz"]].to_numpy(float),
                                 nah["rv_bekannt"].to_numpy(bool), h, kontrolle=False)
        # Gefunden, wenn eine signifikante Gruppe zu DIESEM Haufen passt. Direkt gegen ihn abgleichen, nicht über
        # „nächster aller bekannten“: Überlappen Katalogeinträge (häufig bei großen HSC/CWNU-Gruppen), bekäme sonst
        # ein Nachbareintrag die Gruppe, und der richtig gefundene Haufen zählte als verfehlt.
        ziel = bekannte[bekannte["name"] == o.name]
        gruppen = haufen.vergleiche_mit_bekannten([g for g in e["gruppen"] if g["kompakt"]], ziel,
                                                  h["abgleich_faktor"], h["abgleich_dv_kms"])
        n_hr = (o.extra or {}).get("N") if isinstance(o.extra, dict) else None
        zeilen.append({"name": o.name, "distanz_pc": float(o.distanz_pc), "n_katalog": n_hr, "sterne_im_umkreis": int(len(nah)),
                       "geladen": geladener_anteil(kat, int(konfig["galaxis"]["kachel_stufe"]), (o.x, o.y, o.z), 2 * (r50 or 3.0)),
                       "gefunden": any(g["bekannt"] == o.name for g in gruppen)})
    return fasse_gruppensuche(pd.DataFrame(zeilen))


def fasse_gruppensuche(df: pd.DataFrame, min_geladen: float = 0.9) -> dict:
    """Trefferquoten nur über Haufen, deren Himmelsgegend (fast) vollständig geladen ist. "alle" nennt zum Vergleich alle."""
    if df.empty:
        return {"haufen": 0}
    d = df[df["geladen"] >= min_geladen]
    nach_entfernung = d.groupby(pd.cut(d["distanz_pc"], [0, 50, 100, 150, 200, 250]), observed=True)["gefunden"].agg(["size", "mean"])
    nach_groesse = d.groupby(pd.cut(pd.to_numeric(d["n_katalog"], errors="coerce"), [0, 20, 50, 100, 300, 1e6]),
                             observed=True)["gefunden"].agg(["size", "mean"])
    return {"haufen": int(len(d)), "gefunden": int(d["gefunden"].sum()), "alle": int(len(df)), "alle_gefunden": int(df["gefunden"].sum()),
            "nach_entfernung_pc": {str(k): {"anzahl": int(v["size"]), "quote": float(v["mean"])} for k, v in nach_entfernung.iterrows()},
            "nach_mitgliederzahl": {str(k): {"anzahl": int(v["size"]), "quote": float(v["mean"])} for k, v in nach_groesse.iterrows()},
            "einzeln": df.to_dict(orient="records")}


def kuenstlicher_haufen(mitte, n: int, rng, r50_pc: float = 3.0, streuung_kms: float = 0.5,
                        fehler_rel: float = 0.01, fehler_kms: float = 0.3) -> tuple[np.ndarray, np.ndarray]:
    """Künstlicher offener Haufen: Plummer-Profil (Plummer 1911; Halbmassenradius r50), gemeinsame Bewegung einer
    typischen Scheiben-Bahn (Bensby et al. 2014, dünne Scheibe), innere Streuung, plus Messfehler: Entfernung
    ±fehler_rel, Querbewegung ±fehler_kms. Ohne Radialgeschwindigkeit wie die meisten echten Sterne.
    Rückgabe: (pos, vel) in Kartenkoordinaten (pc, km/s relativ zur Sonne; nur Querbewegung)."""
    from . import haufen
    # Plummer: Radius aus gleichverteilter Masse m: r = a / sqrt(m^(-2/3) − 1); r50 ≈ 1,305 a
    a = r50_pc / 1.305
    m = rng.uniform(0.0, 0.95, n)                    # äußerste 5 % weglassen (sonst einzelne Sterne sehr weit draußen)
    r = a / np.sqrt(m ** (-2.0 / 3.0) - 1.0)
    richtung = rng.normal(size=(n, 3)); richtung /= np.linalg.norm(richtung, axis=1, keepdims=True)
    pos = np.asarray(mitte, float) + r[:, None] * richtung
    pos *= (1.0 + rng.normal(0.0, fehler_rel, n))[:, None]                           # Entfernungsfehler
    v_gruppe = rng.normal([-10.0, -20.0, -7.0], [35.0, 20.0, 16.0])                  # wie Scheibensterne relativ zur Sonne
    vel = v_gruppe + rng.normal(0.0, streuung_kms, (n, 3)) + rng.normal(0.0, fehler_kms, (n, 3))
    return pos, haufen.quer_geschwindigkeit(pos, vel)


def haufen_einschleusen(konfig: dict, kat, felder: int = 12, groessen=(20, 40, 80, 160),
                        entfernungen=(50.0, 100.0, 150.0, 200.0), radius_pc: float = 30.0, seed: int = 0,
                        merkmalsraeume=("ort_bewegung", "hunt_reffert")) -> dict:
    """Injection-Recovery für die Gruppensuche: In echte Sternfelder (Umkreis radius_pc um zufällige Orte in der
    gewünschten Entfernung) wird je ein künstlicher Haufen gesetzt; wiedergefunden, wenn eine signifikante Gruppe
    mindestens die Hälfte seiner Sterne enthält und selbst zu mindestens der Hälfte aus ihnen besteht.
    Dazu je Feld die Gegenprobe OHNE Haufen (Fehlalarme). Je Suchraum und (Größe, Entfernung): Anteil gefunden."""
    from . import haufen
    h = konfig["haufen"]
    rng = np.random.default_rng(seed)
    zeilen, fehlalarme = [], dict.fromkeys(merkmalsraeume, 0)
    for d in entfernungen:
        for _ in range(felder):
            richtung = rng.normal(size=3); richtung /= np.linalg.norm(richtung)
            mitte = richtung * d
            nah = kat.umgebung(*[float(x) for x in mitte], radius_pc, ohne_bits=16)
            nah = nah[(nah["parallax"] / nah["parallax_error"]) >= h["min_parallaxe_snr"]].reset_index(drop=True)
            if len(nah) < 50:
                continue
            pos_f = nah[["x", "y", "z"]].to_numpy(float)
            vel_f = haufen.quer_geschwindigkeit(pos_f, nah[["vx", "vy", "vz"]].to_numpy(float))
            for raum in merkmalsraeume:
                e = {**h, "merkmalsraum": raum}
                leer = haufen.finde_gruppen(pos_f, vel_f, np.zeros(len(pos_f), bool), e, kontrolle=False)
                fehlalarme[raum] += sum(g["kompakt"] for g in leer["gruppen"])
            for n in groessen:
                pos_h, vel_h = kuenstlicher_haufen(mitte, n, rng)
                pos, vel = np.vstack([pos_f, pos_h]), np.vstack([vel_f, vel_h])
                ist_haufen = np.r_[np.zeros(len(pos_f), bool), np.ones(n, bool)]
                for raum in merkmalsraeume:
                    e = haufen.finde_gruppen(pos, vel, np.zeros(len(pos), bool), {**h, "merkmalsraum": raum}, kontrolle=False)
                    gefunden = False
                    for g in e["gruppen"]:
                        if not g["kompakt"]:
                            continue
                        drin = e["labels"] == g["nr"]
                        treffer = int((drin & ist_haufen).sum())
                        if treffer >= 0.5 * n and treffer >= 0.5 * drin.sum():
                            gefunden = True
                            break
                    zeilen.append({"raum": raum, "entfernung_pc": d, "groesse": n, "gefunden": gefunden, "feld_sterne": len(pos_f)})
    df = pd.DataFrame(zeilen)
    if df.empty:
        return {"felder": 0}
    ergebnis: dict = {"felder_je_entfernung": felder, "radius_pc": radius_pc, "fehlalarme_ohne_haufen": fehlalarme,
                      "geprueft_ohne_haufen": int(df[(df["raum"] == merkmalsraeume[0]) & (df["groesse"] == groessen[0])].shape[0]),
                      "quote": {}}
    for raum, teil in df.groupby("raum"):
        tab = teil.groupby(["groesse", "entfernung_pc"])["gefunden"].mean().unstack()
        ergebnis["quote"][raum] = {"zeilen_groesse": [int(x) for x in tab.index],
                                   "spalten_entfernung_pc": [float(x) for x in tab.columns],
                                   "werte": [[None if pd.isna(v) else round(float(v), 3) for v in z] for z in tab.to_numpy()]}
    return ergebnis


def main() -> None:
    from . import archiv
    from .katalog import Katalog, release_ordner
    from .konfiguration import GOLDSTANDARD, STANDARD_KONFIG, lade_konfiguration

    p = argparse.ArgumentParser(description="Empfindlichkeit der Detektoren mit eingeschleusten Testfällen messen")
    p.add_argument("--konfig", default=str(STANDARD_KONFIG))
    p.add_argument("--katalog", default=None, help="Katalogordner (Standard: daten/katalog_dr4)")
    p.add_argument("--sterne", type=int, default=300_000, help="Stichprobe aus dem Katalog (feste Auswahl)")
    p.add_argument("--anzahl", type=int, default=500, help="Testfälle je Stärke")
    p.add_argument("--arten", nargs="*", default=list(STANDARD_STAERKEN))
    p.add_argument("--ziel", default="daten/validierung.json")
    p.add_argument("--goldstandard", action="store_true", help="bekannte Objekte + Gaia-Bahnlösungen prüfen (Internet)")
    p.add_argument("--gruppen", action="store_true", help="Gruppensuche um alle bekannten Haufen bis 250 pc prüfen")
    p.add_argument("--karte", action="store_true", help="zusätzlich die Empfindlichkeitskarte (Entfernung × Farbe)")
    p.add_argument("--haufen-einschleusen", action="store_true",
                   help="künstliche Haufen in echte Felder setzen und die Gruppensuche vermessen (beide Suchräume)")
    p.add_argument("--literatur", action="store_true",
                   help="Infrarot-Detektor gegen Cotten & Song (2016) und die Hephaistos-Kandidaten prüfen (Internet)")
    a = p.parse_args()
    k = lade_konfiguration(a.konfig)
    archiv.setze_zugangsdaten(k["abfrage"].get("zugangsdaten_datei"))         # eigene Warteschlange, falls angemeldet
    release = "dr4" if k["abfrage"].get("nss_dr4") else "dr3"                 # config_dr3.toml misst die alten DR3-Kacheln
    kat = Katalog(a.katalog or release_ordner(k["galaxis"]["katalog_ordner"], release), k["galaxis"]["schichten"], k["geschwindigkeit"]["rv_fehlmessung_grenze"])
    stand = {"katalog": str(kat.ordner), "release": release, "kacheln": len(kat.vorhandene_kacheln("nah")),
             "datenlage": kat.datenlage(int(k["galaxis"]["kachel_stufe"]))}
    if a.haufen_einschleusen:
        from .herkunft import herkunft
        bericht_h = {"herkunft": herkunft(k, stand, kat.ordner), "haufen_einschleusen": haufen_einschleusen(k, kat)}
        print(json.dumps(bericht_h["haufen_einschleusen"], indent=2, ensure_ascii=False))
        Path(a.ziel).parent.mkdir(parents=True, exist_ok=True)
        Path(a.ziel).write_text(json.dumps(bericht_h, indent=2, ensure_ascii=False, default=str), encoding="utf-8")
        return
    if a.literatur:
        from . import literatur
        from .herkunft import herkunft
        bericht_l = {"herkunft": herkunft(k, stand, kat.ordner), "literatur": literatur.pruefe(k, kat)}
        print(json.dumps(bericht_l["literatur"], indent=2, ensure_ascii=False))
        Path(a.ziel).parent.mkdir(parents=True, exist_ok=True)
        Path(a.ziel).write_text(json.dumps(bericht_l, indent=2, ensure_ascii=False, default=str), encoding="utf-8")
        return
    if a.goldstandard or a.gruppen:
        from .herkunft import herkunft
        bericht: dict = {"herkunft": herkunft(k, stand, kat.ordner)}
        if a.goldstandard:
            bericht["goldstandard"] = goldstandard_pruefen(k, kat, GOLDSTANDARD,
                                                           Path(k["galaxis"]["katalog_ordner"]) / "goldstandard_namen.json")
            print(json.dumps({"zusammenfassung": bericht["goldstandard"]["zusammenfassung"],
                              "bahnloesungen": bericht["goldstandard"]["bahnloesungen"]}, indent=2, ensure_ascii=False))
            for z in bericht["goldstandard"]["objekte"]:
                print(f"   {z['name']:<18} {z['detektor']:<22} {z['art']:<9} {z['status']}")
        if a.gruppen:
            tab = pd.read_parquet(Path(k["galaxis"]["katalog_ordner"]) / "objekte" / "sternhaufen.parquet")
            tab["extra"] = tab["extra"].map(json.loads)
            bericht["gruppensuche"] = gruppensuche_pruefen(k, kat, tab)
            print(json.dumps({s: v for s, v in bericht["gruppensuche"].items() if s != "einzeln"}, indent=2, ensure_ascii=False))
        Path(a.ziel).parent.mkdir(parents=True, exist_ok=True)
        Path(a.ziel).write_text(json.dumps(bericht, indent=2, ensure_ascii=False, default=str), encoding="utf-8")
        return
    roh = kat.daten_fuer_detektoren()
    roh = roh[~detektoren.ist_unzuverlaessig(roh, k["qualitaet"]["min_vertrauen"])]
    roh = roh.sort_values("zufall").head(a.sterne) if len(roh) > a.sterne else roh    # feste, gleichmäßige Stichprobe
    nullpunkt = float(k["abfrage"].get("parallaxe_nullpunkt_mas", 0.0))
    from .herkunft import herkunft
    bericht = {"sterne": int(len(roh)), "anzahl_je_stufe": a.anzahl, "arten": {},
               "herkunft": herkunft(k, {**stand, "stichprobe": int(len(roh))}, kat.ordner)}
    for art in a.arten:
        e = vermesse(roh, k, art, anzahl=a.anzahl, nullpunkt_mas=nullpunkt)
        bericht["arten"][art] = {"grundrate": e["grundrate"], "stufen": e["stufen"], "schwelle_50": schwelle_50(e["stufen"])}
        if art == "infrarot" and len(e["einzeln"]):
            # Aufschlüsselung nach W3-Qualität: Wie sehr hängt die Empfindlichkeit an der Messgüte?
            q = roh.reset_index(drop=True)["ph_qual"].str[2].to_numpy()[e["einzeln"]["zeile"].to_numpy()]
            tab = e["einzeln"].assign(w3q=q).groupby(["staerke", "w3q"])["gefunden"].mean().unstack()
            bericht["arten"][art]["nach_w3_qualitaet"] = {str(s): {str(k2): float(v) for k2, v in zeile.items()}
                                                          for s, zeile in tab.iterrows()}
        print(f"\n{art}: Grundrate {100 * e['grundrate']:.2f} %, 50 %-Schwelle {schwelle_50(e['stufen'])}")
        for s in e["stufen"]:
            print(f"   Stärke {s['staerke']:>6}: {s['gefunden']:4d}/{s['eingeschleust']} = {100 * s['quote']:5.1f} %")
        if a.karte:
            karte = empfindlichkeitskarte(roh, k, art, anzahl=max(a.anzahl * 6, 1000), nullpunkt_mas=nullpunkt)
            bericht["arten"][art]["karte"] = karte
            print(f"   Karte bei Stärke {karte['staerke']} (Zeilen: Entfernung pc, Spalten: {', '.join(karte['spalten'])}):")
            for z, q in zip(karte["zeilen"], karte["quote"], strict=True):
                print(f"     {z:>12}: " + "  ".join("  –  " if v is None else f"{100 * v:4.0f}%" for v in q))
    Path(a.ziel).parent.mkdir(parents=True, exist_ok=True)
    Path(a.ziel).write_text(json.dumps(bericht, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"\nGespeichert: {a.ziel}")


if __name__ == "__main__":
    main()
