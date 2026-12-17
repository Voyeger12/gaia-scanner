import { describe, expect, it } from "vitest";
import { EBENEN_BITS, MARKER_ARGUS, MARKER_FARBEN, MARKER_MEHRFACH, MARKER_OFFEN, MARKER_PLANET, OFFEN_BIT, hrFarbe, markiere, type Anzeige } from "./ansicht";
import { DETEKTOR_FARBEN } from "./farben";

// Sterne: 0 unauffällig | 1 Infrarot | 2 RUWE | 3 Infrarot + Schnellläufer | 4 nur Planeten | 5 HR-Sonderling, unzuverlässig
const FELD = { anzahl: 6, flags: Uint8Array.of(0, 1, 2, 1 | 4, 0, 8 | 16), planeten: Uint8Array.of(0, 0, 0, 2, 3, 0), argus: new Uint8Array(6) };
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

  it("Infrarot mit offener Herkunft: eigener Ring, aber nie Teil von „mehrfach“ und nie vor einem belegten Treffer", () => {
    const feld = { anzahl: 4, flags: Uint8Array.of(OFFEN_BIT, OFFEN_BIT | 4, OFFEN_BIT, 0), planeten: Uint8Array.of(0, 0, 1, 1), argus: new Uint8Array(4) };
    const mit = anzeige({ ebenen: new Set([...ALLES, "infrarot_offen"]) });
    expect([...markiere(feld, mit).marker]).toEqual([MARKER_OFFEN, 2, MARKER_OFFEN, MARKER_PLANET]);
    expect([...markiere(feld, anzeige()).marker]).toEqual([-1, 2, MARKER_PLANET, MARKER_PLANET]);
    expect(EBENEN_BITS.map(([, b]) => b)).toEqual([1, 2, 4, 8, 32]);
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

it("jede Markierung hat eine Ringfarbe, und Shader und Sternschicht haben dafür Platz", async () => {
  // Anlass (16.12.2026): siebte Markierung, aber nur sechs Plätze – die Seite brach beim Start ab und kein Knopf reagierte
  const { neueRegler } = await import("./karte/sternschicht"), { RING_FRAGMENT } = await import("./karte/shader");
  expect(MARKER_FARBEN[MARKER_OFFEN]).toBe(DETEKTOR_FARBEN.infrarot_offen);
  expect(MARKER_FARBEN.every((f) => /^#[0-9a-f]{6}$/.test(f))).toBe(true);
  expect(Math.max(MARKER_MEHRFACH, MARKER_PLANET, MARKER_OFFEN, MARKER_ARGUS)).toBe(MARKER_FARBEN.length - 1);
  expect(neueRegler(1).uMarkerFarben.value).toHaveLength(MARKER_FARBEN.length);
  expect(RING_FRAGMENT).toContain(`uMarkerFarben[${MARKER_FARBEN.length}]`);
});

it("Argus: eigener Ring nur, wenn eingeschaltet, und ein Detektor geht vor", () => {
  const feld = { anzahl: 4, flags: Uint8Array.of(0, 1, 0, 0), planeten: Uint8Array.of(0, 0, 1, 0), argus: Uint8Array.of(1, 2, 16, 0) };
  const ring = (ebenen: string[]) => [...markiere(feld, { ebenen: new Set(ebenen), nurMarkierte: false, unzuverlaessigAus: false, hervorgehoben: null }).marker];
  expect(ring([])).toEqual([-1, -1, -1, -1]);
  expect(ring(["argus", "infrarot_ueberschuss", "planeten"])).toEqual([MARKER_ARGUS, 0, MARKER_ARGUS, -1]);
  expect(ring(["argus"])).toEqual([MARKER_ARGUS, MARKER_ARGUS, MARKER_ARGUS, -1]);
});
