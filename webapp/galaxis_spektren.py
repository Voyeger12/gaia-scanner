"""Galaxis-Dienst, Teil Zusatzmessungen: Radialgeschwindigkeiten aus Spektroskopie (APOGEE, GALAH) und Hipparcos–Gaia-Anomalie.

Als Mixin in GalaxisDienst eingebunden (webapp/galaxis.py).
"""

from __future__ import annotations

import logging
import threading
import time
from datetime import datetime, timezone
from pathlib import Path
from typing import Callable

import pandas as pd

from scanner import archiv
from scanner.dateien import geduldig, schreibe_tabelle
from scanner.katalog import Katalog

from .dienst import json_wert

log = logging.getLogger(__name__)


class SpektrenMixin:
    # Was dieser Teil vom GalaxisDienst benutzt (dort angelegt) – nur für die Typprüfung angegeben
    konfig: dict
    g: dict
    kataloge: dict[str, Katalog]
    spektren_status: dict
    _spektren_roh: list[pd.DataFrame]
    _pma: pd.DataFrame | None
    _quelle: Callable[[str], str]
    katalog: Callable[[str], Katalog]
    ist_vollstaendig: Callable[[str], bool]
    _werte_sicher_aus: Callable[..., None]

    def _lade_spektren(self) -> None:
        """Einmal beim Start (eigener Thread, VizieR statt Gaia-Archiv): APOGEE/GALAH laden bzw. aus dem
        Zwischenspeicher lesen, dann für jeden Katalog mit Daten zuordnen und die Detektoren neu laufen lassen."""
        k = self.konfig.get("spektren", {})
        if not k.get("aktiv") or self.g.get("nur_lesen"):      # nur lesen heißt auch: keine neue Auswertung schreiben
            self.spektren_status = {"status": "aus"}
            return
        import pyarrow.parquet as pq

        from scanner import spektren
        ordner = Path(self.g["katalog_ordner"]).parent / "spektren"
        ordner.mkdir(parents=True, exist_ok=True)
        tabellen, fehler = [], {}
        for eintrag in k["kataloge"]:
            datei = ordner / f"{eintrag['name']}.parquet"
            try:
                if not datei.is_file() or "fe_h" not in geduldig(pq.read_schema, datei).names or time.time() - datei.stat().st_mtime > float(k["neu_laden_tage"]) * 86400:
                    self.spektren_status = {"status": "laedt", "katalog": eintrag["name"]}
                    spalten = [eintrag[s] for s in ("id", "rv", "fehler", "streuung", "besuche", "metall", "metall_fehler") if eintrag.get(s)]
                    spalten += eintrag.get("metall_flaggen", [])
                    schreibe_tabelle(spektren.vereinheitliche(
                        archiv.lade_vizier_spalten(eintrag["quelle"], spalten, self.g["vizier_spiegel"]), eintrag), datei)
                tabellen.append(geduldig(pd.read_parquet, datei))
            except Exception as f:                    # noqa: BLE001 – ein Katalog darf ausfallen
                log.warning("Spektroskopie-Katalog %s: %s", eintrag["name"], f)
                fehler[eintrag["name"]] = str(f)
                if datei.is_file():                   # VizieR gestört: lieber die ältere Datei (evtl. ohne Metallgehalt) als gar nichts
                    tabellen.append(geduldig(pd.read_parquet, datei).reindex(columns=spektren.SPALTEN))
        self._spektren_roh = tabellen
        self.spektren_status = {"status": "fertig", "fehler": fehler}
        for quelle in ("dr4",):                       # DR3 ist nur noch Nachschlagewerk und wird nicht mehr ausgewertet
            if self.kataloge[quelle].hat_daten():
                self._werte_sicher_aus(quelle, vollstaendig=self.ist_vollstaendig(quelle))
        # Sonst fehlten die Werte bis zum nächsten Neustart (der Server läuft oft tagelang)
        if fehler and float(k.get("erneut_nach_min", 0)) > 0:
            nochmal = threading.Timer(60 * float(k["erneut_nach_min"]), self._lade_spektren)
            nochmal.daemon = True
            nochmal.start()

    def _lade_pma(self, ordner: Path) -> None:
        """Hipparcos–Gaia-Eigenbewegungsanomalie (Kervella et al. 2022, scanner/pma.py): einmal laden (VizieR,
        Zwischenspeicher wie bei den Spektren), danach nur lokal. Fällt VizieR aus, fehlt nur diese Gegenprobe."""
        from scanner import pma
        datei = ordner / "pma_kervella2022.parquet"
        try:
            ordner.mkdir(parents=True, exist_ok=True)
            if not datei.is_file() or time.time() - datei.stat().st_mtime > float(self.konfig.get("spektren", {}).get("neu_laden_tage", 90)) * 86400:
                schreibe_tabelle(pma.vereinheitliche(archiv.lade_vizier_spalten(pma.QUELLE, pma.SPALTEN, self.g["vizier_spiegel"])), datei)
            self._pma = geduldig(pd.read_parquet, datei).set_index("source_id")
        except Exception as f:                        # noqa: BLE001 – nur eine Zusatz-Gegenprobe
            log.warning("Hipparcos–Gaia-Anomalie (Kervella 2022) nicht ladbar: %s", f)

    def pma_fuer(self, dr3_id) -> dict:
        """Eigenbewegungsanomalie eines Sterns (leer, wenn nicht im Katalog von Kervella et al. – dort nur helle Sterne)."""
        tabelle = getattr(self, "_pma", None)
        if tabelle is None or dr3_id is None or int(dr3_id) not in tabelle.index:
            return {}
        z = tabelle.loc[int(dr3_id)]
        return {"pma_snr": json_wert(z["pma_snr"]), "pma_dvt_ms": json_wert(z["pma_dvt_ms"]),
                "pma_dvt_fehler_ms": json_wert(z["pma_dvt_fehler_ms"])}

    def _aktualisiere_rv(self, quelle: str) -> None:
        """Spektroskopie-Werte den Sternen dieses Katalogs zuordnen (rv_spektro.parquet). Nur lokal, Sekunden.
        Nur Sterne, die im Katalog sind – sonst müsste jede Abfrage eine Million fremde Zeilen mitlesen."""
        tabellen = getattr(self, "_spektren_roh", None)
        if not tabellen or self._quelle(quelle) == "demo":
            return
        from scanner import spektren
        k, katalog = self.konfig["spektren"], self.katalog(quelle)
        try:
            sterne = katalog._df("SELECT dr3_source_id AS source_id, rv_gaia AS radial_velocity, phot_g_mean_mag FROM sterne "
                                 "WHERE dr3_source_id <> 0").drop_duplicates("source_id")
            gaia = sterne[sterne["radial_velocity"].notna()]
            versatz, info = {}, {}
            for t in tabellen:
                name = str(t["quelle"].iloc[0]) if len(t) else "?"
                versatz[name] = spektren.nullpunkt(t, gaia, int(k["min_vergleich"]))
                eintrag: dict = next((e for e in k["kataloge"] if e["name"] == name), {})
                info[name] = {"titel": eintrag.get("titel", name), "sterne": int(len(t)),
                              "versatz_kms": round(versatz[name]["versatz"], 3), "vergleichssterne": versatz[name]["paare"],
                              "versatz_je_g": [[round(g, 2), round(v, 3)] for g, v in zip(versatz[name]["g"], versatz[name]["je_g"], strict=True)]}
            alle = spektren.kombiniere([t[t["source_id"].isin(sterne["source_id"])] for t in tabellen], versatz,
                                       sterne.set_index("source_id")["phot_g_mean_mag"])
            ohne_gaia = ~alle["source_id"].isin(gaia["source_id"])
            katalog.speichere_rv_spektro(alle.reset_index(drop=True), {
                "erstellt_am": datetime.now(timezone.utc).isoformat(timespec="seconds"), "kataloge": info,
                "im_katalog": int(len(alle)), "neu_ohne_gaia": int(ohne_gaia.sum())})
        except Exception:                             # darf die Auswertung nie verhindern
            log.exception("Zuordnung der Spektroskopie-Werte fehlgeschlagen (%s)", katalog.ordner.name)
