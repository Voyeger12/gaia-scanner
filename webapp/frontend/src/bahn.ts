// Gemeinsame Grundlagen für Bahnen – reine Rechnung, ohne Grafik. Die Bahnrechnung selbst steht in bahnfeld.ts.

/** 1 km/s = 1,022712165… pc pro Million Jahre (1 AE = 149 597 870,7 km, 1 pc = 648 000/π AE) – wie scanner/physik.py */
export const PC_PRO_MYR_PRO_KMS = (1e6 * 365.25 * 86_400) / ((149_597_870.7 * 648_000) / Math.PI);

export interface Punkt3 { x: number; y: number; z: number }

/** Position auf einer berechneten Bahn (Punkte [t, x, y, z], nach t sortiert) zur Zeit t – linear
 *  zwischen den Nachbarpunkten. null außerhalb des berechneten Zeitraums. */
export function aufBahn(punkte: number[][], tMyr: number): Punkt3 | null {
  if (!punkte.length || tMyr < punkte[0][0] || tMyr > punkte[punkte.length - 1][0]) return null;
  let lo = 0, hi = punkte.length - 1;
  while (hi - lo > 1) { const m = (lo + hi) >> 1; if (punkte[m][0] <= tMyr) lo = m; else hi = m; }
  const a = punkte[lo], b = punkte[hi], f = b[0] > a[0] ? (tMyr - a[0]) / (b[0] - a[0]) : 0;
  return { x: a[1] + f * (b[1] - a[1]), y: a[2] + f * (b[2] - a[2]), z: a[3] + f * (b[3] - a[3]) };
}
