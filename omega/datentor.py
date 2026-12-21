"""Datentor: der einzige Weg, auf dem Omega Sterndaten bekommt (Forschungsplan 2.6).

Gesperrt sind der Research-Holdout (Kern und Zusatz), die Schlusssterne von Argus 1.0 (Teil 5) und deren Verwandte (Teil 6),
dazu jeder Stern, dessen Rolle unbekannt ist. Geprüft wird jede Nummer, ob DR4 oder DR3, jede Verwandtschaft und jeder Stern,
der in einer Antwort mitkommt. Zeilennummern gibt es nur über das Tor, und auch dann wird der Stern dahinter geprüft.

Jede Spalte hat eine Klasse:
  A  Messung oder daraus fest berechnet: darf Eingabe sein
  B  abgeleiteter Wert aus einem Modell (Temperatur, Masse, Staub): nur zum Prüfen und als Zeuge
  C  fremdes Urteil (Doppelsternlösung, Vertrauenswert): nie Eingabe, nur zum Bewerten
  K  Kennung oder Verwaltung (Nummer, Rolle): immer dabei, nie Eingabe
Unbekannte Spalten gibt das Tor nicht heraus.

Jede Anfrage steht im Protokoll (Zeit, Version des Tors, Prüfsumme des Datenstands, Anfrage, Prüfsumme der Antwort); die
Antwort selbst wird gespeichert, damit sie wiederholbar ist.
"""

from __future__ import annotations

import hashlib
import io
import json
import time
from pathlib import Path

import numpy as np
import pandas as pd

from omega import datenstand
from omega.datenstand import DatenstandFehler

# Rollen aus Argus Research/holdout/rollen.parquet, dazu die Explorationsprobe (Plan, Abschnitt 12)
GESPERRT = ("holdout_kern", "holdout_zusatz", "argus1_schluss", "argus1_verwandt", "unbekannt")
OFFEN = ("training", "exploration", "entwicklung", "eichung", "vergleich")
SCHLUSS, VERWANDT = 5, 6                       # Teile von Argus 1.0 (argus/aufteilung_pruefen.py)
ZUFALL_EXPLORATION = 20261218_1                # eigene feste Zufallszahl, nur für diesen Zweck
EXPLORATION_PROMILLE = 100                     # rund 10 % der Trainings-Verwandtschaften

ZWECKE = {"eingabe": {"A"}, "zeuge": {"A", "B"}, "bewertung": {"A", "B", "C"}}
_A = ["ra", "dec", "l", "b", "parallax", "parallax_error", "parallax_over_error", "pmra", "pmdec", "radial_velocity", "phot_g_mean_mag",
      "bp_rp", "ruwe", "w1mpro", "w2mpro", "w3mpro", "w4mpro", "ph_qual", "cc_flags", "j_m", "h_m", "ks_m", "tmass_ph_qual",
      "parallaxe_nullpunkt", "tentative_parallax_bias", "pmra_error", "pmdec_error", "radial_velocity_error", "pmra_pmdec_corr",
      "parallax_pmra_corr", "parallax_pmdec_corr", "w1mpro_error", "w3mpro_error", "w4mpro_error", "ks_msigcom", "phot_bp_rp_excess_factor",
      "astrometric_params_solved", "nu_eff_used_in_astrometry", "pseudocolour", "ecl_lat", "ipd_gof_harmonic_amplitude", "ipd_frac_multi_peak",
      "ipd_frac_odd_win", "phot_g_mean_flux_over_error", "phot_bp_mean_flux_over_error", "phot_rp_mean_flux_over_error",
      "visibility_periods_used", "ir_nachbar_abstand", "wise_mates", "wise_abstand", "ext_flag", "astrometric_excess_noise", "astrometry_origin",
      # fest aus Messungen berechnet (Herkunftsgraph, omega/herkunft.py)
      "farbguete_c_stern", "distanz_pc", "distanz_lo", "distanz_hi", "x", "y", "z", "vx", "vy", "vz", "abs_g", "v_tan_kms", "r_gc_pc"]
