// Abschnitt "Bahn in der Milchstraße" der Infotafel: genaue Bahn (galpy, Server) anzeigen.
// Gerechnet wird auf dem Server (scanner/physik.integriere_bahn); hier steht nur Oberfläche.

import type { Bahn } from "./api";
import { esc, zahl } from "./format";

export interface BahnKontext {
  /** Bahn in der Karte zeigen (null = entfernen) */
  zeige: (punkte: number[][] | null) => void;
  /** Wird der Abschnitt noch angezeigt? (sonst Nachfragen beenden) */
  aktiv: () => boolean;
}

const POPULATION_TITEL: Record<string, string> = {
  duenne_scheibe: "Dünne Scheibe", dicke_scheibe: "Dicke Scheibe", halo: "Halo", hercules_strom: "Hercules-Strom",
};

export function bahnAbschnitt(el: HTMLElement, laden: () => Promise<Bahn>, k: BahnKontext): void {
  el.innerHTML = `<h3>Bahn in der Milchstraße</h3>
    <p class="kleingedruckt">Genaue Bahn über ±500 Mio. Jahre, numerisch berechnet mit <b>galpy</b> im Massenmodell der
    Milchstraße von McMillan (2017) – Scheiben, Bulge, Gas und dunkle Materie.</p>
    <button class="knopf breit haupt" data-bahn="los">Bahn berechnen</button>
    <div data-bahn="ergebnis"></div>`;
  const ziel = el.querySelector<HTMLElement>('[data-bahn="ergebnis"]')!;
  const knopf = el.querySelector<HTMLButtonElement>('[data-bahn="los"]')!;
  knopf.addEventListener("click", async () => {
    knopf.disabled = true;
    const start = Date.now();
    try {
      let b = await laden();
      while (b.status === "rechnet" && k.aktiv()) {
        const s = Math.round((Date.now() - start) / 1000);
        ziel.innerHTML = `<div class="lade-text">berechne Bahn … ${s} s${b.c_teil === false
          ? " (auf diesem Rechner ohne galpys C-Teil: ~10–20 s)" : ""}</div>`;
        await new Promise((r) => setTimeout(r, 1500));
        b = await laden();
      }
      if (!k.aktiv()) return;
      if (b.status === "fehler") throw new Error(b.meldung ?? "Bahnberechnung fehlgeschlagen");
      ziel.innerHTML = bahnHtml(b);
      knopf.textContent = "Bahn neu zeigen";
      k.zeige(b.punkte ?? null);
    } catch (e) {
      ziel.innerHTML = `<div class="hinweis">${esc((e as Error).message)}</div>`;
    } finally {
      knopf.disabled = false;
    }
  });
}

function bahnHtml(b: Bahn): string {
  const kachel = (t: string, w: string, e = "") => `<div class="wert-kachel"><div class="k">${t}</div><div class="v">${w}${e ? ` <small>${e}</small>` : ""}</div></div>`;
  const pop = b.population
    ? Object.entries(b.population.wahrscheinlichkeit).sort((a, c) => c[1] - a[1]).map(([n, p]) =>
      `<div class="schicht-zeile"><div class="kopf-z"><b>${esc(POPULATION_TITEL[n] ?? n)}</b><span class="mono">${zahl(100 * p, 1)} %</span></div>
        <div class="balken-hg"><div style="width:${Math.round(100 * p)}%"></div></div></div>`).join("")
    : `<p class="kleingedruckt">Einordnung nur mit Radialgeschwindigkeit möglich (volle 3D-Bewegung nötig).</p>`;
  return `
    <div class="werte">
      ${kachel("Nächster Punkt zum Zentrum", zahl(b.rperi_kpc, 2), "kpc")}
      ${kachel("Fernster Punkt", zahl(b.rapo_kpc, 2), "kpc")}
      ${kachel("Max. Höhe über der Ebene", zahl((b.zmax_kpc ?? NaN) * 1000, 0), "pc")}
      ${kachel("Exzentrizität", zahl(b.exzentrizitaet, 3), "0 = Kreis")}
      ${kachel("Umlaufzeit", zahl(b.umlauf_myr, 0), "Mio. Jahre")}
    </div>
    <h3 style="margin-top:12px">Zugehörigkeit (Bensby et al. 2014)</h3>${pop}
    ${b.ohne_radialgeschwindigkeit ? `<p class="hinweis"><b>Radialgeschwindigkeit unbekannt</b> – als 0 angenommen. Die Bahn ist darum nur eine Möglichkeit, nicht gemessen.</p>` : ""}
    <p class="kleingedruckt">In der Karte: blau = Vergangenheit, orange = Zukunft. Auf der kosmischen Zeitachse markiert ein
    weißer Punkt die genaue Position zur gewählten Zeit (die Sterne selbst laufen auf der schnellen Näherung).
    Modell ${esc(b.potential)} (R₀ = ${zahl(b.ro_kpc, 2)} kpc, v₀ = ${zahl(b.vo_kms, 1)} km/s) · Rechenzeit ${zahl(b.rechenzeit_s, 1)} s.</p>`;
}
