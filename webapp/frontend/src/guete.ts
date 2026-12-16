// Abschnitt "Wie gut sind die Detektoren?" im Reiter Ebenen: Ergebnisse von scanner/validierung.py
// (eingeschleuste Testfälle, Empfindlichkeitskarte, Goldstandard, Gruppensuche). Nur Anzeige.

import type { Validierung } from "./api";
import { esc, ganz, zahl } from "./format";
import { t } from "./i18n";

const ART_ZU_DETEKTOR: Record<string, string> = {
  infrarot: "infrarot_ueberschuss", unsichtbare_begleiter: "unsichtbare_begleiter",
  schnelllaeufer: "schnelllaeufer", hr_sonderlinge: "hr_sonderlinge",
};
const EINHEIT: Record<string, string> = { infrarot: "mag", unsichtbare_begleiter: "RUWE", schnelllaeufer: "km/s", hr_sonderlinge: "mag" };

const prozent = (v: number | null | undefined) => (v === null || v === undefined ? "–" : `${ganz(100 * v)} %`);

/** HTML des Abschnitts; leer, wenn noch keine Messung vorliegt. titel: Detektorname -> angezeigter Titel. */
export function gueteHtml(v: Validierung | null, titel: (detektor: string) => string): string {
  if (!v || (!v.empfindlichkeit && !v.goldstandard && !v.gruppensuche)) return "";
  const teile: string[] = [`<p class="kleingedruckt">${t("guete.einleitung")}</p>`];      // Titel: aufklappbare Zeile in main.ts
  const e = v.empfindlichkeit;
  if (e) {
    teile.push(`<p class="kleingedruckt">${t("guete.stichprobe", { n: ganz(e.sterne), k: ganz(e.anzahl_je_stufe) })}</p>`);
    for (const [art, a] of Object.entries(e.arten)) {
      const name = titel(ART_ZU_DETEKTOR[art] ?? art);
      const schwelle = a.schwelle_50 === null ? t("guete.nieErreicht") : `${zahl(a.schwelle_50, art === "schnelllaeufer" ? 0 : 2)} ${EINHEIT[art] ?? ""}`;
      teile.push(`<div class="guete-detektor"><b>${esc(name)}</b>
        <div class="kleingedruckt">${t("guete.zeile", { grund: zahl(100 * a.grundrate, 2), schwelle })}</div>
        ${a.karte ? karteHtml(a.karte, EINHEIT[art] ?? "") : ""}</div>`);
    }
  }
  const g = v.goldstandard;
  if (g) {
    const z = Object.entries(g.zusammenfassung).map(([d, s]) =>
      `${esc(titel(d))}: ${t("guete.goldZeile", { gefunden: ganz(s.gefunden), geprueft: ganz(s.geprueft), fehl: ganz(s.fehlalarme), gegen: ganz(s.gegenproben) })}`);
    teile.push(`<div class="guete-detektor"><b>${t("guete.gold")}</b><div class="kleingedruckt">${z.join("<br>")}</div>`
      + (g.bahnloesungen?.geprueft ? `<div class="kleingedruckt">${t(g.bahnloesungen.unabhaengig === false ? "guete.bahnenEigene" : "guete.bahnen", {
        gefunden: ganz(g.bahnloesungen.gefunden), geprueft: ganz(g.bahnloesungen.geprueft), q: prozent(g.bahnloesungen.quote),
        ueber: ganz(g.bahnloesungen.ueber_hauptreihe) })}</div>` : "")
      + (g.hipparcos_gaia?.geprueft ? `<div class="kleingedruckt">${t("guete.pma", {
        auch: ganz(g.hipparcos_gaia.auch_ruwe), geprueft: ganz(g.hipparcos_gaia.geprueft), q: prozent(g.hipparcos_gaia.quote) })}</div>` : "")
      + `</div>`);
  }
  const s = v.gruppensuche;
  if (s && s.haufen) {
    const zeilen = Object.entries(s.nach_entfernung_pc ?? {}).map(([b, w]) => `${esc(b)} pc: ${prozent(w.quote)} (${ganz(w.anzahl)})`);
    teile.push(`<div class="guete-detektor"><b>${t("guete.gruppen")}</b><div class="kleingedruckt">${t("guete.gruppenZeile", {
      gefunden: ganz(s.gefunden), n: ganz(s.haufen) })}<br>${zeilen.join(" · ")}</div></div>`);
  }
  return teile.join("");
}

function karteHtml(k: NonNullable<Validierung["empfindlichkeit"]>["arten"][string]["karte"], einheit: string): string {
  if (!k) return "";
  const kopf = `<tr><th>pc</th>${k.spalten.map((s) => `<th>${esc(s)}</th>`).join("")}</tr>`;
  const zeilen = k.zeilen.map((z, i) => `<tr><th>${esc(z)}</th>${k.quote[i].map((q, j) => {
    const n = k.anzahl[i][j];
    const farbe = q === null ? "transparent" : `rgba(79,209,139,${(0.15 + 0.6 * q).toFixed(2)})`;
    return `<td style="background:${farbe}" title="${n ?? 0} ${t("guete.testfaelle")}">${q === null || !n ? "–" : ganz(100 * q)}</td>`;
  }).join("")}</tr>`).join("");
  return `<details class="guete-karte"><summary>${t("guete.karte", { s: zahl(k.staerke, 2), e: einheit })}</summary>
    <table>${kopf}${zeilen}</table></details>`;
}
