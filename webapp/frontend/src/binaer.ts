// Gegenstück zu webapp/binaer.py: liest das kompakte Binärformat der Sterndaten.
// Aufbau: [4 Byte Kopflänge][Kopf-JSON][Spalten, jede ab der nächsten durch 8 teilbaren Position]

type Kuerzel = "f4" | "f8" | "i8" | "u1" | "i4";
const GROESSE: Record<Kuerzel, number> = { f4: 4, f8: 8, i8: 8, u1: 1, i4: 4 };

export type Spalte = Float32Array | Float64Array | BigInt64Array | Uint8Array | Int32Array;

export interface BinaerKopf {
  anzahl: number;
  gesamt: number;
  zufall_grenze: number | null;
  rest_vorhanden: boolean;
  quelle: string;
  detail: boolean;
  spalten: { name: string; typ: Kuerzel; anzahl: number }[];
  [weitere: string]: unknown;      // z. B. Kodierungen der statischen Online-Demo
}

export function dekodiere(puffer: ArrayBuffer): { kopf: BinaerKopf; spalten: Record<string, Spalte> } {
  const laenge = new DataView(puffer).getUint32(0, true);
  const kopf = JSON.parse(new TextDecoder().decode(new Uint8Array(puffer, 4, laenge))) as BinaerKopf;
  const spalten: Record<string, Spalte> = {};
  let position = 4 + laenge;
  for (const s of kopf.spalten) {
    const start = Math.ceil(position / 8) * 8;
    // Die Daten werden NICHT kopiert, sondern direkt als Zahlen-Array "angesehen"
    spalten[s.name] =
      s.typ === "f4" ? new Float32Array(puffer, start, s.anzahl)
      : s.typ === "f8" ? new Float64Array(puffer, start, s.anzahl)
      : s.typ === "i8" ? new BigInt64Array(puffer, start, s.anzahl)
      : s.typ === "i4" ? new Int32Array(puffer, start, s.anzahl)
      : new Uint8Array(puffer, start, s.anzahl);
    position = start + s.anzahl * GROESSE[s.typ];
  }
  return { kopf, spalten };
}

/** Vertrag "Katalog → Oberfläche": Name und Datentyp je Stern-Spalte. Dieselbe Liste steht in scanner/vertraege.py (STERNE_BINAER). */
export const STERN_SPALTEN = {
  id: "i8", x: "f4", y: "f4", z: "f4", vx: "f4", vy: "f4", vz: "f4", bp_rp: "f4", abs_g: "f4", distanz_pc: "f4", ruwe: "f4",
  ir_farbe: "f4", fidelity: "f4", flags: "u1", rv_bekannt: "u1", planeten: "u1", argus: "u1",
} as const;

type Feld<K extends Kuerzel> = K extends "f4" ? Float32Array : K extends "u1" ? Uint8Array : K extends "i8" ? BigInt64Array : never;
export type SternSpalten = { [N in keyof typeof STERN_SPALTEN]: Feld<(typeof STERN_SPALTEN)[N]> };

/** Nur für die Online-Demo: Ihre Sterndatei kann älter sein als die Argus-Ansicht. Ohne die Spalte gilt "keine Meldung"; alles andere bleibt Pflicht. */
export function ohneArgusLesbar(kopf: BinaerKopf, spalten: Record<string, Spalte>): { kopf: BinaerKopf; spalten: Record<string, Spalte> } {
  if (kopf.spalten.some((s) => s.name === "argus")) return { kopf, spalten };
  return { kopf: { ...kopf, spalten: [...kopf.spalten, { name: "argus", typ: "u1", anzahl: kopf.anzahl }] },
           spalten: { ...spalten, argus: new Uint8Array(kopf.anzahl) } };
}

/** Prüft den Vertrag beim Empfang: alle Spalten da, richtiger Typ, richtige Länge. Sonst zeigte die Karte still falsche Sterne. */
export function pruefeSterne(kopf: BinaerKopf, spalten: Record<string, Spalte>): SternSpalten {
  const typ = new Map(kopf.spalten.map((s) => [s.name, s.typ]));
  const falsch = Object.entries(STERN_SPALTEN).filter(([n, t]) => typ.get(n) !== t || spalten[n]?.length !== kopf.anzahl).map(([n]) => n);
  if (falsch.length) throw new Error(`Sterndaten unvollständig: ${falsch.join(", ")}`);
  return spalten as unknown as SternSpalten;
}
