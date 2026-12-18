"""E0.3, E0.4 und E1 15.1 mit Argus 1.0 (python -m omega.restfehler). Entwicklungssterne der Gruppe 3, nur Prozessor.

Restfehler r = gemessener Wert − Median der Vorhersage des Netzpaars bei verdecktem Merkmal (Einzelverdeckung wie S0).

E0.3  Steckt in r noch Information aus den SICHTBAREN Eingaben? Entscheidungsbäume (HistGradientBoosting, feste
      Standardeinstellungen, nichts eingestellt) sagen r voraus; Cross-Fitting über fünf Teile mit ganzen Verwandtschaften.
      Nullprobe: dieselbe Rechnung mit r vertauscht unter Sternen ähnlicher Helligkeit und ähnlichen Messfehlers. Übersehene
      Information zählt nur über die Nullprobe hinaus, und nur das Vorzeichen oder die Größe über den Messfehler hinaus.
E0.4  Streuung von r gegen den angegebenen Messfehler σ je Band: s² = s0² + (k σ)². k ≈ 1 heißt: Fehler richtig angegeben.
      s0 enthält die Streuung der Sterne UND den Fehler der Vorhersage; beide werden als unabhängig von σ angenommen.
15.1  dazu: zusammenhängende Fehler (W3 und W4 gemeinsam verdeckt) und systematische Abweichungen gegen Helligkeit, Farbe,
      Nachbarabstand und Himmelsgegend (nur zur Prüfung, nie als Eingabe).
"""

from __future__ import annotations

import json
from pathlib import Path

import numpy as np

from argus import merkmale as M
from omega.datentor import Datentor
from omega.e0 import ORDNER, entwicklungssterne

TEILE = 5
ZUFALL = 20261218_5
MIT_FEHLER = ("bp_rp", "g_ks", "g_w1", "g_w3", "g_w4")


def restfehler(ordner: Path = ORDNER) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """(Werte, Messfehler, Restfehler) der Entwicklungssterne; Restfehler je Prüfpaar in Einheiten des Merkmals."""
    norm = json.loads((ordner / "norm_g3.json").read_text(encoding="utf-8"))
    x, f = np.load(ordner / "m_entwicklung.npy"), np.load(ordner / "f_entwicklung.npy")
    mitte = np.load(ordner / "p_entwicklung_team_mitte.npy")
    ziel = np.array([norm["merkmale"].index(m) for _, m in M.PAARE])
    r = x[:, ziel] - (np.asarray(norm["mitte"])[ziel] + np.asarray(norm["breite"])[ziel] * mitte)
    return x, f, r


def _klassen(*spalten: np.ndarray, stufen: int = 10) -> np.ndarray:
    """Gemeinsame Klasse aus Quantilsstufen mehrerer Größen (NaN = eigene Stufe)."""
    k = np.zeros(len(spalten[0]), dtype=np.int64)
    for s in spalten:
        q = np.nanquantile(s, np.linspace(0, 1, stufen + 1)[1:-1]) if np.isfinite(s).any() else []
        k = k * (stufen + 1) + np.where(np.isfinite(s), np.searchsorted(q, s), stufen)
    return k


