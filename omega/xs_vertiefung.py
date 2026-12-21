"""ΩA: ergänzende Untersuchung vor der Architekturfreigabe (.venv-ki: python -m omega.xs_vertiefung [cpu]). Freigabe 21.12.2026.

Vermessen werden die Netze aus omega/xs_stabil.py ohne zusätzliche Stabilisierung (residuen_stabil = keine), je drei Samen:
fest 4 (Referenz), variabel 1–6, 2–8, 2–12. Kein neues Training hier. Alle Messungen auf Prüfsternen der Modellwelt.

1. Tiefe: Qualität jeder einzelnen rekursiven Vorhersage (je Schritt) getrennt von der gewichteten Gesamtausgabe (Abschluss-
   mischung); wohin der Abschluss das Gewicht legt (Anteile je Schritt, mittlere Verarbeitungstiefe); Gradient nach Z bei 16 und
   24 Schritten. Hinweis: Omega-XS rechnet immer alle Schritte (kein vorzeitiges Ende); der Rechenaufwand folgt der gerechneten
   Schrittzahl, nicht der mittleren Tiefe.
2. Selbstkorrektur, je mit und ohne Residuenweg, drei Arten unterschieden:
   a) fehlerhafte Beobachtung: ein sichtbares Band (W1) um 0,3 mag zu hell, physikalisch allein nicht erklärbar. W3 und W4
      verdeckt. Übertragung = Änderung der Vorhersage für W3 / 0,3 (ideal 0). Dazu: Hypothesenkopf (Ursache) vorher/nachher.
   b) physikalische Anomalie: echte Staubscheiben der Modellwelt. (i) W3 verdeckt, W4 sichtbar: Wie viel des wahren W3-Über-
      schusses gibt die Vorhersage wieder (Regression auf den wahren Überschuss bei Kontrolle der rauschfreien Photosphäre,
      ideal 1)? Ein Netz, das Anomalien an gewöhnliche Sterne angleicht, läge nahe 0. (ii) W3 und W4 verdeckt: Erkennbarkeit der
      Scheiben über die NLL der verdeckten Werte (AUC Scheibe gegen gewöhnlich; Unterdrücken senkte sie).
   c) fehlende Information: W3 verdeckt, sichtbare Bänder schrittweise entfernt (W4, dann W2, dann W1). Ehrliche Unsicherheit:
      Anteil der Wahrheit im zentralen 68-%-Bereich (ideal 0,68), mittlere vorhergesagte Breite, NLL.
3. Informationserhalt in Z: kleine nichtlineare Auslesemodelle (MLP) und lineare Sonden auf Z nach Schritt 1, 2, 4, 8, 16, im
   Vergleich zu denselben Auslesemodellen auf den Rohdaten. Getrennte Prüfsterne für Lernen und Prüfen der Sonden. Auslesbar heißt
   nicht verwendet; verwendet wird das Entfernungsmodul nachweislich im Physik-Pfad (dessen R² gegen die Wahrheit wird berichtet).
4. Ressourcen: Laufzeit und Spitzenspeicher der Inferenz bei 4, 8, 12, 16 Schritten; Trainingsspeicher und -zeit aus xs_stabil.

Schutz (nach dem Absturz am 21.12.2026, GPU_Schutzregeln.md): harte Speichergrenze (omega/gpu_schutz.py), alles in Stapeln
(Vorwärts 2 048 Sterne, Gradientenmessung 256 Sterne), Freigabe nach jeder Messung und jedem Netz, Speicherhöchstwerte je
Abschnitt im Ergebnis, Ergebnis nach jedem Netz gespeichert. Gestartet wird nur zusammen mit omega/gpu_waechter.ps1.
Die Stapelgröße ändert keine Kennzahl: Die Sterne sind im Netz unabhängig; der Verlust für die Gradientenmessung ist die Summe
über alle Sterne geteilt durch die Zahl ALLER Ziele, also derselbe wie in einem einzigen Stapel (geprüft in xs_pruefung).
"""

from __future__ import annotations

import json
import math
import sys
import time
from pathlib import Path

import numpy as np
import torch
from torch import nn