_B = ["teff", "logg", "mh", "ap_origin", "a_g", "e_bp_rp", "m1", "m1_lo", "m1_hi", "m2", "m2_lo", "m2_hi", "begleiter_licht", "masse_methode"]
_C = ["fidelity", "nss_typ", "nss_periode", "nss_exzentrizitaet", "nss_signifikanz", "nss_gof", "nss_beschleunigung", "nss_a0_mas", "flags"]
_K = ["source_id", "dr3_source_id", "schicht", "zufall", "distanz_quelle", "los", "gruppe", "teil", "rolle", "verwandtschaft"]
KLASSE = {s: k for k, liste in (("A", _A), ("B", _B), ("C", _C), ("K", _K)) for s in liste}


class Gesperrt(RuntimeError):
    """Eine Anfrage berührt einen gesperrten Stern. Die Meldung nennt nur Anzahlen, keine Nummern."""


def streuzahl(nummern: np.ndarray, zufall: int) -> np.ndarray:
    """SplitMix64 wie in holdout/versiegeln.py: feste Zufallszahl je Nummer, unabhängig von Programmversionen."""
    with np.errstate(over="ignore"):
        z = np.asarray(nummern).astype(np.uint64) + np.uint64(zufall) * np.uint64(0x9E3779B97F4A7C15)
        z = (z ^ (z >> np.uint64(30))) * np.uint64(0xBF58476D1CE4E5B9)
        z = (z ^ (z >> np.uint64(27))) * np.uint64(0x94D049BB133111EB)
        return z ^ (z >> np.uint64(31))


def _sha(daten: bytes) -> str:
    return hashlib.sha256(daten).hexdigest()


def _tabellen_sha(df: pd.DataFrame) -> str:
    """Prüfsumme einer Tabelle, unabhängig vom Dateiformat: Spaltennamen, Typen und Werte in fester Reihenfolge."""
    h = hashlib.sha256(json.dumps([list(map(str, df.columns)), [str(t) for t in df.dtypes]]).encode())
    h.update(pd.util.hash_pandas_object(df, index=False).to_numpy().tobytes())
    return h.hexdigest()


