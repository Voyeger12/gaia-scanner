"""Baut Banner, Schaubilder und Diagramme der README in beiden Sprachen (python docs/gestaltung/bauen.py [name ...]).

Alle Messwerte kommen aus dem Katalog und den Prüfberichten (daten.py). Gezeichnet wird mit HTML und CSS in einem unsichtbaren Chrome.
"""

import html
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

import numpy as np
from PIL import Image

ORT = Path(__file__).parent
sys.path[:0] = [str(ORT), str(ORT.parents[1])]
import daten as D  # noqa: E402

ZIEL = ORT.parent / "bilder"
CHROME = next((p for p in (shutil.which("chrome"), shutil.which("google-chrome"), r"C:\Program Files\Google\Chrome\Application\chrome.exe") if p and Path(p).exists()), None)
SCHRIFT = "https://fonts.googleapis.com/css2?family=IBM+Plex+Mono:wght@400;500;600&family=IBM+Plex+Sans+Condensed:wght@400;500;600&display=block"
ARGUS, NEUTRAL, CYAN, GITTER = "#ff8ad4", "#6b7686", "#5ec8e5", "#1d222a"
DE = True


def t(de: str, en: str) -> str:
    return de if DE else en


def z(wert: float, stellen: int = 0) -> str:
    s = f"{wert:,.{stellen}f}"
    return s.replace(",", "\u202f").replace(".", ",") if DE else s


def p(anteil: float, stellen: int = 1) -> str:
    return z(100 * anteil, stellen) + "\u202f%"


# ---------------------------------------------------------------- Banner
def banner() -> tuple[str, int]:
    n = len(D.sterne()["bp_rp"])
    return f"""<div class="banner"><img src="{D.hr_bild(((-0.9, 5.4), (-4, 17.5)), (1560, 1040))}" style="right:-30px;top:0;width:780px;height:520px">
    <div style="position:absolute;inset:0;background:linear-gradient(90deg,#07080a 38%,rgba(7,8,10,.55) 56%,rgba(7,8,10,0) 72%)"></div>
    <div class="text" style="bottom:50px"><div class="marke"><span class="zeichen"></span><span>GAIA<b>/</b>SCANNER</span></div>
    <div class="satz">{t("Probabilistische Anomalieerkennung und<br>wissenschaftliche Visualisierung für Gaia&nbsp;DR4", "Probabilistic anomaly detection and<br>scientific visualization for Gaia&nbsp;DR4")}</div>
    <div class="klein">{t("Computational Astrophysics · Self-Supervised Transformer<br>GPU-Computing · Reproduzierbare Forschung", "Computational astrophysics · Self-supervised transformers<br>GPU computing · Reproducible research")}</div></div>
    <div class="leiste"><span><b>{z(D.zahlen()["app"]["sterne"])}</b> {t("Sterne", "stars")}</span><span><b>≤ 250 pc</b></span><span><b>Gaia DR4 · 2MASS · AllWISE</b></span>
    <span style="margin-left:auto">{t("Bild: Farben-Helligkeits-Diagramm,", "Image: colour–magnitude diagram,")} {z(n)} {t("Sterne", "stars")}</span></div></div>""", 520


def argus_banner() -> tuple[str, int]:
    bild, info = D.latent_bild((1500, 1290))
    return f"""<div class="banner argus" style="height:460px"><img src="{bild}" style="right:24px;top:-8px;width:500px;height:430px">
    <div class="text" style="bottom:50px"><div class="marke">ARGUS<span>1.0</span></div>
    <div class="satz">{t("Self-Supervised Transformer-Ensemble für<br>probabilistische Anomalieerkennung", "Self-supervised transformer ensemble<br>for probabilistic anomaly detection")}</div>
    <div class="klein">Masked Feature Modeling · Gaussian Mixture Density Head<br>Out-of-Fold Inference · Latent Similarity Search</div></div>
    <div class="leiste"><span><b>10</b> {t("Modelle", "models")}</span><span><b>{z(917482)}</b> {t("Parameter je Modell", "parameters each")}</span>
    <span style="margin-left:auto">{t("Bild: latente Repräsentation von", "Image: latent representation of")} {z(info["sterne"])} {t("ungesehenen Sternen", "unseen stars")}</span></div></div>""", 460


