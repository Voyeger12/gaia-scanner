// Die Anzeigen zu den Stern-Werkzeugen: Mitbeweger (in der Infotafel) und Lasso-Auswahl.
// Hier steht nur Oberfläche; gerechnet wird in auswahl.ts bzw. auf dem Server.

import type { Mitbeweger, SternFeld } from "./api";
import { alsCsv, kennzahlen, stellenVon } from "./auswahl";
import { type Datenlage, dateiZusatz, datenlageHtml } from "./datenlage";
import { DETEKTOR_FARBEN } from "./farben";
import { esc, ganz, zahl } from "./format";
import { t } from "./i18n";

export interface WerkzeugKontext {
  /** Sterne hervorheben (alle anderen abdunkeln); null = aufheben */
  hebeHervor: (indizes: Set<number> | null) => void;
  verbinde: (mitte: Verbindungspunkt, andere: Verbindungspunkt[]) => void;
  waehleStern: (i: number) => void;
  /** Ort markieren und hinfliegen; abstand = Kameraabstand in pc (Standard: 5 % der Entfernung) */
  zeigeOrt: (pos: [number, number, number], name: string, abstand?: number) => void;
  meldung: (text: string, fehler?: boolean) => void;
}

export interface Verbindungspunkt { index: number | null; pos: [number, number, number] }

// ------------------------------------------------------------------ Mitbeweger
export interface MitbewegerQuelle {
  standard: { radius_pc: number; max_dv_kms: number };
  suche: (radius: number, dv: number) => Promise<Mitbeweger>;
}

export function mitbewegerAbschnitt(el: HTMLElement, feld: SternFeld, selbst: number, q: MitbewegerQuelle, k: WerkzeugKontext): void {
  el.innerHTML = `<h3>${t("mb.titel")}</h3>
    <p class="kleingedruckt">${t("mb.einleitung")}</p>
    <div class="paar">
      <label>${t("mb.umkreis")}<input data-mb="radius" type="number" min="1" max="50" step="1" value="${q.standard.radius_pc}" /></label>
      <label>${t("mb.dv")}<input data-mb="dv" type="number" min="0.5" max="15" step="0.5" value="${q.standard.max_dv_kms}" /></label>
    </div>
    <button class="knopf breit haupt" data-mb="los">${t("mb.finden")}</button>
    <div data-mb="ergebnis"></div>`;
  const feldVon = (n: string) => el.querySelector<HTMLInputElement>(`[data-mb="${n}"]`)!;
  const ziel = el.querySelector<HTMLElement>('[data-mb="ergebnis"]')!;
  el.querySelector('[data-mb="los"]')!.addEventListener("click", async () => {
    ziel.innerHTML = `<div class="lade-text">${t("mb.sucht")}</div>`;
    try {
      const r = await q.suche(Number(feldVon("radius").value), Number(feldVon("dv").value));
      zeigeMitbeweger(ziel, feld, selbst, r, k);
    } catch (e) {
      ziel.innerHTML = `<div class="hinweis">${esc((e as Error).message)}</div>`;
    }
  });
}

function zeigeMitbeweger(el: HTMLElement, feld: SternFeld, selbst: number, r: Mitbeweger, k: WerkzeugKontext): void {
  const stellen = stellenVon(feld, r.treffer.map((t) => t.source_id));
  const punkt = (tr: Mitbeweger["treffer"][number]): Verbindungspunkt => ({ index: stellen.get(tr.source_id) ?? null, pos: [tr.x, tr.y, tr.z] });
  const sicher = r.treffer.filter((tr) => tr.sicher).length;
  const deutlich = r.anzahl > 3 && r.anzahl > 3 * r.zufall_erwartet;
  el.innerHTML = `${datenlageHtml(r.datenlage)}
    <div class="treffer-karte" style="color:${deutlich ? "var(--ok)" : "var(--text-2)"}">
      <div class="t">${t("mb.anzahl", { n: ganz(r.anzahl) })}<span class="mono">${t("mb.zufall", { n: zahl(r.zufall_erwartet, 1) })}</span></div>
      <p>${t("mb.sicher", { sicher: ganz(sicher), kandidaten: ganz(r.treffer.length - sicher), geprueft: ganz(r.geprueft) })}</p>
      ${r.gebunden ? `<p>${t("mb.gebunden", { n: ganz(r.gebunden), m: zahl(r.masse_sonnen, 2) })}</p>` : ""}
      ${r.monte_carlo ? `<p>${t("mb.monteCarlo", { n: ganz(r.wahrscheinlich ?? 0), alle: ganz(r.treffer.length), z: ganz(r.monte_carlo) })}</p>` : ""}
      <p>${t(r.anzahl === 0 ? "mb.niemand" : deutlich ? "mb.deutlich" : "mb.kaum")}</p>
      ${r.hinweis ? `<p><b>${esc(r.hinweis)}</b></p>` : ""}
    </div>
    <div class="liste">${r.treffer.slice(0, 60).map((tr, n) => `
      <div class="zeile" data-n="${n}"><span class="id">${esc(tr.source_id)}</span><span class="wert">${zahl(tr.dv_kms, 1)} km/s</span>
      <span class="neben">${t("mb.entfernt", { n: zahl(tr.abstand_pc, 2) })} · ${t(tr.sicher ? "mb.bestaetigt" : "mb.kandidat")}${
        tr.wahrscheinlichkeit !== undefined ? ` · ${t("mb.prozent", { p: ganz(100 * tr.wahrscheinlichkeit) })}` : ""}${tr.gebunden
        ? ` · <b style="color:var(--ok)">${t("mb.gebundenKurz")}</b> (${zahl(tr.dv_quer_kms, 2)} < ${zahl(tr.v_flucht_kms, 2)} km/s${
          tr.p_gebunden !== undefined ? `, ${t("mb.prozent", { p: ganz(100 * tr.p_gebunden) })}` : ""})` : ""}</span></div>`).join("")}</div>
    ${r.anzahl > 60 ? `<p class="kleingedruckt">${t("mb.gezeigt", { n: ganz(60), alle: ganz(r.treffer.length) })}</p>` : ""}`;
  el.querySelectorAll<HTMLElement>("[data-n]").forEach((z) => z.addEventListener("click", () => {
    const tr = r.treffer[Number(z.dataset.n)], i = stellen.get(tr.source_id);
    if (i !== undefined) k.waehleStern(i);
    else k.zeigeOrt([tr.x, tr.y, tr.z], tr.source_id);
  }));
  if (!r.treffer.length) return;
  k.hebeHervor(new Set([selbst, ...stellen.values()]));
  k.verbinde({ index: selbst, pos: [feld.x[selbst], feld.y[selbst], feld.z[selbst]] }, r.treffer.map(punkt));
}

