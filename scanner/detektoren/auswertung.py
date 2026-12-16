"""Alle Detektoren zusammen: Einstellungen, Durchlauf, gemeinsame Bewertung."""

from __future__ import annotations

import logging
from typing import Any

import numpy as np
import pandas as pd

from .. import vertraege
from .begleiter import finde_unsichtbare_begleiter
from .hr_sonderlinge import finde_hr_sonderlinge
from .infrarot import finde_infrarot_ueberschuss
from .schnelllaeufer import finde_schnelllaeufer

log = logging.getLogger(__name__)


# Registrierung aller Detektoren: Name -> (Funktion, Konfig-Abschnitt)
DETEKTOREN = {
    "infrarot_ueberschuss": (finde_infrarot_ueberschuss, "infrarot"),
    "unsichtbare_begleiter": (finde_unsichtbare_begleiter, "ruwe"),
    "schnelllaeufer": (finde_schnelllaeufer, "geschwindigkeit"),
    "hr_sonderlinge": (finde_hr_sonderlinge, "hr_diagramm"),
}
P_SPALTE = {"infrarot_ueberschuss": "p_wert_infrarot", "unsichtbare_begleiter": "p_wert_ruwe",
            "schnelllaeufer": "p_wert_schnell", "hr_sonderlinge": "p_wert_hr"}


def gesamt_bewertung(ergebnisse: dict[str, pd.DataFrame]) -> tuple[pd.DataFrame, dict]:
    """Über ALLE Detektoren zusammen (Punkt „look-elsewhere“: je mehr man prüft, desto mehr findet man zufällig).

    - q_gesamt: Benjamini-Hochberg über alle Tests aller Detektoren (Zahl der Tests = Summe der bewerteten Sterne
      je Detektor); je Stern der kleinste q-Wert seiner Treffer.
    - p_kombiniert: für Sterne mit mehreren Treffern Fishers Methode über deren p-Werte. Setzt UNABHÄNGIGE Tests
      voraus – Infrarot und HR teilen sich z. B. die Entfernung; der Wert ist darum eher zu klein (zu optimistisch).
    Rückgabe: (Tabelle source_id, q_gesamt, p_kombiniert, anzahl_detektoren; Zusammenfassung je Detektor)."""
    from ..physik import bh_q_werte, fisher_kombiniert
    teile, tests = [], 0
    for name, t in ergebnisse.items():
        spalte = P_SPALTE.get(name)
        tests += int((t.attrs.get("fehlalarme") or {}).get("bewertet", len(t)))
        if t.empty or spalte not in t.columns:
            continue
        teile.append(pd.DataFrame({"source_id": t["source_id"].astype("int64"), "detektor": name,
                                   "p": pd.to_numeric(t[spalte], errors="coerce").to_numpy(float)}))
    if not teile:
        return pd.DataFrame(columns=["source_id", "q_gesamt", "p_kombiniert", "anzahl_detektoren"]), {}
    alle = pd.concat(teile, ignore_index=True)
    alle["q"] = bh_q_werte(alle["p"].to_numpy(), tests)
    je_stern = alle.groupby("source_id").agg(q_gesamt=("q", "min"), anzahl_detektoren=("detektor", "nunique"))
    kombiniert = alle.groupby("source_id")["p"].apply(lambda s: fisher_kombiniert(s.to_numpy()) if s.notna().sum() >= 2 else np.nan)
    je_stern["p_kombiniert"] = kombiniert
    zusammen: dict[str, Any] = {n: {"treffer": int((alle["detektor"] == n).sum()),
                    "q_unter_5_prozent": int(((alle["detektor"] == n) & (alle["q"] < 0.05)).sum())}
                for n in alle["detektor"].unique()}
    zusammen["_tests"] = tests
    return je_stern.reset_index(), zusammen


def einstellungen_fuer(name: str, konfig: dict) -> dict:
    """Konfig-Abschnitt eines Detektors, ergänzt um gemeinsame Werte, die er braucht (HR: Sonnenbewegung für die
    Einordnung in Populationen beim Verdunkelungs-Test)."""
    abschnitt = DETEKTOREN[name][1]
    e = dict(konfig[abschnitt])
    if name == "hr_sonderlinge" and "geschwindigkeit" in konfig:
        e.setdefault("sonne_pekuliar_kms", konfig["geschwindigkeit"]["sonne_pekuliar_kms"])
    return e


class Ergebnisse(dict[str, pd.DataFrame]):
    """Treffer je Detektor. infrarot_offen: klar gemessene Infrarot-Überschüsse, deren Herkunft offen ist (Spalte ir_vorbehalt) – bewusst kein
    eigener Detektor: Sie zählen weder in die gemeinsame Bewertung noch als „mehrfach auffällig“."""
    infrarot_offen: pd.DataFrame

    def __init__(self) -> None:
        super().__init__()
        self.infrarot_offen = pd.DataFrame()


def fuehre_alle_aus(df: pd.DataFrame, konfig: dict) -> Ergebnisse:
    """Startet alle Detektoren; ein Fehler in einem stoppt nicht die anderen. df kommt aus vorbereitung.bereite_vor."""
    vertraege.DETEKTOR_EINGANG.pruefe(df)
    ergebnisse = Ergebnisse()
    for name, (funktion, _abschnitt) in DETEKTOREN.items():
        try:
            offen: list[pd.DataFrame] = []
            zusatz: dict[str, Any] = {"offen_aus": offen} if name == "infrarot_ueberschuss" else {}
            ergebnisse[name] = vertraege.pruefe_ergebnis(funktion(df, einstellungen_fuer(name, konfig), **zusatz), df)
            if offen:
                ergebnisse.infrarot_offen = vertraege.pruefe_ergebnis(offen[0], df)
            log.info("Detektor %-22s: %d Treffer", name, len(ergebnisse[name]))
        except Exception as fehler:
            log.exception("Detektor %s ist fehlgeschlagen – wird übersprungen.", name)
            # Leere Tabelle, aber als FEHLGESCHLAGEN markiert – sonst sähe ein Ausfall aus wie „0 Treffer“
            ergebnisse[name] = pd.DataFrame()
            ergebnisse[name].attrs["fehler"] = f"{type(fehler).__name__}: {fehler}"[:300]
    return ergebnisse


def mehrfach_auffaellige(ergebnisse: dict[str, pd.DataFrame], df: pd.DataFrame) -> pd.DataFrame:
    """Sterne, die von mindestens zwei Detektoren gemeldet wurden – die spannendsten."""
    treffer: dict[int, list[str]] = {}
    for name, tabelle in ergebnisse.items():
        if tabelle.empty:
            continue
        for sid in tabelle["source_id"]:
            treffer.setdefault(int(sid), []).append(name)

    zeilen = [{"source_id": sid, "anzahl": len(n), "detektoren": ", ".join(n)}
              for sid, n in treffer.items() if len(n) >= 2]
    if not zeilen:
        return pd.DataFrame(columns=["source_id", "anzahl", "detektoren", "distanz_pc", "bp_rp", "abs_g"])
    mehrfach = pd.DataFrame(zeilen)
    info = df[["source_id", "distanz_pc", "bp_rp", "abs_g"]].astype({"source_id": "int64"})
    mehrfach = mehrfach.merge(info, on="source_id", how="left")
    return mehrfach.sort_values(["anzahl", "distanz_pc"], ascending=[False, True])
