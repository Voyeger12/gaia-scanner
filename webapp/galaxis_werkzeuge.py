"""Galaxis-Dienst, Teil Werkzeuge: Mitbeweger, Bahnen (mit Monte-Carlo-Fächer) und Gruppensuche um einen Stern.

Als Mixin in GalaxisDienst eingebunden (webapp/galaxis.py). Ausgelagert nur der Übersicht wegen.
"""

from __future__ import annotations

import contextvars
import json
import os
import logging
import threading
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from typing import Callable

import numpy as np
import pandas as pd

from scanner import archiv, datenlage, lichtkurve, physik, sprache
from scanner.dateien import geduldig, ist_platte_voll, schreibe_text
from scanner.katalog import Katalog

from .dienst import QUALITAET_BIT, json_wert
from .galaxis_download import _z

log = logging.getLogger(__name__)


def _integriere_bahn_auftrag(auftrag: tuple) -> dict:
    """Eine Fächer-Bahn (auf oberster Ebene, damit ein eigener Prozess sie ausführen kann)."""
    return physik.integriere_bahn(*auftrag)


class WerkzeugMixin:
    # Was dieser Teil vom GalaxisDienst benutzt (dort angelegt) – nur für die Typprüfung angegeben
    konfig: dict
    g: dict
    _sperre: threading.Lock
    _bahn_arbeiter: ThreadPoolExecutor
    _bahnen: dict[str, dict]
    _haufen_arbeiter: ThreadPoolExecutor
    _haufen: dict[str, dict]
    _quelle: Callable[[str], str]
    katalog: Callable[[str], Katalog]
    objekte: Callable[[], dict]
    fehler_faktor: Callable[[str], float]
    datenlage: Callable[..., dict]

    @staticmethod
    def _merke(datei: Path, ergebnis: dict) -> None:
        """Fertiges Ergebnis zwischenspeichern. Geht das nicht (Platte voll), ist es trotzdem gültig und wird gezeigt."""
        try:
            schreibe_text(json.dumps(ergebnis), datei)
        except OSError as fehler:
            log.warning("Ergebnis nicht zwischengespeichert (%s).", "Festplatte voll" if ist_platte_voll(fehler) else type(fehler).__name__)

    def mitbeweger(self, quelle: str, source_id: int, radius_pc: float | None, max_dv: float | None) -> dict:
        """Sterne in der Nähe mit (fast) gleicher Geschwindigkeit wie der gewählte Stern."""
        k = self.konfig["mitbeweger"]
        radius = float(radius_pc if radius_pc is not None else k["radius_pc"])
        dv = float(max_dv if max_dv is not None else k["max_dv_kms"])
        if not 0 < radius <= float(k["max_radius_pc"]) or not 0 < dv <= float(k["max_dv_grenze"]):
            raise ValueError(sprache.text(_z(f"Umkreis bis {k['max_radius_pc']:g} pc, Unterschied bis {k['max_dv_grenze']:g} km/s.",
                                             f"Radius up to {k['max_radius_pc']:g} pc, difference up to {k['max_dv_grenze']:g} km/s.")))
        katalog = self.katalog(quelle)
        ref = katalog.stern(source_id)
        if ref is None:
            raise KeyError(source_id)
        if not np.isfinite(np.array([ref["vx"], ref["vy"], ref["vz"]], float)).all():
            raise ValueError(sprache.text(_z("Für diesen Stern ist keine Eigenbewegung bekannt.", "No proper motion is known for this star.")))
        mitte = (float(ref["x"]), float(ref["y"]), float(ref["z"]))
        # Der Vergleich beruht auf Geschwindigkeiten: Ungeprüfte Radialgeschwindigkeiten täuschten Mitbeweger vor oder verdeckten sie
        lage = datenlage.verlange_auswertbar(self.datenlage(quelle, (mitte, radius), bewertung_noetig=True))
        nah = katalog.umgebung(*mitte, radius, ohne_bits=QUALITAET_BIT)     # Fehlmessungen zählen nicht
        nah = nah[nah["source_id"] != int(source_id)].reset_index(drop=True)
        faktor = self.fehler_faktor(quelle)                    # angegebene Parallaxenfehler sind etwas zu klein
        ref["parallax_error"], nah["parallax_error"] = ref["parallax_error"] * faktor, nah["parallax_error"] * faktor
        v_ref = np.array([ref["vx"], ref["vy"], ref["vz"]], float)
        rv = ref.get("radial_velocity")
        ref_rv = rv is not None and not pd.isna(rv)
        pos, vel = nah[["x", "y", "z"]].to_numpy(float), nah[["vx", "vy", "vz"]].to_numpy(float)
        bekannt = np.isfinite(vel).all(axis=1)
        pos, vel, nah = pos[bekannt], vel[bekannt], nah[bekannt].reset_index(drop=True)
        if len(nah):
            abstand_v, sicher = physik.geschwindigkeitsabstand(pos, vel, nah["rv_bekannt"].to_numpy(bool), v_ref, ref_rv)
            zufall = physik.zufalls_mitbeweger(pos, vel, nah["rv_bekannt"].to_numpy(bool), v_ref, ref_rv, dv)
        else:
            abstand_v, sicher, zufall = np.array([]), np.array([], bool), 0.0
        # Gebunden-Prüfung für ALLE Nachbarn: Ein gebundener Partner bewegt sich per Definition mit, auch
        # wenn seine Bahnbewegung (bei engen Paaren einige km/s) über der Tempo-Grenze für Haufen liegt
        alle_bindung = self._bindung(ref, nah) if len(nah) else None
        gebunden_alle = alle_bindung["gebunden"] if alle_bindung else np.zeros(len(nah), bool)
        passt = np.flatnonzero((abstand_v <= dv) | gebunden_alle)
        bindung = {s: w[passt] for s, w in alle_bindung.items()} if alle_bindung and len(passt) else None
        entfernung = np.linalg.norm(pos[passt] - np.array(mitte), axis=1) if len(passt) else np.array([])
        reihenfolge = np.argsort(entfernung)[: int(k["max_treffer"])]
        treffer = [{"source_id": str(int(nah["source_id"].iloc[passt[j]])),
                    "x": float(pos[passt[j], 0]), "y": float(pos[passt[j], 1]), "z": float(pos[passt[j], 2]),
                    "abstand_pc": round(float(entfernung[j]), 3), "dv_kms": round(float(abstand_v[passt[j]]), 2),
                    "sicher": bool(sicher[passt[j]]),
                    **({"gebunden": bool(bindung["gebunden"][j]), "s_pc": round(float(bindung["s_pc"][j]), 4),
                        "dv_quer_kms": round(float(bindung["dv_quer_kms"][j]), 3),
                        "v_flucht_kms": round(float(bindung["v_flucht_kms"][j]), 3)} if bindung else {})}
                   for j in reihenfolge]
        # Messfehler: Wie sicher ist jeder Treffer? (Monte-Carlo, physik.mitbewegung_wahrscheinlichkeit)
        n_mc = int(k.get("monte_carlo", 0))
        mit_fehlern = False
        if n_mc and treffer:
            auswahl = nah.iloc[[passt[j] for j in reihenfolge]].reset_index(drop=True)
            w_n, w_r = self._mc_werte(auswahl), self._mc_werte(pd.DataFrame([ref]))
            mit_fehlern = bool(np.isfinite(w_r["pmra_error"]).all())
            if mit_fehlern:
                w_r1 = {s: v[0] for s, v in w_r.items()}
                p = physik.mitbewegung_wahrscheinlichkeit(w_r1, w_n, dv, n_mc)
                masse_ref = float(self._masse(ref)[0])
                p_bindung = physik.bindung_wahrscheinlichkeit(
                    w_r1, w_n, masse_ref, self._masse(auswahl), n_mc)
                for t, pw, pb, fehler_da in zip(treffer, p, p_bindung, w_n["fehler_bekannt"], strict=True):
                    if fehler_da:
                        t["wahrscheinlichkeit"] = round(float(pw), 3)
                        t["p_gebunden"] = round(float(pb), 3)
        hinweis = None
        if int(ref.get("flags") or 0) & QUALITAET_BIT:
            hinweis = sprache.text(_z("Achtung: Die Messung des gewählten Sterns gilt als unzuverlässig.",
                                      "Caution: the measurement of the selected star is considered unreliable."))
        elif not ref_rv:
            hinweis = sprache.text(_z("Dem gewählten Stern fehlt die Radialgeschwindigkeit – alle Treffer sind nur Kandidaten.",
                                      "The selected star has no radial velocity – all hits are only candidates."))
        return {"anzahl": int(len(passt)), "geprueft": int(len(nah)), "zufall_erwartet": round(zufall, 1),
                "gebunden": int(bindung["gebunden"].sum()) if bindung else 0,
                "masse_sonnen": round(float(self._masse(ref)[0]), 2),
                "radius_pc": radius, "max_dv_kms": dv, "treffer": treffer, "hinweis": hinweis, "datenlage": datenlage.lokalisiert(lage),
                "monte_carlo": n_mc if mit_fehlern else 0,
                "wahrscheinlich": sum(1 for t in treffer if float(t.get("wahrscheinlichkeit") or 0) >= 0.9)}  # type: ignore[arg-type,misc]

    @staticmethod
    def _mc_werte(df: pd.DataFrame) -> dict:
        """Tabelle -> Spalten-Arrays für physik.ziehe_messwerte (+ Blickrichtung aus x, y, z, rv_bekannt)."""
        spalten = ("ra", "dec", "parallax", "parallax_error", "parallaxe_nullpunkt", "pmra", "pmdec", "pmra_error",
                   "pmdec_error", "pmra_pmdec_corr", "parallax_pmra_corr", "parallax_pmdec_corr", "radial_velocity",
                   "rv_fehler", "distanz_pc", "distanz_lo", "distanz_hi")
        w = {s: pd.to_numeric(df[s], errors="coerce").to_numpy(float) if s in df else np.full(len(df), np.nan) for s in spalten}
        w["parallaxe_nullpunkt"] = np.nan_to_num(w["parallaxe_nullpunkt"])
        w["distanz_quelle"] = df["distanz_quelle"].astype(str).to_numpy() if "distanz_quelle" in df else np.full(len(df), "parallaxe")
        pos = df[["x", "y", "z"]].to_numpy(float)
        w["richtung"] = pos / np.maximum(np.linalg.norm(pos, axis=1, keepdims=True), 1e-12)
        w["rv_bekannt"] = np.isfinite(w["radial_velocity"])
        w["fehler_bekannt"] = np.isfinite(w["pmra_error"]) & np.isfinite(w["pmdec_error"])
        return w

    # ---------------------------------------------------------------- Bahn eines Sterns (galpy)
    def lichtkurve(self, quelle: str, source_id: int) -> dict:
        """Gaia-Lichtkurve (DR4) eines Sterns mit Suche nach Einbrüchen. Geht auch aus dem DR3-Katalog heraus:
        dann wird zuerst die DR4-Nummer desselben Sterns gesucht."""
        quelle = self._quelle(quelle)
        if quelle == "demo":
            raise ValueError(sprache.text(_z("Für künstliche Demo-Sterne gibt es keine Lichtkurve.",
                                             "There is no light curve for synthetic demo stars.")))
        if self.katalog(quelle).stern(source_id) is None:
            raise KeyError(source_id)
        k = self.konfig["lichtkurve"]
        try:
            dr4 = int(source_id) if quelle == "dr4" else lichtkurve.finde_dr4(source_id, k["dr3_bruecke"])
            if dr4 is None:
                return {"status": "kein_partner"}
            return {**lichtkurve.bewerte(lichtkurve.lade(dr4, self.konfig["webapp"]["cache_ordner"]), k), "dr4_id": str(dr4)}
        except Exception as fehler:                   # Archiv nicht erreichbar/überlastet
            log.warning("Lichtkurve für %s nicht ladbar: %s", source_id, fehler)
            raise ValueError(sprache.text(_z(f"Lichtkurve nicht ladbar ({type(fehler).__name__}). Das Archiv ist oft überlastet – später noch einmal versuchen.",
                                             f"Could not load the light curve ({type(fehler).__name__}). The archive is often overloaded – try again later."))) from fehler

    def bahn(self, quelle: str, source_id: int) -> dict:
        """Genaue Bahn im Milchstraßen-Potential. Erster Aufruf startet die Rechnung im Hintergrund
        ({"status": "rechnet"}); danach kommt das Ergebnis aus dem Zwischenspeicher."""
        quelle = self._quelle(quelle)
        zeile = self.katalog(quelle).stern(source_id)
        if zeile is None:
            raise KeyError(source_id)
        werte = {k: json_wert(zeile.get(k)) for k in ("ra", "dec", "distanz_pc", "pmra", "pmdec", "radial_velocity",
                                                      "vx", "vy", "vz", "flags", "x", "y", "z",
                                                      # Messfehler für den Bahnfächer (Monte-Carlo)
                                                      "parallax", "parallax_error", "parallaxe_nullpunkt", "pmra_error",
                                                      "pmdec_error", "pmra_pmdec_corr", "parallax_pmra_corr",
                                                      "parallax_pmdec_corr", "rv_fehler", "distanz_lo", "distanz_hi",
                                                      "distanz_quelle")}
        if werte["parallax_error"] is not None:
            werte["parallax_error"] *= self.fehler_faktor(quelle)
        if any(werte[k] is None for k in ("ra", "dec", "distanz_pc", "pmra", "pmdec")):
            raise ValueError(sprache.text(_z("Für diesen Stern fehlen Entfernung oder Eigenbewegung – keine Bahn möglich.",
                                             "Distance or proper motion missing for this star – no orbit possible.")))
        lage = self._datenlage_bahn(quelle, werte, zeile.get("rv_quelle"))
        kb = self.konfig["bahnen"]
        einstellung = {"potential": kb["potential"], "zeitraum_myr": float(kb["zeitraum_myr"]),
                       "schritte": int(kb["schritte"]), "sonne_pekuliar_kms": list(self.konfig["geschwindigkeit"]["sonne_pekuliar_kms"]),
                       "z_sonne_pc": float(self.g["z_sonne_pc"]),
                       "monte_carlo": int(kb.get("monte_carlo", 0) if physik.galpy_mit_c() else kb.get("monte_carlo_ohne_c", 0)),
                       "monte_carlo_schritte": int(kb.get("monte_carlo_schritte", 201)),
                       "verfahren": 2,                       # erhöhen, wenn sich die Rechnung ändert: alte Ergebnisse im Zwischenspeicher gelten dann nicht mehr
                       "monte_carlo_anzeige": int(kb.get("monte_carlo_anzeige", 50))}
        schluessel = archiv.cache_schluessel(json.dumps({"q": quelle, "s": int(source_id), "w": werte, "e": einstellung, "d": [g["art"] for g in lage["gruende"]]},
                                                         sort_keys=True, default=str))
        datei = self.katalog(quelle).ordner / "bahnen" / f"{schluessel}.json"
        with self._sperre:
            stand = self._bahnen.get(schluessel)
            if stand is None and datei.is_file():
                stand = self._bahnen[schluessel] = json.loads(geduldig(datei.read_text, encoding="utf-8"))
            if stand is None:
                stand = self._bahnen[schluessel] = {"status": "rechnet", "c_teil": physik.galpy_mit_c()}
                self._bahn_arbeiter.submit(contextvars.copy_context().run, self._rechne_bahn, schluessel, datei, werte, einstellung, lage)
        return {**stand, "population": self._population(werte), **({"datenlage": datenlage.lokalisiert(stand["datenlage"])} if "datenlage" in stand else {})}

    def _datenlage_bahn(self, quelle: str, werte: dict, rv_quelle) -> dict:
        """Eine Bahn hängt nur an diesem Stern. Fehlende Kacheln spielen keine Rolle, seine Radialgeschwindigkeit umso mehr."""
        hat_rv = werte["radial_velocity"] is not None
        # Gaias Wert muss geprüft sein; Werte aus der Spektroskopie sind es durch ihre eigene Quelle
        alle = self.datenlage(quelle, bewertung_noetig=hat_rv and rv_quelle == "gaia")["gruende"]
        gruende = [g for g in alle if g["art"].startswith(("bewertung_", "spektroskopie_")) and (hat_rv or g["art"].startswith("spektroskopie_"))]
        if not hat_rv:
            gruende.append(datenlage.grund("ohne_radialgeschwindigkeit", "Die Radialgeschwindigkeit dieses Sterns ist nicht bekannt.", "The radial velocity of this star is not known.",
                                           {"de": "Gerechnet wird mit 0 km/s. Form und Ausdehnung der Bahn können deutlich abweichen.",
                                            "en": "The orbit is computed with 0 km/s. Its shape and extent may differ considerably."}))
        return datenlage.verlange_auswertbar(datenlage.feststellen(gruende))

    def _rechne_bahn(self, schluessel: str, datei: Path, w: dict, e: dict, lage: dict) -> None:
        start = time.time()
        try:
            b = physik.integriere_bahn(w["ra"], w["dec"], w["distanz_pc"], w["pmra"], w["pmdec"], w["radial_velocity"],
                                       e["zeitraum_myr"], e["schritte"], e["potential"], e["sonne_pekuliar_kms"], e["z_sonne_pc"])
            ergebnis = {"status": "fertig", "datenlage": lage, "rechenzeit_s": round(time.time() - start, 1),
                        "punkte": [[round(float(t), 3), round(float(x), 2), round(float(y), 2), round(float(z), 2)]
                                   for t, x, y, z in zip(b["t_myr"], b["x"], b["y"], b["z"], strict=True)],
                        **{k: json_wert(v) for k, v in b.items() if k not in ("t_myr", "x", "y", "z")}}
        except Exception as fehler:
            log.exception("Bahnberechnung fehlgeschlagen")
            with self._sperre:
                self._bahnen[schluessel] = {"status": "fehler", "meldung": str(fehler)}
            return
        fehler_da = w.get("pmra_error") is not None and w.get("pmdec_error") is not None
        if e.get("monte_carlo") and fehler_da:
            ergebnis["faecher_status"] = "rechnet"           # Hauptbahn schon zeigen, Fächer folgt
        with self._sperre:
            self._bahnen[schluessel] = ergebnis
        if ergebnis.get("faecher_status"):
            try:
                ergebnis = {**ergebnis, **self._bahn_faecher(w, e), "faecher_status": "fertig"}
            except Exception as fehler:               # die Hauptbahn bleibt gültig
                log.exception("Bahnfächer fehlgeschlagen")
                ergebnis = {**ergebnis, "faecher_status": "fehler", "faecher_meldung": str(fehler)}
        with self._sperre:                            # zuerst zeigen, dann speichern: Bei voller Platte blieb die Anzeige sonst ewig bei „rechnet“
            self._bahnen[schluessel] = ergebnis
        self._merke(datei, ergebnis)

    def _bahn_faecher(self, w: dict, e: dict) -> dict:
        """Messfehler -> mehrere mögliche Bahnen (Monte-Carlo). Spannweite (16./50./84. Perzentil, entspricht ±1σ)
        aus ALLEN Ziehungen; für die Karte nur die ersten monte_carlo_anzeige Bahnen mit monte_carlo_schritte Punkten (Antwortgröße).
        Gerechnet wird so fein wie die Hauptbahn, sonst wären Wert und Spannweite nicht vergleichbar."""
        start = time.time()
        z = physik.ziehe_messwerte({k: np.atleast_1d(np.nan if v is None else v) for k, v in w.items()},
                                   int(e["monte_carlo"]), seed=0)
        kennzahlen: dict[str, list[float]] = {k: [] for k in ("rperi_kpc", "rapo_kpc", "zmax_kpc", "exzentrizitaet")}
        faecher = []
        auftraege = [(w["ra"], w["dec"], float(z["d_pc"][0, j]), float(z["pmra"][0, j]), float(z["pmdec"][0, j]),
                      float(z["rv"][0, j]), e["zeitraum_myr"], int(e.get("schritte", e["monte_carlo_schritte"])), e["potential"],
                      e["sonne_pekuliar_kms"], e["z_sonne_pc"])
                     for j in range(int(e["monte_carlo"])) if np.isfinite(z["d_pc"][0, j])]
        # Ohne galpys C-Teil dauert jede Bahn ~20 s -> auf mehrere Prozessorkerne verteilen (eigene Prozesse,
        # weil Python-Threads hier nicht gleichzeitig rechnen). Mit C-Teil lohnt sich das nicht.
        kerne = max(1, min(len(auftraege), (os.cpu_count() or 2) - 1))
        if kerne > 1 and not physik.galpy_mit_c():
            from concurrent.futures import ProcessPoolExecutor
            with ProcessPoolExecutor(max_workers=kerne) as pool:
                bahnen = list(pool.map(_integriere_bahn_auftrag, auftraege))
        else:
            bahnen = [_integriere_bahn_auftrag(a) for a in auftraege]
        anzeige = int(e.get("monte_carlo_anzeige", 50))
        for nr, b in enumerate(bahnen):
            for k in kennzahlen:
                kennzahlen[k].append(float(b[k]))
            if nr < anzeige:
                i = np.unique(np.linspace(0, len(b["x"]) - 1, int(e["monte_carlo_schritte"])).round().astype(int))
                faecher.append([[round(float(x), 1), round(float(y), 1), round(float(zz), 1)] for x, y, zz in zip(b["x"][i], b["y"][i], b["z"][i], strict=True)])
        streuung = {k: [round(float(p), 4) for p in np.percentile(v, [16, 50, 84])] for k, v in kennzahlen.items() if v}
        return {"streuung": streuung, "faecher": faecher, "monte_carlo": len(bahnen),
                "faecher_zeit_s": round(time.time() - start, 1)}

    # ---------------------------------------------------------------- Gruppen finden (HDBSCAN)
    def haufen(self, quelle: str, source_id: int, radius_pc: float | None) -> dict:
        """Sternhaufen/Bewegungsgruppen im Umkreis eines Sterns. Wie bei den Bahnen: Der erste Aufruf
        startet die Rechnung im Hintergrund ({"status": "rechnet"}), danach kommt das gespeicherte Ergebnis."""
        k = self.konfig["haufen"]
        radius = float(radius_pc if radius_pc is not None else k["radius_pc"])
        if not 0 < radius <= float(k["max_radius_pc"]):
            raise ValueError(sprache.text(_z(f"Umkreis bis {k['max_radius_pc']:g} pc.", f"Radius up to {k['max_radius_pc']:g} pc.")))
        quelle = self._quelle(quelle)
        katalog = self.katalog(quelle)
        ref = katalog.stern(source_id)
        if ref is None:
            raise KeyError(source_id)
        mitte = [round(float(ref[a]), 2) for a in ("x", "y", "z")]
        # ALLE Einstellungen weitergeben: Eine Auswahlliste hier ließ neue Einträge (radius_faktoren, cst_…) still weg –
        # die App suchte dann anders als die Validierung.
        einstellung = dict(k)
        # Der Sternbestand gehört zum Schlüssel: Nach neuen Kacheln wird neu gesucht
        bestand = katalog.statistik()["sterne"]
        lage = datenlage.verlange_auswertbar(self.datenlage(quelle, (mitte, radius), bewertung_noetig=True))
        # Die Datenlage auch: Ein Ergebnis mit Lücken gilt nicht mehr, sobald sie geschlossen sind. Gespeichert behält es seinen Zustand
        schluessel = archiv.cache_schluessel(json.dumps({"q": quelle, "m": mitte, "r": radius, "e": einstellung, "n": bestand,
                                                         "d": [(g["art"], g.get("kacheln")) for g in lage["gruende"]]},
                                                         sort_keys=True))
        datei = katalog.ordner / "haufen" / f"{schluessel}.json"
        with self._sperre:
            stand = self._haufen.get(schluessel)
            if stand is None and datei.is_file():
                stand = self._haufen[schluessel] = json.loads(geduldig(datei.read_text, encoding="utf-8"))
            if stand is None:
                stand = self._haufen[schluessel] = {"status": "rechnet"}
                self._haufen_arbeiter.submit(contextvars.copy_context().run, self._rechne_haufen, schluessel, datei,
                                             quelle, mitte, radius, einstellung, lage)
        return {**stand, **({"datenlage": datenlage.lokalisiert(stand["datenlage"])} if "datenlage" in stand else {})}

    def _rechne_haufen(self, schluessel: str, datei: Path, quelle: str, mitte: list[float], radius: float, e: dict, lage: dict) -> None:
        from scanner import haufen

        start = time.time()
        try:
            mx, my, mz = mitte
            nah = self.katalog(quelle).umgebung(mx, my, mz, radius, ohne_bits=QUALITAET_BIT)
            with np.errstate(divide="ignore", invalid="ignore"):
                snr = nah["parallax"].to_numpy(float) / nah["parallax_error"].to_numpy(float)
            nah = nah[(snr >= float(e["min_parallaxe_snr"])) & np.isfinite(nah[["vx", "vy", "vz"]].to_numpy(float)).all(axis=1)]
            pos = nah[["x", "y", "z"]].to_numpy(float)
            abstand = np.linalg.norm(pos - np.array(mitte), axis=1)
            radius_effektiv = radius
            if len(nah) > int(e["max_sterne"]):
                # Zu viele: die nächsten max_sterne behalten (kleinerer Umkreis, aber vollständig)
                auswahl = np.argsort(abstand)[: int(e["max_sterne"])]
                radius_effektiv = float(abstand[auswahl[-1]])
                nah, pos = nah.iloc[np.sort(auswahl)].reset_index(drop=True), pos[np.sort(auswahl)]
            ergebnis = haufen.finde_gruppen(pos, nah[["vx", "vy", "vz"]].to_numpy(float), nah["rv_bekannt"].to_numpy(bool), e)
            bekannte = haufen.bekannte_aus_objekten(self.objekte()["objekte"])
            # Gezeigt werden nur signifikante Gruppen (CST nach Hunt & Reffert 2021); die übrigen Kandidaten werden nur gezählt
            gruppen = haufen.vergleiche_mit_bekannten([g for g in ergebnis["gruppen"] if g["kompakt"]], bekannte,
                                                      e["abgleich_faktor"], e["abgleich_dv_kms"])
            ids = nah["source_id"].to_numpy(np.int64)
            for g in gruppen:
                g["mitglieder"] = [str(int(i)) for i in ids[ergebnis["labels"] == g["nr"]]]
                for s in ("entfernung_pc", "r50_pc", "streuung_kms", "erwartet", "kontrast", "cst_sigma",
                          "bekannt_abstand_pc", "bekannt_dv_kms"):
                    if g.get(s) is not None:          # NaN wäre kein gültiges JSON für den Browser -> None
                        g[s] = round(float(g[s]), 3) if np.isfinite(float(g[s])) else None
                for s in ("mitte", "v_quer", "v_raum"):
                    if g.get(s) is not None:
                        g[s] = [round(w, 2) for w in g[s]]
            stand = {"status": "fertig", "datenlage": lage, "rechenzeit_s": round(time.time() - start, 1), "geprueft": int(len(nah)),
                     "radius_pc": radius, "radius_effektiv_pc": round(radius_effektiv, 2), "mitte": mitte,
                     "zufall_gruppen": ergebnis["zufall_gruppen"], "gruppen": gruppen,
                     "verworfen": len(ergebnis["gruppen"]) - len(gruppen),
                     "bekannte_im_katalog": int(len(bekannte)), "einstellung": e}
            self._merke(datei, stand)
        except Exception as fehler:
            log.exception("Gruppensuche fehlgeschlagen")
            stand = {"status": "fehler", "meldung": str(fehler)}
        with self._sperre:
            self._haufen[schluessel] = stand

    def _population(self, w: dict) -> dict | None:
        """Dünne/dicke Scheibe/Halo nach Bensby et al. (2014) – nur mit voller 3D-Geschwindigkeit."""
        if w.get("radial_velocity") is None or any(w.get(k) is None for k in ("vx", "vy", "vz")):
            return None
        u_, v_, w_ = physik.geschwindigkeit_lsr(w["vx"], w["vy"], w["vz"], self.konfig["geschwindigkeit"]["sonne_pekuliar_kms"])
        p = physik.populations_wahrscheinlichkeit(u_, v_, w_)
        return {"wahrscheinlichkeit": {n: round(float(v), 4) for n, v in p.items()},
                "v_lsr_kms": [round(float(u_), 1), round(float(v_), 1), round(float(w_), 1)]}

    def _masse(self, sterne: dict | pd.DataFrame) -> np.ndarray:
        """Masse je Stern (Sonnenmassen). Doppelsterne: Gaias Massen beider Partner zusammen; rote Zwerge: aus 2MASS-Ks."""
        hr = self.konfig["hr_diagramm"]
        df = pd.DataFrame([sterne]) if isinstance(sterne, dict) else sterne

        def spalte(name):
            return pd.to_numeric(df[name], errors="coerce").to_numpy(float) if name in df else np.full(len(df), np.nan)
        ks_gut = np.array([isinstance(c, str) and len(c) == 3 and c[2] == "A" for c in df["tmass_ph_qual"]], bool) if "tmass_ph_qual" in df else np.zeros(len(df), bool)
        with np.errstate(divide="ignore", invalid="ignore"):
            abs_ks = np.where(ks_gut, spalte("ks_m") - 5.0 * np.log10(spalte("distanz_pc") / 10.0), np.nan)
        return physik.masse_aus_helligkeit(spalte("abs_g"), spalte("bp_rp"), hr["wd_steigung"], hr["wd_achsenabschnitt"], abs_ks,
                                           spalte("m1") + np.nan_to_num(spalte("m2")))

    def _bindung(self, ref: dict, nachbarn: pd.DataFrame) -> dict | None:
        """Gravitativ gebunden? (physik.gebunden_pruefung) – None, wenn Messwerte fehlen."""
        noetig = ("ra", "dec", "pmra", "pmdec", "parallax", "parallax_error", "distanz_pc")
        if any(ref.get(s) is None or pd.isna(ref.get(s)) for s in noetig):
            return None
        spalten = {s: nachbarn[s].to_numpy(float) for s in ("ra", "dec", "pmra", "pmdec", "parallax", "parallax_error")}
        return physik.gebunden_pruefung(ref, spalten, float(self._masse(ref)[0]), self._masse(nachbarn))
