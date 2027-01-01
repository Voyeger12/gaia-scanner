"""Lichtkurven aus Gaia DR4: Wird ein Stern zwischendurch dunkler ("Dip")?

Gaia hat jeden Stern 2014–2020 einige Dutzend Mal gemessen, jedes Mal für etwa 44 Sekunden. Seit DR4 sind diese
Einzelmessungen für praktisch alle Sterne öffentlich. Etwas Undurchsichtiges vor dem Stern – ein Begleiter, eine
Staubwolke, theoretisch auch ein großes Bauwerk – macht ihn kurz dunkler (bekanntester Fall: KIC 8462852).

Grenzen: Zwischen zwei Messungen liegen oft Wochen. Ein Einbruch von Stunden wird fast immer verpasst; "kein Dip
gefunden" heißt also NICHT "es gab keinen". Deshalb ist das eine Zusatzprüfung für einzelne Sterne, kein Detektor.

Aufruf: python -m scanner.lichtkurve 2081900940499099136 [weitere Nummern] [--release dr3]
"""

from __future__ import annotations

import functools
import json
import time
from io import StringIO
from pathlib import Path

import numpy as np
import pandas as pd

from .dateien import geduldig, schreibe_text
from .physik import MAD_ZU_SIGMA

SPALTEN = ["transit_id", "g_n_obs", "g_obs_time", "g_flux", "g_flux_error", "g_mag", "bp_obs_time", "bp_flux", "bp_flux_error", "bp_mag",
           "rp_obs_time", "rp_flux", "rp_flux_error", "rp_mag", "transit_proc_flags"]
ZUSATZFEHLER = Path(__file__).resolve().parent / "tabellen" / "esa_dr4_lichtkurvenfehler.json"
# transit_proc_flags (DR4-Doku, epoch_photometry): Bit 14 = Problem beim Zentrieren, Bit 15 = Lage des Satelliten unklar
SCHLECHTE_BITS = (1 << 14) | (1 << 15)
TAGE_PRO_JAHR = 365.25


def zeit_zu_jahr(tage) -> np.ndarray:
    """Gaia-Zeit (baryzentrisches JD in TCB − 2 455 197,5 = Tage seit 1.1.2010) -> Kalenderjahr mit Nachkommastellen."""
    return 2010.0 + np.asarray(tage, float) / TAGE_PRO_JAHR


def lies_csv(text: str) -> pd.DataFrame:
    """Antwort des Archivs -> Tabelle. Leere Antwort (keine Lichtkurve) -> leere Tabelle."""
    if not text.strip():
        return pd.DataFrame(columns=SPALTEN)
    df = pd.read_csv(StringIO(text))
    fehlend = [s for s in SPALTEN if s not in df.columns]
    if fehlend:
        raise RuntimeError(f"Unerwartetes Format der Lichtkurve, es fehlen: {', '.join(fehlend)}")
    return df[SPALTEN].sort_values("g_obs_time", kind="stable").reset_index(drop=True)


def lade(dr4_id: int, cache_ordner: str | Path, timeout_s: float = 120) -> pd.DataFrame:
    """Lichtkurve eines Sterns aus dem Gaia-Archiv (DataLink, ohne Anmeldung). Einmal geladen, bleibt sie lokal –
    veröffentlichte DR4-Messungen ändern sich nicht."""
    from . import archiv
    datei = Path(cache_ordner) / f"lichtkurve_dr4_{int(dr4_id)}.csv"
    if datei.is_file():
        return lies_csv(geduldig(datei.read_text, encoding="utf-8"))
    text = archiv.lade_lichtkurve_text(dr4_id, timeout_s)
    df = lies_csv(text)
    schreibe_text(text, datei)
    return df


@functools.cache
def _zusatzfehler_tabelle() -> dict:
    return json.loads(ZUSATZFEHLER.read_text(encoding="utf-8"))["baender"]


def zusatzfehler(band: str, mag: float) -> float:
    """Was den angegebenen Messfehlern laut ESA fehlt (Elektronen je Sekunde, quadratisch zu addieren; nur DR4). Zwischen den
    Stützstellen linear, außerhalb der Tabelle der Randwert, wie von der ESA beschrieben. Ohne Helligkeit unbekannt (NaN)."""
    t = _zusatzfehler_tabelle()[band]
    return float(np.interp(mag, t["mag"], t["zusatzfehler"])) if np.isfinite(mag) else float("nan")


def messfehler(df: pd.DataFrame, band: str, mit_zusatz: bool = True) -> np.ndarray:
    """Messfehler je Durchgang. Der Zusatz richtet sich nach der mittleren Helligkeit des Sterns, nicht nach der einzelnen Messung:
    Sonst bekäme gerade ein Einbruch einen anderen Fehler als der Rest der Kurve."""
    e = pd.to_numeric(df[f"{band}_flux_error"], errors="coerce").to_numpy(float)
    if not mit_zusatz:
        return e
    mag = pd.to_numeric(df[f"{band}_mag"], errors="coerce").to_numpy(float)
    return np.hypot(e, zusatzfehler(band, float(np.median(mag[np.isfinite(mag)])) if np.isfinite(mag).any() else float("nan")))


