// Auswertung einer Stern-Auswahl (z. B. aus dem Lasso). Reine Rechnung, testbar.

import { EBENEN_BITS } from "./ansicht";
import type { SternFeld } from "./api";

export type Punkt = [number, number];

/** Liegt (x, y) innerhalb des Vielecks? (Strahl-Verfahren: ungerade Zahl von Kanten-Schnitten) */
export function punktInVieleck(x: number, y: number, vieleck: Punkt[]): boolean {
  let drin = false;
  for (let i = 0, j = vieleck.length - 1; i < vieleck.length; j = i++) {
    const [xi, yi] = vieleck[i], [xj, yj] = vieleck[j];
    if ((yi > y) !== (yj > y) && x < ((xj - xi) * (y - yi)) / (yj - yi) + xi) drin = !drin;
  }
  return drin;
}

const median = (a: number[]) => {
  if (!a.length) return NaN;
  const s = [...a].sort((x, y) => x - y), m = s.length >> 1;
  return s.length % 2 ? s[m] : (s[m - 1] + s[m]) / 2;
};

export interface Kennzahlen {
  anzahl: number;
  distMedian: number; distMin: number; distMax: number;
  tempoMedian: number;
  mitRadialgeschwindigkeit: number;
  unzuverlaessig: number;
  /** Treffer je Ebene, Reihenfolge wie EBENEN_BITS */
  detektoren: number[];
}

export function kennzahlen(d: SternFeld, indizes: Iterable<number>, unzuverlaessigBit: number): Kennzahlen {
  const dist: number[] = [], tempo: number[] = [];
  const detektoren = EBENEN_BITS.map(() => 0);
  let anzahl = 0, rv = 0, schlecht = 0, min = Infinity, max = -Infinity;
  for (const i of indizes) {
    anzahl++;
    const e = d.dist[i];
    if (Number.isFinite(e)) { dist.push(e); min = Math.min(min, e); max = Math.max(max, e); }
    if (Number.isFinite(d.vx[i])) tempo.push(Math.hypot(d.vx[i], d.vy[i] || 0, d.vz[i] || 0));
    if (d.rv_bekannt[i]) rv++;
    if (d.flags[i] & unzuverlaessigBit) schlecht++;
    EBENEN_BITS.forEach(([, bit], k) => { if (d.flags[i] & bit) detektoren[k]++; });
  }
  return {
    anzahl, distMedian: median(dist), distMin: dist.length ? min : NaN, distMax: dist.length ? max : NaN,
    tempoMedian: median(tempo), mitRadialgeschwindigkeit: rv, unzuverlaessig: schlecht, detektoren,
  };
}

/** Auswahl als CSV-Text. Gaia-Nummern stehen als Text darin (19 Stellen, exakt). */
export function alsCsv(d: SternFeld, indizes: Iterable<number>): string {
  const z = (v: number, n = 4) => (Number.isFinite(v) ? v.toFixed(n) : "");
  const zeilen = ["source_id,x_pc,y_pc,z_pc,distanz_pc,vx_kms,vy_kms,vz_kms,bp_rp,abs_g,ruwe,w1_w3,vertrauen,detektor_bits"];
  for (const i of indizes) {
    zeilen.push([d.id.at(i), z(d.x[i]), z(d.y[i]), z(d.z[i]), z(d.dist[i]), z(d.vx[i], 2), z(d.vy[i], 2), z(d.vz[i], 2),
      z(d.bp_rp[i], 3), z(d.abs_g[i], 3), z(d.ruwe[i], 3), z(d.ir_farbe[i], 3), z(d.fidelity[i], 3), String(d.flags[i])].join(","));
  }
  return zeilen.join("\n") + "\n";
}

/** Stellen der gesuchten Gaia-Nummern im Feld (EIN Durchlauf, auch bei Millionen Sternen schnell). */
export function stellenVon(d: SternFeld, ids: Iterable<string>): Map<string, number> {
  return d.id.stellen(ids);
}