from argus.netz import log_dichte
from omega import gpu_schutz as S
from omega.schnittstellen import neutral
from omega.xs import Eingabe, OmegaXS
from omega.xs_lauf import KONTROLLMERKMALE, VOLL, Welt, baue
from omega.xs_stabil import ORDNER as STABIL, SAMEN, _geraet

ORDNER = Path("daten/omega/arbeit/omegaA/vertiefung")
TIEFEN = ("fest4", "variabel1_6", "variabel2_8", "variabel2_12")
STERNE = 8192
STAPEL = 2048          # Vorwärts ohne Gradient
GRAD_STAPEL = 256      # Gradientenmessung (Freigabe: mit 256 beginnen, nur bei nachgewiesener Reserve erhöhen)


def lade(tiefe: str, samen: int, welt: Welt, geraet: torch.device) -> OmegaXS:
    m = baue(neutral().mit(**VOLL, residuen_stabil="keine"), welt, geraet)
    m.load_state_dict(torch.load(STABIL / f"{tiefe}_keine_{samen}" / "netz.pt", map_location=geraet)["netz"])
    m.gedaechtnis_version = f"geladen-{tiefe}-{samen}"
    return m.eval()


class Messung:
    def __init__(self, welt: Welt, geraet: torch.device) -> None:
        self.w, self.g = welt, geraet
        k = welt.kanaele
        self.i = {n: k.index(n) for n in ("g_w1", "g_w2", "g_w3", "g_w4", "g_j")}
        m4 = welt._eingaben["m_dr4"]
        pool = welt.pruefen
        alle = np.isfinite(m4[pool][:, [self.i[n] for n in ("g_w1", "g_w2", "g_w3", "g_w4")]]).all(1)
        ursache = welt.wahrheit("ursache_dr4", pool)
        self.normal = pool[alle & (ursache == 0)][:STERNE]
        self.scheibe = pool[alle & (welt.wahrheit("wahr_ursache", pool) == 1)][:STERNE]
        self.tief = pool[:STERNE]                                     # für Tiefe, Korrektur, Ressourcen
        self.sonde = pool[STERNE:STERNE + 30_000]                     # Sonden: 20 000 lernen, 10 000 prüfen

    # ------------------------------------------------------------------ Hilfen
    def eingabe(self, idx: np.ndarray, m: OmegaXS, verdeckt: list[int] | None) -> tuple[Eingabe, torch.Tensor, torch.Tensor]:
        e, ziel, maske = self.w.stapel(idx, m.cfg, np.random.default_rng(5), self.g, verdeckt=verdeckt, bedingung_zufall=False)
        e.nicht_abgefragt = None
        return e, ziel, maske

    @staticmethod
    def ohne_residuen(m: OmegaXS, an: bool):
        alt = m._gewichte
        if an:
            def g(z, r, wege, o=alt):
                gw, ab = o(z, r, wege)
                if "residuen" in gw:
                    gw["residuen"] = torch.zeros_like(gw["residuen"])
                return gw, ab
            m._gewichte = g  # type: ignore[method-assign]
        return alt

    def vorhersage(self, m: OmegaXS, e: Eingabe, schritte: int, ohne: bool = False):
        alt = self.ohne_residuen(m, ohne)
        try:
            return S.stapelweise(m, e, schritte, STAPEL)
        finally:
            m._gewichte = alt  # type: ignore[method-assign]

    def mag(self, a, kanal: str) -> np.ndarray:
        i = self.i[kanal]
        return ((a.gewicht.exp() * a.mitte).sum(-1)[:, i] * self.w.breite[i] + self.w.mitte[i]).cpu().numpy()

    # ------------------------------------------------------------------ 1. Tiefe
    def tiefe(self, m: OmegaXS) -> dict:
        e, ziel, maske = self.eingabe(self.tief, m, None)
        k = m.bewertet
        haupt = torch.tensor([n not in KONTROLLMERKMALE for n in self.w.kanaele[:k]], device=self.g)
        mh = maske[:, :k] & haupt

        def nll(v) -> float:
            return float(-(log_dichte(ziel[:, :k], *v) * mh).sum() / mh.sum())
        aus: dict = {}
        for t in (4, 8, 12, 16):
            a = self.vorhersage(m, e, t)
            anteile = torch.stack(a.anteile).mean(1).cpu().numpy() if a.anteile else None
            aus[f"T{t}"] = {"ausgabe_nll": nll((a.gewicht, a.mitte, a.breite)), "je_schritt_nll": [nll(v) for v in a.schritte],
                            "anteile_je_schritt": None if anteile is None else anteile.tolist(),
                            "mittlere_tiefe": None if a.abschluss is None else float(a.abschluss.mean())}
        for t in (16, 24):
            g = z_gradienten(m, e, ziel[:, :k], mh, t, GRAD_STAPEL)
            aus[f"gradient_T{t}"] = {"groesstes_verhaeltnis": max(g) / g[-1], "letzter_absolut": g[-1], "je_schritt": g,
                                     "stapel": GRAD_STAPEL}
            S.aufraeumen(self.g)
        return aus

    # ------------------------------------------------------------------ 2. Selbstkorrektur
    def korrektur(self, m: OmegaXS, schritte: int) -> dict:
        aus: dict = {}
        i3, i4, i1 = self.i["g_w3"], self.i["g_w4"], self.i["g_w1"]
        for ohne in (False, True):
            r: dict = {}
            # a) fehlerhafte Beobachtung: W1 0,3 mag zu hell (G − W1 größer), W3 und W4 verdeckt
            e, _, _ = self.eingabe(self.normal, m, [i3, i4])
            a0 = self.vorhersage(m, e, schritte, ohne)
            e.x[:, i1] += 0.3 / self.w.breite[i1]
            a1 = self.vorhersage(m, e, schritte, ohne)
            d = self.mag(a1, "g_w3") - self.mag(a0, "g_w3")
            hyp = lambda a: torch.softmax(a.hypothesen, -1).mean(0).cpu().numpy().tolist() if a.hypothesen is not None else None  # noqa: E731
            r["fehlbeobachtung_uebertragung_w3"] = float(np.mean(d) / 0.3)
            r["fehlbeobachtung_hypothesen_vorher_nachher"] = [hyp(a0), hyp(a1)]
            # b-i) Staubscheibe sichtbar in W4, W3 verdeckt: Anteil des wahren Überschusses in der Vorhersage
            e, _, _ = self.eingabe(self.scheibe, m, [i3])
            a = self.vorhersage(m, e, schritte, ohne)
            p = self.mag(a, "g_w3")
            g_erw = self.w.wahrheit("prozess_dr4_erwartet_g", self.scheibe)
            photo = g_erw - self.w.wahrheit("wahr_band_w3mpro", self.scheibe)            # G − W3 der Photosphäre, rauschfrei
            ueber = -self.w.wahrheit("wahr_stoerung_scheibe_w3mpro", self.scheibe)       # wahrer Überschuss in G − W3
            X = np.c_[np.ones(len(p)), photo, ueber]
            beta, *_ = np.linalg.lstsq(X, p, rcond=None)
            rest = p - X @ beta
            se = math.sqrt(float(rest.var() * len(p) / (len(p) - 3) * np.linalg.inv(X.T @ X)[2, 2]))
            r["scheibe_wiedergabe"] = float(beta[2])
            r["scheibe_wiedergabe_fehler"] = se
            r["scheibe_hypothese_p_scheibe"] = float(torch.softmax(a.hypothesen, -1)[:, 1].mean()) if a.hypothesen is not None else None
            # b-ii) W3 und W4 verdeckt: Erkennbarkeit der Scheiben über die NLL der verdeckten Werte
            nll = []
            for idx in (self.scheibe, self.normal):
                e, ziel, maske = self.eingabe(idx, m, [i3, i4])
                a = self.vorhersage(m, e, schritte, ohne)
                k = m.bewertet
                d_ = -(log_dichte(ziel[:, :k], a.gewicht, a.mitte, a.breite) * maske[:, :k]).sum(1) / maske[:, :k].sum(1).clamp(min=1)
                nll.append(d_.cpu().numpy())
            y = np.r_[np.ones(len(nll[0])), np.zeros(len(nll[1]))]
            s = np.r_[nll[0], nll[1]]
            ordnung = s.argsort().argsort() + 1
            r["scheibe_erkennbarkeit_auc"] = float((ordnung[y == 1].sum() - y.sum() * (y.sum() + 1) / 2) / (y.sum() * (1 - y).sum()))
            # c) fehlende Information: W3 verdeckt, sichtbare Bänder schrittweise entfernt
            r["fehlende_information"] = {}
            for name, weg in (("alle_da", []), ("ohne_w4", ["g_w4"]), ("ohne_w4_w2", ["g_w4", "g_w2"]), ("ohne_w4_w2_w1", ["g_w4", "g_w2", "g_w1"])):
                e, ziel, maske = self.eingabe(self.normal, m, [i3])
                for n in weg:
                    e.da[:, self.i[n]] = False
                a = self.vorhersage(m, e, schritte, ohne)
                w_, mi, br = a.gewicht[:, i3], a.mitte[:, i3], a.breite[:, i3]
                x = ziel[:, i3]
                cdf = (w_.exp() * 0.5 * (1 + torch.erf((x[:, None] - mi) / (br.exp() * math.sqrt(2))))).sum(-1)
                ok = maske[:, i3]
                r["fehlende_information"][name] = {
                    "anteil_im_68_bereich": float(((cdf > 0.16) & (cdf < 0.84))[ok].float().mean()),
                    "nll": float(-(log_dichte(x[:, None], w_[:, None], mi[:, None], br[:, None])[:, 0][ok]).mean()),
                    "breite_mag": float((w_.exp() * br.exp()).sum(-1)[ok].mean()) * float(self.w.breite[i3])}
            aus["ohne_residuen" if ohne else "mit_residuen"] = r
        return aus

    # ------------------------------------------------------------------ 3. Sonden
    def sonden(self, m: OmegaXS) -> dict:
        idx = self.sonde
        lern, pruef = np.arange(20_000), np.arange(20_000, 30_000)
        alt = m.cfg
        m.cfg = alt.mit(spur="an")
        zs: dict[int, list[np.ndarray]] = {t: [] for t in (1, 2, 4, 8, 16)}
        mu_physik = []
        for a_ in range(0, len(idx), STAPEL):
            e, _, _ = self.eingabe(idx[a_:a_ + STAPEL], m, [])
            with torch.no_grad():
                a = m(e, schritte=16)
            spur = [s["z"] for s in a.spur if "z" in s]
            for t in zs:
                zs[t].append(spur[t - 1].reshape(len(spur[t - 1]), -1).numpy())
            # µ des Physik-Pfads ist nur eine Vorhersage, wenn abs_g verdeckt ist (sichtbare Kanäle werden nicht trainiert;
            # Fehler bis 21.12.2026: hier war nichts verdeckt). Darum eigener Durchgang mit der Gruppe von abs_g verdeckt.
            i_a = self.w.kanaele.index("abs_g")
            e_mu, _, _ = self.eingabe(idx[a_:a_ + STAPEL], m, next(gr for gr in self.w.gruppen if gr[0] == i_a))
            a_mu = S.stapelweise(m, e_mu, 16, STAPEL)
            mu_physik.append(a_mu.entfernungsmodul.cpu().numpy() if a_mu.entfernungsmodul is not None else np.full(len(e.x), np.nan))
        m.cfg = alt
        roh = (self.w._eingaben["m_dr4"][idx] - self.w.mitte) / self.w.breite
        roh = np.c_[np.nan_to_num(np.clip(roh, -50, 50)), np.isfinite(roh)].astype(np.float32)
        aus: dict = {}
        for ziel_name in ("wahr_entfernungsmodul", "wahr_a_v", "wahr_mh", "wahr_log_alter"):
            y = self.w.wahrheit(ziel_name, idx).astype(np.float32)
            eintrag = {"roh": {"linear": _r2_lern_pruef(roh, y, lern, pruef), "mlp": _mlp_r2(roh, y, lern, pruef, self.g)}}
            for t, teile in zs.items():
                z = np.concatenate(teile).astype(np.float32)
                eintrag[f"z_schritt_{t}"] = {"linear": _r2_lern_pruef(z, y, lern, pruef), "mlp": _mlp_r2(z, y, lern, pruef, self.g)}
            aus[ziel_name] = eintrag
        mu = np.concatenate(mu_physik)
        wahr = self.w.wahrheit("wahr_entfernungsmodul", idx)
        ok = np.isfinite(mu)
        aus["physik_pfad_mu_r2_gegen_wahrheit_abs_g_verdeckt"] = float(1 - np.var(mu[ok] - wahr[ok]) / np.var(wahr[ok])) if ok.any() else None
        return aus

    # ------------------------------------------------------------------ 4. Ressourcen
    def ressourcen(self, m: OmegaXS) -> dict:
        e, _, _ = self.eingabe(self.tief[:STAPEL], m, None)
        aus = {}
        for t in (4, 8, 12, 16):
            if self.g.type == "cuda":
                torch.cuda.synchronize(self.g)
                torch.cuda.reset_peak_memory_stats(self.g)
            zeiten = []
            for _ in range(4):
                t0 = time.perf_counter()
                self.vorhersage(m, e, t)
                if self.g.type == "cuda":
                    torch.cuda.synchronize(self.g)
                zeiten.append(time.perf_counter() - t0)
            aus[f"T{t}"] = {"ms_je_1000_sterne": 1000 * float(np.median(zeiten[1:])) / (STAPEL / 1000), "stapel": STAPEL,
                            "spitzenspeicher_mb": float(torch.cuda.max_memory_allocated(self.g) / 2 ** 20) if self.g.type == "cuda" else None}
        return aus


