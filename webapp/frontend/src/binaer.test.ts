import { describe, expect, it } from "vitest";
import { STERN_SPALTEN, dekodiere, ohneArgusLesbar, pruefeSterne } from "./binaer";

/** Baut eine Datei wie webapp/binaer.py: Kopflänge, Kopf, Spalten an durch 8 teilbaren Stellen. */
function kodiere(anzahl: number, spalten: Record<string, string>, laenge = anzahl): ArrayBuffer {
  const GROESSE: Record<string, number> = { f4: 4, i8: 8, u1: 1 };
  const kopf = new TextEncoder().encode(JSON.stringify({ anzahl, spalten: Object.entries(spalten).map(([name, typ]) => ({ name, typ, anzahl: laenge })) }));
  const stellen: [string, number][] = [];
  let pos = 4 + kopf.length;
  for (const typ of Object.values(spalten)) { const start = Math.ceil(pos / 8) * 8; stellen.push([typ, start]); pos = start + laenge * GROESSE[typ]; }
  const puffer = new ArrayBuffer(pos), v = new DataView(puffer);
  v.setUint32(0, kopf.length, true);
  new Uint8Array(puffer, 4).set(kopf);
  stellen.forEach(([typ, start], k) => {
    for (let i = 0; i < laenge; i++) {
      if (typ === "f4") v.setFloat32(start + 4 * i, k + i / 8, true);
      else if (typ === "i8") v.setBigInt64(start + 8 * i, 5401795662560500353n + BigInt(i), true);
      else v.setUint8(start + i, k + i);
    }
  });
  return puffer;
}

describe("Sterndaten vom Server", () => {
  it("alle Werte kommen an, Gaia-Nummern auf die letzte Stelle genau", () => {
    const { kopf, spalten } = dekodiere(kodiere(3, STERN_SPALTEN));
    const s = pruefeSterne(kopf, spalten);
    expect([...s.id].map(String)).toEqual(["5401795662560500353", "5401795662560500354", "5401795662560500355"]);
    expect([...s.y]).toEqual([2, 2.125, 2.25]);
    expect([...s.planeten]).toEqual([15, 16, 17]);
  });

  it("fehlende Spalte, falscher Typ oder falsche Länge werden gemeldet statt still angezeigt", () => {
    const { vx: _, ...ohne } = STERN_SPALTEN;
    const pruefe = (p: ArrayBuffer) => { const { kopf, spalten } = dekodiere(p); return () => pruefeSterne(kopf, spalten); };
    expect(pruefe(kodiere(3, ohne))).toThrow(/vx/);
    expect(pruefe(kodiere(3, { ...STERN_SPALTEN, flags: "f4" }))).toThrow(/flags/);
    expect(pruefe(kodiere(3, STERN_SPALTEN, 2))).toThrow(/id/);
    expect(pruefe(kodiere(0, STERN_SPALTEN))).not.toThrow();
  });

  it("Online-Demo: eine ältere Sterndatei ohne Argus bleibt lesbar, andere Lücken nicht", () => {
    const { argus: _, ...alt } = STERN_SPALTEN;
    const lies = (p: ArrayBuffer) => { const d = dekodiere(p), m = ohneArgusLesbar(d.kopf, d.spalten); return pruefeSterne(m.kopf, m.spalten); };
    expect([...lies(kodiere(3, alt)).argus]).toEqual([0, 0, 0]);
    expect([...lies(kodiere(3, STERN_SPALTEN)).argus]).toEqual([16, 17, 18]);        // vorhandene Meldungen bleiben
    const { vx: __, ...luecke } = alt;
    expect(() => lies(kodiere(3, luecke))).toThrow(/vx/);
  });
});
