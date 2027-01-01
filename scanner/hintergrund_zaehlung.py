"""Zählt rote Infrarotquellen in AllWISE und baut daraus hintergrund_dichte.json (für scanner/hintergrund.py).

Aufruf:  python -m scanner.hintergrund_zaehlung            fehlende Felder laden (IRSA, mehrere Stunden), dann Tabelle schreiben
         python -m scanner.hintergrund_zaehlung --nur-tabelle     nur aus den schon geladenen Feldern rechnen

Vier Messungen, Rohdaten je Feld in daten/hintergrund/:
  tief    Kreise um den nördlichen Ekliptikpol (rund 75 Aufnahmen): Form der Galaxienzählung bis W3 = 13 / W4 = 9,5
  himmel  56 Felder bei |b| >= 10° über den ganzen Himmel: Höhe der Zählung (der Pol allein könnte zufällig dicht/leer sein)
  ebene   Gitter bei |b| < 10°: alle roten Quellen, auch die der Milchstraße, örtlich
  paare   rote Quellen um DR4-Sterne: ab welchem Abstand trennt AllWISE sie vom Stern?
"""

from __future__ import annotations

import argparse
import io
import json
import logging
import time
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
from pathlib import Path

import numpy as np
import pandas as pd

from .hintergrund import BILDPUNKT_FWHM, DATEI
from .physik import winkelabstand_bogensek

log = logging.getLogger(__name__)
ORDNER = Path("daten/hintergrund")
MAGELLANSCHE_WOLKEN = [(280.5, -32.9, 8.0), (302.8, -44.3, 5.0)]        # (l, b, Radius in Grad): auslassen
EBENE_L = list(range(0, 360, 10))
EBENE_B = [-8.5, -6.5, -5.0, -3.5, -2.0, -1.0, 0.0, 1.0, 2.0, 3.5, 5.0, 6.5, 8.5]
Q = 1.5                                        # Anzahl ~ Licht^-Q; nur für die Fehlerabschätzung der Trennung gebraucht
# Je Band: Stelle in cc_flags, Stufen am Pol, Stufen in der Ebene (dort bis SNR ~ 5 brauchbar), Vergleichsbereich Pol/Himmel
GRUNDLAGE = {"w3": (2, np.arange(9.0, 13.01, 0.25), np.arange(8.0, 12.01, 0.5), (10.0, 11.0)),
             "w4": (3, np.arange(6.0, 9.51, 0.25), np.arange(4.0, 8.01, 0.5), (6.5, 7.75))}


def felder(art: str) -> list[tuple[float, float, float]]:
    """(l, b, Radius in Grad) aller Felder einer Messung."""
    import astropy.units as u
    from astropy.coordinates import SkyCoord
    if art == "tief":
        orte = [(0.0, 89.5)] + [(lam, b) for b in (88, 86) for lam in (0, 90, 180, 270)]
        orte += [(lam + (15 if b == 85 else 0), b) for b in (87, 85, 84) for lam in range(0, 360, 30)]
        g = SkyCoord([o[0] for o in orte] * u.deg, [o[1] for o in orte] * u.deg, frame="barycentrictrueecliptic").galactic
        return [(round(float(lo), 3), round(float(b), 3), 0.5) for lo, b in zip(g.l.deg, g.b.deg, strict=True)]
    if art == "ebene":
        return [(float(lo), b, 0.25) for lo in EBENE_L for b in EBENE_B]
    aus = []
    for i, b in enumerate((2, 5, 10, 15, 20, 30, 45, 60, 80)):
        for k in range(8):
            lo, br = (k * 45 + 22 + 11 * i) % 360, (1 if k % 2 else -1) * b
            ort = SkyCoord(lo * u.deg, br * u.deg)
            if b >= 10 and not any(ort.separation(SkyCoord(wl * u.deg, wb * u.deg)).deg < r for wl, wb, r in MAGELLANSCHE_WOLKEN):
                aus.append((float(lo), float(br), 0.6))
    return aus


