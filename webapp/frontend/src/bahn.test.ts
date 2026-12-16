// Das Bahnmodell der Oberfläche muss EXAKT dieselben Bahnen liefern wie scanner/physik.py.
// Die Vergleichswerte wurden mit physik.epizykel_position erzeugt (gleiche Parameter wie config.toml).
import { describe, expect, it } from "vitest";
import { aufBahn, bahnParameter, bahnPunkt, fuehrungsradius, kreisgeschwindigkeit, mittelebeneZ, type Bahnmodell } from "./bahn";

const M: Bahnmodell = {
  sgra: { x: 8178, y: -8, z: -6.6 }, vSonne: [11.1, 248.5, 7.25], vKreis: 236.3, steigung: -0.0017,
  zSonne: 20.8, nuSonne: 0.074, r0: 8178, skalenlaenge: 2600, maxHoehe: 1000, ausblenden: [2, 8],
};
const STERNE = [[0, 0, 0, 0, 0, 0], [120, -80, 35, 25, -12, 8], [-300, 500, -60, -40, 30, -15], [2000, -1500, 100, 60, -80, 20]];
const PYTHON: [number, number[][]][] = [
  [57, [[9566.6500, 8527.5528, -92.3058], [11212.0494, 6703.5030, -212.6257], [5750.7747, 11615.3100, -4.8115], [10582.7676, 5875.0979, 32.7669]]],
  [333, [[16261.4116, 919.8237, -71.8632], [13754.3637, -4525.7130, 87.1698], [4680.5815, 8368.9857, 145.2632], [1824.3360, 149.1682, -234.3291]]],
];

function position(stern: number[], t: number) {
  const q = bahnParameter(M, ...(stern as [number, number, number, number, number, number]));
  return bahnPunkt(q.slice(0, 4), q.slice(4, 8), 0, q.slice(8, 10), 0, t, M);
}

describe("Bahnmodell (kosmische Zeitachse)", () => {
  it("liefert heute genau die gemessenen Positionen", () => {
    for (const s of STERNE) {
      const p = position(s, 0);
      expect(Math.max(Math.abs(p.x - s[0]), Math.abs(p.y - s[1]), Math.abs(p.z - s[2]))).toBeLessThan(1e-6);
    }
  });

  it("stimmt mit scanner/physik.py überein (auf 1 mm … 1 pc nach Hunderten Millionen Jahren)", () => {
    for (const [t, erwartet] of PYTHON) {
      STERNE.forEach((s, i) => {
        const p = position(s, t);
        expect(Math.hypot(p.x - erwartet[i][0], p.y - erwartet[i][1], p.z - erwartet[i][2])).toBeLessThan(0.01);
      });
    }
  });

  it("Führungsradius löst R · v(R) = Drehimpuls; Mittelebene geht durch Sgr A*", () => {
    const rg = fuehrungsradius(8000 * 240, M);
    expect(rg * kreisgeschwindigkeit(rg, M)).toBeCloseTo(8000 * 240, 6);
    expect(mittelebeneZ(M.sgra.x, M)).toBeCloseTo(M.sgra.z, 9);
    expect(mittelebeneZ(0, M)).toBeCloseTo(-M.zSonne, 9);
  });
});

describe("Position auf der genauen Bahn (galpy)", () => {
  const punkte = [[-10, 0, 0, 0], [0, 10, 0, 0], [10, 10, 20, 0]];
  it("linear zwischen Nachbarpunkten, außerhalb des Zeitraums nichts", () => {
    expect(aufBahn(punkte, -5)).toEqual({ x: 5, y: 0, z: 0 });
    expect(aufBahn(punkte, 0)).toEqual({ x: 10, y: 0, z: 0 });
    expect(aufBahn(punkte, 7.5)).toEqual({ x: 10, y: 15, z: 0 });
    expect(aufBahn(punkte, 11)).toBeNull();
    expect(aufBahn([], 0)).toBeNull();
  });
});

describe("Grenzen der Näherung", () => {
  it("Steile/exzentrische Bahnen gelten als nicht darstellbar, rückläufige Kreisbahnen schon – wie in Python", () => {
    expect(bahnParameter(M, 0, 0, 0, 0, 0, 0)[10]).toBe(1);                     // Sonne
    expect(bahnParameter(M, 120, -80, 35, 25, -12, 8)[10]).toBe(1);             // normaler Scheibenstern
    expect(bahnParameter(M, 50, 20, 10, -40, -480, 30)[10]).toBe(1);            // rückläufig, fast kreisförmig: läuft andersherum
    expect(bahnParameter(M, 50, 20, 10, 20, -30, 150)[10]).toBe(0);             // schwingt > 1 kpc aus der Scheibe
  });
});