def e0_3(x: np.ndarray, f: np.ndarray, r: np.ndarray, verwandt: np.ndarray, populationen: dict[str, np.ndarray]) -> dict:
    from sklearn.ensemble import HistGradientBoostingRegressor
    from sklearn.metrics import r2_score, roc_auc_score
    from sklearn.model_selection import GroupKFold
    rng = np.random.default_rng(ZUFALL)
    aus = {}
    teile = list(GroupKFold(TEILE).split(x, groups=verwandt))
    g_mag = x[:, M.MERKMALE.index("g_mag")]
    for k, m in enumerate(M.BEWERTET):                 # Prüfgruppe k verdeckt genau das Merkmal m
        j = M.MERKMALE.index(m)
        ziel = r[:, k]
        da = np.isfinite(ziel)
        sichtbar = np.delete(x, j, axis=1)
        fehler = f[:, M.BEWERTET.index(m)]
        klasse = _klassen(g_mag, np.where(fehler > 0, fehler, np.nan))
        vertauscht = ziel.copy()
        for c in np.unique(klasse[da]):
            i = np.flatnonzero(da & (klasse == c))
            vertauscht[i] = ziel[rng.permutation(i)]
        eintrag: dict = {"sterne": int(da.sum())}
        for name, y in (("echt", ziel), ("nullprobe", vertauscht)):
            vorhersage = np.full(len(y), np.nan)
            for lern, pruef in teile:
                lern, pruef = lern[da[lern]], pruef[da[pruef]]
                baum = HistGradientBoostingRegressor(random_state=ZUFALL).fit(sichtbar[lern], y[lern])
                vorhersage[pruef] = baum.predict(sichtbar[pruef])
            vz = (y[da] > np.median(y[da])).astype(int)
            eintrag[name] = {"r2": float(r2_score(y[da], vorhersage[da])), "auc_vorzeichen": float(roc_auc_score(vz, vorhersage[da])),
                             "streuung_r": float(np.std(y[da])), "streuung_rest": float(np.std(y[da] - vorhersage[da]))}
            if name == "echt":
                eintrag["je_population_r2"] = {p: float(r2_score(y[da & w], vorhersage[da & w])) for p, w in populationen.items() if (da & w).sum() >= 200}
        aus[m] = eintrag
    return aus


def _robust(a: np.ndarray) -> float:
    return float(1.4826 * np.median(np.abs(a - np.median(a))))


def e0_4(x: np.ndarray, f: np.ndarray, r: np.ndarray, guete: dict[str, np.ndarray]) -> dict:
    """Streuung gegen angegebenen Fehler je Band, angepasst s² = s0² + (k σ)²; dazu getrennt nach Gütezeichen und Helligkeit."""
    aus = {}
    g_mag = x[:, M.MERKMALE.index("g_mag")]
    for m in MIT_FEHLER:
        k = M.BEWERTET.index(m)
        sigma, rest = f[:, k], r[:, k]
        da = np.isfinite(rest) & (sigma > 0)

        def anpassung(w: np.ndarray) -> dict | None:
            w = w & da
            if w.sum() < 2000:
                return None
            # Gerundete Fehler (WISE: 0,001 mag) lassen Quantilgrenzen zusammenfallen: doppelte Grenzen weg, nur Stufen ab 100 Sternen
            grenzen_s = np.unique(np.quantile(sigma[w], np.linspace(0, 1, 11)))
            stufe = np.clip(np.searchsorted(grenzen_s, sigma[w], side="right") - 1, 0, len(grenzen_s) - 2)
            voll = [i for i in range(len(grenzen_s) - 1) if (stufe == i).sum() >= 100]
            if len(voll) < 3:
                return None
            s = np.array([np.median(sigma[w][stufe == i]) for i in voll])
            b = np.array([_robust(rest[w][stufe == i]) for i in voll])
            (s0q, kq), *_ = np.linalg.lstsq(np.c_[np.ones(len(voll)), s ** 2], b ** 2, rcond=None)
            return {"sterne": int(w.sum()), "k": float(np.sqrt(kq)) if kq > 0 else 0.0, "s0": float(np.sqrt(s0q)) if s0q > 0 else 0.0,
                    "sigma_bereich": [float(s[0]), float(s[-1])], "streuung_je_stufe": [round(float(v), 5) for v in b],
                    "sigma_je_stufe": [round(float(v), 5) for v in s]}
        eintrag = {"alle": anpassung(np.ones(len(x), bool)), "G_unter_15": anpassung(g_mag < 15), "G_ab_15": anpassung(g_mag >= 15)}
        if m in guete:
            for q in ("A", "B", "C"):
                eintrag[f"guete_{q}"] = anpassung(guete[m] == q)
        aus[m] = eintrag
    return aus


