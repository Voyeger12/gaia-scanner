"""Erstellt Diagramme, CSV-Dateien und einen lesbaren Bericht (Markdown)."""

from __future__ import annotations

import json
import logging
from datetime import datetime
from pathlib import Path

import matplotlib

matplotlib.use("Agg")  # ohne Bildschirm zeichnen (funktioniert auch auf Servern)
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from . import datenlage
from .dateien import schreibe_text
from .detektoren import wise_band_sauber

log = logging.getLogger(__name__)

FARBEN = {
    "infrarot_ueberschuss": "#d62728",
    "unsichtbare_begleiter": "#1f77b4",
    "schnelllaeufer": "#2ca02c",
    "hr_sonderlinge": "#ff7f0e",
}
TITEL = {
    "infrarot_ueberschuss": "Infrarot-Überschuss (Dyson-Sphären-Suche)",
    "unsichtbare_begleiter": "Unsichtbare Begleiter (hoher RUWE)",
    "schnelllaeufer": "Schnellläufer",
    "hr_sonderlinge": "Sonderlinge im HR-Diagramm",
}
ERKLAERUNG = {
    "infrarot_ueberschuss": (
        "Diese Sterne strahlen bei 12/22 µm deutlich mehr als vergleichbare Sterne. "
        "Genau so würde Abwärme einer Dyson-Sphäre aussehen. Häufigste echte Ursachen: "
        "Staub- oder Trümmerscheiben, junge Sterne, eine Hintergrundgalaxie im selben "
        "WISE-Bildpunkt (WISE ist sehr unscharf, ~6–12″)."),
    "unsichtbare_begleiter": (
        "Die Position dieser Sterne 'wackelt'. Meist steckt ein Doppelstern, ein Brauner "
        "Zwerg oder ein großer Planet dahinter. So wurden auch die ruhenden Schwarzen "
        "Löcher Gaia BH1–BH3 entdeckt."),
    "schnelllaeufer": (
        "Ungewöhnlich schnell quer zur Sichtlinie. Meist alte Sterne aus dem Halo der "
        "Milchstraße oder durch eine Supernova aus einem Doppelsystem geschleuderte Sterne."),
    "hr_sonderlinge": (
        "Für ihre Farbe viel zu hell oder zu lichtschwach. 'Zu lichtschwach' passt zu "
        "metallarmen Unterzwergen – aber auch zu einem teilweise verdeckten Stern. "
        "'Zu hell' sind oft unaufgelöste Doppelsterne oder Riesen."),
}


# ------------------------------------------------------------------ Diagramme
def _hr_diagramm(df, ergebnisse, pfad):
    fig, ax = plt.subplots(figsize=(7, 8))
    ax.scatter(df["bp_rp"], df["abs_g"], s=1, c="0.75", label="alle Sterne", rasterized=True)
    ir = ergebnisse.get("infrarot_ueberschuss", pd.DataFrame())
    if not ir.empty:
        ax.scatter(ir["bp_rp"], ir["abs_g"], s=18, c=FARBEN["infrarot_ueberschuss"],
                   label=TITEL["infrarot_ueberschuss"], edgecolors="k", linewidths=0.3, zorder=3)
    hr = ergebnisse.get("hr_sonderlinge", pd.DataFrame())
    if not hr.empty:  # als offene Ringe, damit überlappende Treffer sichtbar bleiben
        ax.scatter(hr["bp_rp"], hr["abs_g"], s=90, facecolors="none",
                   edgecolors=FARBEN["hr_sonderlinge"], linewidths=1.5,
                   label=TITEL["hr_sonderlinge"], zorder=4)
    ax.invert_yaxis()  # Konvention: hell oben
    ax.set_xlabel("Farbe BP−RP  (blau ← → rot)")
    ax.set_ylabel("absolute Helligkeit M_G  (hell oben)")
    ax.set_title("Hertzsprung-Russell-Diagramm der Sonnenumgebung")
    ax.legend(loc="lower left", fontsize=8)
    fig.tight_layout()
    fig.savefig(pfad, dpi=130)
    plt.close(fig)


