"""Daten für die Grafiken der README: Katalog, Prüfberichte und latente Karte von Argus 1.0. Liest nur, rechnet keine Prüfung neu."""

import base64
import io
import json
from functools import lru_cache
from pathlib import Path

import duckdb
import numpy as np
import pandas as pd
from PIL import Image
from scipy.ndimage import gaussian_filter

A1, KATALOG = Path("daten/argus1"), "read_parquet('daten/katalog_dr4/nah/*.parquet', union_by_name = true)"
# Sternfarbe je BP−RP, nur zur Darstellung
STERNFARBE = np.array([(-0.5, 150, 178, 255), (0.0, 178, 200, 255), (0.5, 232, 238, 255), (0.8, 255, 246, 236), (1.2, 255, 226, 190), (2.0, 255, 196, 140), (3.0, 255, 158, 92), (4.5, 255, 112, 64)], float)


def lies(pfad: str | Path) -> dict:
    return json.loads(Path(pfad).read_text(encoding="utf-8"))


def farbe(bp_rp: np.ndarray) -> np.ndarray:
    return np.stack([np.interp(bp_rp, STERNFARBE[:, 0], STERNFARBE[:, i]) for i in (1, 2, 3)], -1)


def als_bild(rgba: np.ndarray) -> str:
    puffer = io.BytesIO()
    Image.fromarray(np.clip(rgba, 0, 255).astype(np.uint8), "RGBA").save(puffer, "PNG")
    return "data:image/png;base64," + base64.b64encode(puffer.getvalue()).decode()


def dichte(x: np.ndarray, y: np.ndarray, bereich: tuple, groesse: tuple[int, int]) -> np.ndarray:
    """Sterne je Bildpunkt, erste Zeile oben (kleinstes y)."""
    b, h = groesse
    return np.histogram2d(y, x, bins=[h, b], range=[bereich[1], bereich[0]])[0]


def helligkeit(n: np.ndarray, kraft: float = 0.8) -> np.ndarray:
    v = np.log1p(n) / np.log1p(np.quantile(n[n > 0], 0.999))
    return np.clip(v, 0, 1) ** kraft


@lru_cache(maxsize=1)
def sterne() -> dict[str, np.ndarray]:
    d = duckdb.sql(f"""select k.bp_rp, k.abs_g, coalesce(f.flags & 8, 0) > 0 as selten from {KATALOG} k left join 'daten/katalog_dr4/flags.parquet' f using (source_id)
                       where k.bp_rp is not null and k.abs_g is not null""").fetchnumpy()
    return {k: np.asarray(v) for k, v in d.items()}


def hr_bild(bereich: tuple, groesse: tuple[int, int]) -> str:
    s = sterne()
    n = dichte(s["bp_rp"], s["abs_g"], bereich, groesse)
    spalte = np.linspace(*bereich[0], groesse[0])
    rgb = np.broadcast_to(farbe(spalte)[None], (*n.shape, 3))
    return als_bild(np.dstack([rgb, 255 * np.where(n > 0, 0.10 + 0.90 * helligkeit(n), 0)]))


@lru_cache(maxsize=1)
def latent() -> pd.DataFrame:
    """Die zwei stärksten Hauptrichtungen der latenten Karte für die 255 546 Sterne der Final Holdout Evaluation: kein Netz hat sie gelernt."""
    d = pd.read_parquet(A1 / "sterne.parquet", columns=["source_id", "teil", "bp_rp"])
    z = np.flatnonzero(d["teil"] == 5)
    k = np.asarray(np.load("daten/argus_app/karte.npy", mmap_mode="r")[z][:, :2], float)
    rand = (np.abs(k) == 127).any(1)                                         # am Ende der 8-Bit-Skala abgeschnitten
    k += np.random.default_rng(0).uniform(-0.5, 0.5, k.shape)                # innerhalb der 8-Bit-Stufe verteilen, sonst zeigt das Bild das Raster
    k *= lies("daten/argus_app/meta.json")["karte"]["stufe"]
    d = d.iloc[z].assign(x=k[:, 0], y=-k[:, 1])[~rand]
    t = duckdb.sql(f"select source_id, teff, mh from {KATALOG}").df()
    return d.merge(t, on="source_id", how="left", validate="one_to_one")


BEREICH = ((-15.5, 16.5), (-18.5, 9.0))


TEMPERATUR = ((2900, 3600, 5000, 6500, 9000), ((190, 48, 66), (235, 104, 72), (250, 214, 150), (170, 220, 240), (94, 150, 240)))
METALL = ((-0.8, -0.4, -0.1, 0.2), ((94, 200, 229), (120, 130, 220), (225, 105, 190), (255, 200, 120)))


def latent_bild(groesse: tuple[int, int], art: str = "bp_rp") -> tuple[str, dict]:
    """Dichte als Deckkraft, Mittelwert der Größe als Farbe (über wenige Bildpunkte geglättet, damit einzelne Sterne nicht flimmern)."""
    d = latent()
    d = d[d[art].notna()]
    x, y, wert = d["x"].to_numpy(), d["y"].to_numpy(), d[art].to_numpy(float)
    n, (b, h) = dichte(x, y, BEREICH, groesse), groesse
    summe = np.histogram2d(y, x, bins=[h, b], range=[BEREICH[1], BEREICH[0]], weights=wert)[0]
    if art == "bp_rp":
        mittel = np.divide(summe, n, out=np.zeros_like(summe), where=n > 0)
        rgb = farbe(mittel)
    else:
        mittel = np.divide(gaussian_filter(summe, 5), gaussian_filter(n, 5), out=np.zeros_like(summe), where=n > 0)
        stufen, farben = TEMPERATUR if art == "teff" else METALL
        rgb = np.stack([np.interp(mittel, stufen, [f[k] for f in farben]) for k in range(3)], -1)
    return als_bild(np.dstack([rgb, 255 * np.where(n > 0, 0.22 + 0.78 * helligkeit(n, 0.55), 0)])), {"sterne": len(d)}


@lru_cache(maxsize=1)
def roc_staubscheiben() -> dict:
    """ROC-Kurve aus den gespeicherten Urteilen der Schlussprüfung; die Fläche muss die des Berichts sein."""
    from argus import schluss as s
    bericht = lies(A1 / "schluss" / "bericht.json")["echte_staubscheiben"]
    gemerkt, original = {}, s.flaeche
    s.flaeche = lambda a, b: gemerkt.update(ja=np.asarray(a), nein=np.asarray(b)) or original(a, b)
    try:
        neu = s.staubscheiben(pd.read_parquet(A1 / "schluss" / "urteile.parquet")[["source_id", "gruppe", "phot_g_mean_mag", "abs_g", "bp_rp", "nss_typ", "Staub"]])
    finally:
        s.flaeche = original
    if neu != bericht:
        raise RuntimeError("Die ROC-Daten passen nicht zum Prüfbericht")
    grenze = np.r_[-1, np.unique(np.r_[gemerkt["ja"], gemerkt["nein"]])]
    return bericht | {"tpr": [float((gemerkt["ja"] <= g).mean()) for g in grenze], "fpr": [float((gemerkt["nein"] <= g).mean()) for g in grenze]}


@lru_cache(maxsize=1)
def zahlen() -> dict:
    b, n, v = lies(A1 / "schluss" / "bericht.json"), lies("daten/argus1_nachpruefung/ergebnis.json"), lies("daten/validierung.json")
    return {"bericht": b, "baeume": lies(A1 / "schluss" / "baeume.json"), "nach": n, "validierung": v, "app": lies("daten/argus_app/meta.json")}