class Datentor:
    def __init__(self, stand: Path = datenstand.ZIEL, protokoll: Path | None = None):
        self.stand = Path(stand)
        self._geprueft: dict[str, tuple[int, int]] = {}
        self.manifest = datenstand.lies_manifest(self.stand)
        self.stand_sha = _sha((self.stand / datenstand.MANIFEST).read_bytes())
        self.version = _sha(Path(__file__).read_bytes())
        self.protokoll = Path(protokoll) if protokoll else self.stand.parent / "protokoll"
        for name, soll in (("holdout/holdout.parquet", datenstand.HOLDOUT_SHA256), ("holdout/rollen.parquet", datenstand.ROLLEN_SHA256)):
            if datenstand.pruefsumme(self._datei(name)) != soll:
                raise DatenstandFehler(f"{name} weicht von der festgeschriebenen Prüfsumme ab")
        self._baue_rollen()

    # ------------------------------------------------------------------ Rollen und Sperren
    def _datei(self, name: str) -> Path:
        """Pfad einer Datei des Stands. Die Prüfsumme wird je Tor einmal gerechnet; Größe und Änderungszeit bei jedem Zugriff."""
        ort = self.stand / name
        if not ort.exists():
            raise DatenstandFehler(f"{name} fehlt")
        merkmal = (ort.stat().st_size, ort.stat().st_mtime_ns)
        if self._geprueft.get(name) != merkmal:
            datenstand.pruefe_datei(self.stand, name, self.manifest)
            self._geprueft[name] = merkmal
        return ort

    def _baue_rollen(self) -> None:
        rollen = pd.read_parquet(self._datei("holdout/rollen.parquet"), columns=["source_id", "verwandtschaft", "rolle"])
        holdout = pd.read_parquet(self._datei("holdout/holdout.parquet"), columns=["source_id"])["source_id"].to_numpy(np.int64)
        a1 = pd.read_parquet(self._datei("argus1/sterne.parquet"), columns=["source_id", "gruppe", "teil"])
        self._zeilen_nummer = a1["source_id"].to_numpy(np.int64)        # Zeile in den .npy-Dateien von Argus 1.0 -> Sternnummer
        self._teil = a1["teil"].to_numpy()
        t = a1.merge(rollen, on="source_id", how="left", validate="one_to_one")
        rolle = t["rolle"].astype(object).to_numpy().copy()
        teil = t["teil"].to_numpy()
        rolle[teil == SCHLUSS] = "argus1_schluss"
        rolle[teil == VERWANDT] = "argus1_verwandt"
        rolle[pd.isna(rolle)] = "unbekannt"
        rolle[np.isin(t["source_id"].to_numpy(np.int64), holdout) & ~np.isin(rolle, ["holdout_kern", "holdout_zusatz"])] = "unbekannt"
        # Explorationsprobe: ganze Verwandtschaften aus dem Training
        anker = t["verwandtschaft"].to_numpy()
        lernen = rolle == "training"
        probe = lernen & (streuzahl(np.nan_to_num(anker).astype(np.int64), ZUFALL_EXPLORATION) % np.uint64(1000) < EXPLORATION_PROMILLE)
        rolle[probe] = "exploration"
        # Verwandtschaft von Argus 1.0 (gemeinsame Infrarotquelle): ein gesperrter Stern sperrt alle Verwandten
        gruppe = t["gruppe"].to_numpy()
        gesperrt = np.isin(rolle, GESPERRT)
        nachgezogen = np.isin(gruppe, gruppe[gesperrt]) & ~gesperrt
        rolle[nachgezogen] = "unbekannt"
        self.nachgezogen = int(nachgezogen.sum())
        self.rollen = pd.DataFrame({"source_id": t["source_id"].to_numpy(np.int64), "rolle": rolle.astype(str), "gruppe": gruppe})
        # DR3-Nummern über die DR4-Kacheln; DR3-Nummern ohne bekannten DR4-Partner bleiben unbekannt und damit gesperrt
        bruecke = self._lies_kacheln("dr4", ["source_id", "dr3_source_id"])
        bruecke = bruecke[bruecke["dr3_source_id"].notna()].astype({"dr3_source_id": np.int64})
        if bruecke["dr3_source_id"].duplicated().any() or bruecke["source_id"].duplicated().any():
            raise DatenstandFehler("Eine DR3-Nummer gehört zu mehreren DR4-Sternen")
        self.bruecke = bruecke.merge(self.rollen[["source_id", "rolle"]], on="source_id", how="left").fillna({"rolle": "unbekannt"})
        zu = self.rollen["rolle"].isin(GESPERRT).to_numpy()
        # Gesperrt ist eine Nummer, wenn sie in DR4 oder DR3 zu einem gesperrten Stern gehört, egal wie die Anfrage sie nennt
        self._gesperrt = np.unique(np.concatenate([self.rollen["source_id"].to_numpy()[zu],
                                                   self.bruecke.loc[self.bruecke["rolle"].isin(GESPERRT), "dr3_source_id"].to_numpy(np.int64)]))
        self._dr4_rolle = dict(zip(self.rollen["source_id"].to_numpy(), self.rollen["rolle"].to_numpy()))
        self._dr3_rolle = dict(zip(self.bruecke["dr3_source_id"].to_numpy(), self.bruecke["rolle"].to_numpy()))

    def rolle(self, nummern, katalog: str = "dr4") -> np.ndarray:
        """Rolle je Nummer; was das Tor nicht kennt, ist "unbekannt"."""
        karte = self._dr4_rolle if katalog == "dr4" else self._dr3_rolle
        return np.array([karte.get(int(n), "unbekannt") for n in np.asarray(nummern, np.int64)], dtype=object)

    def gesperrt(self, nummern) -> np.ndarray:
        return np.isin(np.asarray(nummern, np.int64), self._gesperrt)

    def pruefe(self, nummern, katalog: str = "dr4", wo: str = "Anfrage") -> None:
        """Bricht ab, wenn eine Nummer gesperrt oder unbekannt ist."""
        n = np.asarray(nummern, np.int64)
        schlecht = self.gesperrt(n) | np.isin(self.rolle(n, katalog), GESPERRT)
        if schlecht.any():
            raise Gesperrt(f"{wo}: {int(schlecht.sum())} von {len(n)} Sternen sind gesperrt oder unbekannt")

    def pruefe_antwort(self, antwort: pd.DataFrame, katalog: str = "dr4") -> pd.DataFrame:
        """Jede Antwort (auch Nachbarsuche oder Kreuzabgleich) darf nur offene Sterne enthalten."""
        if "source_id" not in antwort:
            raise Gesperrt("Antwort ohne Sternnummern: nicht prüfbar")
        self.pruefe(antwort["source_id"].to_numpy(np.int64), katalog, "Antwort")
        if "dr3_source_id" in antwort:
            dr3 = antwort["dr3_source_id"].dropna().to_numpy(np.int64)
            self.pruefe(dr3, "dr3", "Antwort (DR3-Nummern)")
        return antwort

    def nummern(self, rolle: str) -> np.ndarray:
        """DR4-Nummern einer offenen Rolle."""
        if rolle not in OFFEN:
            raise Gesperrt(f"Rolle {rolle!r} ist nicht offen")
        return self.rollen.loc[self.rollen["rolle"] == rolle, "source_id"].to_numpy(np.int64)

    # ------------------------------------------------------------------ Zeilen von Argus 1.0
    def zeilen(self, rolle: str) -> np.ndarray:
        """Zeilen der .npy-Dateien von Argus 1.0, die zu einer offenen Rolle gehören."""
        nr = self.nummern(rolle)
        return np.flatnonzero(np.isin(self._zeilen_nummer, nr))

    def lade_zeilen(self, name: str, zeilen) -> np.ndarray:
        """Zeilen aus einer .npy-Datei von Argus 1.0 (zum Beispiel argus1/m_alle.npy). Jede Zeile wird über ihren Stern geprüft."""
        z = np.asarray(zeilen, np.int64)
        if (z < 0).any() or (z >= len(self._zeilen_nummer)).any():
            raise Gesperrt("Zeilennummer außerhalb des Datenstands")
        self.pruefe(self._zeilen_nummer[z], "dr4", f"Zeilen aus {name}")
        aus = np.load(self._datei(name), mmap_mode="r")[z]
        self._protokolliere({"art": "zeilen", "datei": name, "anzahl": len(z), "zeilen_sha256": _sha(z.tobytes())}, np.ascontiguousarray(aus).tobytes())
        return np.asarray(aus)

    def zeilen_der_gruppe(self, gruppe: int, rolle: str) -> tuple[np.ndarray, np.ndarray]:
        """(Positionen in den Gruppendateien von Argus 1.0, Zeilen in m_alle) der Sterne einer offenen Rolle.

        Die Gruppendateien (p_g*_*.npy) enthalten nur Sterne der eigenen Sterngruppe; das wird hier nachgeprüft. So beurteilt jedes
        Netzpaar nur Sterne, die es nie gelernt hat (Plan, Abschnitt 13: Regel für vorhandene Modelle)."""
        zeilen = np.load(self._datei(f"argus1/zeilen_g{gruppe}.npy"))
        if not (self._teil[zeilen] == gruppe).all():
            raise Gesperrt(f"zeilen_g{gruppe}.npy enthält Sterne anderer Gruppen")
        offen = np.flatnonzero(np.isin(self._zeilen_nummer[zeilen], self.nummern(rolle)))
        self.pruefe(self._zeilen_nummer[zeilen[offen]], "dr4", f"Gruppe {gruppe}")
        return offen, zeilen[offen]

    def lade_gruppenwerte(self, name: str, gruppe: int, positionen) -> np.ndarray:
        """Zeilen einer Gruppendatei (zum Beispiel argus1/p_g3_team_wahrsch.npy) an Positionen aus zeilen_der_gruppe."""
        import re
        if not re.search(rf"_g{gruppe}[ab]?(?:_|\.npy$)", name):          # p_g3_team_..., zeilen_g3.npy, karte_g3a.npy
            raise Gesperrt(f"{name} gehört nicht zu Gruppe {gruppe}")
        pos = np.asarray(positionen, np.int64)
        zeilen = np.load(self._datei(f"argus1/zeilen_g{gruppe}.npy"))
        if (pos < 0).any() or (pos >= len(zeilen)).any():
            raise Gesperrt("Position außerhalb der Gruppendatei")
        self.pruefe(self._zeilen_nummer[zeilen[pos]], "dr4", f"Gruppendatei {name}")
        aus = np.asarray(np.load(self._datei(name), mmap_mode="r")[pos])
        self._protokolliere({"art": "gruppenwerte", "datei": name, "anzahl": len(pos), "positionen_sha256": _sha(pos.tobytes())}, np.ascontiguousarray(aus).tobytes())
        return aus

    def datei(self, name: str) -> Path:
        """Pfad einer geprüften Datei ohne Sternwerte (Netze, Pläne, Literaturlisten). Sterndaten gibt es nur über lade*."""
        if not name.endswith((".pt", ".json")) and not name.startswith("spektren/"):
            raise Gesperrt(f"{name}: Sterndaten nur über das Tor")
        return self._datei(name)

    # ------------------------------------------------------------------ Kataloge
    def _lies_kacheln(self, katalog: str, spalten: list[str], nummern: np.ndarray | None = None) -> pd.DataFrame:
        import pyarrow as pa
        import pyarrow.compute as pc
        import pyarrow.parquet as pq
        teile = []
        for name in sorted(n for n in self.manifest["dateien"] if n.startswith(katalog + "/")):
            tab = pq.read_table(self._datei(name))
            da = [s for s in spalten if s in tab.column_names]
            tab = tab.select(da)
            if nummern is not None:
                tab = tab.filter(pc.is_in(tab["source_id"], value_set=pa.array(nummern, type="int64")))
            df = tab.to_pandas()
            for s in spalten:
                if s not in df:
                    df[s] = np.nan
            teile.append(df[spalten])
        if not teile:
            raise DatenstandFehler(f"Keine Kacheln für {katalog}")
        voll = [t for t in teile if len(t)]
        return pd.concat(voll, ignore_index=True) if voll else teile[0]

    def lade(self, nummern, spalten: list[str], zweck: str, katalog: str = "dr4") -> pd.DataFrame:
        """Katalogwerte offener Sterne. katalog: "dr4" oder "dr3" (dann sind es DR3-Nummern)."""
        if zweck not in ZWECKE:
            raise ValueError(f"Unbekannter Zweck {zweck!r}")
        unbekannt = [s for s in spalten if s not in KLASSE]
        verboten = [s for s in spalten if s in KLASSE and KLASSE[s] not in ZWECKE[zweck] | {"K"}]
        if unbekannt or verboten:
            raise Gesperrt(f"Spalten für Zweck {zweck!r} nicht erlaubt: {unbekannt + verboten}")
        n = np.unique(np.asarray(nummern, np.int64))
        self.pruefe(n, katalog)
        felder = list(dict.fromkeys(["source_id", *(["dr3_source_id"] if katalog == "dr4" else []), *spalten]))
        antwort = self._lies_kacheln(katalog, felder, n).drop_duplicates("source_id").sort_values("source_id").reset_index(drop=True)
        self.pruefe_antwort(antwort, katalog)
        anfrage = {"art": "katalog", "katalog": katalog, "zweck": zweck, "spalten": spalten, "anzahl": len(n), "nummern_sha256": _sha(n.tobytes())}
        self._protokolliere(anfrage, antwort)
        return antwort

    # ------------------------------------------------------------------ Protokoll
    def _protokolliere(self, anfrage: dict, antwort) -> None:
        if isinstance(antwort, pd.DataFrame):
            summe = _tabellen_sha(antwort)
            ablage = self.protokoll / "antworten" / f"{summe}.parquet"
            if not ablage.exists():
                ablage.parent.mkdir(parents=True, exist_ok=True)
                puffer = io.BytesIO()
                antwort.to_parquet(puffer, index=False)
                ablage.write_bytes(puffer.getvalue())
        else:
            summe = _sha(antwort)
        self.protokoll.mkdir(parents=True, exist_ok=True)
        eintrag = {"zeit": time.strftime("%Y-%m-%d %H:%M:%S"), "tor": self.version, "stand": self.stand_sha, "anfrage": anfrage, "antwort_sha256": summe}
        with (self.protokoll / "protokoll.jsonl").open("a", encoding="utf-8") as f:
            f.write(json.dumps(eintrag, ensure_ascii=False) + "\n")

    def anzahlen(self) -> dict[str, int]:
        return {str(r): int(n) for r, n in self.rollen["rolle"].value_counts().sort_index().items()}
