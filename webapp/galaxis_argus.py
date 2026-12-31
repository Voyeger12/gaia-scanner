"""Galaxis-Dienst, Teil Argus: Urteile des neuronalen Netzes zeigen (argus/anwenden.py rechnet, hier wird nur zusammengestellt).

Als Mixin in GalaxisDienst eingebunden (webapp/galaxis.py). Argus urteilt nur über echte Sterne bis 250 pc. Für Demo-Sterne, weiter
entfernte Sterne und ohne Datenpaket lautet die Antwort „nicht beurteilt“ mit Grund, nie „gewöhnlich“.
"""

from __future__ import annotations

import logging
import threading
from pathlib import Path
from typing import Callable

import numpy as np
import pandas as pd

from argus.anwenden import FRAGEN, ArgusPaket
from argus.merkmale import BEWERTET, INFRAROT
from scanner import datenlage, sprache
from scanner.katalog import Katalog

from .dienst import DETEKTOR_BITS, OFFEN_BIT, json_wert

log = logging.getLogger(__name__)

TIEFE = 3000                # so viele Plätze je Frage werden für die Filter der Rangliste durchsucht
NACHBAR_BOGENSEK = 15.0     # so nah stört eine zweite Infrarotquelle das WISE-Bild (wie argus/vergleich.py)
HELLIGKEITEN = {"abs_g", *INFRAROT}
LISTEN_SPALTEN = ["source_id", "x", "y", "z", "distanz_pc", "phot_g_mean_mag", "abs_g", "bp_rp", "flags", "ir_nachbar_abstand", "ext_flag", "cc_flags"]


def stoerungen(w: dict) -> list[str]:
    """Messbedingungen, die einen Infrarot-Überschuss vortäuschen können. Hinweise, kein Beweis für ein Artefakt."""
    zahl = lambda k: w[k] if isinstance(w.get(k), (int, float, np.number)) and np.isfinite(w[k]) else None
    aus = []
    if (zahl("ext_flag") or 0) > 0:
        aus.append("ausgedehnt")
    if (n := zahl("ir_nachbar_abstand")) is not None and n < NACHBAR_BOGENSEK:
        aus.append("nachbar")
    cc = w.get("cc_flags")
    if isinstance(cc, str) and any(z not in "0 " for z in cc.zfill(4)[2:4]):
        aus.append("wise_stoerung")
    return aus