def lade_feld(lo: float, b: float, radius: float, versuche: int = 4) -> pd.DataFrame:
    """Alle roten AllWISE-Quellen (W2 − W3 > 1,5, also keine Sterne) in einem Kreis."""
    import astropy.units as u
    import requests
    from astropy.coordinates import SkyCoord

    from .archiv import IRSA_URL, tor
    ort = SkyCoord(lo * u.deg, b * u.deg, frame="galactic").icrs
    adql = ("SELECT w2mpro, w3mpro, w4mpro, w3snr, w4snr, cc_flags FROM allwise_p3as_psd WHERE CONTAINS(POINT('ICRS', ra, dec), "
            f"CIRCLE('ICRS', {ort.ra.deg:.6f}, {ort.dec.deg:.6f}, {radius})) = 1 AND w3mpro < 14 AND w3snr > 2 AND w2mpro - w3mpro > 1.5")
    fehler = ""
    for versuch in range(versuche):
        try:
            text = tor.hole(IRSA_URL, art="POST", hoechstens_mb=1000, pause_s=300, gesamt_s=3600,
                            data={"QUERY": adql, "FORMAT": "csv", "LANG": "ADQL", "REQUEST": "doQuery"}).text
            if not text.lstrip().startswith("<"):
                return pd.read_csv(io.StringIO(text), dtype={"cc_flags": str}).assign(l=lo, b=b, flaeche=np.pi * radius ** 2)
            fehler = text[:200]
        except requests.RequestException as f:
            fehler = type(f).__name__
        time.sleep(5 * (versuch + 1))
    raise RuntimeError(f"Feld l={lo}, b={b}: {fehler}")


def feld_datei(art: str, lo: float, b: float) -> Path:
    return ORDNER / art / f"{lo}_{b}.parquet"


def lade_alle(art: str) -> None:
    (ORDNER / art).mkdir(parents=True, exist_ok=True)
    offen = [f for f in felder(art) if not feld_datei(art, f[0], f[1]).is_file()]

    def eins(f):
        try:
            lade_feld(*f).to_parquet(feld_datei(art, f[0], f[1]), index=False)
            log.info("%s l=%s b=%s fertig", art, f[0], f[1])
        except RuntimeError as fehler:             # ein Feld darf fehlen; lies_felder meldet, welche
            log.warning("%s", fehler)
    with ThreadPoolExecutor(3) as arbeiter:
        list(arbeiter.map(eins, offen))


def lies_felder(art: str) -> tuple[pd.DataFrame, pd.DataFrame]:
    """(Quellen, Felder). Fehlende Felder brechen ab: Eine Lücke im Gitter fiele sonst nicht auf."""
    alle = felder(art)
    fehlend = [f[:2] for f in alle if not feld_datei(art, f[0], f[1]).is_file()]
    if fehlend:
        raise RuntimeError(f"{art}: {len(fehlend)} von {len(alle)} Feldern fehlen, z. B. {fehlend[:3]}")
    teile = [pd.read_parquet(feld_datei(art, f[0], f[1])) for f in alle]
    return (pd.concat([t.assign(feld=i) for i, t in enumerate(teile)], ignore_index=True),
            pd.DataFrame([{"feld": i, "l": f[0], "b": f[1], "flaeche": np.pi * f[2] ** 2} for i, f in enumerate(alle)]))


