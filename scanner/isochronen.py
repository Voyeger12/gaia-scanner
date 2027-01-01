"""Theoretische Hauptreihen (PARSEC-Isochronen) im Gaia-Farbsystem – für den Verdunkelungs-Test.

Wo ein Hauptreihenstern im Farben-Helligkeits-Diagramm steht, hängt von seiner Farbe, seinem Metallgehalt und
(bei sonnenähnlichen und heißeren Sternen) seinem Alter ab: Metallarme Sterne (Unterzwerge) und junge Sterne
stehen bei gleicher Farbe tiefer. Mit den PARSEC-Modellen (Bressan et al. 2012, MNRAS 427, 127; Version 1.2S) in
den Gaia-DR4-Bändern lässt sich sagen, wie tief ein Hauptreihenstern bei gegebener Farbe
HÖCHSTENS stehen kann – auch wenn er sehr metallarm und jung ist. Wer noch tiefer steht, ist durch Metallgehalt
und Alter NICHT erklärt (wohl aber z. B. durch einen Weißen Zwerg als Begleiter oder eine falsche Parallaxe).

Zweite Frage an dieselben Modelle: Wie lichtschwach kann ein normaler Stern einer bestimmten MASSE höchstens sein
(schwaechste_helligkeit)? Damit prüft detektoren/begleitermasse.py, ob ein schwerer Begleiter leuchten müsste.

Die Modelle kommen vom offiziellen CMD-Dienst (Formularfelder wie im Paket ezpadova von M. Fouesneau). Die
Zertifikatskette des Dienstes ist unvollständig; statt die Prüfung abzuschalten, wird über den Zertifikatsspeicher
des Betriebssystems geprüft (Paket truststore, nur zum Erzeugen nötig). Einmal erzeugen, Ergebnis im Repository:
    python -m scanner.isochronen
"""

from __future__ import annotations

import io
import json
import re
from functools import lru_cache
from pathlib import Path

import numpy as np
import pandas as pd

CMD_URL = "https://stev.oapd.inaf.it/cgi-bin/cmd_3.9"
TABELLE = Path(__file__).parent / "tabellen" / "isochronen_parsec.json"
ALTER_LOG = (7.5, 8.0, 8.5, 9.0, 9.5, 10.0)    # 30 / 100 / 300 Mio. / 1 / 3 / 10 Milliarden Jahre (heiße Sterne gibt es nur jung)
METALL = tuple(round(-2.0 + 0.2 * i, 1) for i in range(12))     # [M/H] = −2,0 … +0,2 (metallreichere stehen höher – für die Untergrenze egal)
METALL_REICH = (0.3, 0.4, 0.5)                 # nur für schwaechste_helligkeit: Bei gleicher MASSE sind metallreiche Sterne die schwächsten
MASSEN = np.r_[np.arange(0.09, 0.3, 0.01), np.arange(0.3, 1.776, 0.025)].round(3)

# Formularfelder (CMD 3.9, Voreinstellungen wie in ezpadova/parsec.json); Gaia-DR4-Bänder
FORMULAR = {
    "cmd_version": "3.9", "track_omegai": "0.00", "track_parsec": "parsec_CAF09_v1.2S",
    "track_colibri": "parsec_CAF09_v1.2S_S_LMC_08_web", "track_postagb": "no", "n_inTPC": "10",
    "eta_reimers": "0.2", "kind_interp": "1", "kind_postagb": "-1",
    "photsys_file": "tab_mag_odfnew/tab_mag_gaiaDR4.dat", "photsys_version": "YBCnewVega",
    "dust_sourceM": "dpmod60alox40", "dust_sourceC": "AMCSIC15", "kind_mag": "2", "kind_dust": "0",
    "extinction_av": "0.0", "extinction_coeff": "constant", "extinction_curve": "cardelli", "kind_LPV": "3",
    "imf_file": "tab_imf/imf_kroupa_orig.dat",
    "isoc_isagelog": "1", "isoc_lagelow": "7.5", "isoc_lageupp": "10.0", "isoc_dlage": "0.5",
    "isoc_ismetlog": "1", "isoc_metlow": "-2.0", "isoc_metupp": "0.21", "isoc_dmet": "0.2",
    "output_kind": "0", "output_evstage": "1",
    "lf_maginf": "-15", "lf_magsup": "20", "lf_deltamag": "0.5", "sim_mtot": "1.0e4", "submit_form": "Submit",
}


def lies_cmd_ausgabe(text: str) -> pd.DataFrame:
    """CMD-Ausgabe (#-Kommentare, die letzte Kommentarzeile vor den Daten = Spaltennamen) -> Tabelle."""
    zeilen = text.splitlines()
    erste = next(i for i, z in enumerate(zeilen) if z.strip() and not z.startswith("#"))
    kopf = zeilen[erste - 1].lstrip("#").split()
    return pd.read_csv(io.StringIO("\n".join(zeilen[erste:])), sep=r"\s+", names=kopf, comment="#")


def hauptreihen(df: pd.DataFrame, n_punkte: int = 80) -> list[dict]:
    """Je Isochrone (Metallgehalt, Alter) nur die Hauptreihe (label = 1), als Farbe -> M_G auf festen Stützstellen."""
    ergebnis = []
    for (mh, alter), teil in df[df["label"] == 1].groupby(["MH", "logAge"]):
        farbe = (teil["G_BPmag"] - teil["G_RPmag"]).to_numpy(float)
        hell = teil["Gmag"].to_numpy(float)
        reihen = np.argsort(farbe)
        farbe, hell = farbe[reihen], hell[reihen]
        stuetz = np.linspace(farbe.min(), farbe.max(), n_punkte)
        ergebnis.append({"mh": round(float(mh), 2), "log_alter": round(float(alter), 2),
                         "farbe": stuetz.round(4).tolist(), "m_g": np.interp(stuetz, farbe, hell).round(4).tolist()})
    return ergebnis