class ArgusMixin:
    # Was dieser Teil vom GalaxisDienst benutzt (dort angelegt) – nur für die Typprüfung angegeben
    konfig: dict
    _quelle: Callable[[str], str]
    katalog: Callable[[str], Katalog]
    datenlage: Callable[..., dict]

    def _argus_lage(self, fehlend: int, bewertung_noetig: bool = False) -> dict:
        """Argus urteilt über ein festes Datenpaket; die Anzeige braucht zusätzlich die Sterne aus dem Katalog."""
        gruende = [g for g in self.datenlage("dr4", bewertung_noetig=bewertung_noetig)["gruende"] if g["art"].startswith("bewertung_") or g["wesentlich"]]
        if fehlend:
            gruende.append(datenlage.grund("sterne_fehlen", f"{fehlend} Stern(e) dieser Liste stehen nicht im geladenen Katalog.", f"{fehlend} star(s) of this list are not in the loaded catalogue.",
                                           {"de": "Sie sind ausgelassen; die Plätze der übrigen bleiben richtig.", "en": "They are omitted; the ranks of the others remain correct."}))
        return datenlage.verlange_auswertbar(datenlage.feststellen(gruende))

    def _argus_anlegen(self) -> None:
        ordner = self.konfig.get("argus", {}).get("ordner")
        self.argus = ArgusPaket(Path(ordner) if ordner else Path("nicht-vorhanden"))
        self._argus_listen: dict[str, tuple[tuple, pd.DataFrame]] = {}
        self._argus_sperre = threading.Lock()

    def argus_bits(self, quelle: str, ids: np.ndarray) -> np.ndarray:
        """Meldungen je Stern für die Karte (Bit = Frage). Demo-Sterne sind künstlich: Argus meldet dort nie etwas."""
        if self._quelle(quelle) != "dr4" or not self.argus.vorhanden:
            return np.zeros(len(ids), np.uint8)
        return self.argus.bits(ids)

    def argus_status(self) -> dict:
        m = self.argus.meta
        if not self.argus.vorhanden:
            return {"vorhanden": False}
        return {"vorhanden": True, "version": m["version"], "gebaut": m["gebaut"], "sterne": m["sterne"], "beurteilbar": m["beurteilbar"], "max_pc": m["max_pc"],
                "fragen": [{"id": f, "bit": 1 << i, **m["je_frage"][f]} for i, f in enumerate(FRAGEN)], "guete": m["guete"]}

    def _argus_fehlt(self) -> ValueError:
        return ValueError(sprache.text({"de": "Das Argus-Datenpaket ist nicht installiert.", "en": "The Argus data package is not installed."}))

    def _sterne_mit(self, ids: np.ndarray) -> pd.DataFrame:
        """Katalogwerte zu diesen Sternnummern, in derselben Reihenfolge (fehlende fallen weg)."""
        if not len(ids):
            return pd.DataFrame(columns=LISTEN_SPALTEN)
        # Die Nummern stehen als Zahlen in der Abfrage: Nur so überspringt DuckDB die übrigen Kacheln
        d = self.katalog("dr4")._df(f"SELECT {', '.join(LISTEN_SPALTEN)} FROM sterne WHERE source_id IN ({', '.join(str(int(i)) for i in ids)})")
        return d.set_index("source_id").reindex([int(i) for i in ids]).dropna(subset=["x"]).reset_index()

    def _argus_tabelle(self, frage: str) -> pd.DataFrame:
        stand = self.katalog("dr4").stand()
        with self._argus_sperre:
            if self._argus_listen.get(frage, (None,))[0] != stand:
                r = self.argus.rangliste(frage, TIEFE)
                d = self._sterne_mit(r["source_id"].to_numpy(np.int64)).merge(r, on="source_id", how="left")
                d["stoerungen"] = [stoerungen(z) for z in d.to_dict("records")]
                d.attrs["fehlend"] = len(r) - len(d)
                self._argus_listen[frage] = (stand, d)
            return self._argus_listen[frage][1]

    @staticmethod
    def _zeile(z: dict) -> dict:
        return {"source_id": str(int(z["source_id"])), **{k: json_wert(z[k]) for k in ("x", "y", "z", "distanz_pc", "phot_g_mean_mag", "abs_g", "bp_rp")},
                "detektoren": [n for n, b in {**DETEKTOR_BITS, "infrarot_offen": OFFEN_BIT}.items() if int(z["flags"] or 0) & b]}

    def argus_rangliste(self, frage: str, anzahl: int = 100, nur_neue: bool = False, ohne_stoerung: bool = False, nur_heller: bool = False) -> dict:
        """Die auffälligsten Sterne einer Frage. nur_neue: kein klassischer Detektor meldet sie. ohne_stoerung: keine auffälligen Messbedingungen.
        nur_heller: der auffälligste Wert ist eine Helligkeit und heller als erwartet. Argus meldet Abweichungen in beide Richtungen."""
        if not self.argus.vorhanden:
            raise self._argus_fehlt()
        if frage not in FRAGEN:
            raise ValueError(sprache.text({"de": "Unbekannte Frage.", "en": "Unknown question."}))
        d = self._argus_tabelle(frage)
        # „Nur neue“ vergleicht mit den klassischen Detektoren: Ohne deren Auswertung sähe alles neu aus
        lage = self._argus_lage(int(d.attrs.get("fehlend", 0)), bewertung_noetig=nur_neue)
        ok = np.ones(len(d), dtype=bool)
        if nur_neue:
            ok &= (d["flags"].fillna(0).astype(int) & (sum(DETEKTOR_BITS.values()) | OFFEN_BIT)).to_numpy() == 0
        if ohne_stoerung:
            ok &= np.array([not s for s in d["stoerungen"]], dtype=bool)
        merkmale = self._merkmal_namen()
        if nur_heller:
            ok &= np.array([merkmale.get(int(j), "") in HELLIGKEITEN for j in d["merkmal"]], dtype=bool) & (d["abweichung"] < 0).to_numpy()   # kleinere Größenklasse = heller
        zeilen = [{**self._zeile(z), "platz": int(z["platz"]), "anteil": float(z["anteil"]), "gemeldet": bool(int(z["gemeldet"]) >> FRAGEN.index(frage) & 1),
                   "merkmal": merkmale.get(int(z["merkmal"])), "abweichung": json_wert(z["abweichung"]), "stoerungen": z["stoerungen"]} for z in d[ok].head(max(1, min(int(anzahl), 500))).to_dict("records")]
        return {"frage": frage, "durchsucht": len(d), "passend": int(ok.sum()), "sterne": zeilen, "datenlage": datenlage.lokalisiert(lage)}

    @staticmethod
    def _merkmal_namen() -> dict[int, str]:
        return dict(enumerate(BEWERTET))

    def argus_stern(self, quelle: str, source_id: int) -> dict:
        """Urteil über einen Stern: je Frage Rang, Meldung und Begründung, oder warum es keins gibt."""
        if not self.argus.vorhanden:
            return {"vorhanden": False}
        if self._quelle(quelle) == "demo":
            return {"vorhanden": True, "beurteilt": False, "gruende": ["demo"], "fragen": [], "stoerungen": []}
        stern = self.katalog(quelle).stern(source_id)
        if stern is None:
            raise KeyError(source_id)
        u = self.argus.urteil(source_id)
        if u is None:
            weit = float(stern.get("distanz_pc") or 0) > float(self.argus.meta["max_pc"])
            return {"vorhanden": True, "beurteilt": False, "gruende": ["zu_weit" if weit else "nicht_im_paket"], "fragen": [], "stoerungen": []}
        gruende = [n for n, b in self.argus.meta["grund_bits"].items() if int(u["grund"]) & b]
        begruendung = {}
        if int(u["beurteilbar"]):
            try:
                begruendung = self.argus.begruende(pd.DataFrame([stern]), u)
            except Exception:                         # ohne Begründung bleibt das Urteil trotzdem gültig
                log.exception("Argus-Begründung fehlgeschlagen (%s)", source_id)
        fragen = []
        for i, f in enumerate(FRAGEN):
            anteil = u[f"anteil_{f.lower()}"]
            fragen.append({"id": f, "beurteilbar": bool(int(u["beurteilbar"]) >> i & 1), "gemeldet": bool(int(u["gemeldet"]) >> i & 1),
                           "anteil": None if not np.isfinite(anteil) else float(anteil), "platz": int(u[f"platz_{f.lower()}"]) if int(u[f"platz_{f.lower()}"]) > 0 else None,
                           "begruendung": begruendung.get(f)})
        return {"vorhanden": True, "beurteilt": bool(int(u["beurteilbar"])), "gruende": gruende, "fragen": fragen, "stoerungen": stoerungen(stern)}

    def argus_aehnliche(self, source_id: int, anzahl: int = 20) -> dict:
        """Sterne mit der ähnlichsten inneren Darstellung (exakte Suche über alle Sterne des Pakets)."""
        if not self.argus.vorhanden:
            raise self._argus_fehlt()
        treffer = self.argus.aehnliche(source_id, max(1, min(int(anzahl), 50)))
        if treffer is None:
            raise KeyError(source_id)
        ids, abstand, verglichen = treffer
        d = self._sterne_mit(ids)
        d = d.merge(pd.DataFrame({"source_id": ids, "abstand": abstand, "argus": self.argus.bits(ids)}), on="source_id")
        return {"verglichen": verglichen, "datenlage": datenlage.lokalisiert(self._argus_lage(len(ids) - len(d))), "sterne": [{**self._zeile(z), "abstand": float(z["abstand"]), "argus": int(z["argus"])} for z in d.to_dict("records")]}
