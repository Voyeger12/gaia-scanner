// Bahnmodell für die kosmische Zeitachse (Epizykel-Näherung) – reine Rechnung, ohne Grafik.
// Gleiche Formeln wie scanner/physik.py (epizykel_parameter / epizykel_position); dort ausführlich
// erklärt und getestet. Der Vertex-Shader in karte.ts rechnet die Position genauso.

/** 1 km/s = 1,022712165… pc pro Million Jahre (1 AE = 149 597 870,7 km, 1 pc = 648 000/π AE) – wie scanner/physik.py */
export const PC_PRO_MYR_PRO_KMS = (1e6 * 365.25 * 86_400) / ((149_597_870.7 * 648_000) / Math.PI);

export interface Punkt3 { x: number; y: number; z: number }

/** Parameter des Bahnmodells (kommen aus config.toml über den Server). */
export interface Bahnmodell {
  sgra: Punkt3;
  vSonne: [number, number, number];   // km/s
  vKreis: number;                      // km/s bei der Sonne
  steigung: number;                    // km/s pro pc (Rotationskurve), 0 = flach
  zSonne: number;                      // Höhe der Sonne über der Mittelebene (pc)
  maxHoehe: number;                    // größere senkrechte Schwingung: Näherung ungültig (pc)
  ausblenden: [number, number];        // nicht darstellbare Sterne zwischen diesen Zeiten ausblenden (Myr)
  nuSonne: number;                     // 1/Myr
  r0: number;                          // pc
  skalenlaenge: number;                // pc
}

/** Kreisgeschwindigkeit im Abstand R (km/s), nie unter 20 % des Wertes bei der Sonne. */
export function kreisgeschwindigkeit(R: number, m: Bahnmodell): number {
  return Math.max(m.vKreis + m.steigung * (R - m.r0), 0.2 * m.vKreis);
}

/** Radius der Kreisbahn mit gleichem Drehimpuls: R · v(R) = |Lz| (Lz in km/s · pc). */
export function fuehrungsradius(lz: number, m: Bahnmodell): number {
  const L = Math.abs(lz), s = m.steigung;
  if (s === 0) return L / m.vKreis;
  const c = m.vKreis - s * m.r0;
  const d = c * c + 4 * s * L;
  return d > 0 ? (-c + Math.sqrt(d)) / (2 * s) : L / (0.2 * m.vKreis);
}

/** Höhe der galaktischen Mittelebene an der Stelle x (geht durch Sgr A*, zSonne unter der Sonne). */
export function mittelebeneZ(x: number, m: Bahnmodell): number {
  return -m.zSonne + (x * (m.sgra.z + m.zSonne)) / m.sgra.x;
}

/** Omega und kappa (1/Myr) auf einer Kreisbahn mit Radius R. */
function frequenzen(R: number, m: Bahnmodell): [number, number] {
  const v = kreisgeschwindigkeit(R, m);
  const omega = (v * PC_PRO_MYR_PRO_KMS) / R;
  const beta = Math.min(1, Math.max(-0.5, (m.steigung * R) / v));
  return [omega, omega * Math.sqrt(2 * (1 + beta))];
}

/**
 * Bahnparameter eines Sterns aus heutiger Position (sonnenzentriert, pc) und Geschwindigkeit
 * relativ zur Sonne (km/s). Ergebnis (11 Zahlen):
 *   [Rg, Winkel des Führungszentrums, Omega mit Drehsinn, kappa, a, b, z0, zv, nu, gamma, darstellbar (1/0)]
 * "darstellbar" = 0: die Näherung gilt für diesen Stern nicht (Halo, rückläufig, weit aus der Scheibe).
 */