def schwaechste_je_masse(df: pd.DataFrame) -> dict[str, list[float]]:
    """Größtes M_G, das ein Hauptreihenstern (label = 1) der Masse m bei irgendeinem Metallgehalt und Alter der Modelle hat."""
    reihen = [np.interp(MASSEN, t["Mini"], t["Gmag"], left=-np.inf, right=-np.inf)
              for _, t in df[df["label"] == 1].sort_values("Mini").groupby(["MH", "logAge"])]
    return {"masse": MASSEN.tolist(), "m_g": np.max(reihen, axis=0).round(4).tolist()}


@lru_cache(maxsize=1)
def _masse_helligkeit() -> tuple[np.ndarray, np.ndarray]:
    t = json.loads(TABELLE.read_text(encoding="utf-8"))["schwaechste_je_masse"]
    return np.asarray(t["masse"], float), np.asarray(t["m_g"], float)


def schwaechste_helligkeit(masse) -> np.ndarray:
    """Wie lichtschwach (größtes M_G) kann ein normaler Stern dieser Masse (Sonnenmassen) höchstens sein? Unter 0,09 Sonnenmassen gibt
    es keine Sterne mit Wasserstoffbrennen in den Modellen: unendlich (kein Licht). Über dem letzten Wert bleibt die Grenze stehen –
    schwerere Sterne sind heller, die Antwort ist dort also vorsichtig."""
    m, hell = _masse_helligkeit()
    return np.interp(np.asarray(masse, float), m, hell, left=np.inf, right=hell[-1])


@lru_cache(maxsize=1)
def lade(pfad: str = str(TABELLE)) -> list[dict] | None:
    p = Path(pfad)
    return json.loads(p.read_text(encoding="utf-8"))["isochronen"] if p.is_file() else None


def tiefste_hauptreihe(farbe0, min_mh: float = -2.0, isochronen: list[dict] | None = None) -> np.ndarray:
    """Wie lichtschwach (größtes M_G) kann ein Hauptreihenstern dieser staubfreien Farbe höchstens sein, wenn
    sein Metallgehalt ≥ min_mh ist und er zwischen 30 Mio. und 10 Mrd. Jahre alt ist? NaN außerhalb der Modelle
    (z. B. röter als die leichtesten Sterne, also Braune Zwerge)."""
    iso = isochronen or lade()
    if iso is None:
        raise FileNotFoundError("scanner/tabellen/isochronen_parsec.json fehlt – python -m scanner.isochronen")
    f = np.asarray(farbe0, float)
    tiefste = np.full(f.shape, -np.inf)
    abgedeckt = np.zeros(f.shape, bool)
    for i in iso:
        if i["mh"] < min_mh - 1e-9:
            continue
        x, y = np.asarray(i["farbe"]), np.asarray(i["m_g"])
        drin = (f >= x[0]) & (f <= x[-1])
        tiefste = np.where(drin, np.maximum(tiefste, np.interp(f, x, y)), tiefste)
        abgedeckt |= drin
    return np.where(abgedeckt & np.isfinite(f), tiefste, np.nan)


def _frage_cmd(**felder: str) -> pd.DataFrame:
    from .archiv import tor
    namen = re.findall(r"output\d+", tor.hole(CMD_URL, art="POST", hoechstens_mb=20, pause_s=600, gesamt_s=1800, data={**FORMULAR, **felder}).text)
    if not namen:
        raise RuntimeError("CMD-Dienst hat keine Ausgabedatei geliefert (hat sich das Formular geändert?)")
    return lies_cmd_ausgabe(tor.hole(f"https://stev.oapd.inaf.it/tmp/{namen[0]}.dat", hoechstens_mb=500, pause_s=600, gesamt_s=1800).text)


def main() -> None:
    try:                                    # Zertifikate des Betriebssystems (lädt fehlende Zwischenzertifikate)
        import truststore
        truststore.inject_into_ssl()
    except ImportError:
        pass
    normal = _frage_cmd()
    reich = _frage_cmd(isoc_metlow=str(METALL_REICH[0]), isoc_metupp=str(METALL_REICH[-1] + 0.01), isoc_dmet="0.1")
    iso = hauptreihen(normal)
    for teil, soll in ((normal, METALL), (reich, METALL_REICH)):       # eine fehlende Stufe verschöbe die Grenzen unbemerkt
        if sorted(teil["MH"].round(2).unique()) != sorted(soll) or sorted(teil["logAge"].round(2).unique()) != sorted(ALTER_LOG):
            raise RuntimeError(f"CMD-Dienst lieferte andere Metallgehalte oder Alter als bestellt: {sorted(teil['MH'].unique())}, {sorted(teil['logAge'].unique())}")
    TABELLE.write_text(json.dumps({
        "quelle": "PARSEC v1.2S (Bressan et al. 2012) über CMD 3.9, Gaia-DR4-Bänder (Vega)",
        "alter_log": list(ALTER_LOG), "metall": list(METALL), "isochronen": iso,
        "schwaechste_je_masse": schwaechste_je_masse(pd.concat([normal, reich]))}), encoding="utf-8")
    print(f"Gespeichert: {TABELLE.name} ({len(iso)} Hauptreihen)")


if __name__ == "__main__":
    main()