def rausch_faktoren(kanten: np.ndarray, gezaehlt: np.ndarray, sigma_licht: float, runden: int = 30,
                    reicht_weiter: float = 3.0) -> np.ndarray:
    """Um so viel überschätzt die Zählung jede Helligkeitsstufe: Rauschen hebt mehr schwache Quellen in eine Stufe hinein als
    helle hinaus (Eddington 1913). Gerechnet durch Nachbilden: wahre Verteilung annehmen, mit dem Rauschen verschmieren, mit
    der Zählung vergleichen, anpassen, wiederholen – bis beides zusammenpasst.

    kanten: Stufengrenzen (mag); gezaehlt: Quellen je Stufe (Stufe 0: heller als die erste Grenze); sigma_licht: Rauschen im
    Lichtstrom (Einheit 10^(−0,4 mag)). Schwächer als die letzte Grenze: Steigung der letzten ganzen Größenklasse.
    reicht_weiter: So viele mag schwächer als die letzte Grenze gibt es noch Katalogquellen, die Rauschen hochheben kann. Genau
    bekannt ist das nicht (AllWISE braucht eine Entdeckung in W1/W2) – galaxien_tabelle rechnet darum mit 2 und 4 mag den Fehler aus."""
    fein = np.arange(kanten[0] - 4.0, kanten[-1] + reicht_weiter, 0.02)                  # Helligkeiten der wahren Quellen
    licht, grenzen = 10.0 ** (-0.4 * (fein - 0.01)), 10.0 ** (-0.4 * kanten)     # Mitte jedes Schritts (das Ende ergäbe 1,4 % zu viel)
    # Anteil der wahren Quellen mit Lichtstrom S, die heller als die Grenze G GEMESSEN werden: Φ((S − G)/σ)
    from scipy.special import ndtr
    heller = ndtr((licht[:, None] - grenzen[None, :]) / sigma_licht)
    n = np.maximum(np.asarray(gezaehlt, float), 0.5)
    faktor = np.ones(len(n))
    schwach = kanten >= kanten[-1] - 1.0 - 1e-9
    for _ in range(runden):
        kum = np.log10(np.cumsum(n / faktor))
        steigung = np.polyfit(kanten[schwach], kum[schwach], 1)[0]
        verlauf = np.interp(fein, kanten, kum) + np.where(fein > kanten[-1], (fein - kanten[-1]) * steigung,
                                                          np.where(fein < kanten[0], (fein - kanten[0]) * 0.6, 0.0))
        je_schritt = np.diff(10.0 ** verlauf, prepend=0.0)
        gemessen = np.diff(je_schritt @ heller, prepend=0.0)                   # so sähe die Zählung aus
        wahr = np.diff(10.0 ** kum, prepend=0.0)
        faktor = gemessen / wahr
    return faktor


def zaehle(quellen: pd.DataFrame, band: str, kanten: np.ndarray, n_felder: int, reicht_weiter: float = 3.0) -> np.ndarray:
    """Quellen je Feld und Helligkeitsstufe, rauschkorrigiert. Spalte 0: alles heller als die erste Kante. [Feld][Stufe]"""
    stelle = GRUNDLAGE[band][0]
    g = quellen[(quellen["cc_flags"].str[stelle] == "0") & (quellen[f"{band}snr"] > 2)]
    mag, snr = g[f"{band}mpro"].to_numpy(float), g[f"{band}snr"].to_numpy(float)
    stufe = np.searchsorted(kanten, mag, side="right")
    aus = np.array([np.bincount(g["feld"].to_numpy(int)[stufe == k], minlength=n_felder) for k in range(len(kanten))], float).T
    # Rauschen des Himmels: bei schwachen Quellen überall gleich -> aus den schwächsten verwendeten Stufen
    schwach = (mag > kanten[-1] - 1.0) & (mag < kanten[-1])
    if schwach.sum() < 20:                      # zu wenige schwache Quellen (Testdaten, sehr kleine Felder): nichts zu korrigieren
        return aus
    sigma = float(np.median(10.0 ** (-0.4 * mag[schwach]) / snr[schwach]))
    return aus / rausch_faktoren(kanten, aus.sum(0), sigma, reicht_weiter=reicht_weiter)