def highlights() -> tuple[str, int]:
    b, baum, r = D.zahlen()["bericht"], D.zahlen()["baeume"], D.zahlen()["bericht"]["echte_staubscheiben"]
    cv, m, g = D.lies("docs/gestaltung/seltenheit.json")["CV"], b["mittel_neun"]["team"], baum["mittel_neun"]
    bereich = lambda w: f'<span style="white-space:nowrap">95{chr(8239)}%: {z(w["von"], 3)}–{z(w["bis"], 3)}</span>'  # noqa: E731
    felder = (("d", z(D.zahlen()["app"]["sterne"]), "", t("analysierte Sterne", "stars analysed"), t("Gaia DR4, ganzer Himmel, bis 250 pc", "Gaia DR4, full sky, within 250 pc")),
              ("a", f"10 × {z(917482)}", "", t("Parameter, selbst trainiert", "parameters, trained from scratch"), t("zehn Transformer, je 2,70 Mio. Sterne", "ten transformers, 2.70 million stars each")),
              ("a", p(m), t("statt ", "vs ") + p(g), t("Recall gegenüber Gradient Boosting", "recall vs gradient boosting"), t(f"neun synthetische Aufgaben: +{z(100 * (m - g), 1)} Prozentpunkte, relativ +{z(100 * (m / g - 1), 1)}{chr(8239)}%", f"nine synthetic tasks: +{z(100 * (m - g), 1)} percentage points, +{z(100 * (m / g - 1), 1)}{chr(8239)}% relative")),
              ("a", z(b["sterne"]), "", t("Sterne im Final Holdout", "stars in the final holdout"), t("von keinem Modell gesehen, einmal geprüft", "seen by no model, evaluated once")),
              ("a", z(r["roc"], 3), "ROC-AUC", t("bekannte Staubscheiben", "known debris discs"), f'n = {r["anzahl"]}, {t("real, mit WISE-Überschuss", "real, with WISE excess")}, {bereich(r)}'),
              ("a", z(cv["roc"], 3), "ROC-AUC", t("kataklysmische Veränderliche", "cataclysmic variables"), f'n = {cv["anzahl"]}, {t("real, Out-of-Fold", "real, out-of-fold")}, {bereich(cv)}'),
              ("s", "~150", "FPS", t("bei 4,87 Mio. Sternen im Bild", "with 4.87 million stars on screen"), t("Lasttest im Browser, Radeon RX 9070 XT", "load test in the browser, Radeon RX 9070 XT")),
              ("s", "73", "ms", t(f"für 500{chr(8239)}000 Bahnen über 1 Mrd. Jahre", "for 500,000 orbits over 1 billion years"), t("GPGPU, höchstens 1,1 pc neben galpy", "GPGPU, at most 1.1 pc from galpy")),
              ("d", "688", "", t("automatisierte Tests", "automated tests"), t("584 Python, 104 TypeScript, bei jedem Push", "584 Python, 104 TypeScript, on every push")))
    innen = "".join(f'<div class="kasten {k}" style="padding:22px 24px 20px"><div style="display:flex;align-items:baseline;gap:12px;white-space:nowrap"><span class="mono" style="font-size:43px;font-weight:600;line-height:1.1;margin:0;letter-spacing:-.02em">{gross}</span><span class="mono" style="font-size:21px;color:var(--t2);margin:0">{klein}</span></div><h3 style="margin:12px 0 5px">{titel}</h3><p>{text}</p></div>' for k, gross, klein, titel, text in felder)
    return f'<div style="padding:1px"><div style="display:grid;grid-template-columns:repeat(3,1fr);gap:16px">{innen}</div></div>', 0


