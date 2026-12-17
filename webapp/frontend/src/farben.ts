// Farben: echte Sternfarben aus der Gaia-Farbe BP-RP, plus Farbskalen für andere Ansichten.

/** Grobe Oberflächentemperatur aus BP-RP (Hauptreihe; Stützstellen nach Mamajek-Tabelle). */
const BP_RP_ZU_TEFF: [number, number][] = [
  [-0.35, 30000], [-0.1, 15000], [0.0, 9700], [0.25, 8000], [0.5, 6600],
  [0.82, 5770], [1.0, 5300], [1.4, 4500], [1.84, 3900], [2.5, 3400],
  [3.0, 3150], [4.0, 2800], [5.0, 2400],
];

export function temperaturAusFarbe(bpRp: number): number {
  const t = BP_RP_ZU_TEFF;
  if (bpRp <= t[0][0]) return t[0][1];
  for (let i = 1; i < t.length; i++) {
    if (bpRp <= t[i][0]) {
      const f = (bpRp - t[i - 1][0]) / (t[i][0] - t[i - 1][0]);
      return t[i - 1][1] + f * (t[i][1] - t[i - 1][1]);
    }
  }
  return t[t.length - 1][1];
}

/** Farbe eines Schwarzen Körpers (Näherung nach Tanner Helland), Werte 0..1. */
export function schwarzkoerperFarbe(teff: number): [number, number, number] {
  const t = teff / 100;
  let r: number, g: number, b: number;
  if (t <= 66) {
    r = 255;
    g = 99.4708025861 * Math.log(t) - 161.1195681661;
    b = t <= 19 ? 0 : 138.5177312231 * Math.log(t - 10) - 305.0447927307;
  } else {
    r = 329.698727446 * Math.pow(t - 60, -0.1332047592);
    g = 288.1221695283 * Math.pow(t - 60, -0.0755148492);
    b = 255;
  }
  const k = (v: number) => Math.min(255, Math.max(0, v)) / 255;
  return [k(r), k(g), k(b)];
}

export function sternFarbe(bpRp: number | null): [number, number, number] {
  if (bpRp === null || !Number.isFinite(bpRp)) return [0.8, 0.8, 0.85];
  return schwarzkoerperFarbe(temperaturAusFarbe(bpRp));
}

/** Farbskala "Viridis-artig" (gut für Farbenblinde) für Werte 0..1. */
const SKALA: [number, number, number][] = [
  [0.27, 0.0, 0.33], [0.28, 0.32, 0.55], [0.13, 0.57, 0.55], [0.37, 0.79, 0.38], [0.99, 0.91, 0.14],
];
export function skalenFarbe(wert: number): [number, number, number] {
  const v = Math.min(1, Math.max(0, wert)) * (SKALA.length - 1);
  const i = Math.min(SKALA.length - 2, Math.floor(v));
  const f = v - i;
  return [0, 1, 2].map((k) => SKALA[i][k] + f * (SKALA[i + 1][k] - SKALA[i][k])) as [number, number, number];
}

// Farben der Detektoren (überall gleich: Karte, Listen, HR-Diagramm)
export const DETEKTOR_FARBEN: Record<string, string> = {
  infrarot_ueberschuss: "#ff5b5b",
  infrarot_offen: "#e08a6a",     // blasser als belegt: gleiche Messung, offene Herkunft
  unsichtbare_begleiter: "#5e9bff",
  schnelllaeufer: "#4fd18b",
  hr_sonderlinge: "#d9c24a",     // gelb-oliv: unterscheidbar von der Signalfarbe Bernstein
};
export const PLANETEN_FARBE = "#c58cff";
export const MEHRFACH_FARBE = "#ffffff";
/** Argus meldet, aber kein klassischer Detektor */
export const ARGUS_FARBE = "#ff8ad4";

export function hexZuRgb(hex: string): [number, number, number] {
  const n = parseInt(hex.slice(1), 16);
  return [((n >> 16) & 255) / 255, ((n >> 8) & 255) / 255, (n & 255) / 255];
}

/** Planetenfarbe nach Gleichgewichtstemperatur (heiß = glühend, kalt = eisig). */
export function planetenFarbe(teq: number | null): string {
  if (teq === null) return "#b9a6ff";
  if (teq > 1500) return "#ff7a45";
  if (teq > 800) return "#ffb36b";
  if (teq > 350) return "#e8c99a";
  if (teq > 180) return "#5fd3a5";   // grob "gemäßigt"
  if (teq > 100) return "#6fb6ff";
  return "#b8d8ff";
}
