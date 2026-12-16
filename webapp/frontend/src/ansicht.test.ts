import { describe, expect, it } from "vitest";
import { MARKER_MEHRFACH, MARKER_PLANET, hrFarbe, markiere, type Anzeige } from "./ansicht";
import { DETEKTOR_FARBEN } from "./farben";

// Sterne: 0 unauffällig | 1 Infrarot | 2 RUWE | 3 Infrarot + Schnellläufer | 4 nur Planeten | 5 HR-Sonderling, unzuverlässig
const FELD = { anzahl: 6, flags: Uint8Array.of(0, 1, 2, 1 | 4, 0, 8 | 16), planeten: Uint8Array.of(0, 0, 0, 2, 3, 0) };
const ALLES = new Set(["infrarot_ueberschuss", "unsichtbare_begleiter", "schnelllaeufer", "hr_sonderlinge", "planeten"]);
const anzeige = (a: Partial<Anzeige> = {}): Anzeige => ({ ebenen: ALLES, nurMarkierte: false, unzuverlaessigAus: false, hervorgehoben: null, ...a });
const rund = (f: Float32Array) => [...f].map((v) => Math.round(v * 1000) / 1000);

describe("Ringe und Sichtbarkeit", () => {
  it("jeder Detektor hat seinen Ring, mehrere zusammen den Mehrfach-Ring, Planeten nur ohne Detektor", () => {
    expect([...markiere(FELD, anzeige()).marker]).toEqual([-1, 0, 1, MARKER_MEHRFACH, MARKER_PLANET, 3]);
  });

  it("ausgeschaltete Ebenen zählen nicht mit – auch nicht für „mehrfach“", () => {
    expect([...markiere(FELD, anzeige({ ebenen: new Set(["schnelllaeufer"]) })).marker]).toEqual([-1, -1, -1, 2, -1, -1]);
    expect([...markiere(FELD, anzeige({ ebenen: new Set() })).marker]).toEqual(Array(6).fill(-1));
  });

  it("nur markierte, hervorgehobene und unzuverlässige Sterne", () => {
    expect(rund(markiere(FELD, anzeige()).sicht)).toEqual([1, 1, 1, 1, 1, 1]);
    expect(rund(markiere(FELD, anzeige({ nurMarkierte: true })).sicht)).toEqual([0.1, 1, 1, 1, 1, 1]);
    expect(rund(markiere(FELD, anzeige({ hervorgehoben: new Set([0, 5]), nurMarkierte: true })).sicht)).toEqual([1, 0.1, 0.1, 0.1, 0.1, 1]);
    expect(rund(markiere(FELD, anzeige({ hervorgehoben: new Set([0, 5]), unzuverlaessigAus: true })).sicht)).toEqual([1, 0.1, 0.1, 0.1, 0.1, 0]);
  });

  it("HR-Farbe: unzuverlässig grau, sonst erster Detektor; RUWE bekommt keine eigene Farbe", () => {
    expect(hrFarbe(1, 8 | 16)).toBe("rgb(105,100,96)");
    expect(hrFarbe(1, 2 | 4)).toBe(DETEKTOR_FARBEN.schnelllaeufer);
    expect(hrFarbe(1, 2)).toBe(hrFarbe(1, 0));
    expect(hrFarbe(0, 0)).not.toBe(hrFarbe(3, 0));
  });
});