# ---------------------------------------------------------------- Schaubilder
def argus_architektur() -> tuple[str, int]:
    pf = '<div class="pfeil">→</div>'
    falten = "".join(f'<span class="z">{t("Paar", "Pair")} {g + 1}</span>' + "".join(f'<i class="{"e" if g == k else ""}"></i>' for k in range(5)) + '<i class="h"></i>' for g in range(5))
    return f"""<div class="blatt"><div class="kopf"><h2>{t("Neuronale Architektur", "Neural architecture")}</h2><span class="ob" style="color:var(--argus)">Argus 1.0</span></div>
    <p class="unter">{t("Ein Stern wird zu einer Folge von Tokens. Das Modell sagt maskierte Messwerte als Wahrscheinlichkeitsdichte voraus.", "A star becomes a sequence of tokens. The model predicts masked measurements as probability densities.")}</p>
    <div class="reihe">
      <div class="stapel">
        <div class="kasten d"><h3>{t("13 Zielmerkmale", "13 target features")}</h3><p>{t("M<sub>G</sub>, BP−RP, G−J … G−W4, RUWE, Rauschen, v<sub>tan</sub>, C*", "M<sub>G</sub>, BP−RP, G−J … G−W4, RUWE, noise, v<sub>tan</sub>, C*")}</p></div>
        <div class="kasten n"><h3>{t("9 Kontextmerkmale", "9 context features")}</h3><p>{t("Helligkeit, S/N, Nachbarn, Bildform", "Magnitude, S/N, neighbours, image shape")}</p></div>
      </div>{pf}
      <div class="stapel">
        <div class="kasten a"><h3>Fourier Feature Embedding</h3><p>{t("8 Frequenzen, MLP, gelernte Tokens für maskiert und fehlend", "8 frequencies, MLP, learned tokens for masked and missing")}</p><div class="mono">d = 128</div></div>
        <div class="kasten a"><h3>Attention Pooling</h3><p>{t("3 gelernte Queries", "3 learned queries")}</p><div class="mono">9 → 3 Tokens</div></div>
      </div>{pf}
      <div class="kasten a" style="flex:.95;display:flex;flex-direction:column;justify-content:center"><h3>Transformer Encoder</h3><p>Multi-Head Self-Attention, Pre-Norm, GELU</p>
        <div class="mono">16 Tokens<br>4 {t("Schichten", "layers")}<br>8 Heads<br>FFN 512</div></div>{pf}
      <div class="stapel">
        <div class="kasten a"><h3>Gaussian Mixture Density Head</h3><p>{t("6 Komponenten je Merkmal, Messunsicherheit in der Varianz", "6 components per feature, measurement uncertainty in the variance")}</p><div class="mono">π, μ, σ² + ε²</div></div>
        <div class="kasten a"><h3>Latent Representation</h3><p>{t("PCA, quantisiertes Embedding", "PCA, quantized embedding")}</p><div class="mono">128 → 32 × int8</div></div>
      </div>{pf}
      <div class="stapel">
        <div class="kasten s"><h3>{t("Kalibrierter Rang", "Calibrated rank")}</h3><p>{t("Tail Probability gegen 675 000 Sterne:", "Tail probability against 675,000 stars:").replace("675 000", z(675000))} {t("Staub, Infrarot, Licht, Bewegung", "dust, infrared, light, motion")}</p></div>
        <div class="kasten s"><h3>{t("Nachbarschaft", "Neighbourhood")}</h3><p>{t("Seltene Typen (k = 20), Latent Similarity Search", "Rare types (k = 20), latent similarity search")}</p></div>
      </div>
    </div>
    <div class="spalten3">
      <div class="kasten n"><h3>{t("Training: Masked Feature Modeling", "Training: masked feature modeling")}</h3><p>{t("16 Maskengruppen oder zufällige Masken, Negative Log-Likelihood der verdeckten Werte, keine Labels", "16 mask groups or random masks, negative log-likelihood of the hidden values, no labels")}</p>
        <div class="mono">Muon + AdamW · LR 0.003<br>Batch Size 2048 · 30 {t("Epochen", "epochs")}</div></div>
      <div class="kasten n"><h3>Grouped 5-Fold Cross-Validation</h3><div class="falten"><span></span>{"".join(f"<span>G{k + 1}</span>" for k in range(5))}<span>Holdout</span>{falten}</div>
        <p style="margin-top:12px"><span style="color:var(--argus)">■</span> {t("Kalibrierung und Out-of-Fold-Urteil", "calibration and out-of-fold verdict")} &nbsp; <span style="color:#465162">■</span> Training</p></div>
      <div class="kasten n"><h3>{t("Inferenz", "Inference")}</h3><p>{t("Je Stern ein Ensemble aus zwei Modellen, die ihn nie gesehen haben. In der App reines NumPy, ohne Grafikkarte.", "One ensemble of two models per star, neither of which has seen it. Plain NumPy in the app, no graphics card.")}</p>
        <div class="mono">|NumPy − PyTorch| ≤ 1.5 · 10⁻¹³</div></div>
    </div></div>""", 0


def plattform() -> tuple[str, int]:
    def stufe(nr: str, klasse: str, titel: str, *kaesten: tuple[str, str, str]) -> str:
        innen = "".join(f'<div class="kasten {klasse}"><h3>{a}</h3><p>{b}</p><div class="mono">{c}</div></div>' for a, b, c in kaesten)
        return f'<div style="display:flex;gap:22px;margin-top:16px"><div style="width:176px;flex:none;padding-top:14px"><div class="ob">{nr}</div><div style="font-size:23px;font-weight:600;line-height:1.2;margin-top:4px">{titel}</div></div><div class="reihe" style="flex:1;gap:16px">{innen}</div></div>'
    return f"""<div class="blatt"><div class="kopf"><h2>{t("Systemarchitektur", "System architecture")}</h2></div>
    <p class="unter" style="margin-bottom:14px">{t("Vom Archiv bis zum Bildpunkt: fünf Ebenen mit geprüften Datenverträgen dazwischen.", "From archive to pixel: five layers with validated data contracts in between.")}</p>
    {stufe("01", "n", t("Quellen", "Sources"), ("ESA Gaia Archive", t("3,64 Mio. Sterne, Bahnen, Lichtkurven", "3.64 million stars, orbits, light curves"), "TAP · UWS · ADQL"), ("IRSA", "2MASS, AllWISE", "J H Ks · W1–W4"), ("CDS · NASA", t("VizieR, SIMBAD, Exoplanet Archive", "VizieR, SIMBAD, Exoplanet Archive"), t("Objekte, Literatur", "objects, literature")))}
    {stufe("02", "d", t("Data Engineering", "Data engineering"), (t("Epochen-Crossmatch", "Epoch crossmatch"), t("Eigenbewegung bis zum Aufnahmetag", "proper motion to the day of observation"),  t("14391 / 14392 wie ESA", "14391 / 14392 match ESA")), (t("HEALPix-Partitionen", "HEALPix partitions"), t("ID-Bereiche statt Polygonabfragen", "ID ranges instead of polygon queries"), "192 × Parquet"), (t("Abfrage", "Query engine"), t("SQL direkt auf den Kacheln", "SQL directly on the tiles"), "DuckDB"))}
    {stufe("03", "s", t("Analyse", "Analysis"), (t("Physik", "Physics"), t("Entfernung, 3D-Staub, Bahnen, Massen", "distance, 3D dust, orbits, masses"), "astropy · galpy"), (t("Vier Detektoren", "Four detectors"), t("robuste Statistik, lokale FDR", "robust statistics, local FDR"), "SciPy · PARSEC"), ("Argus 1.0", t("Transformer-Ensemble, Latent Space", "transformer ensemble, latent space"), "PyTorch → NumPy"))}
    {stufe("04", "d", t("Transport", "Serving"), ("REST API", t("Suche, Werkzeuge, Urteile", "search, tools, verdicts"), "FastAPI"), (t("Binärprotokoll", "Binary protocol"), t("spaltenweise, ohne Kopie lesbar", "column-wise, zero-copy"), t("248 MB in 2,1 s", "248 MB in 2.1 s")))}
    {stufe("05", "s", t("Visualisierung", "Visualization"), (t("Rendering", "Rendering"), t("alle Sterne, HDR, Tone Mapping", "all stars, HDR, tone mapping"), "Three.js · GLSL"), ("GPGPU", t("Bahnintegration 4. Ordnung je Stern", "4th-order orbit integration per star"), "Float Textures"), (t("Oberfläche", "Interface"), t("Deutsch und Englisch", "German and English"), "TypeScript"))}
    </div>""", 0


