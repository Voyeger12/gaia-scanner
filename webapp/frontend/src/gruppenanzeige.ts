// Abschnitt "Gruppen in der Umgebung finden" der Infotafel: Sternhaufen und Bewegungsgruppen
// ohne Vorwissen (Server: scanner/haufen.py – HDBSCAN + Konvergenzpunkt-Methode). Hier nur Oberfläche.

import type { Haufensuche, SternFeld } from "./api";
import { stellenVon } from "./auswahl";
import { esc, ganz, zahl } from "./format";
import { t } from "./i18n";
import { datenlageHtml } from "./datenlage";
import type { WerkzeugKontext } from "./werkzeuge";

export interface GruppenQuelle {
  standard: { radius_pc: number; max_radius_pc: number };
  suche: (radius: number) => Promise<Haufensuche>;
  /** Wird der Abschnitt noch angezeigt? (sonst Nachfragen beenden) */
  aktiv: () => boolean;
}

export function gruppenAbschnitt(el: HTMLElement, feld: SternFeld, q: GruppenQuelle, k: WerkzeugKontext): void {
  el.innerHTML = `<h3>${t("gr.titel")}</h3>
    <p class="kleingedruckt">${t("gr.einleitung")}</p>
    <div class="paar">
      <label>${t("gr.umkreis")}<input data-gr="radius" type="number" min="5" max="${q.standard.max_radius_pc}" step="5" value="${q.standard.radius_pc}" /></label>
    </div>
    <button class="knopf breit haupt" data-gr="los">${t("gr.finden")}</button>
    <div data-gr="ergebnis"></div>`;
  const ziel = el.querySelector<HTMLElement>('[data-gr="ergebnis"]')!;
  const knopf = el.querySelector<HTMLButtonElement>('[data-gr="los"]')!;
  knopf.addEventListener("click", async () => {
    knopf.disabled = true;
    const start = Date.now();
    const radius = Number(el.querySelector<HTMLInputElement>('[data-gr="radius"]')!.value);
    try {
      let r = await q.suche(radius);
      while (r.status === "rechnet" && q.aktiv()) {
        ziel.innerHTML = `<div class="lade-text">${t("gr.rechnet", { s: Math.round((Date.now() - start) / 1000) })}</div>`;
        await new Promise((w) => setTimeout(w, 1500));
        r = await q.suche(radius);
      }
      if (!q.aktiv()) return;
      if (r.status === "fehler") throw new Error(r.meldung ?? t("gr.fehler"));
      zeigeGruppen(ziel, feld, r, k);
    } catch (e) {
      ziel.innerHTML = `<div class="hinweis">${esc((e as Error).message)}</div>`;
    } finally {
      knopf.disabled = false;
    }
  });
}

/** Kurzbeschreibung einer Gruppe (auch für Tests). */
export function gruppenZeile(g: NonNullable<Haufensuche["gruppen"]>[number]): string {
  const sig = typeof g.cst_sigma === "number" ? zahl(g.cst_sigma, 1) : "–";
  const sicher = typeof g.sichere_mitglieder === "number" ? ganz(g.sichere_mitglieder) : "–";
  return t("gr.zeile", { n: ganz(g.anzahl), sicher, d: zahl(g.entfernung_pc, 0), r: zahl(g.r50_pc, 1), s: zahl(g.streuung_kms, 2), sig, k: zahl(g.kontrast, 1) });
}

function zeigeGruppen(el: HTMLElement, feld: SternFeld, r: Haufensuche, k: WerkzeugKontext): void {
  const gruppen = r.gruppen ?? [];
  const alle = stellenVon(feld, gruppen.flatMap((g) => g.mitglieder));        // ein Durchlauf über alle Sterne
  const stellen = gruppen.map((g) => g.mitglieder.map((id) => alle.get(id)).filter((i): i is number => i !== undefined));
  const unbekannt = gruppen.some((g) => !g.bekannt);
  el.innerHTML = `${datenlageHtml(r.datenlage)}
    <div class="treffer-karte" style="color:${gruppen.length && (r.zufall_gruppen ?? 0) === 0 ? "var(--ok)" : "var(--text-2)"}">
      <div class="t">${t("gr.anzahl", { n: ganz(gruppen.length) })}<span class="mono">${t("gr.zufall", { n: ganz(r.zufall_gruppen ?? 0) })}</span></div>
      <p>${t("gr.zusammenfassung", { geprueft: ganz(r.geprueft ?? 0), r: zahl(r.radius_pc, 0), verworfen: ganz(r.verworfen ?? 0) })}</p>
      ${(r.radius_effektiv_pc ?? 0) < (r.radius_pc ?? 0) ? `<p><b>${t("gr.verkleinert", { r: zahl(r.radius_effektiv_pc, 1) })}</b></p>` : ""}
      <p>${gruppen.length === 0 ? t("gr.keine") : (r.zufall_gruppen ?? 0) > 0 ? t("gr.zufallHinweis", { n: ganz(r.zufall_gruppen ?? 0) }) : t("gr.zufallNull")}</p>
    </div>
    ${gruppen.length > 1 ? `<button class="knopf breit" data-gr="alle">${t("gr.alle")}</button>` : ""}
    <div class="liste">${gruppen.map((g, n) => `
      <div class="zeile" data-n="${n}"><span class="id">${g.bekannt ? esc(t("gr.bekannt", { name: g.bekannt })) : `<b>${t("gr.unbekannt")}</b>`}</span>
        <span class="neben">${gruppenZeile(g)}${g.v_raum ? `<br>${t("gr.raum", { u: zahl(g.v_raum[0], 1), v: zahl(g.v_raum[1], 1), w: zahl(g.v_raum[2], 1) })}` : ""}</span></div>`).join("")}</div>
    ${unbekannt ? `<p class="kleingedruckt">${t("gr.unbekanntHinweis")}</p>` : ""}
    <p class="kleingedruckt">${t("gr.legende", { s: zahl(r.rechenzeit_s, 1) })}</p>`;
  const markiere = (indizes: number[]) => k.hebeHervor(indizes.length ? new Set(indizes) : null);
  el.querySelectorAll<HTMLElement>("[data-n]").forEach((z) => z.addEventListener("click", () => {
    const n = Number(z.dataset.n), g = gruppen[n];
    el.querySelectorAll(".zeile").forEach((x) => x.classList.toggle("aktiv", x === z));
    markiere(stellen[n]);
    // Abstand so, dass die ganze Gruppe ins Bild passt
    k.zeigeOrt(g.mitte as [number, number, number], g.bekannt ?? t("gr.unbekannt"), Math.max(8 * g.r50_pc, 20));
  }));
  el.querySelector('[data-gr="alle"]')?.addEventListener("click", () => markiere(stellen.flat()));
  // Größte Gruppe gleich ins Bild holen – die Mitglieder lagen sonst meist außerhalb des Ausschnitts
  if (gruppen.length) {
    el.querySelector<HTMLElement>('[data-n="0"]')!.click();
    markiere(stellen.flat());
  }
}
