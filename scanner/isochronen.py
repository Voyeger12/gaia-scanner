"""Theoretische Hauptreihen (PARSEC-Isochronen) im Gaia-Farbsystem – für den Verdunkelungs-Test.

Wo ein Hauptreihenstern im Farben-Helligkeits-Diagramm steht, hängt von seiner Farbe, seinem Metallgehalt und
(bei sonnenähnlichen und heißeren Sternen) seinem Alter ab: Metallarme Sterne (Unterzwerge) und junge Sterne
stehen bei gleicher Farbe tiefer. Mit den PARSEC-Modellen (Bressan et al. 2012, MNRAS 427, 127; Version 1.2S) in
den Gaia-EDR3-Bändern (Riello et al. 2021) lässt sich sagen, wie tief ein Hauptreihenstern bei gegebener Farbe
HÖCHSTENS stehen kann – auch wenn er sehr metallarm und jung ist. Wer noch tiefer steht, ist durch Metallgehalt
und Alter NICHT erklärt (wohl aber z. B. durch einen Weißen Zwerg als Begleiter oder eine falsche Parallaxe).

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

CMD_URL = "https://stev.oapd.inaf.it/cgi-bin/cmd"
TABELLE = Path(__file__).with_name("isochronen_parsec.json")
ALTER_LOG = (8.5, 9.0, 9.5, 10.0)              # 0,3 / 1 / 3 / 10 Milliarden Jahre
METALL = tuple(round(-2.0 + 0.2 * i, 1) for i in range(12))     # [M/H] = −2,0 … +0,2 (metallreichere stehen höher – für die Untergrenze egal)

# Formularfelder (CMD 3.8, Voreinstellungen wie in ezpadova/parsec.json); Gaia-EDR3-Bänder
FORMULAR = {
    "cmd_version": "3.8", "track_omegai": "0.00", "track_parsec": "parsec_CAF09_v1.2S",
    "track_colibri": "parsec_CAF09_v1.2S_S_LMC_08_web", "track_postagb": "no", "n_inTPC": "10",
    "eta_reimers": "0.2", "kind_interp": "1", "kind_postagb": "-1",
    "photsys_file": "YBC_tab_mag_odfnew/tab_mag_gaiaEDR3.dat", "photsys_version": "YBCnewVega",
    "dust_sourceM": "dpmod60alox40", "dust_sourceC": "AMCSIC15", "kind_mag": "2", "kind_dust": "0",
    "extinction_av": "0.0", "extinction_coeff": "constant", "extinction_curve": "cardelli", "kind_LPV": "3",
    "imf_file": "tab_imf/imf_kroupa_orig.dat",
    "isoc_isagelog": "1", "isoc_lagelow": "8.5", "isoc_lageupp": "10.0", "isoc_dlage": "0.5",
    "isoc_ismetlog": "1", "isoc_metlow": "-2.0", "isoc_metupp": "0.2", "isoc_dmet": "0.2",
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


@lru_cache(maxsize=1)
def lade(pfad: str = str(TABELLE)) -> list[dict] | None:
    p = Path(pfad)
    return json.loads(p.read_text(encoding="utf-8"))["isochronen"] if p.is_file() else None


def tiefste_hauptreihe(farbe0, min_mh: float = -2.0, isochronen: list[dict] | None = None) -> np.ndarray:
    """Wie lichtschwach (größtes M_G) kann ein Hauptreihenstern dieser staubfreien Farbe höchstens sein, wenn
    sein Metallgehalt ≥ min_mh ist und er zwischen 0,3 und 10 Mrd. Jahre alt ist? NaN außerhalb der Modelle
    (z. B. röter als die leichtesten Sterne, also Braune Zwerge)."""
    iso = isochronen or lade()
    if iso is None:
        raise FileNotFoundError("scanner/isochronen_parsec.json fehlt – python -m scanner.isochronen")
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


def main() -> None:
    import requests
    try:                                    # Zertifikate des Betriebssystems (lädt fehlende Zwischenzertifikate)
        import truststore
        truststore.inject_into_ssl()
    except ImportError:
        pass
    antwort = requests.post(CMD_URL, params=FORMULAR, timeout=600)
    antwort.raise_for_status()
    namen = re.findall(r"output\d+", antwort.text)
    if not namen:
        raise RuntimeError("CMD-Dienst hat keine Ausgabedatei geliefert")
    text = requests.get(f"https://stev.oapd.inaf.it/tmp/{namen[0]}.dat", timeout=600).text
    iso = hauptreihen(lies_cmd_ausgabe(text))
    TABELLE.write_text(json.dumps({
        "quelle": "PARSEC v1.2S (Bressan et al. 2012) über CMD 3.8, Gaia-EDR3-Bänder (YBC, Vega)",
        "alter_log": list(ALTER_LOG), "metall": list(METALL), "isochronen": iso}), encoding="utf-8")
    print(f"Gespeichert: {TABELLE.name} ({len(iso)} Hauptreihen)")


if __name__ == "__main__":
    main()
