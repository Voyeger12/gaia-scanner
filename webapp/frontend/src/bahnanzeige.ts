// Abschnitt "Bahn in der Milchstraße" der Infotafel: genaue Bahn (galpy, Server) anzeigen.
// Gerechnet wird auf dem Server (scanner/physik.integriere_bahn); hier steht nur Oberfläche.

import type { Bahn } from "./api";
import { datenlageHtml } from "./datenlage";
import { esc, zahl } from "./format";
import { t, type Schluessel } from "./i18n";

export interface BahnKontext {
  /** Bahn in der Karte zeigen (null = entfernen) */
  zeige: (punkte: number[][] | null) => void;
  /** Bahnfächer (mögliche Bahnen innerhalb der Messfehler) in der Karte zeigen */
  zeigeFaecher: (spuren: number[][][] | null) => void;
  /** Wird der Abschnitt noch angezeigt? (sonst Nachfragen beenden) */
  aktiv: () => boolean;
}

const POPULATION_TITEL: Record<string, Schluessel> = {
  duenne_scheibe: "bahn.duenneScheibe", dicke_scheibe: "bahn.dickeScheibe", halo: "bahn.halo", hercules_strom: "bahn.hercules",
};

const warte = (ms: number) => new Promise((r) => setTimeout(r, ms));

export function bahnAbschnitt(el: HTMLElement, laden: () => Promise<Bahn>, k: BahnKontext): void {
  el.innerHTML = `<h3>${t("bahn.titel")}</h3>
    <p class="kleingedruckt">${t("bahn.einleitung")}</p>
    <button class="knopf breit haupt" data-bahn="los">${t("bahn.berechnen")}</button>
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
        ziel.innerHTML = `<div class="lade-text">${t("bahn.rechnet", { s })}${b.c_teil === false ? ` ${t("bahn.ohneC")}` : ""}</div>`;
        await warte(1500);
        b = await laden();
      }
      if (!k.aktiv()) return;
      if (b.status === "fehler") throw new Error(b.meldung ?? t("bahn.fehler"));
      ziel.innerHTML = bahnHtml(b);
      knopf.textContent = t("bahn.neuZeigen");
      k.zeige(b.punkte ?? null);
      // Hauptbahn steht – der Fächer aus den Messfehlern wird im Hintergrund nachgerechnet
      while (b.faecher_status === "rechnet" && k.aktiv()) {
        await warte(3000);
        b = await laden();
      }
      if (!k.aktiv()) return;
      ziel.innerHTML = bahnHtml(b);
      if (b.faecher?.length) k.zeigeFaecher(b.faecher);
    } catch (e) {
      ziel.innerHTML = `<div class="hinweis">${esc((e as Error).message)}</div>`;
    } finally {
      knopf.disabled = false;
    }
  });
}

/** Wert mit Spannweite aus dem Bahnfächer: "8,12 (7,95–8,30)". */
export function mitSpanne(wert: number | undefined, spanne: [number, number, number] | undefined, stellen: number, faktor = 1): string {
  const w = zahl(wert === undefined ? undefined : wert * faktor, stellen);
  return spanne ? `${w} <small>(${zahl(spanne[0] * faktor, stellen)}–${zahl(spanne[2] * faktor, stellen)})</small>` : w;
}

function bahnHtml(b: Bahn): string {
  const kachel = (titel: string, w: string, e = "") => `<div class="wert-kachel"><div class="k">${titel}</div><div class="v">${w}${e ? ` <small>${e}</small>` : ""}</div></div>`;
  const s = b.streuung ?? {};
  const pop = b.population
    ? Object.entries(b.population.wahrscheinlichkeit).sort((a, c) => c[1] - a[1]).map(([n, p]) =>
      `<div class="schicht-zeile"><div class="kopf-z"><b>${esc(POPULATION_TITEL[n] ? t(POPULATION_TITEL[n]) : n)}</b><span class="mono">${zahl(100 * p, 1)} %</span></div>
        <div class="balken-hg"><div style="width:${Math.round(100 * p)}%"></div></div></div>`).join("")
    : `<p class="kleingedruckt">${t("bahn.ohneRvEinordnung")}</p>`;
  const faecher = b.faecher_status === "rechnet" ? `<p class="lade-text">${t("bahn.faecherRechnet")}</p>`
    : b.monte_carlo ? `<p class="kleingedruckt">${t("bahn.faecher", { n: b.monte_carlo })}</p>`
    : b.faecher_status === "fehler" ? "" : `<p class="kleingedruckt">${t("bahn.ohneFehler")}</p>`;
  return `${datenlageHtml(b.datenlage)}
    <div class="werte">
      ${kachel(t("bahn.peri"), mitSpanne(b.rperi_kpc, s.rperi_kpc, 2), "kpc")}
      ${kachel(t("bahn.apo"), mitSpanne(b.rapo_kpc, s.rapo_kpc, 2), "kpc")}
      ${kachel(t("bahn.zmax"), mitSpanne(b.zmax_kpc, s.zmax_kpc, 0, 1000), "pc")}
      ${kachel(t("doppel.exzentrizitaet"), mitSpanne(b.exzentrizitaet, s.exzentrizitaet, 3), t("doppel.kreis"))}
      ${kachel(t("doppel.umlauf"), zahl(b.umlauf_myr, 0), t("objekt.mioJahre"))}
    </div>
    ${faecher}
    <h3 style="margin-top:12px">${t("bahn.zugehoerigkeit")}</h3>${pop}
    ${b.ohne_radialgeschwindigkeit && !b.datenlage ? `<p class="hinweis">${t("bahn.ohneRv")}</p>` : ""}
    <p class="kleingedruckt">${t("bahn.legende", { modell: esc(b.potential), r0: zahl(b.ro_kpc, 2), v0: zahl(b.vo_kms, 1), s: zahl(b.rechenzeit_s, 1) })}</p>`;
}