# ---------------------------------------------------------------- Diagramme
def benchmark() -> tuple[str, int]:
    b, baum = D.zahlen()["bericht"], D.zahlen()["baeume"]
    gruppen = ((t("Infrarot-Überschuss bei 12 und 22 µm (W3, W4)", "Infrared excess at 12 and 22 µm (W3, W4)"), [("staub_0.5", "Δm = −0.5 mag"), ("staub_1.0", "Δm = −1.0 mag"), ("staub_2.0", "Δm = −2.0 mag")]),
               (t("Infrarot-Überschuss in allen WISE-Bändern (W1–W4)", "Infrared excess in all WISE bands (W1–W4)"), [("wise_0.2", "Δm = −0.2 mag"), ("wise_0.5", "Δm = −0.5 mag")]),
               (t("Abschwächung des sichtbaren Lichts *", "Dimming of visible light *"), [("dunkel_0.2", "Δm = +0.2 mag"), ("dunkel_0.5", "Δm = +0.5 mag"), ("dunkel_1.0", "Δm = +1.0 mag")]),
               (t("Inkonsistenter Messwert", "Inconsistent measurement"), [("vertauscht", t("1 Wert vertauscht", "1 value swapped"))]))
    y, teile, breite = 26, [], 8.6
    for titel, zeilen in gruppen:
        teile.append(f'<text x="0" y="{y}" class="w" style="font-weight:500">{titel}</text>')
        y += 16
        for name, text in zeilen:
            a, g = b["aufgaben"][name], baum[name]
            text = text.replace(".", ",") if DE else text
            teile.append(f'<text x="188" y="{y + 29}" text-anchor="end" class="m">{text}</text>')
            for k, (w, f) in enumerate(((a["wert"], ARGUS), (g, NEUTRAL))):
                teile.append(f'<rect x="204" y="{y + 4 + 20 * k}" width="{100 * w * breite:.1f}" height="17" rx="2" fill="{f}"/><text x="{204 + 100 * w * breite + 10:.1f}" y="{y + 18 + 20 * k}" class="m {"w" if k == 0 else ""}">{p(w)}</text>')
            y += 52
        y += 26
    m, g = b["mittel_neun"]["team"], baum["mittel_neun"]
    return f"""<div class="blatt"><div class="kopf"><h2>{t("Synthetischer Benchmark", "Synthetic benchmark")}</h2><div class="legende"><span><i style="background:{ARGUS}"></i>Argus 1.0</span><span><i style="background:{NEUTRAL}"></i>Histogram Gradient Boosting</span></div></div>
    <p class="unter">{t(f"Recall bei einem Meldebudget von 0,1 % je Frage. 20{chr(8239)}000 ungesehene Sterne je Aufgabe mit künstlich veränderten Messwerten.", "Recall at a reporting budget of 0.1 % per question. 20,000 unseen stars per task with synthetically altered measurements.")}</p>
    <svg width="1184" height="{y - 20}">{"".join(teile)}</svg>
    <div style="display:flex;gap:56px;align-items:baseline;border-top:1px solid var(--l1);padding-top:20px"><span style="font-size:22px">{t("Mittel der neun Aufgaben", "Mean of the nine tasks")}</span>
      <span class="mono" style="font-size:34px;font-weight:600;color:{ARGUS}">{p(m)}</span><span class="mono" style="font-size:34px;font-weight:600;color:var(--t2)">{p(g)}</span><span class="mono" style="font-size:22px;color:var(--t2)">+{z(100 * (m - g), 1)} {t("Prozentpunkte", "percentage points")}</span></div>
    <div class="fuss">* {t("Enthält einen nachgewiesenen Shortcut-Anteil, siehe Nachprüfung. Negatives Δm bedeutet heller.", "Contains a verified shortcut component, see follow-up. Negative Δm means brighter.")}</div></div>""", 0


