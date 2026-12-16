// @vitest-environment node
// Vergleichsbahnen: galpy (physik.integriere_bahn, McMillan17). Dass Tabelle und Vergleichsbahnen zu galpy passen, prüft
// tests/test_kraftfeld.py – hier wird nur gerechnet.
import { readFileSync } from "node:fs";
import { describe, expect, it } from "vitest";
import { PC_PRO_MYR_PRO_KMS } from "./bahn";
import { BahnVerfolger, SCHRITT_MYR, beschleunigung, integriere, kartenOrt, liesKraftfeld, startZustand, type Zustand } from "./bahnfeld";
import referenz from "./tabellen/bahnfeld.referenz.json";

const roh = readFileSync(new URL("./tabellen/kraftfeld.bin", import.meta.url));
const datei = roh.buffer.slice(roh.byteOffset, roh.byteOffset + roh.byteLength) as ArrayBuffer;
const FELD = liesKraftfeld(datei);
const SONNE = referenz.sonne as { hoehePc: number; pekuliarKms: [number, number, number] };
type Sechs = [number, number, number, number, number, number];
const start = (i: number): Zustand => startZustand(FELD, SONNE, ...(referenz.sterne[i].start as Sechs));
const abstand = (p: { x: number; y: number; z: number }, o: number[]) => Math.hypot(p.x - o[1], p.y - o[2], p.z - o[3]);