def _himmelskarte(df, ergebnisse, pfad):
    def zu_rad(l, b):
        l = np.radians(np.asarray(l, float))
        l = np.where(l > np.pi, l - 2 * np.pi, l)  # 0..360 -> -180..180
        return -l, np.radians(np.asarray(b, float))  # l wächst nach links (Konvention)

    fig = plt.figure(figsize=(11, 6))
    ax = fig.add_subplot(111, projection="aitoff")
    x, y = zu_rad(df["l"], df["b"])
    sc = ax.scatter(x, y, s=0.5, c=df["distanz_pc"], cmap="viridis", alpha=0.5, rasterized=True)
    for name, t in ergebnisse.items():
        # RUWE-Treffer sind sehr zahlreich und würden die Karte zudecken
        if name != "unsichtbare_begleiter" and not t.empty:
            xx, yy = zu_rad(t["l"], t["b"])
            ax.scatter(xx, yy, s=10, c=FARBEN[name], label=TITEL[name])
    ax.grid(True, alpha=0.3)
    ax.set_title("Himmelskarte (galaktische Koordinaten, Mitte = Milchstraßenzentrum)", pad=20)
    fig.colorbar(sc, ax=ax, orientation="horizontal", fraction=0.04, pad=0.08, label="Entfernung [pc]")
    ax.legend(loc="lower right", fontsize=7, bbox_to_anchor=(1.05, -0.05))
    fig.savefig(pfad, dpi=130, bbox_inches="tight")
    plt.close(fig)


def _infrarot_diagramm(df, ergebnisse, pfad, erlaubte_qualitaet):
    # Nur Sterne mit sauberer W1- UND W3-Messung zeigen (sonst viel Rauschen)
    sauber = (wise_band_sauber(df, "w1", erlaubte_qualitaet)
              & wise_band_sauber(df, "w3", erlaubte_qualitaet))
    d = df[sauber]
    fig, ax = plt.subplots(figsize=(8, 5))
    ax.scatter(d["bp_rp"], d["w1mpro"] - d["w3mpro"], s=1, c="0.75",
               label=f"Sterne mit sauberer W1/W3-Messung ({len(d)})", rasterized=True)
    t = ergebnisse.get("infrarot_ueberschuss", pd.DataFrame())
    if not t.empty:
        ax.scatter(t["bp_rp"], t["w1_w3"], s=25, c=FARBEN["infrarot_ueberschuss"],
                   edgecolors="k", linewidths=0.3, label="Infrarot-Überschuss")
    ax.set_xlabel("Farbe BP−RP")
    ax.set_ylabel("W1 − W3  (höher = mehr Wärmestrahlung)")
    ax.set_title("Suche nach Abwärme im mittleren Infrarot")
    ax.set_ylim(-1, 5)
    ax.legend(fontsize=8)
    fig.tight_layout()
    fig.savefig(pfad, dpi=130)
    plt.close(fig)


def _dichte_karte(richtungen, pfad):
    tabelle = richtungen.pivot(index="b_band", columns="l_sektor", values="poisson_z")
    fig, ax = plt.subplots(figsize=(9, 3.8))
    grenze = max(3.0, float(np.nanmax(np.abs(tabelle.values))))
    bild = ax.imshow(tabelle.values, origin="lower", cmap="RdBu_r", vmin=-grenze, vmax=grenze,
                     aspect="auto")
    l_beschriftung = richtungen.drop_duplicates("l_sektor").sort_values("l_sektor")
    b_beschriftung = richtungen.drop_duplicates("b_band").sort_values("b_band")
    ax.set_xticks(range(len(l_beschriftung)))
    ax.set_xticklabels([f"{a:.0f}–{e:.0f}°" for a, e in
                        zip(l_beschriftung["l_von_grad"], l_beschriftung["l_bis_grad"], strict=True)], fontsize=8)
    ax.set_yticks(range(len(b_beschriftung)))
    ax.set_yticklabels([f"b {a:.0f}…{e:.0f}°" for a, e in
                        zip(b_beschriftung["b_von_grad"], b_beschriftung["b_bis_grad"], strict=True)], fontsize=8)
    for (i, j), wert in np.ndenumerate(tabelle.values):
        if np.isfinite(wert):
            ax.text(j, i, f"{wert:+.1f}", ha="center", va="center", fontsize=8,
                    color="white" if abs(wert) > 0.6 * grenze else "black")
    ax.set_xlabel("galaktische Länge l")
    ax.set_title("Sterndichte je Sektor: Abweichung von der Erwartung (σ)")
    fig.colorbar(bild, ax=ax, label="Poisson-z")
    fig.tight_layout()
    fig.savefig(pfad, dpi=130)
    plt.close(fig)


