// Abschnitt "Lichtkurve" der Infotafel: Einzelmessungen aus Gaia DR4 und gefundene Einbrüche.
// Gerechnet wird auf dem Server (scanner/lichtkurve.py); hier steht nur Oberfläche.

import type { Lichtkurve } from "./api";
import { esc, ganz, zahl } from "./format";
import { t } from "./i18n";

const B = 300, H = 110, RAND = 6;

/** Punktwolke als SVG: Zeit nach rechts, Helligkeit nach oben. Bestätigte Einbrüche sind hervorgehoben. */
export function lichtkurveSvg(l: Lichtkurve): string {
  const p = l.punkte ?? [];
  if (p.length < 2) return "";
  const jahre = p.map((q) => q[0]), werte = p.map((q) => q[1]);
  const t0 = Math.min(...jahre), t1 = Math.max(...jahre);
  // Mindestens ±0,5 % zeigen – sonst sähe reines Rauschen wie ein wilder Stern aus
  const unten = Math.min(...werte, -0.005), oben = Math.max(...werte, 0.005);
  const x = (j: number) => RAND + ((j - t0) / (t1 - t0 || 1)) * (B - 2 * RAND);
  const y = (w: number) => RAND + ((oben - w) / (oben - unten)) * (H - 2 * RAND);
  const dips = (l.dips ?? []).filter((d) => d.urteil === "bestaetigt");
  const imDip = (q: [number, number, number]) => q[2] > 3 && dips.some((d) => Math.abs(d.jahr - q[0]) < 1.5 / 365.25);
  const titel = t("licht.achse", { a: `${zahl(100 * unten, 1)} %`, b: `+${zahl(100 * oben, 1)} %` });
  return `<svg class="lichtkurve" viewBox="0 0 ${B} ${H}" role="img" aria-label="${esc(titel)}">
    <line x1="${RAND}" x2="${B - RAND}" y1="${y(0).toFixed(1)}" y2="${y(0).toFixed(1)}"/>
    ${p.map((q) => `<circle cx="${x(q[0]).toFixed(1)}" cy="${y(q[1]).toFixed(1)}" r="${imDip(q) ? 3 : 1.8}"${imDip(q) ? ' class="dip"' : ""}/>`).join("")}
  </svg>
  <div class="lichtkurve-achse"><span>${Math.floor(t0)}</span><span>${esc(titel)}</span><span>${Math.floor(t1)}</span></div>`;
}

export function lichtkurveHtml(l: Lichtkurve): string {
  if (l.status === "kein_partner") return `<p class="hinweis">${t("licht.kein_partner")}</p>`;
  const n = ganz(l.messungen ?? 0);
  if (l.status === "zu_wenig") return `<p class="hinweis">${t("licht.zu_wenig", { n })}</p>`;
  const dips = (l.dips ?? []).filter((d) => d.urteil === "bestaetigt").sort((a, b) => b.tiefe - a.tiefe);
  const tief = dips.length ? zahl(100 * dips[0].tiefe, 1) : "";
  const urteil = l.status === "ruhig" ? t("licht.ruhig", { n })
    : l.status === "schwankt" ? t("licht.schwankt", { s: zahl(100 * (l.streuung ?? 0), 1) })
    : l.status === "einzelne" ? t("licht.einzelne", { n: ganz(l.dips?.length ?? 0), w: ganz(l.widerlegt ?? 0) })
    : dips.length === 1 ? t("licht.dipEiner", { t: tief }) : t("licht.dips", { n: ganz(dips.length), t: tief });
  return `<p><b>${urteil}.</b>${dips.length || l.status === "schwankt" ? ` ${t("licht.natuerlich")}` : ""}</p>
    ${lichtkurveSvg(l)}
    ${dips.slice(0, 5).map((d) => `<div class="kleingedruckt mono">${t("licht.dipZeile", { j: d.jahr.toFixed(2), t: zahl(100 * d.tiefe, 1), s: zahl(d.sigma, 1) })}</div>`).join("")}
    ${dips.length || l.aufhellungen_bestaetigt ? `<p class="kleingedruckt">${t("licht.gegenprobe", { n: ganz(l.aufhellungen_bestaetigt ?? 0) })}</p>` : ""}
    <p class="kleingedruckt">${t("licht.grenze", { n, t: ganz(l.naechte ?? 0), s: zahl(100 * (l.streuung ?? 0), 2) })}</p>`;
}

export function lichtkurveAbschnitt(el: HTMLElement, laden: () => Promise<Lichtkurve>, aktiv: () => boolean): void {
  el.innerHTML = `<h3>${t("licht.titel")}</h3>
    <p class="kleingedruckt">${t("licht.einleitung")}</p>
    <button class="knopf breit haupt" data-licht="los">${t("licht.laden")}</button>
    <div data-licht="ergebnis"></div>`;
  const ziel = el.querySelector<HTMLElement>('[data-licht="ergebnis"]')!;
  const knopf = el.querySelector<HTMLButtonElement>('[data-licht="los"]')!;
  knopf.addEventListener("click", async () => {
    knopf.disabled = true;
    ziel.innerHTML = `<div class="lade-text">${t("licht.laedt")}</div>`;
    try {
      const l = await laden();
      if (!aktiv()) return;
      ziel.innerHTML = lichtkurveHtml(l);
      knopf.textContent = t("licht.neu");
    } catch (e) {
      ziel.innerHTML = `<div class="hinweis">${esc((e as Error).message)}</div>`;
    } finally {
      knopf.disabled = false;
    }
  });
}