// ------------------------------------------------------------------ Lasso-Auswahl
export interface AuswahlAktionen {
  titelVon: (detektor: number) => { titel: string; id: string };
  zurPruefliste: (ids: string[]) => void;
  aufheben: () => void;
  unzuverlaessigBit: number;
  datenlage?: Datenlage;
}

export function auswahlTafel(el: HTMLElement, feld: SternFeld, indizes: number[], a: AuswahlAktionen): void {
  const k = kennzahlen(feld, indizes, a.unzuverlaessigBit);
  const kachel = (titel: string, w: string, e = "") => `<div class="wert-kachel"><div class="k">${titel}</div><div class="v">${w}${e ? ` <small>${e}</small>` : ""}</div></div>`;
  const auffaellig = indizes.filter((i) => feld.flags[i] & 0b1101).map((i) => feld.id.at(i));        // IR, schnell, HR
  el.innerHTML = `
    <div class="kopfbereich"><button class="mini" data-aw="zu" title="${t("hr.aufhebenTitel")}">✕</button>
      <div class="objekt-art">${t("lasso.titel")}</div><div class="objekt-name">${t("lasso.sterne", { n: ganz(k.anzahl) })}</div></div>
    <div class="detail-inhalt">
      ${datenlageHtml(a.datenlage)}<p class="hinweis">${t("lasso.kegel")}</p>
      <div class="abschnitt"><div class="werte">
        ${kachel(t("lasso.distMedian"), zahl(k.distMedian, 1), "pc")}
        ${kachel(t("lasso.spanne"), `${zahl(k.distMin, 0)}–${zahl(k.distMax, 0)}`, "pc")}
        ${kachel(t("lasso.tempoMedian"), zahl(k.tempoMedian, 1), "km/s")}
        ${kachel(t("lasso.mitRv"), ganz(k.mitRadialgeschwindigkeit))}
        ${kachel(t("panel.unzuverlaessig"), ganz(k.unzuverlaessig))}
      </div></div>
      <div class="abschnitt"><h3>${t("lasso.auffaellig")}</h3>${k.detektoren.map((n, b) => {
        const info = a.titelVon(b);
        return `<div class="planet-zeile" style="color:${DETEKTOR_FARBEN[info.id]}"><span class="kugel"></span><span style="color:var(--text)">${esc(info.titel)}</span><span class="neben">${ganz(n)}</span></div>`;
      }).join("")}</div>
      <button class="knopf breit haupt" data-aw="csv">${t("lasso.csv")}</button>
      <button class="knopf breit" data-aw="pruefen" ${auffaellig.length ? "" : "disabled"}>${t("lasso.pruefliste", { n: ganz(Math.min(500, auffaellig.length)) })}</button>
      <button class="knopf breit geist" data-aw="zu2">${t("hr.aufhebenTitel")}</button>
    </div>`;
  const knopf = (n: string) => el.querySelector<HTMLElement>(`[data-aw="${n}"]`)!;
  knopf("zu").addEventListener("click", a.aufheben);
  knopf("zu2").addEventListener("click", a.aufheben);
  knopf("pruefen").addEventListener("click", () => a.zurPruefliste(auffaellig.slice(0, 500)));
  knopf("csv").addEventListener("click", () => {
    const url = URL.createObjectURL(new Blob([alsCsv(feld, indizes)], { type: "text/csv;charset=utf-8" }));
    const link = document.createElement("a");
    link.href = url;
    link.download = `gaia_auswahl_${indizes.length}_sterne${dateiZusatz(a.datenlage?.zustand)}.csv`;
    link.click();
    setTimeout(() => URL.revokeObjectURL(url), 10_000);
  });
}
