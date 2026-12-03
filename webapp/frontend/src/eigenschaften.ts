// Sterne nach beliebigen Eigenschaften einfärben und in der Größe verändern.
// Reine Rechnung (ohne Grafik, ohne DOM) – darum einfach testbar.

import type { SternFeld } from "./api";
import { skalenFarbe, sternFarbe } from "./farben";
import { t } from "./i18n";

export interface Eigenschaft {
  id: string;
  titel: string;
  einheit: string;
  /** NaN = für diesen Stern unbekannt */
  wert: (d: SternFeld, i: number) => number;
  /** logarithmische Skala (für Größen, die über Zehnerpotenzen streuen) */
  log?: boolean;
}

export const EIGENSCHAFTEN: Eigenschaft[] = [
  { id: "entfernung", titel: t("eigenschaft.entfernung"), einheit: "pc", wert: (d, i) => d.dist[i], log: true },
  { id: "tempo", titel: t("eigenschaft.tempo"), einheit: "km/s", log: true,
    wert: (d, i) => (Number.isFinite(d.vx[i]) ? Math.hypot(d.vx[i], d.vy[i] || 0, d.vz[i] || 0) : NaN) },
  { id: "leuchtkraft", titel: t("eigenschaft.leuchtkraft"), einheit: "mag", wert: (d, i) => d.abs_g[i] },
  { id: "farbindex", titel: t("eigenschaft.farbe"), einheit: "mag", wert: (d, i) => d.bp_rp[i] },
  { id: "infrarot", titel: t("eigenschaft.infrarot"), einheit: "mag", wert: (d, i) => d.ir_farbe[i] },
  { id: "hoehe", titel: t("eigenschaft.hoehe"), einheit: "pc", wert: (d, i) => d.z[i] },
  { id: "ruwe", titel: t("eigenschaft.ruwe"), einheit: "", wert: (d, i) => d.ruwe[i] },
  { id: "vertrauen", titel: t("panel.vertrauen"), einheit: "", wert: (d, i) => d.fidelity[i] },
];

export const eigenschaft = (id: string): Eigenschaft | undefined => EIGENSCHAFTEN.find((e) => e.id === id);

export interface Bereich { von: number; bis: number }

/**
 * Wertebereich für die Farbskala: 2. bis 98. Perzentil einer Stichprobe. Einzelne Ausreißer
 * würden sonst die ganze Skala zusammendrücken.
 */
export function bereichVon(d: SternFeld, e: Eigenschaft, stichprobe = 20_000): Bereich {
  const schritt = Math.max(1, Math.floor(d.anzahl / stichprobe));
  const werte: number[] = [];
  for (let i = 0; i < d.anzahl; i += schritt) {
    const w = e.wert(d, i);
    if (Number.isFinite(w)) werte.push(w);
  }
  if (!werte.length) return { von: 0, bis: 1 };
  werte.sort((a, b) => a - b);
  const von = werte[Math.floor(werte.length * 0.02)], bis = werte[Math.min(werte.length - 1, Math.floor(werte.length * 0.98))];
  return bis > von ? { von, bis } : { von, bis: von + 1 };
}

/** Wert -> 0..1 innerhalb des Bereichs (NaN bleibt NaN). */
export function anteil(wert: number, b: Bereich, log = false): number {
  if (!Number.isFinite(wert)) return NaN;
  const t = log
    ? (Math.log10(1 + Math.max(0, wert)) - Math.log10(1 + Math.max(0, b.von))) / (Math.log10(1 + Math.max(0, b.bis)) - Math.log10(1 + Math.max(0, b.von)) || 1)
    : (wert - b.von) / (b.bis - b.von);
  return Math.min(1, Math.max(0, t));
}

export const FARBE_UNBEKANNT: [number, number, number] = [0.25, 0.27, 0.32];

/** Farbe je Stern (RGB 0..1, hintereinander). modus "stern" = echte Sternfarbe. */
export function farbenFuer(d: SternFeld, modus: string): { farben: Float32Array; bereich: Bereich | null } {
  const farben = new Float32Array(d.anzahl * 3);
  const e = eigenschaft(modus);
  const bereich = e ? bereichVon(d, e) : null;
  for (let i = 0; i < d.anzahl; i++) {
    let rgb: [number, number, number];
    if (!e) rgb = sternFarbe(d.bp_rp[i]);
    else {
      const t = anteil(e.wert(d, i), bereich!, e.log);
      rgb = Number.isNaN(t) ? FARBE_UNBEKANNT : skalenFarbe(t);
    }
    farben.set(rgb, i * 3);
  }
  return { farben, bereich };
}

/** Grundgröße aus der absoluten Helligkeit: hellere Sterne größer (Leuchtkraft^~0,3). */
export function leuchtGroesse(absG: number): number {
  return Number.isFinite(absG) ? Math.min(6, Math.max(0.7, Math.pow(10, -0.12 * (absG - 10)))) : 1;
}

/** Größe je Stern. modus: "helligkeit" (Standard), "gleich" oder die id einer Eigenschaft. */
export function groessenFuer(d: SternFeld, modus: string): Float32Array {
  const g = new Float32Array(d.anzahl);
  const e = eigenschaft(modus);
  const bereich = e ? bereichVon(d, e) : null;
  for (let i = 0; i < d.anzahl; i++) {
    if (e) {
      const t = anteil(e.wert(d, i), bereich!, e.log);
      g[i] = Number.isNaN(t) ? 0.7 : 0.7 + 4.3 * t * t;          // quadratisch: große Werte stechen heraus
    } else g[i] = modus === "gleich" ? 1.6 : leuchtGroesse(d.abs_g[i]);
  }
  return g;
}