def galaxien_tabelle(tief, himmel, band: str, ziehungen: int = 1000) -> dict:
    """Form aus den tiefen Feldern, Höhe aus dem ganzen Himmel (Verhältnis im hellen Bereich, wo beide sicher messen).
    Fehler: Felder zufällig mit Zurücklegen neu ziehen (Bootstrap) – enthält so auch die Häufung der Galaxien."""
    kanten, vergleich = GRUNDLAGE[band][1], GRUNDLAGE[band][3]
    (qt, ft), (qh, fh) = tief, himmel
    nt, nh = zaehle(qt, band, kanten, len(ft)), zaehle(qh, band, kanten, len(fh))
    hell = np.zeros(len(kanten), bool)
    hell[1:] = (kanten[:-1] >= vergleich[0] - 1e-9) & (kanten[1:] <= vergleich[1] + 1e-9)

    def rechne(i, j):
        at, ah = ft["flaeche"].to_numpy()[i].sum(), fh["flaeche"].to_numpy()[j].sum()
        dichte = nt[i].sum(0) / at
        hoehe = (nh[j][:, hell].sum() / ah) / (nt[i][:, hell].sum() / at)
        return np.cumsum(dichte) * hoehe, hoehe
    alle, hoehe = rechne(np.arange(len(ft)), np.arange(len(fh)))
    rng = np.random.default_rng(0)
    # Wie weit reichen die schwachen Quellen? Halbe Spanne zwischen 2 und 4 mag jenseits der Zählgrenze
    spanne = [np.cumsum(zaehle(qt, band, kanten, len(ft), w).sum(0)) for w in (2.0, 4.0)]
    weite = np.abs(spanne[0] - spanne[1]) / 2 / np.maximum(np.cumsum(nt.sum(0)), 1e-9)
    gezogen = np.array([rechne(rng.integers(0, len(ft), len(ft)), rng.integers(0, len(fh), len(fh)))[0] for _ in range(ziehungen)])
    return {"mag": [float(k) for k in kanten], "je_quadratgrad": [round(float(x), 3) for x in alle],
            "fehler": [round(float(x), 3) for x in np.hypot(gezogen.std(0), weite * alle)], "hoehe_himmel_zu_pol": round(float(hoehe), 3)}


def ebene_tabelle(ebene, band: str) -> dict:
    """Quellen je Quadratgrad, Gitterpunkt und Stufe. Ein Feld (0,2 Quadratgrad) enthält bei hellen Stufen nur wenige Quellen;
    darum wird jedes Feld zum Mittel seiner Breite |b| gezogen, und zwar so stark, wie seine Abweichung durch Zählzufall erklärbar
    ist (James-Stein/Empirical Bayes): echte Streuung = beobachtete Streuung − Poisson. "fehler": So stark weicht ein Feld im Mittel von der Vorhersage aus
    seinen beiden Nachbarn in l ab (Wurzel aus der mittleren quadrierten Abweichung, geteilt durch den Mittelwert)."""
    q, f = ebene
    stufen = np.asarray(GRUNDLAGE[band][2], float)
    flaeche = f["flaeche"].to_numpy(float)
    dichte, abweichung = np.zeros((len(f), len(stufen))), []
    for b in sorted({abs(x) for x in EBENE_B}):                         # Rauschen und Mittelwert hängen von |b| ab
        drin = np.flatnonzero(np.abs(f["b"].to_numpy(float)) == b)
        neu = {alt: i for i, alt in enumerate(f["feld"].to_numpy(int)[drin])}
        teil = q[q["feld"].isin(neu)]
        n = np.cumsum(zaehle(teil.assign(feld=teil["feld"].map(neu)), band, stufen, len(drin)), axis=1)
        x, a = n / flaeche[drin, None], float(flaeche[drin][0])
        mittel = np.maximum(x.mean(0), 0.5 / flaeche[drin].sum())          # nie ganz leer: höchstens halbe Quelle übersehen
        zufall = mittel / a
        echt = np.maximum(x.var(0, ddof=1) - zufall, 0.0)
        dichte[drin] = np.maximum.accumulate(mittel + echt / (echt + zufall) * (x - mittel), axis=1)
        for seite in (b, -b) if b else (0.0,):
            reihe = drin[np.argsort(f["l"].to_numpy(float)[drin][:], kind="stable")]
            reihe = reihe[f["b"].to_numpy(float)[reihe] == seite]
            y = dichte[reihe]
            abweichung.append((y - 0.5 * (np.roll(y, 1, 0) + np.roll(y, -1, 0))) / y.mean(0))
    # Vorhersage aus zwei Nachbarn im Abstand 10° ist die ungünstigste Lage; zwischen zwei Gitterpunkten (höchstens 5°) ist sie besser
    mitte = (stufen >= stufen[-1] - 2.0)
    fehler = float(np.sqrt(np.mean(np.concatenate(abweichung)[:, mitte] ** 2)))
    return {"mag": [float(s) for s in stufen], "je_quadratgrad": np.round(dichte, 2).reshape(len(EBENE_L), len(EBENE_B), len(stufen)).tolist(),
            "fehler": round(fehler, 3)}


