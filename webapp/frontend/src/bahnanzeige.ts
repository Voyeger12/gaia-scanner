// Abschnitt "Bahn in der Milchstraße" der Infotafel: genaue Bahn (galpy, Server) anzeigen.
// Gerechnet wird auf dem Server (scanner/physik.integriere_bahn); hier steht nur Oberfläche.

import type { Bahn } from "./api";
import { esc, zahl } from "./format";
import { t, type Schluessel } from "./i18n";

export interface BahnKontext {
  /** Bahn in der Karte zeigen (null = entfernen) */
  zeige: (punkte: number[][] | null) => void;
  /** Wird der Abschnitt noch angezeigt? (sonst Nachfragen beenden) */
  aktiv: () => boolean;
}

const POPULATION_TITEL: Record<string, Schluessel> = {
  duenne_scheibe: "bahn.duenneScheibe", dicke_scheibe: "bahn.dickeScheibe", halo: "bahn.halo", hercules_strom: "bahn.hercules",
};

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
        await new Promise((r) => setTimeout(r, 1500));
        b = await laden();
      }
      if (!k.aktiv()) return;
      if (b.status === "fehler") throw new Error(b.meldung ?? t("bahn.fehler"));
      ziel.innerHTML = bahnHtml(b);
      knopf.textContent = t("bahn.neuZeigen");
      k.zeige(b.punkte ?? null);
    } catch (e) {
      ziel.innerHTML = `<div class="hinweis">${esc((e as Error).message)}</div>`;
    } finally {
      knopf.disabled = false;
    }
  });
}

function bahnHtml(b: Bahn): string {
  const kachel = (titel: string, w: string, e = "") => `<div class="wert-kachel"><div class="k">${titel}</div><div class="v">${w}${e ? ` <small>${e}</small>` : ""}</div></div>`;
  const pop = b.population
    ? Object.entries(b.population.wahrscheinlichkeit).sort((a, c) => c[1] - a[1]).map(([n, p]) =>
      `<div class="schicht-zeile"><div class="kopf-z"><b>${esc(POPULATION_TITEL[n] ? t(POPULATION_TITEL[n]) : n)}</b><span class="mono">${zahl(100 * p, 1)} %</span></div>
        <div class="balken-hg"><div style="width:${Math.round(100 * p)}%"></div></div></div>`).join("")
    : `<p class="kleingedruckt">${t("bahn.ohneRvEinordnung")}</p>`;
  return `
    <div class="werte">
      ${kachel(t("bahn.peri"), zahl(b.rperi_kpc, 2), "kpc")}
      ${kachel(t("bahn.apo"), zahl(b.rapo_kpc, 2), "kpc")}
      ${kachel(t("bahn.zmax"), zahl((b.zmax_kpc ?? NaN) * 1000, 0), "pc")}
      ${kachel(t("doppel.exzentrizitaet"), zahl(b.exzentrizitaet, 3), t("doppel.kreis"))}
      ${kachel(t("doppel.umlauf"), zahl(b.umlauf_myr, 0), t("objekt.mioJahre"))}
    </div>
    <h3 style="margin-top:12px">${t("bahn.zugehoerigkeit")}</h3>${pop}
    ${b.ohne_radialgeschwindigkeit ? `<p class="hinweis">${t("bahn.ohneRv")}</p>` : ""}
    <p class="kleingedruckt">${t("bahn.legende", { modell: esc(b.potential), r0: zahl(b.ro_kpc, 2), v0: zahl(b.vo_kms, 1), s: zahl(b.rechenzeit_s, 1) })}</p>`;
}