def referenz() -> tuple[str, int]:
    r = D.roc_staubscheiben()
    cv = D.lies("docs/gestaltung/seltenheit.json")["CV"]
    g = 400
    punkte = " ".join(f"{60 + g * f:.1f},{20 + g * (1 - w):.1f}" for f, w in zip(r["fpr"], r["tpr"]))
    gitter = "".join(f'<line x1="{60 + g * k / 4}" x2="{60 + g * k / 4}" y1="20" y2="{20 + g}" stroke="{GITTER}"/><line x1="60" x2="{60 + g}" y1="{20 + g * k / 4}" y2="{20 + g * k / 4}" stroke="{GITTER}"/>'
                     f'<text x="{60 + g * k / 4}" y="{g + 46}" text-anchor="middle" class="m">{z(k / 4, 2)}</text><text x="50" y="{26 + g * (1 - k / 4)}" text-anchor="end" class="m">{z(k / 4, 2)}</text>' for k in range(5))
    x0, skala = 40, 520 / 0.22
    ort = lambda w: x0 + (w - 0.8) * skala  # noqa: E731
    wald = "".join(f'<line x1="{ort(k)}" x2="{ort(k)}" y1="40" y2="340" stroke="{GITTER}"/><text x="{ort(k)}" y="366" text-anchor="middle" class="m">{z(k, 2)}</text>' for k in (0.8, 0.85, 0.9, 0.95, 1.0))
    for y, titel, art, w, grenze in ((70, t("Staubscheiben", "Debris discs"), f"{r['anzahl']} · Cotten &amp; Song 2016", r, 0.95), (220, t("Kataklysmische Veränderliche", "Cataclysmic variables"), f"{cv['anzahl']} · Gaia DR4", cv, 0.90)):
        wald += (f'<text x="{x0}" y="{y}" class="w" style="font-weight:500;font-size:21px">{titel}</text><text x="{x0 + 520 + 2}" y="{y}" class="m" text-anchor="end">n = {art}</text>'
                 f'<line x1="{ort(grenze)}" x2="{ort(grenze)}" y1="{y + 18}" y2="{y + 72}" stroke="#f2a93b" stroke-width="2" stroke-dasharray="5 4"/>'
                 f'<line x1="{ort(w["von"])}" x2="{ort(w["bis"])}" y1="{y + 45}" y2="{y + 45}" stroke="{ARGUS}" stroke-width="4"/><circle cx="{ort(w["roc"])}" cy="{y + 45}" r="9" fill="{ARGUS}" stroke="#07080a" stroke-width="2"/>'
                 f'<text x="{ort(w["roc"])}" y="{y + 92}" text-anchor="middle" class="m w" style="font-size:20px">{z(w["roc"], 3)}</text>')
    return f"""<div class="blatt"><div class="kopf"><h2>{t("Reale Referenzobjekte", "Real reference objects")}</h2></div>
    <p class="unter">{t("Ordnet Argus bekannte Objekte vor Vergleichssterne ein? ROC-AUC 0,5 entspricht Zufall, 1 perfekter Trennung.", "Does Argus rank known objects ahead of reference stars? ROC-AUC 0.5 is chance, 1 is perfect separation.")}</p>
    <div style="display:flex;gap:60px"><div><div class="ob" style="margin-bottom:10px">{t("ROC-Kurve · Staubscheiben", "ROC curve · debris discs")}</div><svg width="500" height="500">{gitter}<line x1="60" y1="{20 + g}" x2="{60 + g}" y2="20" stroke="#3a4350" stroke-dasharray="5 5"/>
      <polyline points="{punkte}" fill="none" stroke="{ARGUS}" stroke-width="3.5" stroke-linejoin="round"/><text x="{60 + g - 14}" y="{g - 16}" text-anchor="end" class="w" style="font-size:24px;font-weight:600">AUC = {z(r["roc"], 3)}</text>
      <text x="{60 + g / 2}" y="{g + 82}" text-anchor="middle">False Positive Rate ({t("Vergleichssterne", "reference stars")}, n = {z(r["kontrollsterne"])})</text><text transform="translate(-2 {20 + g / 2}) rotate(-90)" text-anchor="middle">True Positive Rate</text></svg></div>
    <div style="flex:1"><div class="ob" style="margin-bottom:10px">{t("ROC-AUC mit 95-%-Bereich", "ROC-AUC with 95 % interval")}</div><svg width="600" height="400">{wald}</svg>
      <p style="color:var(--t2);font-size:19px;margin-top:6px"><span style="color:#f2a93b">┆</span> {t("vorab festgelegte Mindestgrenze", "minimum fixed in advance")}</p></div></div>
    <div class="fuss">{t("Staubscheiben: nur Objekte, bei denen auch der klassische Detektor einen WISE-Überschuss misst (47 von 98). Veränderliche: Out-of-Fold-Urteile.", "Debris discs: only objects for which the classical detector also measures a WISE excess (47 of 98). Variables: out-of-fold verdicts.")}</div></div>""", 0


