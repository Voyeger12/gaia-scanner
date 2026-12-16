// Sternbahnen im Milchstraßen-Potential (McMillan 2017) – reine Rechnung, ohne Grafik.
//
// Für jeden Stern wird die Bewegungsgleichung x'' = a(x) numerisch gelöst. Die Beschleunigung a kommt aus der Tabelle kraftfeld.bin
// (erzeugt von scanner/kraftfeld.py aus galpy). Gleiches Potential, gleiche Sonne wie bei „Bahn berechnen“.
//
// Übergaben:
//   liesKraftfeld   Datei (Aufbau siehe scanner/kraftfeld.py)            -> Kraftfeld
//   startZustand    Ort/Geschwindigkeit in Kartenkoordinaten (pc, km/s)  -> Zustand (pc, pc/Myr, Ruhesystem der Milchstraße)
//   integriere      Zustand + Zahl der Schritte                          -> Zustand
//   kartenOrt       Zustand                                              -> Ort in Kartenkoordinaten (pc)
// Der GPU-Teil (bahngpu.ts) benutzt dieselben Formeln und Zahlen in GLSL.

import type { Punkt3 } from "./bahn";
import { PC_PRO_MYR_PRO_KMS } from "./bahn";

export interface Kraftfeld {
  nr: number; nz: number;
  skalaR: number; skalaZ: number; maxPc: number;
  r0: number;                     // Abstand Sonne – Drehachse (pc)
  v0: number;                     // Kreisgeschwindigkeit bei der Sonne (km/s)
  werte: Float32Array;            // (a_R, a_z) in pc/Myr², Zeilen = |z|, Spalten = R
}

/** Lage und Bewegung der Sonne (kommt aus config.toml über den Server). */
export interface Sonnenlage { hoehePc: number; pekuliarKms: [number, number, number] }

/** [x, y, z, vx, vy, vz] mit dem Zentrum der Milchstraße im Ursprung, z senkrecht zur Scheibe. */
export type Zustand = Float64Array;

/** Schrittweite in Millionen Jahren. Geprüft gegen galpy, siehe bahnfeld.test.ts. */
export const SCHRITT_MYR = 0.5;

/** Beiwerte des Verfahrens (PEFRL, 4. Ordnung, symplektisch: Omelyan, Mryglod & Folk 2002, Comput. Phys. Commun. 146, 188). */
export const XI = 0.1786178958448091, LAMBDA = -0.2123418310626054, CHI = -0.06626458266981849;

export function liesKraftfeld(datei: ArrayBuffer): Kraftfeld {
  const n = new DataView(datei).getUint32(0, true);
  const k = JSON.parse(new TextDecoder().decode(new Uint8Array(datei, 4, n))) as Record<string, number>;
  const werte = new Float32Array(datei, 4 + n);
  if (werte.length !== k.nr * k.nz * 2) throw new Error(`Kraftfeld: ${werte.length} Werte statt ${k.nr * k.nz * 2}`);
  return { nr: k.nr, nz: k.nz, skalaR: k.skala_r, skalaZ: k.skala_z, maxPc: k.max_pc, r0: k.r0_pc, v0: k.v0_kms, werte };
}

/** Drehung zwischen Karte (Sonne im Ursprung, x zum Zentrum) und Milchstraße. Die Sonne steht hoehePc über der Scheibe. */
export function rahmen(f: Kraftfeld, s: Sonnenlage): { abstand: number; cos: number; sin: number; sonne: [number, number, number] } {
  const abstand = Math.hypot(f.r0, s.hoehePc);
  const [u, v, w] = s.pekuliarKms;
  return { abstand, cos: f.r0 / abstand, sin: s.hoehePc / abstand, sonne: [-u, f.v0 + v, w] };
}

/** Schreibt Ort (ab ort[o]) und Geschwindigkeit (ab tempo[p]) eines Sterns – ohne Zwischenspeicher, für Millionen Sterne. */
export function schreibeStart(r: ReturnType<typeof rahmen>, x: number, y: number, z: number, vx: number, vy: number, vz: number,
  ort: Float32Array | Float64Array, o: number, tempo: Float32Array | Float64Array, p: number): void {
  const k = PC_PRO_MYR_PRO_KMS, a = r.abstand - x;
  const u = -(vx || 0), w = vz || 0;                     // fehlende Geschwindigkeit: relativ zur Sonne 0
  ort[o] = r.cos * a - r.sin * z; ort[o + 1] = y; ort[o + 2] = r.sin * a + r.cos * z;
  tempo[p] = (r.cos * u - r.sin * w + r.sonne[0]) * k;
  tempo[p + 1] = ((vy || 0) + r.sonne[1]) * k;
  tempo[p + 2] = (r.sin * u + r.cos * w + r.sonne[2]) * k;
}

export function startZustand(f: Kraftfeld, s: Sonnenlage, x: number, y: number, z: number, vx: number, vy: number, vz: number): Zustand {
  const q = new Float64Array(6);
  schreibeStart(rahmen(f, s), x, y, z, vx, vy, vz, q, 0, q, 3);
  return q;
}

