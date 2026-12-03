import { describe, expect, it } from "vitest";
import { bloomStaerke, dichteMinimum, MIN_HELLIGKEIT, RING_MIN_DECKKRAFT, RING_MIN_PIXEL, ringDarstellung, zielHelligkeit } from "./belichtung";

describe("Belichtung bei sehr vielen Sternen", () => {
  it("lässt einzelne Sterne hell und dunkelt nur sehr dichte Ansichten stärker ab", () => {
    expect(zielHelligkeit(0.3)).toBe(1);
    expect(zielHelligkeit(1.9)).toBeCloseTo(MIN_HELLIGKEIT);           // wie bisher: Untergrenze 0,3
    expect(dichteMinimum(8)).toBeCloseTo(0.15);                          // 0,3 · √(2/8)
    expect(zielHelligkeit(50)).toBeCloseTo(0.06);                        // nie dunkler als 0,06
    expect(zielHelligkeit(1000)).toBeCloseTo(0.06);
  });

  it("hält Ringe auch in dichten Gegenden sichtbar", () => {
    expect(ringDarstellung(0.1)).toEqual({ pixel: 15, deckkraft: 0.9 });
    const dicht = ringDarstellung(100);
    expect(dicht.pixel).toBe(RING_MIN_PIXEL);
    expect(dicht.deckkraft).toBe(RING_MIN_DECKKRAFT);
  });

  it("schwächt den Leucht-Effekt in dichten Ansichten", () => {
    expect(bloomStaerke(0.5)).toBe(0.6);
    expect(bloomStaerke(4)).toBeCloseTo(0.3);
    expect(bloomStaerke(400)).toBe(0.15);
    expect(bloomStaerke(4, 1.0)).toBeCloseTo(0.5);                       // Regler "Leuchten" bleibt die Grundlage
  });
});
