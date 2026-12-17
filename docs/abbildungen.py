"""Zeichnet die Messdiagramme der README aus Katalog und Prüfberichten (python docs/abbildungen.py).

hr_diagramm       daten/katalog_dr4 (alle Sterne bis 250 pc) und flags.parquet
empfindlichkeit   daten/validierung.json (python -m scanner.validierung --karte)
argus_pruefung    daten/argus1/schluss/bericht.json und baeume.json (einmalige Schlussprüfung)
"""

import json
from pathlib import Path

import duckdb
import matplotlib
import numpy as np

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.colors import LinearSegmentedColormap, LogNorm  # noqa: E402

ZIEL = Path(__file__).parent / "bilder"
GRUND, TEXT, LEISE, GITTER = "#0b0e14", "#e8eaf0", "#9aa3b5", "#1e2533"
Z = 1.959964                 # 95-%-Bereich
BLAU, ORANGE = "#3987e5", "#d95926"
plt.rcParams.update({"figure.facecolor": GRUND, "axes.facecolor": GRUND, "savefig.facecolor": GRUND, "text.color": TEXT, "axes.labelcolor": LEISE, "xtick.color": LEISE, "ytick.color": LEISE,
                     "axes.edgecolor": GITTER, "axes.spines.top": False, "axes.spines.right": False, "font.size": 13, "axes.titlesize": 14, "axes.titleweight": "bold", "axes.titlelocation": "left"})


def zahl(n: int, sprache: str) -> str:
    return f"{n:,}".replace(",", " " if sprache == "de" else ",")


def speichern(fig, name: str, sprache: str) -> None:
    ziel = ZIEL / f"{name}{'' if sprache == 'de' else '_en'}.webp"
    if sprache == "de":
        fig.canvas.draw()
        for ax in fig.axes:
            for achse in (ax.xaxis, ax.yaxis):
                if achse.get_scale() == "linear" and any("." in t.get_text() for t in achse.get_ticklabels()):
                    achse.set_major_formatter(lambda w, _: f"{w:.1f}".replace(".", ",").replace("-", "\u2212"))
    fig.savefig(ziel, dpi=100, pil_kwargs={"quality": 88, "method": 6})
    plt.close(fig)
    print(ziel.name, ziel.stat().st_size)


def hr_diagramm(sprache: str) -> None:
    de = sprache == "de"
    d = duckdb.sql("""select k.bp_rp, k.abs_g, (f.flags & 8) > 0 as selten from read_parquet('daten/katalog_dr4/nah/*.parquet', union_by_name = true) k
                      left join 'daten/katalog_dr4/flags.parquet' f using (source_id) where k.bp_rp is not null and k.abs_g is not null""").fetchnumpy()
    farbe, hell, selten = (np.ma.filled(d[s], 0) for s in ("bp_rp", "abs_g", "selten"))
    selten = selten.astype(bool)
    fig, ax = plt.subplots(figsize=(16, 9.4), layout="constrained")
    rampe = LinearSegmentedColormap.from_list("blau", ["#12233d", "#1c5cab", "#3987e5", "#86b6ef", "#e8f1fc"])
    bild = ax.hist2d(farbe, hell, bins=[700, 500], range=[[-0.7, 5.2], [-4.5, 18]], cmap=rampe, norm=LogNorm(), rasterized=True)[3]
    ax.scatter(farbe[selten], hell[selten], s=26, facecolor=ORANGE, edgecolor=GRUND, linewidth=0.8,
               label=f"{'HR-Sonderlinge' if de else 'HR outliers'} ({zahl(int(selten.sum()), sprache)})")
    ax.set(xlim=(-0.7, 5.2), ylim=(18, -4.5), xlabel="BP − RP (mag)", ylabel="M$_G$ (mag)")
    ax.set_title(f"{'Farben-Helligkeits-Diagramm, Gaia DR4 bis 250 pc' if de else 'Colour–magnitude diagram, Gaia DR4 within 250 pc'}: {zahl(len(farbe), sprache)} {'Sterne' if de else 'stars'}")
    for x, y, a, b in ((1.75, 1.0, "Roter Riesenast", "Red giant branch"), (2.75, 7.0, "Hauptreihe", "Main sequence"), (0.45, 16.9, "Weiße Zwerge", "White dwarfs")):
        ax.text(x, y, a if de else b, fontsize=14)
    leiste = fig.colorbar(bild, ax=ax, pad=0.01, aspect=40)
    leiste.set_label("Sterne je Bildfeld" if de else "Stars per bin")
    leiste.outline.set_visible(False)
    ax.legend(loc="upper right", frameon=False, fontsize=13, markerscale=1.8, bbox_to_anchor=(0.98, 0.93))
    speichern(fig, "15_hr_diagramm", sprache)


