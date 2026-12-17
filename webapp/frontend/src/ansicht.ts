// Was eine "Ansicht" ist: ein Satz Sterne + woher Details kommen. Dazu die Übersetzung der Flag-Bits in Ringe, Farben und Sichtbarkeit.
// Übergabe: galaxis.ts baut eine Ansicht, main.ts zeigt sie. Reine Rechnung, ohne Grafik und ohne Seite.

import type * as THREE from "three";
import type { Bahn, Haufensuche, KandidatQuelle, Lichtkurve, LiveDaten, Mitbeweger, Planet, SternDetails, SternFeld } from "./api";
import { ARGUS_FARBE, DETEKTOR_FARBEN, MEHRFACH_FARBE, PLANETEN_FARBE, sternFarbe } from "./farben";

// Reihenfolge = Index der Ringfarbe im Shader
export const DETEKTOR_REIHE = ["infrarot_ueberschuss", "unsichtbare_begleiter", "schnelllaeufer", "hr_sonderlinge"];
export const MARKER_MEHRFACH = 4, MARKER_PLANET = 5, MARKER_OFFEN = 6, MARKER_ARGUS = 7;
/** Infrarot-Überschuss klar gemessen, Herkunft offen: eigene Ebene, aber kein Detektor (zählt nicht für „mehrfach“). Wie OFFEN_BIT auf dem Server. */
export const OFFEN_BIT = 32;
/** Ringfarbe je Markierung (Index = Wert in markiere). Einzige Quelle: Shader und Sternschicht richten sich nach der Länge dieser Liste. */
export const MARKER_FARBEN = [...DETEKTOR_REIHE.map((n) => DETEKTOR_FARBEN[n]), MEHRFACH_FARBE, PLANETEN_FARBE, DETEKTOR_FARBEN.infrarot_offen, ARGUS_FARBE];
/** Alle Ebenen mit Markierung: Name -> Bit im Flag-Byte. */
export const EBENEN_BITS: [string, number][] = [...DETEKTOR_REIHE.map((n, k): [string, number] => [n, 1 << k]), ["infrarot_offen", OFFEN_BIT]];
/** Bit im Flag-Byte: Messung unzuverlässig (kein Detektor, wie QUALITAET_BIT auf dem Server). */
export const QUALITAET_BIT = 16;
export const DETEKTOR_MASKE = 15;
export const FARBE_UNZUVERLAESSIG: [number, number, number] = [0.36, 0.34, 0.33];

export interface Ansicht {
  art: "galaxis";
  feld: SternFeld;
  planeten: Planet[];
  radius: number;               // Ausdehnung in pc (für Farbskalen)
  demo: boolean;
  release: string;
  stern: (id: string) => Promise<SternDetails>;
  live: (id: string) => Promise<LiveDaten>;
  kandidatQuelle: KandidatQuelle;   // damit die Prüfliste den Stern auf dem Server findet
  mitbeweger: { standard: { radius_pc: number; max_dv_kms: number }; suche: (id: string, radius: number, dv: number) => Promise<Mitbeweger> };
  bahn: (id: string) => Promise<Bahn>;
  lichtkurve: (id: string) => Promise<Lichtkurve>;
  gruppen: { standard: { radius_pc: number; max_radius_pc: number }; suche: (id: string, radius: number) => Promise<Haufensuche> };
}

export interface AnsichtOptionen {
  kamera: boolean;              // true = Kamera + Raster neu setzen, false = Ansicht behalten (Nachladen)
  zentrum?: THREE.Vector3;
  rasterRadius?: number;
  mitRichtungen?: boolean;
}

/** Was im Reiter "Ebenen" eingestellt ist. */
export interface Anzeige {
  ebenen: ReadonlySet<string>;                     // eingeschaltete Detektoren, "planeten" und "argus"
  nurMarkierte: boolean;
  unzuverlaessigAus: boolean;
  hervorgehoben: ReadonlySet<number> | null;      // HR-Rechteck, Lasso oder Mitbeweger
}

/** Ring (−1 = keiner, sonst Index der Ringfarbe) und Sichtbarkeit (0 versteckt, 0,1 abgedunkelt, 1 normal) für jeden Stern. */
export function markiere(d: Pick<SternFeld, "anzahl" | "flags" | "planeten" | "argus">, a: Anzeige): { marker: Float32Array; sicht: Float32Array } {
  const marker = new Float32Array(d.anzahl), sicht = new Float32Array(d.anzahl);
  const aktiveBits = DETEKTOR_REIHE.reduce((s, n, k) => (a.ebenen.has(n) ? s | (1 << k) : s), 0);
  const offenAn = a.ebenen.has("infrarot_offen");
  for (let i = 0; i < d.anzahl; i++) {
    const f = d.flags[i] & aktiveBits;
    let m = -1;
    if (f) m = f & (f - 1) ? MARKER_MEHRFACH : Math.log2(f);        // mehr als ein Bit -> "mehrfach"
    else if (offenAn && d.flags[i] & OFFEN_BIT) m = MARKER_OFFEN;
    else if (a.ebenen.has("argus") && d.argus[i]) m = MARKER_ARGUS;             // der Ring eines Detektors geht vor
    else if (a.ebenen.has("planeten") && d.planeten[i] > 0) m = MARKER_PLANET;
    marker[i] = m;
    const voll = a.hervorgehoben ? a.hervorgehoben.has(i) : !a.nurMarkierte || m >= 0;
    sicht[i] = a.unzuverlaessigAus && d.flags[i] & QUALITAET_BIT ? 0 : voll ? 1 : 0.1;
  }
  return { marker, sicht };
}

/** Farbe eines Punktes im HR-Diagramm. */
export function hrFarbe(bpRp: number, flags: number): string {
  if (flags & QUALITAET_BIT) return "rgb(105,100,96)";
  // RUWE (k = 1) bekommt keine eigene Farbe – zu häufig, würde das Diagramm einfärben
  for (let k = 0; k < DETEKTOR_REIHE.length; k++) {
    if (k !== 1 && flags & (1 << k)) return DETEKTOR_FARBEN[DETEKTOR_REIHE[k]];
  }
  const [r, g, b] = sternFarbe(bpRp);
  return `rgb(${Math.round(r * 220)},${Math.round(g * 220)},${Math.round(b * 235)})`;
}
