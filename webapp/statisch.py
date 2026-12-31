"""Daten für die Online-Demo (GitHub Pages, ohne Server) erzeugen.

Aufruf:  python -m webapp.statisch [--quelle dr4] [--anzahl 150000] [--ziel docs/demo/daten]

Die Online-Demo ist dieselbe Oberfläche, nur ohne Python-Server: Sie liest feste Dateien.
  konfig_de.json / konfig_en.json    wie /api/konfig
  status_de.json / status_en.json    wie /api/galaxis/status (Download-Teile entfernt)
  objekte.json, planeten.json        wie /api/galaxis/objekte bzw. /planeten
  sterne.bin.gz                      eine Auswahl echter Sterne MIT allen Werten der Infotafel (Binärformat aus binaer.py,
                                     verlustfrei gepackt: ein Drittel der Größe; der Browser packt aus und baut die Details selbst)
Auswahl: alle Sterne mit seltenem Detektor-Treffer oder Planeten, dazu eine gleichmäßige Zufallsstichprobe
(fester Zufallswert je Stern, siehe katalog.zufallswert) bis zur gewünschten Anzahl.

Nur LESEN: Der Katalog wird nicht verändert, darum darf der Server dabei weiterlaufen.
"""

from __future__ import annotations

import argparse
import gzip
import json
import logging
from datetime import datetime, timezone
from pathlib import Path

import numpy as np
import pandas as pd

from scanner import sprache, vertraege
from scanner.dateien import geduldig
from scanner.herkunft import ohne_persoenliches
from scanner.katalog import werte_je_id
from scanner.konfiguration import STANDARD_KONFIG, lade_konfiguration

from . import binaer
from .dienst import DETEKTOR_BITS, json_wert, konfig_fuer_oberflaeche, ohne_nan
from .galaxis import DETEKTOR_WERTE, GalaxisDienst

log = logging.getLogger(__name__)

# Spalten der Infotafel (zusätzlich zu den Kartenspalten wie in sterne_binaer)
F8_SPALTEN = ["ra", "dec"]
F4_SPALTEN = ["x", "y", "z", "vx", "vy", "vz", "bp_rp", "abs_g", "distanz_pc", "ruwe", "ir_farbe", "fidelity",
              "l", "b", "parallax", "parallax_over_error", "distanz_lo", "distanz_hi", "v_tan_kms", "radial_velocity", "rv_gaia", "rv_fehlmessung",
              "phot_g_mean_mag", "w1mpro", "w2mpro", "w3mpro", "w4mpro", "j_m", "h_m", "ks_m",
              # Doppelstern-Lösung und Massen (Gaia DR4)
              "nss_periode", "nss_exzentrizitaet", "nss_signifikanz", "nss_beschleunigung", "m1", "m1_lo", "m1_hi", "m2", "m2_lo", "m2_hi"]
# Detektor-Zusatzwerte (Zahlen) aus flags.parquet
KEINE_ZAHL = ("ir_basis", "ir_vorbehalt", "richtung", "kategorie", "hr_grund", "hr_erklaerung", "begleiter_art", "auf_hauptreihe", "v_lsr_3d", "gaia_bahn", "wise_verschmolzen",
              "photosphaere_bestaetigt")
F4_DETEKTOR = [s for s in DETEKTOR_WERTE if s not in KEINE_ZAHL]
# Text- und Ja/Nein-Werte als Kennziffer (Liste der Werte im Kopf; 0 = leer)
KODIERT = ["distanz_quelle", "rv_quelle", "nss_typ", *KEINE_ZAHL]


def _kodiere_text(werte: pd.Series) -> tuple[np.ndarray, list]:
    text = [None if pd.isna(v) else str(v) for v in werte.astype("object")]
    liste = [""] + sorted({v for v in text if v is not None})
    nummer = {v: i for i, v in enumerate(liste)}
    return np.array([nummer.get(v, 0) if v is not None else 0 for v in text], dtype=np.uint8), liste


