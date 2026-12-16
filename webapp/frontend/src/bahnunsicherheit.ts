// Wie genau ist der Ort eines Sterns in ferner Zeit bekannt? Tabelle aus echten Messfehlern: scanner/bahnunsicherheit.py
import tabelle from "./tabellen/bahnunsicherheit.json";

/** Typische Abweichung in pc nach 'jahre' (Vorzeichen egal). Zwischen den gerechneten Zeiten linear in log–log; davor wächst sie proportional zur Zeit. */
export function bahnUnsicherheit(jahre: number, mitRv: boolean): number {
  const t = Math.abs(jahre) / 1e6, x = tabelle.zeit_myr, y = mitRv ? tabelle.mit_rv_pc : tabelle.ohne_rv_pc;
  if (t <= x[0]) return (y[0] * t) / x[0];
  const i = Math.min(x.findIndex((w) => w >= t) < 0 ? x.length - 1 : x.findIndex((w) => w >= t), x.length - 1);
  const anteil = Math.min((Math.log(t) - Math.log(x[i - 1])) / (Math.log(x[i]) - Math.log(x[i - 1])), 1);
  return Math.exp(Math.log(y[i - 1]) + anteil * (Math.log(y[i]) - Math.log(y[i - 1])));
}
