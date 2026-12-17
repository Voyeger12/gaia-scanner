// Tests für die reine Logik der Stern-Werkzeuge (Einfärben, Größe, Lasso-Auswertung).
import { describe, expect, it } from "vitest";
import * as THREE from "three";
import type { SternFeld } from "./api";
import { Sternnummern } from "./nummern";
import { FOKUS_STERNE, fokusAnteil, sterneImKreis } from "./belichtung";
import { alsCsv, kennzahlen, punktInVieleck, stellenVon } from "./auswahl";
import { anteil, bereichVon, eigenschaft, EIGENSCHAFTEN, FARBE_UNBEKANNT, farbenFuer, groessenFuer, leuchtGroesse } from "./eigenschaften";

function feld(n: number): SternFeld {
  const f = (w: (i: number) => number) => Float32Array.from({ length: n }, (_, i) => w(i));
  const u = (w: (i: number) => number) => Uint8Array.from({ length: n }, (_, i) => w(i));
  return {
    anzahl: n, id: Sternnummern.aus(Array.from({ length: n }, (_, i) => `44728321309425759${String(10 + i).padStart(2, "0").slice(-2)}`)),
    x: f((i) => i), y: f(() => 0), z: f((i) => i - n / 2),
    vx: f((i) => (i === 3 ? NaN : 10)), vy: f(() => 0), vz: f(() => 0),
    bp_rp: f(() => 1), abs_g: f((i) => i), dist: f((i) => 10 + i), ruwe: f(() => 1),
    flags: u((i) => (i === 1 ? 1 : i === 2 ? 16 : i === 4 ? 2 | 8 : 0)),
    planeten: u(() => 0), argus: u(() => 0), rv_bekannt: u((i) => (i % 2 ? 1 : 0)),
    ir_farbe: f((i) => (i === 0 ? NaN : i / 10)), fidelity: f(() => 0.9),
  };
}

describe("Freies Einfärben", () => {
  it("jede Eigenschaft liefert Farben für alle Sterne", () => {
    const d = feld(100);
    for (const e of EIGENSCHAFTEN) {
      const { farben, bereich } = farbenFuer(d, e.id);
      expect(farben.length).toBe(300);
      expect(bereich!.bis).toBeGreaterThan(bereich!.von);
      expect(farben.every((v) => v >= 0 && v <= 1)).toBe(true);
    }
    expect(farbenFuer(d, "stern").bereich).toBeNull();
  });

  it("unbekannte Werte werden grau, Ausreißer bestimmen die Skala nicht", () => {
    const d = feld(100);
    const { farben } = farbenFuer(d, "infrarot");
    expect([...farben.slice(0, 3)]).toEqual(FARBE_UNBEKANNT.map((v) => Math.fround(v)));
    d.ruwe.fill(1); d.ruwe[7] = 500; d.ruwe[8] = 1.2; for (let i = 20; i < 60; i++) d.ruwe[i] = 1.4;
    expect(bereichVon(d, eigenschaft("ruwe")!).bis).toBeLessThan(2);
    expect(anteil(500, { von: 1, bis: 2 })).toBe(1);
    expect(anteil(NaN, { von: 1, bis: 2 })).toBeNaN();
  });

  it("Größe nach Eigenschaft, Leuchtkraft oder gleich", () => {
    const d = feld(50);
    expect(new Set(groessenFuer(d, "gleich")).size).toBe(1);
    const nachEntfernung = groessenFuer(d, "entfernung");
    expect(nachEntfernung[49]).toBeGreaterThan(nachEntfernung[1]);
    expect(groessenFuer(d, "helligkeit")[0]).toBeCloseTo(leuchtGroesse(0), 4);
  });
});

describe("Lasso-Auswahl", () => {
  it("erkennt Punkte in einem eingebuchteten Vieleck", () => {
    const l: [number, number][] = [[0, 0], [10, 0], [10, 3], [3, 3], [3, 10], [0, 10]];
    expect(punktInVieleck(1, 8, l)).toBe(true);
    expect(punktInVieleck(8, 1, l)).toBe(true);
    expect(punktInVieleck(8, 8, l)).toBe(false);          // in der Einbuchtung
    expect(punktInVieleck(-1, 1, l)).toBe(false);
  });

  it("zählt Kennzahlen der Auswahl", () => {
    const k = kennzahlen(feld(10), [1, 2, 3, 4], 16);
    expect(k.anzahl).toBe(4);
    expect(k.distMedian).toBeCloseTo(12.5);
    expect([k.distMin, k.distMax]).toEqual([11, 14]);
    expect(k.detektoren).toEqual([1, 1, 0, 1, 0]);             // zuletzt: Infrarot mit offener Herkunft
    expect(k.unzuverlaessig).toBe(1);
    expect(k.mitRadialgeschwindigkeit).toBe(2);
    expect(k.tempoMedian).toBeCloseTo(10);                // Stern ohne Bewegung zählt nicht
  });

  it("CSV behält die 19-stelligen Nummern exakt; Suche über Nummern", () => {
    const d = feld(5);
    const zeilen = alsCsv(d, [0, 4]).trim().split("\n");
    expect(zeilen).toHaveLength(3);
    expect(zeilen[1].startsWith("4472832130942575910,")).toBe(true);
    expect(zeilen[1].split(",")[11]).toBe("");            // unbekannte Infrarot-Farbe bleibt leer
    expect([...stellenVon(d, [d.id.at(3), "gibtsnicht"])]).toEqual([[d.id.at(3), 3]]);
  });
});

describe("Fokus unter der Maus", () => {
  it("hebt in dichten Feldern nur eine begrenzte Zahl hervor", () => {
    expect(fokusAnteil(10)).toBe(1);
    expect(fokusAnteil(10 * FOKUS_STERNE)).toBeCloseTo(0.1);
  });

  it("schätzt die Sterne im Kreis um die Maus", () => {
    const kamera = new THREE.PerspectiveCamera(60, 1, 0.1, 1000);
    kamera.position.set(0, 0, 100); kamera.lookAt(0, 0, 0); kamera.updateMatrixWorld();
    const n = 1000, pos = new Float32Array(n * 3);          // alle genau in der Bildmitte
    const e = { pos, hell: new Float32Array(n).fill(1), sicht: new Float32Array(n).fill(1), marker: new Float32Array(n),
      anzahl: n, kamera, uRef: 20, uGroesse: 1, pixelRatio: 1, breite: 800, hoehe: 800 };
    expect(sterneImKreis(e, 400, 400, 50)).toBeCloseTo(n);
    expect(sterneImKreis(e, 100, 100, 50)).toBe(0);
  });
});