def z_gradienten(m: OmegaXS, e: Eingabe, ziel: torch.Tensor, maske: torch.Tensor, schritte: int, stapel: int) -> list[float]:
    """Mittlerer Betrag des Gradienten des Verlusts nach Z je Schritt. Verlust: Summe der NLL aller Ziele / Zahl aller Ziele, also
    für jeden Stern derselbe Gradient wie in einem einzigen großen Stapel. Gerechnet in Stapeln von `stapel` Sternen; nach jedem
    Stapel werden Graph und Zustände freigegeben."""
    n_ziele = float(maske.sum())
    summe: list[float] = []
    for a in range(0, len(e.x), stapel):
        m.zero_grad(set_to_none=True)
        m.diagnose_zustaende = []
        try:
            aus = m(S.teil(e, a, a + stapel), schritte=schritte)
            (-(log_dichte(ziel[a:a + stapel], *aus.schritte[-1]) * maske[a:a + stapel]).sum() / n_ziele).backward()
            normen = [z.grad.norm(dim=-1).mean(1).sum() for z in m.diagnose_zustaende]   # je Stern: Mittel über die Plätze
            werte = [float(x) for x in normen]
        finally:
            m.diagnose_zustaende = None
            m.zero_grad(set_to_none=True)
            del aus
        summe = werte if not summe else [s + w for s, w in zip(summe, werte)]
    return [s / len(e.x) for s in summe]


