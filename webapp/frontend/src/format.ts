// Zahlen und Texte für die Anzeige (Format der gewählten Sprache, sichere HTML-Ausgabe).

import { gebietsschema, t } from "./i18n";

export function zahl(v: unknown, stellen = 2): string {
  if (v === null || v === undefined || typeof v !== "number" || !Number.isFinite(v)) return "–";
  return v.toLocaleString(gebietsschema(), { minimumFractionDigits: stellen, maximumFractionDigits: stellen });
}

export function ganz(v: unknown): string {
  if (typeof v !== "number" || !Number.isFinite(v)) return "–";
  return Math.round(v).toLocaleString(gebietsschema());
}

/** Text sicher in HTML einsetzen (verhindert, dass fremder Text als HTML ausgeführt wird). */
export function esc(v: unknown): string {
  return String(v ?? "").replace(/[&<>"']/g, (c) =>
    ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" })[c]!);
}

/** Geschätzter Anteil 0..1 als Prozentzahl (ohne Zeichen). Aus endlich vielen Sternen oder Ziehungen folgt nie genau 0 oder 100 %. */
export function prozentZahl(x: number): string {
  if (!Number.isFinite(x)) return "–";
  if (x < 0.001) return `< ${zahl(0.1, 1)}`;
  if (x > 0.999) return `> ${zahl(99.9, 1)}`;
  return zahl(100 * x, 1);
}

export const LICHTJAHRE_PRO_PC = 648_000 / Math.PI * 149_597_870.7 / (299_792.458 * 365.25 * 86_400);      // 3,261563…

/** Restzeit lesbar: "45 min", "3 h 20 min", "2 Tage 5 h". */
export function dauerText(sekunden: number): string {
  if (!Number.isFinite(sekunden) || sekunden < 0) return "–";
  const min = Math.ceil(sekunden / 60);
  if (min < 60) return `${min} min`;
  const h = Math.floor(min / 60);
  if (h < 24) return `${h} h ${min % 60} min`;
  const tage = Math.floor(h / 24);
  return t(tage === 1 ? "zeit.tagStunden" : "zeit.tageStunden", { tage, h: h % 24 });
}

/** "+1,25 Mrd. Jahre" statt "+1.250.000.000 Jahre"; ohneEinheit: nur Zahl + Größenordnung (für die Epoche). */
export function jahrText(jahre: number, ohneEinheit = false): string {
  const vorzeichen = jahre > 0 ? "+" : jahre < 0 ? "−" : "±";
  const b = Math.abs(jahre), gs = gebietsschema();
  const mit = (n: string, schluessel: "zeit.mrdJahre" | "zeit.mioJahre" | "zeit.jahre") =>
    `${vorzeichen}${ohneEinheit && schluessel === "zeit.jahre" ? n : t(ohneEinheit ? (`${schluessel}Kurz` as "zeit.mrdJahreKurz") : schluessel, { n })}`;
  if (b >= 1e9) return mit((b / 1e9).toLocaleString(gs, { maximumFractionDigits: 2 }), "zeit.mrdJahre");
  if (b >= 1e6) return mit((b / 1e6).toLocaleString(gs, { maximumFractionDigits: b >= 1e8 ? 0 : 1 }), "zeit.mioJahre");
  return mit(Math.round(b).toLocaleString(gs), "zeit.jahre");
}