def shortcut() -> tuple[str, int]:
    n = D.zahlen()["nach"]["aufgaben"]
    def tafel(x: int, titel: str, werte: list) -> str:
        aus = f'<text x="{x}" y="20" class="titel">{titel}</text>'
        for i, (text, vorher, nachher) in enumerate(werte):
            y = 70 + 62 * i
            s = lambda w: x + 92 + w * 3.9  # noqa: E731
            aus += (f'<text x="{x + 76}" y="{y + 6}" text-anchor="end" class="m">{text}</text><line x1="{s(0)}" x2="{s(100)}" y1="{y}" y2="{y}" stroke="{GITTER}" stroke-width="2"/>'
                    f'<line x1="{s(nachher)}" x2="{s(vorher)}" y1="{y}" y2="{y}" stroke="#4a5462" stroke-width="5"/><circle cx="{s(vorher)}" cy="{y}" r="9" fill="{NEUTRAL}" stroke="#07080a" stroke-width="2"/><circle cx="{s(nachher)}" cy="{y}" r="9" fill="{ARGUS}" stroke="#07080a" stroke-width="2"/>'
                    f'<text x="{s(vorher) + (16 if vorher < 88 else 8)}" y="{y - 15 if vorher - nachher < 14 else y + 6}" class="m">{z(vorher, 1)}</text><text x="{s(nachher) - 16}" y="{y + 6}" text-anchor="end" class="m w">{z(nachher, 1)}</text>')
        return aus
    stufen = [(f"+{z(float(k), 1)} mag", n[f"dunkel_{k}"]) for k in ("0.2", "0.5", "1.0")]
    return f"""<div class="blatt"><div class="kopf"><h2>{t("Nachprüfung: Shortcut Learning bei der Abschwächung", "Follow-up: shortcut learning in the dimming task")}</h2></div>
    <p class="unter">{t("Im Benchmark behielten abgeschwächte Sterne ihre ursprüngliche Messschärfe. Argus kann daraus auf Entfernung und Leuchtkraft schließen. Mit der Messschärfe entsprechend schwächerer Sterne sinkt der Recall.", "In the benchmark, dimmed stars kept their original measurement precision. Argus can infer distance and luminosity from it. With the precision of correspondingly fainter stars, recall drops.")}</p>
    <div class="legende" style="margin-bottom:26px"><span><i style="background:{NEUTRAL};border-radius:50%"></i>{t("ursprüngliche Messschärfe", "original precision")}</span><span><i style="background:{ARGUS};border-radius:50%"></i>{t("angepasste Messschärfe", "adjusted precision")}</span></div>
    <svg width="1184" height="218">{tafel(0, t("Recall (%), alle vier Fragen", "Recall (%), all four questions"), [(a, w["schaerfe"]["vorher"], w["schaerfe"]["treffer"]) for a, w in stufen])}{tafel(620, t("Recall (%), nur Frage „Licht“", "Recall (%), question “light” only"), [(a, w["schaerfe_nur_licht"]["vorher"], w["schaerfe_nur_licht"]["treffer"]) for a, w in stufen])}</svg>
    <div class="fuss">{t(f"Development-Sterne, 20{chr(8239)}000 je Stufe, ein Modellpaar. Getrennt von der Final Holdout Evaluation und nicht mit ihr verrechnet.", "Development stars, 20,000 per step, one model pair. Separate from the final holdout evaluation and not merged with it.")}</div></div>""", 0