def waehle_sterne(dienst: GalaxisDienst, quelle: str, anzahl: int) -> pd.DataFrame:
    """Alle Sterne mit Detektor-Treffer oder Planeten + gleichmäßige Stichprobe bis 'anzahl'."""
    katalog = dienst.katalog(quelle)
    spalten = ", ".join(sorted(set(F8_SPALTEN + F4_SPALTEN + ["source_id", "dr3_source_id", "flags", "zufall",
                                                               "distanz_quelle", "rv_quelle", "nss_typ"]) - {"ir_farbe"}))
    planeten = dienst._planeten_je_stern(quelle)
    # Vollständig: die SELTENEN Treffer (Infrarot belegt und offen, Schnellläufer, HR = Bits 1, 32, 4, 8). RUWE-Treffer (Bit 2) sind
    # so häufig (~9 % aller Sterne), dass sie die Auswahl überschwemmen würden – sie kommen anteilig über die Stichprobe.
    wichtig = katalog._df(f"SELECT {spalten}, (w1mpro - w3mpro) AS ir_farbe FROM sterne WHERE (flags & 45) <> 0")
    if planeten:
        mit_planet = katalog._df(f"SELECT {spalten}, (w1mpro - w3mpro) AS ir_farbe FROM sterne WHERE dr3_source_id IN "
                                 f"(SELECT unnest(?::BIGINT[]))", [list(planeten)])
        wichtig = pd.concat([wichtig, mit_planet]).drop_duplicates("source_id")
    rest = max(0, int(anzahl) - len(wichtig))
    stichprobe = katalog._df(f"SELECT {spalten}, (w1mpro - w3mpro) AS ir_farbe FROM sterne WHERE (flags & 45) = 0 "
                             f"ORDER BY zufall LIMIT ?", [rest])
    df = pd.concat([wichtig, stichprobe]).drop_duplicates("source_id").sort_values("zufall").reset_index(drop=True)
    # Detektor-Zusatzwerte (hr_z, Infrarot-Kennzahlen …) aus der Auswertung
    flags_datei = katalog.ordner / "flags.parquet"
    if flags_datei.is_file():
        zusatz = geduldig(pd.read_parquet, flags_datei)
        zusatz = zusatz[[c for c in zusatz.columns if c in DETEKTOR_WERTE or c == "source_id"]]
        df = df.merge(zusatz, on="source_id", how="left")
    df["planeten"] = werte_je_id(df["dr3_source_id"], planeten).astype("uint8") if planeten else 0
    return df


def kodiere_sterne(df: pd.DataFrame, quelle: str, stand: dict, regeln: dict | None = None) -> bytes:
    """regeln: Grenzwerte, die der Browser für die Infotafel braucht (Weiße-Zwerg-Linie, Mindest-Vertrauen)."""
    # dr3_id: Nummer desselben Sterns für SIMBAD (kennt DR4 noch nicht); 0 = keine
    spalten = {"id": ("i8", df["source_id"].to_numpy(np.int64)),
               "dr3_id": ("i8", df["dr3_source_id"].astype("Int64").fillna(0).to_numpy(np.int64))}
    spalten |= {s: ("f8", pd.to_numeric(df[s], errors="coerce").to_numpy(float)) for s in F8_SPALTEN}
    spalten |= {s: ("f4", pd.to_numeric(df[s], errors="coerce").to_numpy(np.float32))
                for s in F4_SPALTEN + F4_DETEKTOR if s in df}
    spalten["flags"] = ("u1", df["flags"].fillna(0).to_numpy(np.uint8))
    spalten["rv_bekannt"] = ("u1", pd.to_numeric(df["radial_velocity"], errors="coerce").notna().to_numpy(np.uint8))
    spalten["planeten"] = ("u1", np.asarray(df["planeten"], dtype=np.uint8))
    spalten["argus"] = ("u1", np.zeros(len(df), np.uint8))      # Argus braucht den Server und fehlt in der Online-Demo
    codes = {}
    for s in KODIERT:
        if s in df:
            werte, codes[s] = _kodiere_text(df[s])
            spalten[s] = ("u1", werte)
    meta = {"anzahl": int(len(df)), "gesamt": int(len(df)), "zufall_grenze": 1.0, "rest_vorhanden": False,
            "quelle": quelle, "detail": False, "statisch": True, "codes": codes, "stand": stand, "regeln": regeln or {}}
    return binaer.kodiere(meta, vertraege.pruefe_sterne_binaer(spalten))


def pruefe_ohne_persoenliches(ordner: Path, heim: Path | None = None) -> None:
    """Letzte Kontrolle vor der Veröffentlichung: Keine Datei der Online-Demo darf den Benutzerordner oder den
    Benutzernamen enthalten (z. B. aus einem absoluten Pfad in einem Bericht). Sonst Abbruch mit Hinweis."""
    heim = heim or Path.home()
    verboten = {heim.name.lower(), heim.as_posix().lower(), str(heim).lower(), str(heim).lower().replace("\\", "\\\\")}
    verboten = {v for v in verboten if len(v) >= 3}
    for datei in ordner.rglob("*"):
        if datei.is_file():
            roh = datei.read_bytes()
            if datei.suffix == ".gz":                       # auch in gepackte Dateien hineinsehen
                roh = gzip.decompress(roh)
            inhalt = roh.decode("utf-8", errors="ignore").lower()
            treffer = [v for v in verboten if v in inhalt]
            if treffer:
                raise RuntimeError(f"{datei.name} enthält persönliche Angaben (Benutzerordner/-name) – Export abgebrochen.")


def exportiere(konfig: dict, quelle: str, anzahl: int, ziel: Path) -> dict:
    """Alle Dateien der Online-Demo schreiben. Rückgabe: Kurzbericht.

    Erst in einen Zwischenordner, dann prüfen, dann veröffentlichen. Anlass: Bricht die Prüfung auf persönliche Angaben
    ab, lag die beanstandete Datei sonst schon im Veröffentlichungsordner (docs/) und wäre beim nächsten Commit dabei."""
    import tempfile
    with tempfile.TemporaryDirectory() as tmp:
        bericht = _schreibe_export(konfig, quelle, anzahl, Path(tmp))
        pruefe_ohne_persoenliches(Path(tmp))
        ziel.mkdir(parents=True, exist_ok=True)
        (ziel / "sterne.bin").unlink(missing_ok=True)       # ungepackter Vorgänger
        for datei in sorted(Path(tmp).iterdir()):
            (ziel / datei.name).write_bytes(datei.read_bytes())
    return bericht