def _r2_lern_pruef(x: np.ndarray, y: np.ndarray, lern: np.ndarray, pruef: np.ndarray) -> float:
    """Lineare Sonde (Ridge), gelernt auf lern, geprüft auf pruef."""
    mu, sd = x[lern].mean(0), x[lern].std(0) + 1e-6
    a = np.c_[(x[lern] - mu) / sd, np.ones(len(lern))]
    b = np.c_[(x[pruef] - mu) / sd, np.ones(len(pruef))]
    w = np.linalg.solve(a.T @ a + 1.0 * np.eye(a.shape[1]), a.T @ y[lern])
    return float(1 - np.var(y[pruef] - b @ w) / np.var(y[pruef]))


def _mlp_r2(x: np.ndarray, y: np.ndarray, lern: np.ndarray, pruef: np.ndarray, geraet: torch.device) -> float:
    """Kleines nichtlineares Auslesemodell: 2 Schichten × 128, AdamW, 40 Durchgänge, Frühstopp auf einem Teil der Lernsterne."""
    torch.manual_seed(0)
    mu, sd = x[lern].mean(0), x[lern].std(0) + 1e-6
    ym, ys = y[lern].mean(), y[lern].std() + 1e-6
    X = torch.as_tensor((x - mu) / sd, device=geraet)
    Y = torch.as_tensor((y - ym) / ys, device=geraet)
    netz = nn.Sequential(nn.Linear(x.shape[1], 128), nn.GELU(), nn.Linear(128, 128), nn.GELU(), nn.Linear(128, 1)).to(geraet)
    opt = torch.optim.AdamW(netz.parameters(), lr=1e-3, weight_decay=1e-3)
    innen, halt = lern[:-2000], lern[-2000:]
    bestes, stand = float("inf"), None
    rng = np.random.default_rng(0)
    for _ in range(40):
        for a in range(0, len(innen), 512):
            k = torch.as_tensor(rng.permutation(innen)[:512], device=geraet)
            verlust = (netz(X[k])[:, 0] - Y[k]).pow(2).mean()
            opt.zero_grad(set_to_none=True)
            verlust.backward()
            opt.step()
        with torch.no_grad():
            v = float((netz(X[halt])[:, 0] - Y[halt]).pow(2).mean())
        if v < bestes:
            bestes, stand = v, {k_: t.clone() for k_, t in netz.state_dict().items()}
    assert stand is not None
    netz.load_state_dict(stand)
    with torch.no_grad():
        p = netz(X[pruef])[:, 0].cpu().numpy() * ys + ym
    return float(1 - np.var(y[pruef] - p) / np.var(y[pruef]))