def latent_space() -> tuple[str, int]:
    tafeln = ""
    for art, titel, (stufen, farben), einheit in (("teff", t("Effektive Temperatur", "Effective temperature"), D.TEMPERATUR, "K"), ("mh", t("Metallgehalt [M/H]", "Metallicity [M/H]"), D.METALL, "dex")):
        bild, info = D.latent_bild((1100, 945), art)
        verlauf = ",".join(f"rgb{f} {100 * (s - stufen[0]) / (stufen[-1] - stufen[0]):.0f}%" for s, f in zip(stufen, farben))
        rand = [(z(s, 0 if art == "teff" else 1) if s >= 0 else "−" + z(-s, 1)) + f" {einheit}" for s in (stufen[0], stufen[-1])]
        tafeln += (f'<div><div style="font-weight:600;font-size:22px;margin-bottom:10px">{titel}</div><div class="karte"><img src="{bild}" style="width:100%;display:block"></div>'
                   f'<div style="display:flex;align-items:center;gap:12px;margin-top:12px"><span class="mono" style="font-size:17px;color:var(--t2)">≤ {rand[0]}</span><div style="height:12px;flex:1;background:linear-gradient(90deg,{verlauf})"></div><span class="mono" style="font-size:17px;color:var(--t2)">≥ {rand[1]}</span></div></div>')
    return f"""<div class="blatt"><div class="kopf"><h2>Latent Stellar Representation</h2><span class="ob" style="color:var(--argus)">Argus 1.0</span></div>
    <p class="unter">{t("Die zwei stärksten Hauptrichtungen der 32-dimensionalen Embeddings für Sterne, die kein Modell gesehen hat. Temperatur und Metallgehalt stammen aus Gaia DR4 und wurden nur zum Einfärben benutzt.", "The two strongest principal directions of the 32-dimensional embeddings for stars no model has seen. Temperature and metallicity come from Gaia DR4 and were used only for colouring.")}</p>
    <div style="display:grid;grid-template-columns:1fr 1fr;gap:32px">{tafeln}</div>
    <div class="fuss">{z(info["sterne"])} {t("Sterne der Final Holdout Evaluation mit beiden Werten. Deckkraft: Sterndichte.", "stars of the final holdout evaluation with both values. Opacity: star density.")}</div></div>""", 0


def hr_diagramm() -> tuple[str, int]:
    s, bereich, b, h = D.sterne(), ((-0.7, 5.2), (-4.5, 17.5)), 1104, 640
    sel = s["selten"].astype(bool)
    px = lambda x: 70 + (x + 0.7) / 5.9 * b  # noqa: E731
    py = lambda y: 10 + (y + 4.5) / 22 * h  # noqa: E731
    punkte = "".join(f'<circle cx="{px(x):.1f}" cy="{py(y):.1f}" r="3.6" fill="none" stroke="#f2a93b" stroke-width="1.8"/>' for x, y in zip(s["bp_rp"][sel], s["abs_g"][sel]) if -0.7 < x < 5.2 and -4.5 < y < 17.5)
    achsen = "".join(f'<text x="{px(k)}" y="{h + 38}" text-anchor="middle" class="m">{k}</text>' for k in range(6)) + "".join(f'<text x="56" y="{py(k) + 6}" text-anchor="end" class="m">{k}</text>' for k in (0, 5, 10, 15))
    namen = "".join(f'<text x="{px(x)}" y="{py(y)}" class="w" style="font-size:21px;font-weight:600;paint-order:stroke;stroke:#0a0c10;stroke-width:7px">{n}</text>' for x, y, n in ((1.7, 1.2, t("Roter Riesenast", "Red giant branch")), (3.3, 7.2, t("Hauptreihe", "Main sequence")), (0.62, 16.75, t("Weiße Zwerge", "White dwarfs"))))
    return f"""<div class="blatt"><div class="kopf"><h2>{t("Farben-Helligkeits-Diagramm der Sonnenumgebung", "Colour–magnitude diagram of the solar neighbourhood")}</h2><div class="legende"><span><i style="border:2px solid #f2a93b;border-radius:50%"></i>HR-Diagram Outliers ({z(int(sel.sum()))})</span></div></div>
    <p class="unter">{z(len(sel))} {t("Sterne aus Gaia DR4 bis 250 pc. Sternfarbe nach BP−RP, Helligkeit nach Sterndichte.", "stars from Gaia DR4 within 250 pc. Star colour from BP−RP, brightness from star density.")}</p>
    <svg width="1184" height="{h + 76}"><rect x="70" y="10" width="{b}" height="{h}" fill="#0a0c10" stroke="{GITTER}"/><image href="{D.hr_bild(bereich, (1656, 960))}" x="70" y="10" width="{b}" height="{h}" preserveAspectRatio="none"/>{punkte}{achsen}{namen}
    <text x="{70 + b / 2}" y="{h + 70}" text-anchor="middle">BP − RP (mag)</text><text transform="translate(14 {10 + h / 2}) rotate(-90)" text-anchor="middle">{t("absolute Helligkeit", "absolute magnitude")} M<tspan dy="5" font-size="14">G</tspan><tspan dy="-5"> (mag)</tspan></text></svg></div>""", 0