def _abweichung(fluss, fehler) -> tuple[np.ndarray, np.ndarray, float]:
    """(relativer Fluss − 1, Abweichung nach UNTEN in σ, Streuung). σ je Messung = das Größere aus angegebenem Fehler
    und robuster Streuung der ganzen Kurve: Auch mit dem Zusatzfehler der ESA (messfehler) kann ein Stern stärker schwanken.
    Folge: Bei stark veränderlichen Sternen zählt nur, was deutlich über ihr übliches Schwanken hinausgeht."""
    f, e = np.asarray(fluss, float), np.asarray(fehler, float)
    if np.isfinite(f).sum() < 3:
        leer = np.full(len(f), np.nan)
        return leer, leer, float("nan")
    median = float(np.nanmedian(f))
    if not median > 0:
        leer = np.full(len(f), np.nan)
        return leer, leer, float("nan")
    rel = f / median - 1.0
    streuung = float(MAD_ZU_SIGMA * np.nanmedian(np.abs(rel)))
    sigma = np.fmax(e / median, streuung)
    with np.errstate(divide="ignore", invalid="ignore"):
        return rel, np.where(sigma > 0, -rel / sigma, np.nan), streuung


def asymmetrie(g_mag) -> float:
    """M nach Cody et al. (2014, AJ 147, 82): Mittel der hellsten und dunkelsten 10 % minus Median, geteilt durch die
    Streuung (in Magnituden). Ab etwa +0,25 fällt der Stern eher ab ("Dipper"), unter −0,25 leuchtet er eher auf."""
    m = np.asarray(g_mag, float)
    m = np.sort(m[np.isfinite(m)])
    if len(m) < 20 or np.std(m) == 0:
        return float("nan")
    n = max(1, len(m) // 10)
    return float((np.mean(np.r_[m[:n], m[-n:]]) - np.median(m)) / np.std(m))


def _ereignisse(zeit, z, rel, rel_xp, sigma_xp, k: dict) -> list[dict]:
    """Einbrüche in G, zeitlich nahe zusammengefasst und gegen die Farbkanäle BP + RP desselben Durchgangs geprüft.

    Anlass (15.12.2026, 30 laut Gaia unveränderliche Sterne): 14 Einbrüche, aber nur 1 gleich starke Aufhellung. In G
    fehlt ab und zu Licht (Fenster nicht genau getroffen), BP und RP messen mit eigenen, größeren Fenstern und zeigen
    nichts. Eine echte Verdunkelung betrifft alle Farben. Ein zweiter Durchgang nach 106 Minuten ist dagegen KEIN
    unabhängiger Beleg: Gaia tastet dann in fast derselben Richtung ab und macht denselben Fehler.
      bestaetigt: BP+RP sind deutlich (dip_bestaetigung_sigma) und mindestens halb so stark gefallen
      widerlegt:  BP+RP liegen deutlich über dem, was der Einbruch in G verlangt -> Messeffekt
      offen:      BP+RP fehlen oder sind zu ungenau"""
    auffaellig = np.flatnonzero(z > float(k["dip_sigma"]))
    if not len(auffaellig):
        return []
    gruppen = np.split(auffaellig, np.flatnonzero(np.diff(zeit[auffaellig]) > float(k["dip_gruppe_tage"])) + 1)
    n_sigma = float(k["dip_bestaetigung_sigma"])
    ergebnis = []
    for g in gruppen:
        tiefe, tiefe_xp = -rel[g], -rel_xp[g]
        with np.errstate(divide="ignore", invalid="ignore"):
            ja = (tiefe_xp / sigma_xp[g] > n_sigma) & (tiefe_xp >= 0.5 * tiefe)
            nein = ~ja & ((tiefe - tiefe_xp) / sigma_xp[g] > n_sigma)
        urteil = "bestaetigt" if ja.any() else "widerlegt" if nein.any() else "offen"
        wahl = g[ja] if ja.any() else g
        tief = wahl[np.argmax(z[wahl])]
        ergebnis.append({"jahr": float(zeit_zu_jahr(zeit[tief])), "tiefe": float(-rel[tief]), "sigma": float(z[tief]),
                         "tiefe_farben": float(-rel_xp[tief]) if np.isfinite(rel_xp[tief]) else None,
                         "messungen": int(len(g)), "urteil": urteil})
    return ergebnis


def bewerte(df: pd.DataFrame, k: dict) -> dict:
    """Lichtkurve auswerten. k = Abschnitt [lichtkurve] aus config.toml.

    Vergleichsprobe wie bei den Detektoren: Dieselbe Suche läuft auf der nach OBEN gespiegelten Kurve ("aufhellungen").
    Kurze Aufhellungen sind Messfehler oder Flares; gibt es davon so viele wie Einbrüche, ist nichts Besonderes los."""
    n_obs = pd.to_numeric(df["g_n_obs"], errors="coerce").to_numpy(float)
    bits = pd.to_numeric(df["transit_proc_flags"], errors="coerce").fillna(0).astype("int64").to_numpy() & 0xFFFF
    fluss = pd.to_numeric(df["g_flux"], errors="coerce").to_numpy(float)
    zeit = pd.to_numeric(df["g_obs_time"], errors="coerce").to_numpy(float)
    gut = np.isfinite(fluss) & np.isfinite(zeit) & (n_obs >= float(k["min_ccd"])) & ((bits & SCHLECHTE_BITS) == 0)
    d = df[gut].reset_index(drop=True)
    zeit = zeit[gut]
    ergebnis: dict = {"messungen": int(gut.sum()), "verworfen": int(len(df) - gut.sum()), "dips": [], "aufhellungen": 0}
    if gut.sum() < int(k["min_messungen"]):
        return {**ergebnis, "status": "zu_wenig"}
    e_g, e_bp, e_rp = (messfehler(d, b, bool(k.get("zusatzfehler", True))) for b in ("g", "bp", "rp"))
    rel, z, streuung = _abweichung(d["g_flux"], e_g)
    bp, rp = (pd.to_numeric(d[s], errors="coerce").to_numpy(float) for s in ("bp_flux", "rp_flux"))
    e_xp = np.hypot(e_bp, e_rp)
    rel_xp, _, streuung_xp = _abweichung(bp + rp, e_xp)            # nur Durchgänge mit beiden Farben
    sigma_xp = np.fmax(e_xp / np.nanmedian(bp + rp), streuung_xp) if np.isfinite(streuung_xp) else np.full(len(d), np.nan)
    z = np.nan_to_num(z, nan=0.0)
    dips = _ereignisse(zeit, z, rel, rel_xp, sigma_xp, k)
    hoch = _ereignisse(zeit, -z, -rel, -rel_xp, sigma_xp, k)
    bestaetigt = [e for e in dips if e["urteil"] == "bestaetigt"]
    fehler_median = float(np.nanmedian(e_g / np.nanmedian(d["g_flux"])))
    m = asymmetrie(d["g_mag"])
    # Enge Doppelsterne ändern ihre Helligkeit DAUERND – dann gibt es keinen Normalwert, von dem ein Einbruch absticht.
    # Zweites Kriterium: viel mehr Streuung als Messfehler, und zwar überwiegend nach unten (Cody et al. 2014).
    schwankt = streuung > float(k["schwankt_faktor"]) * fehler_median and m > float(k["schwankt_asymmetrie"])
    return {**ergebnis, "status": "dips" if bestaetigt else "schwankt" if schwankt else "einzelne" if dips else "ruhig",
            "dips": dips, "bestaetigt": len(bestaetigt), "widerlegt": sum(e["urteil"] == "widerlegt" for e in dips), "aufhellungen": len(hoch),
            "aufhellungen_bestaetigt": sum(e["urteil"] == "bestaetigt" for e in hoch),
            "streuung": streuung, "fehler_median": fehler_median, "asymmetrie": None if np.isnan(m) else m,
            "von": float(zeit_zu_jahr(zeit[0])), "bis": float(zeit_zu_jahr(zeit[-1])),
            "naechte": int(len(np.unique(np.floor(zeit)))),
            "punkte": [[round(float(zeit_zu_jahr(t)), 4), round(float(r), 6), round(float(s), 2)]
                       for t, r, s in zip(zeit, rel, z, strict=True)]}


def finde_dr4(dr3_id: int, bruecke: str) -> int | None:
    """DR3-Nummer -> Nummer desselben Sterns in DR4 (die Nummern sind meist, aber nicht immer gleich)."""
    from . import archiv
    return archiv.finde_dr4_nummer(dr3_id, bruecke)


def main() -> None:
    import argparse

    from .konfiguration import STANDARD_KONFIG, lade_konfiguration
    p = argparse.ArgumentParser(description=(__doc__ or "").split("\n")[0])
    p.add_argument("nummern", nargs="+", type=int, help="Gaia-Nummern")
    p.add_argument("--config", default=str(STANDARD_KONFIG))
    p.add_argument("--release", choices=["dr3", "dr4"], default="dr4", help="Zu welchem Release gehören die Nummern?")
    a = p.parse_args()
    k = lade_konfiguration(a.config)
    for nr in a.nummern:
        start = time.time()
        dr4 = nr if a.release == "dr4" else finde_dr4(nr, k["lichtkurve"]["dr3_bruecke"])
        if dr4 is None:
            print(f"{nr}: kein Partner in DR4")
            continue
        e = bewerte(lade(dr4, k["webapp"]["cache_ordner"]), k["lichtkurve"])
        print(f"{nr}: {e['status']}, {e['messungen']} Messungen ({e['verworfen']} verworfen), "
              f"{e.get('bestaetigt', 0)} bestätigte Einbrüche, {e.get('aufhellungen_bestaetigt', 0)} bestätigte Aufhellungen, "
              f"{time.time() - start:.1f} s")
        for dip in e["dips"]:
            print(f"   {dip['jahr']:.3f}  −{100 * dip['tiefe']:.2f} %  ({dip['sigma']:.1f} σ, {dip['urteil']})")


if __name__ == "__main__":
    main()
