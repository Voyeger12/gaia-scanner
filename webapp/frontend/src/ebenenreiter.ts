// Reiter "Ebenen": Liste der Detektoren mit Zähler und Schalter, Farblegende und die ausklappbaren Erklärungen (ⓘ).

import { DETEKTOR_MASKE, EBENEN_BITS, QUALITAET_BIT } from "./ansicht";
import { galaxisApi, type Konfig, type SternFeld } from "./api";
import { $, $$ } from "./dom";
import { eigenschaft, type Bereich } from "./eigenschaften";
import { ARGUS_FARBE, DETEKTOR_FARBEN, MEHRFACH_FARBE, PLANETEN_FARBE, skalenFarbe } from "./farben";
import { esc, ganz, zahl } from "./format";
import { gueteHtml } from "./guete";
import { t } from "./i18n";
import { infoKnopf } from "./info";

/** Erklärungen auf Wunsch (ⓘ): ein Zuhörer für die ganze Seite. */
export function richteInfoKnoepfeEin(): void {
  document.addEventListener("click", (ev) => {
    const knopf = (ev.target as HTMLElement).closest<HTMLElement>(".info-knopf");
    if (!knopf) return;
    ev.preventDefault();
    ev.stopPropagation();                    // vor dem Klick auf die Zeile abfangen – sonst schaltet ⓘ die Ebene um
    const ziel = knopf.dataset.infoZiel ? document.getElementById(knopf.dataset.infoZiel) : null;
    if (ziel) ziel.hidden = !ziel.hidden;
    const auf = ziel ? !ziel.hidden : knopf.closest(".ebene")!.classList.toggle("info-auf");
    knopf.setAttribute("aria-expanded", String(auf));
  }, true);
}

/** Farbskala unter der Karte. bereich = null: Sternfarbe (Temperatur). */
export function zeigeLegende(farbmodus: string, bereich: Bereich | null): void {
  const el = $("#legende"), e = eigenschaft(farbmodus);
  if (!e || !bereich) {
    el.innerHTML = `<div class="balken" style="background:linear-gradient(90deg,#9bb0ff,#fff,#ffd27a,#ff8a3c,#ff5a3a)"></div><div class="achse"><span>${t("legende.heiss")}</span><span>${t("legende.kuehl")}</span></div>`;
    return;
  }
  const stops = Array.from({ length: 6 }, (_, i) => { const [r, g, b] = skalenFarbe(i / 5); return `rgb(${r * 255},${g * 255},${b * 255})`; });
  const stellen = Math.abs(bereich.bis) >= 100 ? 0 : 2;
  el.innerHTML = `<div class="balken" style="background:linear-gradient(90deg,${stops.join(",")})"></div>
    <div class="achse"><span>${zahl(bereich.von, stellen)} ${e.einheit}</span><span>${e.log ? t("legende.log") : ""}</span><span>${zahl(bereich.bis, stellen)} ${e.einheit}</span></div>
    <p class="kleingedruckt">${esc(e.titel)} · ${t("legende.unbekannt")}</p>`;
}

/** Liste neu aufbauen. Schalter ändern 'ebenen' direkt und melden sich über geaendert(). */
export function baueEbenen(k: Konfig, d: SternFeld, planetensterne: number, ebenen: Set<string>, geaendert: () => void, mitArgus = false): void {
  const anzahl = (bit: number) => { let n = 0; for (let i = 0; i < d.anzahl; i++) if (d.flags[i] & bit) n++; return n; };
  const mehrfach = (() => { let n = 0; for (let i = 0; i < d.anzahl; i++) { const f = d.flags[i] & DETEKTOR_MASKE; if (f & (f - 1)) n++; } return n; })();
  const eintraege = [
    ...EBENEN_BITS.map(([n, bit]) => ({ id: n, titel: k.detektoren[n].titel, farbe: DETEKTOR_FARBEN[n], anzahl: anzahl(bit), info: k.detektoren[n].natuerlich })),
    ...(mitArgus ? [{ id: "argus", titel: t("argus.ebene"), farbe: ARGUS_FARBE, anzahl: d.argus.reduce((n, b) => n + (b ? 1 : 0), 0), info: t("argus.ebeneInfo") }] : []),
    { id: "planeten", titel: t("ebenen.planeten"), farbe: PLANETEN_FARBE, anzahl: planetensterne, info: t("ebenen.planetenInfo") },
  ];
  $("#ebenen-liste").innerHTML = eintraege.map((e) => `
    <div class="ebene ${ebenen.has(e.id) ? "" : "aus"}" data-ebene="${e.id}">
      <span class="farbpunkt" style="color:${e.farbe}"></span><span>${esc(e.titel)}</span>
      <span class="anzahl">${ganz(e.anzahl)}</span>${infoKnopf()}
      <label class="schalter"><input type="checkbox" ${ebenen.has(e.id) ? "checked" : ""}/><span></span></label>
      <div class="ebene-info">${e.id === "argus" ? "" : t("ebenen.natuerlichMeist")} ${esc(e.info)}</div>
    </div>`).join("")
    + `<div class="ebene" style="cursor:default"><span class="farbpunkt" style="color:${MEHRFACH_FARBE}"></span><span>${t("ebenen.mehrfach")}</span><span class="anzahl">${ganz(mehrfach)}</span>${infoKnopf()}<span></span>
       <div class="ebene-info">${t("ebenen.mehrfachInfo")}</div></div>`
    + `<div class="ebene" style="cursor:default"><span class="farbpunkt" style="color:#8f8780"></span><span>${t("ebenen.unzuverlaessig")}</span><span class="anzahl">${ganz(anzahl(QUALITAET_BIT))}</span>${infoKnopf()}<span></span>
       <div class="ebene-info">${t("ebenen.unzuverlaessigInfo")}</div></div>`
    + `<div id="ebenen-guete"></div>`;
  galaxisApi.validierung()
    .then((v) => { const el = document.querySelector("#ebenen-guete"); const html = gueteHtml(v, (n) => k.detektoren[n]?.titel ?? n);
      // Messergebnisse eingeklappt: wichtig, aber nichts für den ersten Blick
      if (el && html) el.innerHTML = `<details class="erweitert"><summary>${t("guete.titel")}</summary>${html}</details>`; })
    .catch(() => { /* ohne Messung kein Abschnitt */ });
  $$("[data-ebene]").forEach((el) => el.addEventListener("click", (ev) => {
    ev.preventDefault();
    const id = el.dataset.ebene!;
    if (ebenen.has(id)) ebenen.delete(id); else ebenen.add(id);
    el.classList.toggle("aus", !ebenen.has(id));
    el.querySelector<HTMLInputElement>("input")!.checked = ebenen.has(id);
    geaendert();
  }));
}