export function bahnParameter(m: Bahnmodell, x: number, y: number, z: number, vx: number, vy: number, vz: number): number[] {
  const X = x - m.sgra.x, Y = y - m.sgra.y, Z = z - mittelebeneZ(x, m);
  const vX = ((vx || 0) + m.vSonne[0]) * PC_PRO_MYR_PRO_KMS;
  const vY = ((vy || 0) + m.vSonne[1]) * PC_PRO_MYR_PRO_KMS;
  const vZ = ((vz || 0) + m.vSonne[2]) * PC_PRO_MYR_PRO_KMS;
  const R = Math.max(Math.hypot(X, Y), 1e-6);
  const phi = Math.atan2(Y, X);
  const vR = (X * vX + Y * vY) / R;
  const Lz = X * vY - Y * vX;
  const s = Lz >= 0 ? 1 : -1;
  let Rg = Math.max(fuehrungsradius(Lz / PC_PRO_MYR_PRO_KMS, m), 50);
  let [omega, kappa] = frequenzen(Rg, m);
  let a = R - Rg, b = vR / kappa;
  // Nur kleine Abweichungen und nicht im Zentrum -> sonst reine Kreisbahn
  const gueltig = Math.abs(a) < 0.5 * Rg && Rg > 1000 && Math.hypot(a, b) < 0.5 * Rg;
  if (!gueltig) {
    a = 0; b = 0; Rg = R;
    [omega, kappa] = frequenzen(Rg, m);
  }
  const gamma = (2 * omega) / kappa;
  const phig0 = phi - (s * gamma * b) / Rg;
  const nu = Math.min(0.5, Math.max(0.02, m.nuSonne * Math.exp(-(Rg - m.r0) / (2 * m.skalenlaenge))));
  const zv = vZ / nu;
  const darstellbar = gueltig && Math.hypot(Z, zv) < m.maxHoehe ? 1 : 0;
  return [Rg, phig0, s * omega, kappa, a, b, Z, zv, nu, gamma, darstellbar];
}

/**
 * Position zur Zeit t (Millionen Jahre). A = [Rg, phig0, Omega, kappa], B = [a, b, z0, zv],
 * C = [nu, gamma, darstellbar] – jeweils ab den Stellen ia (A, B) bzw. ic (C).
 */
export function bahnPunkt(A: ArrayLike<number>, B: ArrayLike<number>, ia: number, C: ArrayLike<number>, ic: number,
  tMyr: number, m: Bahnmodell): Punkt3 {
  const kt = A[ia + 3] * tMyr, gamma = C[ic + 1];
  const xr = B[ia] * Math.cos(kt) + B[ia + 1] * Math.sin(kt);
  const yr = -gamma * (B[ia] * Math.sin(kt) - B[ia + 1] * Math.cos(kt));
  const R = A[ia] + xr;
  const phi = A[ia + 1] + A[ia + 2] * tMyr + (Math.sign(A[ia + 2]) * yr) / A[ia];
  const nt = C[ic] * tMyr;
  const x = R * Math.cos(phi) + m.sgra.x;
  return { x, y: R * Math.sin(phi) + m.sgra.y, z: B[ia + 2] * Math.cos(nt) + B[ia + 3] * Math.sin(nt) + mittelebeneZ(x, m) };
}

/** Position auf einer berechneten Bahn (Punkte [t, x, y, z], nach t sortiert) zur Zeit t – linear
 *  zwischen den Nachbarpunkten. null außerhalb des berechneten Zeitraums. */
export function aufBahn(punkte: number[][], tMyr: number): Punkt3 | null {
  if (!punkte.length || tMyr < punkte[0][0] || tMyr > punkte[punkte.length - 1][0]) return null;
  let lo = 0, hi = punkte.length - 1;
  while (hi - lo > 1) { const m = (lo + hi) >> 1; if (punkte[m][0] <= tMyr) lo = m; else hi = m; }
  const a = punkte[lo], b = punkte[hi], f = b[0] > a[0] ? (tMyr - a[0]) / (b[0] - a[0]) : 0;
  return { x: a[1] + f * (b[1] - a[1]), y: a[2] + f * (b[2] - a[2]), z: a[3] + f * (b[3] - a[3]) };
}