def verschmolzen_tabelle(paare: pd.DataFrame, sterne: int) -> dict:
    """Anteil der Quellen, die AllWISE NICHT getrennt vom Stern führt, je Abstand. Vergleich: Dichte bei 15–24″.
    paare: r (Abstand ″) roter Quellen um 'sterne' Sterne; r < 1,5″ ist der Stern selbst und zählt als verschmolzen."""
    r = paare["r"].to_numpy(float)
    weit = ((r >= 15) & (r < 24)).sum() / (24 ** 2 - 15 ** 2)
    ringe = [(1.5, 4), (4, 6), (6, 7), (7, 8), (8, 10), (10, 12), (12, 15)]
    anteil = [1.0 - ((r >= a) & (r < b)).sum() / (weit * (b * b - a * a)) for a, b in ringe]
    glatt = np.minimum.accumulate(np.clip(anteil, 0.0, 1.0))             # mit dem Abstand nie steigend
    return {"abstand": [0.0, *(round((a + b) / 2, 2) for a, b in ringe), 18.0], "anteil": [1.0, *(round(float(x), 3) for x in glatt), 0.0],
            "sterne": int(sterne), "quellen": int(len(r))}


def lade_paare(portion: int = 5000) -> tuple[pd.DataFrame, int]:
    """Rote Quellen (W3 < 11,5) bis 24″ um geladene DR4-Sterne bei |b| > 15°. Nur W1 > 10: Um hellere Sterne erzeugt AllWISE
    bei 8–12″ viele falsche Quellen (gemessen: bis 6-mal so viele wie am übrigen Himmel)."""
    datei = ORDNER / "paare.parquet"
    if datei.is_file():
        d = pd.read_parquet(datei)
        return d, int(d.attrs.get("sterne") or d["sterne"].iloc[0])
    from . import archiv, infrarot_abgleich
    from .katalog import release_ordner
    ordner = release_ordner("daten/katalog") / "nah"
    spalten = ["ra", "dec", "pmra", "pmdec", "w1mpro", "b"]
    s = pd.concat([pd.read_parquet(f, columns=spalten) for f in sorted(ordner.glob("kachel_*.parquet"))[:8]], ignore_index=True)
    s = s[(s["b"].abs() > 15) & (s["w1mpro"] > 10)].reset_index(drop=True)
    liste = infrarot_abgleich.suchliste(s, "wise", 2017.5)
    adql = ("SELECT u.nr, w.ra, w.dec, w.w3snr, w.cc_flags FROM TAP_UPLOAD.my_table AS u, allwise_p3as_psd AS w WHERE "
            f"CONTAINS(POINT('ICRS', w.ra, w.dec), CIRCLE('ICRS', u.ra_g, u.dec_g, {24 / 3600:.8f})) = 1 AND w.w3mpro < 11.5 "
            "AND w.w2mpro - w.w3mpro > 1.5 AND w.w3snr > 5")
    with ThreadPoolExecutor(3) as arbeiter:
        g = pd.concat(list(arbeiter.map(lambda i: archiv.frage_irsa(adql, liste.iloc[i:i + portion].reset_index(drop=True)),
                                        range(0, len(liste), portion))), ignore_index=True)
    g = g[g["cc_flags"].str[2] == "0"]
    p = liste.iloc[g["nr"].to_numpy()]
    aus = pd.DataFrame({"r": winkelabstand_bogensek(p["ra_g"].to_numpy(), p["dec_g"].to_numpy(), g["ra"], g["dec"]), "sterne": len(s)})
    aus.to_parquet(datei, index=False)
    return aus, len(s)


