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