def empfindlichkeit(sprache: str) -> None:
    de = sprache == "de"
    v = json.loads(Path("daten/validierung.json").read_text(encoding="utf-8"))
    tafeln = (("schnelllaeufer", "Schnellläufer", "High-velocity stars", "zusätzliche Querbewegung (km/s)", "added transverse velocity (km/s)"),
              ("unsichtbare_begleiter", "Unsichtbare Begleiter", "Invisible companions", "eingesetzter RUWE", "injected RUWE"),
              ("infrarot", "Infrarot-Überschuss", "Infrared excess", "zusätzliches Licht (mag)", "added light (mag)"),
              ("hr_sonderlinge", "HR-Sonderlinge", "HR outliers", "Verdunkelung (mag)", "dimming (mag)"))
    fig, achsen = plt.subplots(1, 4, figsize=(16, 4.8), sharey=True, layout="constrained")
    for ax, (art, name_de, name_en, x_de, x_en) in zip(achsen, tafeln):
        x, q, n = (np.array([s[k] for s in v["arten"][art]["stufen"]], float) for k in ("staerke", "quote", "eingeschleust"))
        mitte, halb = (q + Z**2 / (2 * n)) / (1 + Z**2 / n), Z * np.sqrt(q * (1 - q) / n + Z**2 / (4 * n**2)) / (1 + Z**2 / n)      # Wilson-Bereich, 95 %
        ax.axhline(50, color=GITTER, lw=1.2)
        ax.fill_between(x, 100 * (mitte - halb), 100 * (mitte + halb), color=BLAU, alpha=0.25, lw=0)
        ax.plot(x, 100 * q, color=BLAU, lw=2, marker="o", ms=8, mec=GRUND, mew=1.5)
        ax.set(title=name_de if de else name_en, xlabel=x_de if de else x_en, ylim=(-3, 104))
        ax.tick_params(length=0)
    achsen[0].set_ylabel("wiedergefunden (%)" if de else "recovered (%)")
    fig.suptitle(f"{'Künstliche Auffälligkeiten in' if de else 'Synthetic anomalies in'} {zahl(v['sterne'], sprache)} {'echten Sternen, 1 000 je Punkt, Band: 95 %' if de else 'real stars, 1,000 per point, band: 95 %'}",
                 x=0.005, ha="left", fontsize=13, color=LEISE)
    speichern(fig, "16_empfindlichkeit", sprache)


def argus_pruefung(sprache: str) -> None:
    de = sprache == "de"
    ordner = Path("daten/argus1/schluss")
    a = json.loads((ordner / "bericht.json").read_text(encoding="utf-8"))["aufgaben"]
    b = json.loads((ordner / "baeume.json").read_text(encoding="utf-8"))
    zeilen = (("staub_0.5", "W3, W4: 0,5 mag heller", "W3, W4: 0.5 mag brighter"), ("staub_1.0", "W3, W4: 1 mag heller", "W3, W4: 1 mag brighter"), ("staub_2.0", "W3, W4: 2 mag heller", "W3, W4: 2 mag brighter"),
              ("wise_0.2", "W1–W4: 0,2 mag heller", "W1–W4: 0.2 mag brighter"), ("wise_0.5", "W1–W4: 0,5 mag heller", "W1–W4: 0.5 mag brighter"),
              ("dunkel_0.2", "Licht: 0,2 mag dunkler", "Light: 0.2 mag fainter"), ("dunkel_0.5", "Licht: 0,5 mag dunkler", "Light: 0.5 mag fainter"), ("dunkel_1.0", "Licht: 1 mag dunkler", "Light: 1 mag fainter"),
              ("vertauscht", "ein Wert vertauscht", "one value swapped"))
    fig, ax = plt.subplots(figsize=(16, 6.6), layout="constrained")
    y = np.arange(len(zeilen))[::-1]
    for versatz, farbe, name, werte in ((0.2, BLAU, "Argus 1.0", [a[z[0]]["wert"] for z in zeilen]), (-0.2, ORANGE, "Entscheidungsbäume" if de else "Decision trees", [b[z[0]] for z in zeilen])):
        ax.barh(y + versatz, 100 * np.array(werte), height=0.36, color=farbe, label=name)
        for yy, w in zip(y, werte):
            t = f"{100 * w:.1f} %"
            ax.text(100 * w + 0.7, yy + versatz, t.replace(".", ",") if de else t, va="center", fontsize=11.5)
    ax.set_yticks(y, [z[1 if de else 2] for z in zeilen], color=TEXT)
    ax.set(xlim=(0, 104), xlabel="gefunden (%), je 20 000 Sterne, Budget 0,1 % je Frage" if de else "recovered (%), 20,000 stars each, budget 0.1 % per question")
    ax.set_title("Schlussprüfung von Argus 1.0: neun künstliche Aufgaben" if de else "Final test of Argus 1.0: nine synthetic tasks")
    ax.tick_params(length=0)
    ax.grid(axis="x", color=GITTER, lw=1)
    ax.set_axisbelow(True)
    ax.legend(loc="lower right", frameon=False, fontsize=13)
    speichern(fig, "17_argus_pruefung", sprache)


if __name__ == "__main__":
    for s in ("de", "en"):
        hr_diagramm(s)
        empfindlichkeit(s)
        argus_pruefung(s)