describe("Bahnen im Milchstraßen-Potential", () => {
  it("stimmen mit galpy überein: Scheibe, dicke Scheibe und Halo, vorwärts und rückwärts", () => {
    // gemessen 16.12.2026: höchstens 0,04 pc bei 57 Mio., 0,21 pc bei 370 Mio. und 0,65 pc bei 1 Mrd. Jahren (Weg rund 240 000 pc)
    expect(referenz.sterne.length).toBe(9);
    referenz.sterne.forEach((s, i) => {
      const bahn = new BahnVerfolger(FELD, SONNE, start(i));
      for (const o of s.orte) {
        const grenze = Math.abs(o[0]) < 60 ? 0.06 : Math.abs(o[0]) < 400 ? 0.3 : 0.9;
        expect(abstand(bahn.ort(o[0]), o), `Stern ${i}, ${o[0]} Myr`).toBeLessThan(grenze);
      }
    });
  });

  it("heute steht jeder Stern genau an seinem gemessenen Ort", () => {
    referenz.sterne.forEach((s, i) => {
      const p = kartenOrt(FELD, SONNE, start(i));
      expect(Math.hypot(p.x - s.start[0], p.y - s.start[1], p.z - s.start[2])).toBeLessThan(1e-8);
    });
  });

  it("Ort hängt nur von der Zeit ab, nicht vom Weg des Reglers", () => {
    const direkt = new BahnVerfolger(FELD, SONNE, start(5)).ort(123.4);
    const hin = new BahnVerfolger(FELD, SONNE, start(5));
    for (const t of [700, -250.2, 0.3, 500, 123.4]) hin.ort(t);
    const p = hin.ort(123.4);
    expect(Math.hypot(p.x - direkt.x, p.y - direkt.y, p.z - direkt.z)).toBeLessThan(1e-6);
  });

  it("Drehimpuls um die Achse bleibt erhalten; Schritte sind umkehrbar", () => {
    for (const i of [2, 5, 6]) {
      const q = start(i), lz = q[0] * q[4] - q[1] * q[3], vorher = q.slice();
      integriere(FELD, q, SCHRITT_MYR, 800);
      expect(Math.hypot(q[0] - vorher[0], q[1] - vorher[1])).toBeGreaterThan(100);        // er hat sich wirklich bewegt
      expect((q[0] * q[4] - q[1] * q[3]) / lz).toBeCloseTo(1, 9);
      integriere(FELD, q, -SCHRITT_MYR, 800);
      expect(Math.hypot(q[0] - vorher[0], q[1] - vorher[1], q[2] - vorher[2])).toBeLessThan(1e-4);
    }
  });

  it("Beschleunigung: zeigt zum Zentrum und zur Scheibe, außerhalb der Tabelle wie eine Punktmasse", () => {
    const a = new Float64Array(3), b = new Float64Array(3);
    beschleunigung(FELD, 3000, -4000, 200, a);
    expect(a[0]).toBeLessThan(0); expect(a[1]).toBeGreaterThan(0); expect(a[2]).toBeLessThan(0);
    expect(a[0] / a[1]).toBeCloseTo(-3 / 4, 9);
    beschleunigung(FELD, 3000, -4000, -200, b);
    expect(b[2]).toBeCloseTo(-a[2], 12);
    beschleunigung(FELD, FELD.maxPc * 0.9999, 0, 0, a); beschleunigung(FELD, FELD.maxPc * 3, 0, 0, b);
    expect(b[0] / a[0]).toBeCloseTo(1 / 9, 3);
  });

  it("Stern auf einer Kreisbahn bleibt auf dem Kreis", () => {
    const a = new Float64Array(3);
    beschleunigung(FELD, 6000, 0, 0, a);
    const v = Math.sqrt(-a[0] * 6000), q = Float64Array.of(6000, 0, 0, 0, v, 0);
    for (let n = 0; n < 20; n++) { integriere(FELD, q, SCHRITT_MYR, 100); expect(Math.hypot(q[0], q[1])).toBeCloseTo(6000, 1); }
    expect(Math.atan2(q[1], q[0])).not.toBeCloseTo(0, 1);
  });

  it("Sonne: Umlauf um das Zentrum und Schwingung durch die Scheibe wie aus Beobachtungen bekannt", () => {
    const q = start(8);
    let winkel = 0, alt = Math.atan2(q[1], q[0]), umlauf = 0, hoehe = q[2];
    const durchgaenge: number[] = [];
    for (let n = 1; n <= 2000; n++) {
      integriere(FELD, q, SCHRITT_MYR, 1);
      const w = Math.atan2(q[1], q[0]);
      winkel += Math.atan2(Math.sin(w - alt), Math.cos(w - alt)); alt = w;
      if (!umlauf && Math.abs(winkel) >= 2 * Math.PI) umlauf = n * SCHRITT_MYR;
      if (Math.sign(q[2]) !== Math.sign(hoehe)) durchgaenge.push(n * SCHRITT_MYR);
      hoehe = q[2];
    }
    expect(umlauf).toBeGreaterThan(200); expect(umlauf).toBeLessThan(240);
    const periode = (2 * (durchgaenge[durchgaenge.length - 1] - durchgaenge[0])) / (durchgaenge.length - 1);
    expect(periode).toBeGreaterThan(70); expect(periode).toBeLessThan(100);
  });

  it("rückläufige Sterne laufen andersherum; über kurze Zeit gilt die gemessene Geschwindigkeit", () => {
    const lz = (vy: number) => { const q = startZustand(FELD, SONNE, 50, 20, 10, -40, vy, 30); integriere(FELD, q, SCHRITT_MYR, 500); return q[0] * q[4] - q[1] * q[3]; };
    expect(Math.sign(lz(-480))).toBe(-Math.sign(lz(0)));
    const v = [30, -20, 10], dt = 0.001, sonne = new BahnVerfolger(FELD, SONNE, start(8)).ort(dt);
    const p = new BahnVerfolger(FELD, SONNE, startZustand(FELD, SONNE, 20, -15, 5, 30, -20, 10)).ort(dt);
    [p.x - sonne.x - 20, p.y - sonne.y + 15, p.z - sonne.z - 5].forEach((weg, n) => expect(weg / (v[n] * PC_PRO_MYR_PRO_KMS * dt)).toBeCloseTo(1, 3));
  });

  it("beschädigte Tabelle wird abgelehnt", () => {
    expect(() => liesKraftfeld(datei.slice(0, datei.byteLength - 8))).toThrow(/Kraftfeld/);
  });
});