def empfindlichkeit() -> tuple[str, int]:
    v, q = D.zahlen()["validierung"], 1.959964
    tafeln = (("schnelllaeufer", "High-Velocity Stars", t("transversales Δv (km/s)", "transverse Δv (km/s)")), ("unsichtbare_begleiter", "Astrometric Companions", "RUWE"), ("infrarot", "Infrared Excess", t("Überschuss in W3, W4 (mag)", "excess in W3, W4 (mag)")), ("hr_sonderlinge", "HR-Diagram Outliers", t("Abschwächung (mag)", "dimming (mag)")))
    b, h, aus = 238, 250, ""
    for i, (art, titel, achse) in enumerate(tafeln):
        x, w, n = (np.array([s[k] for s in v["arten"][art]["stufen"]], float) for k in ("staerke", "quote", "eingeschleust"))
        mitte, halb = (w + q**2 / (2 * n)) / (1 + q**2 / n), q * np.sqrt(w * (1 - w) / n + q**2 / (4 * n**2)) / (1 + q**2 / n)
        x0 = 52 + i * 290
        px, py = x0 + 10 + (x - x[0]) / (x[-1] - x[0]) * (b - 20), lambda a: 40 + h * (1 - a)
        band = " ".join(f"{a:.1f},{py(c):.1f}" for a, c in [*zip(px, mitte + halb), *zip(px[::-1], (mitte - halb)[::-1])])
        aus += f'<text x="{x0}" y="16" class="w" style="font-weight:600;font-size:21px">{titel}</text>'
        aus += "".join(f'<line x1="{x0}" x2="{x0 + b}" y1="{py(k)}" y2="{py(k)}" stroke="{GITTER}"/>' + (f'<text x="{x0 - 10}" y="{py(k) + 6}" text-anchor="end" class="m">{int(100 * k)}</text>' if i == 0 else "") for k in (0, 0.25, 0.5, 0.75, 1))
        aus += f'<polygon points="{band}" fill="{CYAN}" opacity=".22"/><polyline points="{" ".join(f"{a:.1f},{py(c):.1f}" for a, c in zip(px, w))}" fill="none" stroke="{CYAN}" stroke-width="3"/>' + "".join(f'<circle cx="{a:.1f}" cy="{py(c):.1f}" r="6" fill="{CYAN}" stroke="#07080a" stroke-width="2"/>' for a, c in zip(px, w))
        for k in {"schnelllaeufer": (50, 200, 300, 400), "unsichtbare_begleiter": (1.2, 1.6, 2, 3), "infrarot": (0.1, 0.5, 1, 1.5), "hr_sonderlinge": (0.5, 1, 2, 3)}[art]:
            aus += f'<text x="{np.interp(k, x, px):.1f}" y="{h + 68}" text-anchor="middle" class="m">{z(k, 0 if k > 10 else 1)}</text>'
        aus += f'<text x="{x0 + b / 2}" y="{h + 98}" text-anchor="middle">{achse}</text>'
    return f"""<div class="blatt"><div class="kopf"><h2>{t("Injection-Recovery der vier Detektoren", "Injection–recovery of the four detectors")}</h2></div>
    <p class="unter">{t("Recall (%) für künstliche Signale in", "Recall (%) for synthetic signals in")} {z(v["sterne"])} {t("echten Sternen,", "real stars,")} {z(v["anzahl_je_stufe"])} {t("je Punkt. Band: 95-%-Bereich (Wilson).", "per point. Band: 95 % interval (Wilson).")}</p>
    <svg width="1184" height="{h + 108}">{aus}</svg></div>""", 0


BILDER = {"banner": banner, "highlights": highlights, "argus_banner": argus_banner, "argus_architektur": argus_architektur, "plattform": plattform, "benchmark": benchmark, "referenzobjekte": referenz, "shortcut": shortcut,
          "latent_space": latent_space, "hr_diagramm": hr_diagramm, "empfindlichkeit": empfindlichkeit}


def aufnahme(inhalt: str, ziel: Path) -> None:
    """Seite in doppelter Auflösung aufnehmen und auf den Inhalt zuschneiden."""
    with tempfile.TemporaryDirectory() as ordner:
        seite, bild = Path(ordner) / "seite.html", Path(ordner) / "bild.png"
        seite.write_text(f'<!doctype html><html lang="{"de" if DE else "en"}"><meta charset="utf-8"><link rel="stylesheet" href="{html.escape(SCHRIFT)}"><style>{(ORT / "stil.css").read_text(encoding="utf-8")}\nhtml{{background:#010203}}</style><body>{inhalt}</body></html>', encoding="utf-8")
        subprocess.run([str(CHROME), "--headless=new", "--hide-scrollbars", "--force-device-scale-factor=2", "--window-size=1280,1400", "--virtual-time-budget=8000", f"--user-data-dir={ordner}/profil", f"--screenshot={bild}", seite.as_uri()],
                       check=True, capture_output=True, timeout=120)
        a = Image.open(bild).convert("RGB")
        zeilen = np.flatnonzero((np.asarray(a)[:, :8] != (1, 2, 3)).any(axis=(1, 2)))             # unterhalb des Inhalts liegt nur die Hintergrundfarbe der Seite
        a.crop((0, 0, 2560, int(zeilen[-1]) + 1)).resize((1920, round((int(zeilen[-1]) + 1) * 0.75)), Image.Resampling.LANCZOS).save(ziel, quality=90, method=6)
    print(ziel.name, Image.open(ziel).size, f"{ziel.stat().st_size / 1000:.0f} kB", flush=True)


if __name__ == "__main__":
    for DE in (True, False):
        for name in sys.argv[1:] or BILDER:
            aufnahme(BILDER[name]()[0], ZIEL / f"{name}{'' if DE else '_en'}.webp")