export function kartenOrt(f: Kraftfeld, s: Sonnenlage, q: ArrayLike<number>): Punkt3 {
  const r = rahmen(f, s);
  return { x: r.abstand - (r.cos * q[0] + r.sin * q[2]), y: q[1], z: -r.sin * q[0] + r.cos * q[2] };
}

/** Gewichte der Kurve dritten Grades durch vier Nachbarpunkte (Lagrange); t = Lage zwischen dem zweiten und dritten. */
function gewichte(t: number, w: Float64Array): void {
  w[0] = (-t * (t - 1) * (t - 2)) / 6; w[1] = ((t + 1) * (t - 1) * (t - 2)) / 2;
  w[2] = (-(t + 1) * t * (t - 2)) / 2; w[3] = ((t + 1) * t * (t - 1)) / 6;
}
const gewR = new Float64Array(4), gewZ = new Float64Array(4);

/** Beschleunigung (pc/Myr²) am Ort (x, y, z): Kurven dritten Grades durch je 4 × 4 Tabellenpunkte; außerhalb der Tabelle nimmt sie mit
 *  dem Quadrat des Abstands ab. Jenseits von R = 0 und z = 0 gilt die Symmetrie: a_R wechselt mit R das Vorzeichen, a_z mit z. */
export function beschleunigung(f: Kraftfeld, x: number, y: number, z: number, aus: Float64Array): void {
  const abstand = Math.hypot(x, y, z), m = abstand > f.maxPc ? f.maxPc / abstand : 1, quer = Math.hypot(x, y);
  const u = Math.min((Math.asinh((quer * m) / f.skalaR) / Math.asinh(f.maxPc / f.skalaR)) * (f.nr - 1), f.nr - 1.001);
  const v = Math.min((Math.asinh((Math.abs(z) * m) / f.skalaZ) / Math.asinh(f.maxPc / f.skalaZ)) * (f.nz - 1), f.nz - 1.001);
  const i = Math.floor(u), j = Math.floor(v), w = f.werte;
  gewichte(u - i, gewR); gewichte(v - j, gewZ);
  let aR = 0, aZ = 0;
  for (let b = 0; b < 4; b++) {
    const zeile = j + b - 1, r = Math.min(Math.abs(zeile), f.nz - 1);
    for (let a = 0; a < 4; a++) {
      const spalte = i + a - 1, o = 2 * (r * f.nr + Math.min(Math.abs(spalte), f.nr - 1)), g = gewR[a] * gewZ[b];
      aR += (spalte < 0 ? -g : g) * w[o]; aZ += (zeile < 0 ? -g : g) * w[o + 1];
    }
  }
  const k = (aR * m * m) / Math.max(quer, 1e-6);
  aus[0] = k * x; aus[1] = k * y; aus[2] = aZ * m * m * Math.sign(z);
}

/** 'schritte' Schritte der Weite h (Myr, negativ = rückwärts). Ändert q an Ort und Stelle. */
export function integriere(f: Kraftfeld, q: Zustand, h: number, schritte: number): Zustand {
  const a = new Float64Array(3);
  const lauf = (c: number) => { q[0] += c * q[3]; q[1] += c * q[4]; q[2] += c * q[5]; };
  const stoss = (c: number) => { beschleunigung(f, q[0], q[1], q[2], a); q[3] += c * a[0]; q[4] += c * a[1]; q[5] += c * a[2]; };
  const aussen = ((1 - 2 * LAMBDA) * h) / 2, innen = LAMBDA * h;
  for (let n = 0; n < schritte; n++) {
    lauf(XI * h); stoss(aussen); lauf(CHI * h); stoss(innen); lauf((1 - 2 * (CHI + XI)) * h); stoss(innen); lauf(CHI * h); stoss(aussen); lauf(XI * h);
  }
  return q;
}

/** Verfolgt EINEN Körper (Sonne, gewählter Stern) zu beliebigen Zeiten. Merkt sich den letzten Gitterpunkt k · SCHRITT_MYR und
 *  rechnet von dort weiter – vorwärts wie rückwärts. Das Ergebnis hängt darum nur von der Zeit ab, nicht vom Weg dorthin. */
export class BahnVerfolger {
  private k = 0;
  private q: Zustand;
  private hilfe = new Float64Array(6);
  constructor(private feld: Kraftfeld, private sonne: Sonnenlage, start: Zustand) { this.q = start.slice(); }

  ort(tMyr: number): Punkt3 {
    const ziel = Math.trunc(tMyr / SCHRITT_MYR);
    if (ziel !== this.k) { integriere(this.feld, this.q, Math.sign(ziel - this.k) * SCHRITT_MYR, Math.abs(ziel - this.k)); this.k = ziel; }
    this.hilfe.set(this.q);
    const rest = tMyr - ziel * SCHRITT_MYR;
    if (rest) integriere(this.feld, this.hilfe, rest, 1);
    return kartenOrt(this.feld, this.sonne, this.hilfe);
  }
}
