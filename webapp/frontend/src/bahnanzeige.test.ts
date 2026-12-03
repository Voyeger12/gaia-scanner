import { describe, expect, it } from "vitest";
import { mitSpanne } from "./bahnanzeige";

describe("Bahnfächer-Anzeige", () => {
  it("zeigt den Wert mit Spannweite aus den Messfehlern", () => {
    expect(mitSpanne(8.123, [7.95, 8.12, 8.3], 2)).toBe("8,12 <small>(7,95–8,30)</small>");
    expect(mitSpanne(0.204, [0.15, 0.2, 0.25], 0, 1000)).toBe("204 <small>(150–250)</small>");   // kpc -> pc
    expect(mitSpanne(8.1, undefined, 1)).toBe("8,1");                                              // ohne Fächer
  });
});