def _schreibe_export(konfig: dict, quelle: str, anzahl: int, ziel: Path) -> dict:
    konfig = json.loads(json.dumps(konfig))
    konfig.setdefault("spektren", {})["aktiv"] = False      # kein Nachladen beim Export
    konfig.setdefault("pma", {})["aktiv"] = False
    # Wirklich nur lesen: Der laufende Server lädt und pflegt den Katalog. Ohne diese Zeile setzte der Export einen
    # angefangenen Download ein zweites Mal fort (zwei Programme schrieben in denselben Ordner).
    konfig["galaxis"]["nur_lesen"] = True
    dienst = GalaxisDienst(konfig)
    ziel.mkdir(parents=True, exist_ok=True)
    katalog = dienst.katalog(quelle)
    statistik = katalog.statistik()
    kacheln = {s: v.get("kacheln", 0) for s, v in statistik["schichten"].items()}
    stand = {"erstellt_am": datetime.now(timezone.utc).isoformat(timespec="seconds"), "katalog_sterne": statistik["sterne"],
             "kacheln": kacheln, "kacheln_je_schicht": 12 * 4 ** int(konfig["galaxis"]["kachel_stufe"])}
    for sp in ("de", "en"):
        marke = sprache.setze(sp)
        try:
            status = dienst.status()
            status["statisch"] = stand
            status["downloads"] = {r: {**d, "status": "statisch", "meldung": ""} for r, d in status["downloads"].items()}
            status["archiv"] = {"datei_vorhanden": False, "angemeldet": False, "benutzer": None, "fehler": None, "hinweis": None}
            (ziel / f"status_{sp}.json").write_text(json.dumps(ohne_persoenliches(ohne_nan(status)), ensure_ascii=False,
                                                               default=json_wert, allow_nan=False), encoding="utf-8")
            (ziel / f"konfig_{sp}.json").write_text(json.dumps(konfig_fuer_oberflaeche(konfig), ensure_ascii=False),
                                                    encoding="utf-8")
        finally:
            sprache.zuruecksetzen(marke)
    objekte = dienst.objekte()
    if objekte.get("fehler"):           # lieber keine neue Demo als eine ohne Sternhaufen oder Pulsare
        raise RuntimeError(f"Objektkataloge nicht vollständig geladen: {', '.join(objekte['fehler'])}")
    (ziel / "objekte.json").write_text(json.dumps(ohne_persoenliches(ohne_nan(objekte)), ensure_ascii=False, allow_nan=False), encoding="utf-8")
    # Güte der Detektoren (falls gemessen) – in der Demo im Reiter Ebenen sichtbar
    # Ältere Berichte können noch absolute Pfade enthalten -> vor der Veröffentlichung bereinigen
    (ziel / "validierung.json").write_text(json.dumps(ohne_persoenliches(ohne_nan(dienst.validierung())), ensure_ascii=False,
                                                      default=str, allow_nan=False), encoding="utf-8")
    df = waehle_sterne(dienst, quelle, anzahl)
    ids = set(df["source_id"].astype(str))
    planeten = [p for p in dienst.planeten_im_katalog(quelle) if p["stern_id"] in ids]
    (ziel / "planeten.json").write_text(json.dumps(ohne_nan(planeten), ensure_ascii=False, allow_nan=False), encoding="utf-8")
    hr = konfig["hr_diagramm"]
    daten = kodiere_sterne(df, quelle, stand, {"wd_steigung": hr["wd_steigung"], "wd_achsenabschnitt": hr["wd_achsenabschnitt"],
                                               "min_vertrauen": konfig["qualitaet"]["min_vertrauen"]})
    gepackt = gzip.compress(daten, 9, mtime=0)              # ohne Uhrzeit: gleiche Sterne ergeben dieselbe Datei
    (ziel / "sterne.bin.gz").write_bytes(gepackt)
    return {"sterne": int(len(df)), "mit_treffer": int((df["flags"].fillna(0).astype(int) & 15).astype(bool).sum()),
            "planeten": len(planeten), "megabyte": round(len(gepackt) / 1e6, 1), "stand": stand,
            "bits": DETEKTOR_BITS}


def main() -> None:
    logging.basicConfig(level=logging.INFO, format="%(levelname)s %(message)s")
    p = argparse.ArgumentParser(description="Daten für die Online-Demo (GitHub Pages) erzeugen")
    p.add_argument("--quelle", default="dr4")
    p.add_argument("--anzahl", type=int, default=150_000)
    p.add_argument("--ziel", default="docs/demo/daten")
    p.add_argument("--konfig", default=str(STANDARD_KONFIG))
    a = p.parse_args()
    bericht = exportiere(lade_konfiguration(a.konfig), a.quelle, a.anzahl, Path(a.ziel))
    print(json.dumps(bericht, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