def zusammenhaengend(f: np.ndarray, r: np.ndarray) -> dict:
    """W3 und W4 gemeinsam verdeckt: wächst der Zusammenhang ihrer Restfehler mit dem Messfehler, spricht das für gemeinsames Rauschen."""
    k3, k4 = (next(i for i, (g, m) in enumerate(M.PAARE) if M.GRUPPEN[g] == ["g_w3", "g_w4"] and m == n) for n in ("g_w3", "g_w4"))
    s = np.hypot(f[:, M.BEWERTET.index("g_w3")], f[:, M.BEWERTET.index("g_w4")])
    da = np.isfinite(r[:, k3]) & np.isfinite(r[:, k4]) & (s > 0)
    stufen = np.quantile(s[da], [0, 1 / 3, 2 / 3, 1])
    aus = []
    for u, o in zip(stufen[:-1], stufen[1:]):
        w = da & (s >= u) & (s <= o)
        aus.append({"fehler_bereich": [float(u), float(o)], "sterne": int(w.sum()), "korrelation": float(np.corrcoef(r[w, k3], r[w, k4])[0, 1])})
    return {"w3_w4_gemeinsam_verdeckt": aus}


def systematisch(x: np.ndarray, r: np.ndarray, zusatz: dict[str, np.ndarray]) -> dict:
    """Median des Restfehlers in Stufen von Helligkeit, Farbe, Nachbarabstand und galaktischer Breite (größte Abweichung je Merkmal)."""
    achsen = {"g_mag": x[:, M.MERKMALE.index("g_mag")], "bp_rp": x[:, M.MERKMALE.index("bp_rp")],
              "nachbar": x[:, M.MERKMALE.index("nachbar")], **zusatz}
    aus = {}
    for k, m in enumerate(M.BEWERTET):
        eintrag = {}
        for name, a in achsen.items():
            da = np.isfinite(r[:, k]) & np.isfinite(a)
            if da.sum() < 2000:
                continue
            q = np.quantile(a[da], np.linspace(0, 1, 11))
            st = np.clip(np.searchsorted(q, a[da], side="right") - 1, 0, 9)
            med = [float(np.median(r[da, k][st == i])) for i in range(10) if (st == i).sum() >= 100]
            eintrag[name] = {"groesster_median": max(med, key=abs), "streuung": _robust(r[da, k])}
        aus[m] = eintrag
    return aus


def main() -> dict:
    tor = Datentor()
    df, _ = entwicklungssterne(tor, ["phot_g_mean_mag", "abs_g", "bp_rp", "ph_qual", "ra", "dec", "l", "b"])
    verwandt = tor.rollen.set_index("source_id").loc[df["source_id"], "gruppe"].to_numpy()
    x, f, r = restfehler()
    if len(x) != len(df):
        raise RuntimeError("Restfehler und Sterne passen nicht zusammen")
    a, c = df["abs_g"].to_numpy(float), df["bp_rp"].to_numpy(float)
    wd = a > 3.2 * c + 9.5
    populationen = {"weisse_zwerge": wd, "riesen": (a < 3.5) & (c > 0.9), "heiss": ~wd & (c < 0.5), "sonnenaehnlich": ~wd & (c >= 0.5) & (c <= 1.0),
                    "k_zwerge": ~wd & (c > 1.0) & (c <= 1.8), "fruehe_m": ~wd & (c > 1.8) & (c <= 2.8), "spaete_m": ~wd & (c > 2.8)}
    q = df["ph_qual"].fillna("").astype(str).str.ljust(4)
    guete = {"g_w1": q.str[0].to_numpy(), "g_w3": q.str[2].to_numpy(), "g_w4": q.str[3].to_numpy()}
    ergebnis = {"e0_4": e0_4(x, f, r, guete), "e1_zusammenhaengend": zusammenhaengend(f, r),
                "e1_systematisch": systematisch(x, r, {"galaktische_breite_betrag": np.abs(df["b"].to_numpy(float))}),
                "e0_3": e0_3(x, f, r, verwandt, populationen)}
    (ORDNER / "restfehler.json").write_text(json.dumps(ergebnis, indent=1, ensure_ascii=False), encoding="utf-8")
    return ergebnis


if __name__ == "__main__":
    print(json.dumps(main(), indent=1, ensure_ascii=False))
