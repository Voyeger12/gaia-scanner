"""Gegenprobe des Herkunftsgraphen an echten Sternen (python -m omega.gegenprobe [ROLLE] [ANZAHL]).

1. Ohne Eingriff: Merkmale aus dem Graphen gegen die eingefrorenen Eingaben von Argus 1.0 (argus1/m_alle.npy), Bit für Bit.
2. Katalogspalten aus den Rohmessungen neu berechnet gegen die gespeicherten Werte.
Läuft nur über das Datentor, also nur mit offenen Rollen. Liest nichts außer dem festen Datenstand.
"""

from __future__ import annotations

import json
import sys

import numpy as np

from argus import merkmale as M
from omega import herkunft as H
from omega.datentor import Datentor

ZUFALL = 20261218_2


def gegenprobe(tor: Datentor, rolle: str = "training", anzahl: int = 200_000) -> dict:
    nummern = tor.nummern(rolle)
    if anzahl < len(nummern):
        nummern = np.sort(np.random.default_rng(ZUFALL).choice(nummern, anzahl, replace=False))
    roh_katalog = sorted({s for ein, _, _ in H.KATALOG.values() for e in ein if (s := H.spalte(e)) is not None} - set(H.KATALOG))
    spalten = list(dict.fromkeys([*(s for s in M.SPALTEN if s != "source_id"), *roh_katalog, *H.KATALOG, "tmass_ph_qual"]))
    df = tor.lade(nummern, spalten, "eingabe")
    # Zeilen derselben Sterne in den Dateien von Argus 1.0
    zeile = {n: i for i, n in enumerate(tor._zeilen_nummer)}
    zeilen = np.array([zeile[n] for n in df["source_id"].to_numpy()])
    a1 = tor.lade_zeilen("argus1/m_alle.npy", zeilen)
    m, _ = H.merkmale(df)
    m = m[:, :a1.shape[1]]
    gleich_spalte = {n: bool(np.array_equal(m[:, i], a1[:, i], equal_nan=True)) for i, n in enumerate(H.EINGABE)}
    aus: dict = {"rolle": rolle, "sterne": len(df), "merkmale_bitgleich": bool(m.dtype == a1.dtype and m.tobytes() == a1.tobytes()),
                 "merkmale_bitgleich_je_spalte": gleich_spalte, "katalog": {}}
    # Belege in neutraler Schalterstellung -> genau die Eingaben und Messfehler von Argus 1.0
    from omega import belege as B
    b = B.aus_sterne(df)
    x, _, _, f = B.fuer_argus1(b)
    f1 = tor.lade_zeilen("argus1/f_alle.npy", zeilen)
    aus["belege_neutral_bitgleich"] = bool(x.tobytes() == a1.tobytes() and f.dtype == f1.dtype and f.tobytes() == f1.tobytes())
    aus["zustaende"] = {k.name: {B.ZUSTAENDE[z]: int(n) for z, n in zip(*np.unique(b.zustand[:, j], return_counts=True))}
                        for j, k in enumerate(B.KANAELE) if (b.zustand[:, j] != B.GEMESSEN).any()}
    aus["messfehler_unbekannt_aber_gemessen"] = {k.name: int(((b.zustand[:, j] == B.GEMESSEN) & np.isnan(b.fehler[:, j])).sum())
                                                 for j, k in enumerate(B.KANAELE) if k.fehler}
    neu, _, offen = H.neu_berechnen(df, H.roh())
    aus["nur_im_archiv_berechenbar"] = offen
    for s in H.KATALOG:
        if s in offen:
            continue
        a, b = df[s].to_numpy(float), neu[s].to_numpy(float)
        da = np.isfinite(a) | np.isfinite(b)
        rel = np.abs(b - a) / np.maximum(np.abs(a), 1e-12)
        aus["katalog"][s] = {"bitgleich_anteil": float(np.mean((a == b) | (np.isnan(a) & np.isnan(b)))), "nur_einer_nan": int((np.isnan(a) != np.isnan(b)).sum()),
                             "max_abweichung": float(np.nanmax(np.abs(b - a)[da])) if da.any() else 0.0,
                             "max_rel_abweichung": float(np.nanmax(rel[da])) if da.any() else 0.0}
    return aus


if __name__ == "__main__":
    rolle = sys.argv[1] if len(sys.argv) > 1 else "training"
    ergebnis = gegenprobe(Datentor(), rolle, int(sys.argv[2]) if len(sys.argv) > 2 else 200_000)
    print(json.dumps(ergebnis, indent=1, ensure_ascii=False))