def main() -> None:
    geraet = _geraet()
    grenze = S.begrenze(geraet)
    print(f"Gerät {geraet}, PyTorch-Speichergrenze {grenze:.0f} MB" if grenze else f"Gerät {geraet}", flush=True)
    probe = "probe" in sys.argv
    torch.set_num_threads(4)
    welt = Welt()
    mess = Messung(welt, geraet)
    ORDNER.mkdir(parents=True, exist_ok=True)
    datei = ORDNER / "ergebnis.json"
    erg = json.loads(datei.read_text(encoding="utf-8")) if datei.exists() else []
    fertig = {(r["tiefe"], r["samen"]) for r in erg}
    stabil = json.loads((STABIL / "ergebnis.json").read_text(encoding="utf-8"))
    for samen in SAMEN:
        for tiefe in TIEFEN:
            if (tiefe, samen) in fertig or not (STABIL / f"{tiefe}_keine_{samen}" / "netz.pt").exists():
                continue
            m = lade(tiefe, samen, welt, geraet)
            groesste = {"fest4": 4, "variabel1_6": 6, "variabel2_8": 8, "variabel2_12": 12}[tiefe]
            alt = next(r for r in stabil if r["tiefe"] == tiefe and r["stabil"] == "keine" and r["samen"] == samen)
            r = {"tiefe": tiefe, "samen": samen, "groesste_trainierte_tiefe": groesste,
                 "training": {"sekunden": alt["sekunden_training"], "spitzenspeicher_mb": alt["spitzenspeicher_mb"], "parameter": alt["parameter"]},
                 "zustandsstoerung": alt["korrektur"], "speicher_je_abschnitt": {}}
            abschnitte = (("tiefe_messung", lambda netz: mess.tiefe(netz)),
                          ("korrektur_bei_trainierter_tiefe", lambda netz, t_=groesste: mess.korrektur(netz, t_)),
                          ("korrektur_bei_16", lambda netz: mess.korrektur(netz, 16)),
                          ("sonden", lambda netz: mess.sonden(netz)), ("ressourcen", lambda netz: mess.ressourcen(netz)))
            for name, messung in abschnitte:
                S.stand(geraet, zuruecksetzen=True)
                t0 = time.perf_counter()
                r[name] = messung(m)
                S.aufraeumen(geraet)
                r["speicher_je_abschnitt"][name] = {**(S.stand(geraet) or {}), "sekunden": time.perf_counter() - t0}
                print(f"  {tiefe} {samen} {name}: {r['speicher_je_abschnitt'][name]}", flush=True)
            del m
            S.aufraeumen(geraet)
            erg.append(r)
            datei.write_text(json.dumps(erg, indent=1), encoding="utf-8")
            k = r["korrektur_bei_trainierter_tiefe"]
            print(f"{tiefe:13s} {samen}: Ausgabe T16 {r['tiefe_messung']['T16']['ausgabe_nll']:.3f} | Fehlbeobachtung mit/ohne Res. "
                  f"{k['mit_residuen']['fehlbeobachtung_uebertragung_w3']:.3f}/{k['ohne_residuen']['fehlbeobachtung_uebertragung_w3']:.3f} | "
                  f"Scheibe {k['mit_residuen']['scheibe_wiedergabe']:.2f}/{k['ohne_residuen']['scheibe_wiedergabe']:.2f}", flush=True)
            if probe:
                return


if __name__ == "__main__":
    main()