# ------------------------------------------------------------------ Bericht
def _markdown_tabelle(df: pd.DataFrame, max_zeilen: int = 10) -> str:
    if df.empty:
        return "_Keine Treffer._\n"
    kurz = df.head(max_zeilen).copy()
    for spalte in kurz.select_dtypes("float").columns:
        kurz[spalte] = kurz[spalte].map(lambda v: "" if pd.isna(v) else f"{v:.2f}")
    kopf = "| " + " | ".join(kurz.columns) + " |\n"
    trenner = "|" + "---|" * len(kurz.columns) + "\n"
    zeilen = "".join("| " + " | ".join(str(v) for v in zeile) + " |\n"
                     for zeile in kurz.itertuples(index=False))
    rest = f"\n_… und {len(df) - max_zeilen} weitere (siehe CSV)._\n" if len(df) > max_zeilen else ""
    return kopf + trenner + zeilen + rest


def erstelle_bericht(df, ergebnisse, mehrfach, dichte, richtungen, konfig, ist_demo, abfrage_meta: dict | None = None) -> Path:
    ordner = Path(konfig["ausgabe"]["ordner"])
    ordner.mkdir(parents=True, exist_ok=True)

    # CSV-Dateien
    ausgefallen = {n: t.attrs["fehler"] for n, t in ergebnisse.items() if t.attrs.get("fehler")}
    lage = datenlage.feststellen(datenlage.aus_detektoren(ausgefallen))
    for name, tabelle in ergebnisse.items():
        if name in ausgefallen:           # keine leere Tabelle, die nach „nichts gefunden“ aussieht, und keine alte vom letzten Lauf
            (ordner / f"{name}.csv").unlink(missing_ok=True)
        else:
            tabelle.to_csv(ordner / f"{name}.csv", index=False)
    schreibe_text(json.dumps(lage, indent=2, ensure_ascii=False), ordner / "datenlage.json")
    mehrfach.to_csv(ordner / "mehrfach_auffaellige.csv", index=False)
    dichte.to_csv(ordner / "sektor_dichte.csv", index=False)

    # Diagramme – jedes einzeln abgesichert
    diagramme = {
        "hr_diagramm.png": lambda p: _hr_diagramm(df, ergebnisse, p),
        "himmelskarte.png": lambda p: _himmelskarte(df, ergebnisse, p),
        "infrarot.png": lambda p: _infrarot_diagramm(
            df, ergebnisse, p, konfig["infrarot"]["erlaubte_qualitaet"]),
        "sektor_dichte.png": lambda p: _dichte_karte(richtungen, p),
    }
    erstellt = []
    for datei, zeichne in diagramme.items():
        try:
            zeichne(ordner / datei)
            erstellt.append(datei)
        except Exception:
            log.exception("Diagramm %s konnte nicht erstellt werden.", datei)

    # Markdown-Bericht
    z = []
    z.append("# Gaia-Scanner – Bericht\n")
    z.append(f"Erstellt: {datetime.now().astimezone():%d.%m.%Y %H:%M}  \n")
    if ist_demo:
        z.append("\n> ⚠️ **DEMO-MODUS: Diese Daten sind künstlich erzeugt, nicht echt!** "
                 "Für echte Gaia-Daten das Programm ohne `--demo` starten.\n")
    z.append(f"\n**{datenlage.TITEL[lage['zustand']]['de']}**" + (":\n\n" + "".join(f"- {g['text']['de']} {g['auswirkung']['de']}\n" for g in lage["gruende"]) if lage["gruende"] else "  \n"))
    z.append(f"\nDatenquelle: `{konfig['abfrage']['gaia_tabelle']}` + AllWISE  \n")
    z.append(f"Suchradius: {konfig['abfrage']['max_distanz_pc']} pc "
             f"(≈ {konfig['abfrage']['max_distanz_pc'] * 3.26:.0f} Lichtjahre)  \n")
    z.append(f"Untersuchte Sterne: **{len(df):,}**".replace(",", ".") + "  \n")
    z.append(f"davon mit WISE-Infrarotdaten: {df['w1mpro'].notna().sum():,}".replace(",", ".") + "\n")
    # Herkunft: Code-Stand, Fingerabdruck der Einstellungen, Abfrage – damit das Ergebnis nachvollziehbar bleibt
    from .herkunft import herkunft
    h = herkunft(konfig, {"sterne": int(len(df))})
    z.append("\n<details><summary>Herkunft dieses Berichts</summary>\n\n")
    z.append(f"- Code-Stand: `{h['code']['commit']}`"
             + (" (mit ungespeicherten Änderungen)" if h["code"].get("ungespeicherte_aenderungen") else "") + "  \n")
    z.append(f"- Einstellungen (Fingerabdruck): `{h['einstellungen']}`  \n")
    if abfrage_meta:
        z.append(f"- Archiv-Abfrage vom {abfrage_meta.get('abgefragt_am', '?')}"
                 + (" (aus dem Zwischenspeicher)" if abfrage_meta.get("aus_cache") else "") + ":\n\n")
        z.append(f"```sql\n{str(abfrage_meta.get('adql', '')).strip()}\n```\n")
    z.append("\n</details>\n")

    z.append("\n## Zusammenfassung\n\n| Suche | Treffer |\n|---|---|\n")
    for name, tabelle in ergebnisse.items():
        z.append(f"| {TITEL[name]} | {'**ausgefallen**' if name in ausgefallen else len(tabelle)} |\n")
    z.append(f"| **Von mehreren Suchen gemeldet** | **{len(mehrfach)}** |\n")

    ir = ergebnisse.get("infrarot_ueberschuss", pd.DataFrame())
    if not ir.empty:
        hs = int(ir["auf_hauptreihe"].sum())
        z.append(f"\nVon den Infrarot-Treffern sind **{hs}** normale Hauptreihensterne – "
                 "das ist die Gruppe, auf die sich Dyson-Sphären-Suchen konzentrieren.\n")

    z.append("\n## Sterndichte nach Richtung\n\n")
    if "sektor_dichte.png" in erstellt:
        z.append("![Sektor-Dichte](sektor_dichte.png)\n\n")
    auffaellig = richtungen[richtungen["poisson_z"].abs() > 3].sort_values(
        "poisson_z", key=np.abs, ascending=False)
    z.append("Sektoren mit |z| > 3 (deutlich mehr/weniger Sterne als erwartet):\n\n")
    z.append(_markdown_tabelle(auffaellig[["l_von_grad", "l_bis_grad", "b_von_grad", "b_bis_grad",
                                           "anzahl", "erwartet", "poisson_z"]]))
    z.append("\nDetailansicht nach Entfernungsschale (|z| > 3) – hier fallen kompakte "
             "Gruppen stärker auf, weil sie nicht über alle Entfernungen verdünnt werden:\n\n")
    detail = dichte[dichte["poisson_z"].abs() > 3].sort_values(
        "poisson_z", key=np.abs, ascending=False)
    z.append(_markdown_tabelle(detail[["l_von_grad", "l_bis_grad", "b_von_grad", "b_bis_grad",
                                       "r_von_pc", "r_bis_pc", "anzahl", "erwartet", "poisson_z"]]))
    z.append("\nÜberdichten sind meist Sternhaufen oder Bewegungsgruppen (z. B. die Hyaden "
             "in ~47 pc Entfernung).\n")

    for name, tabelle in ergebnisse.items():
        z.append(f"\n## {TITEL[name]}\n\n{ERKLAERUNG[name]}\n\n")
        z.append("_Dieser Detektor ist ausgefallen; es gibt kein Ergebnis._\n" if name in ausgefallen else _markdown_tabelle(tabelle))

    z.append("\n## Mehrfach auffällige Sterne\n\n"
             "Diese Sterne wurden von mindestens zwei Suchen gemeldet – hier lohnt sich "
             "ein genauerer Blick (z. B. `source_id` in SIMBAD oder ESASky eingeben).\n\n")
    z.append(_markdown_tabelle(mehrfach, max_zeilen=20))

    z.append("\n## Diagramme\n\n")
    z += [f"![{datei}]({datei})\n\n" for datei in erstellt if datei != "sektor_dichte.png"]

    z.append("\n## Einordnung\n\nEin Treffer bedeutet *statistisch ungewöhnlich*, nicht "
             "*unerklärlich*. Auch die Profis (Project Hephaistos, 2024) fanden unter ~5 Mio. "
             "Sternen nur 7 Dyson-Kandidaten – und für mehrere davon wurden später "
             "Hintergrundgalaxien als natürliche Ursache vorgeschlagen. Der nächste Schritt wäre immer: Kandidat in "
             "anderen Katalogen und Bildern prüfen.\n")

    pfad = ordner / "bericht.md"
    pfad.write_text("".join(z), encoding="utf-8")
    return pfad