def _fehler_der_zahl(tabelle: dict, band: str, typisch: tuple[float, ...]) -> float:
    """Relativer Fehler: Zählung an den typischen Helligkeiten und – halbe Spanne – Trennung wie gemessen gegen "nie getrennt"
    (gemessen ist sie an Quellen bis W3 = 11,5; schwächere werden eher seltener getrennt)."""
    g = tabelle["galaxien"][band]
    zaehlung = float(np.mean([np.interp(m, g["mag"], g["fehler"]) / np.interp(m, g["mag"], g["je_quadratgrad"]) for m in typisch]))
    sigma = BILDPUNKT_FWHM[band] / 2.3548
    r = np.linspace(0, 40, 4001)
    gewicht = np.exp(-r ** 2 / (4 * sigma ** 2)) ** Q * r
    v = tabelle["verschmolzen"]
    mit = float(np.sum(gewicht * np.interp(r, v["abstand"], v["anteil"])))
    trennung = 0.5 * (float(np.sum(gewicht)) / mit - 1.0)
    return round(float(np.hypot(zaehlung, trennung)), 3)


def baue_tabelle() -> dict:
    tief, himmel, ebene = (lies_felder(a) for a in ("tief", "himmel", "ebene"))
    paare, sterne = lade_paare()
    t: dict = {"quelle": "AllWISE (IRSA, allwise_p3as_psd), W2 - W3 > 1.5, cc_flags 0, rauschkorrigiert; erzeugt von scanner/hintergrund_zaehlung.py",
               "gezaehlt_am": str(datetime.now(timezone.utc).date()), "felder": {"tief": len(tief[1]), "himmel": len(himmel[1]), "ebene": len(ebene[1])},
               "galaxien": {b: galaxien_tabelle(tief, himmel, b) for b in GRUNDLAGE}, "verschmolzen": verschmolzen_tabelle(paare, sterne)}
    t["ebene"] = {"l": EBENE_L, "b": EBENE_B, **{b: ebene_tabelle(ebene, b) for b in GRUNDLAGE}}
    t["unsicherheit"] = {"w3": _fehler_der_zahl(t, "w3", (12.0, 12.5, 13.0)), "w4": _fehler_der_zahl(t, "w4", (8.5, 9.0, 9.5)),
                         "ebene": round(float(max(t["ebene"][b]["fehler"] for b in GRUNDLAGE)), 2)}
    return t


def main(argv: list[str] | None = None) -> None:
    p = argparse.ArgumentParser(description="Rote Infrarotquellen zählen (Hintergrundgalaxien)")
    p.add_argument("--nur-tabelle", action="store_true", help="nichts laden, nur aus den vorhandenen Feldern rechnen")
    a = p.parse_args(argv)
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(message)s", datefmt="%H:%M:%S")
    if not a.nur_tabelle:
        for art in ("tief", "himmel", "ebene"):
            lade_alle(art)
    t = baue_tabelle()
    DATEI.write_text(json.dumps(t, ensure_ascii=False) + "\n", encoding="utf-8", newline="\n")
    print(json.dumps({k: v for k, v in t.items() if k != "ebene"}, indent=1, ensure_ascii=False))


if __name__ == "__main__":
    main()
