import { describe, expect, it } from "vitest";
import { aufBahn } from "./bahn";

describe("Position auf der genauen Bahn (galpy)", () => {
  const punkte = [[-10, 0, 0, 0], [0, 10, 0, 0], [10, 10, 20, 0]];
  it("linear zwischen Nachbarpunkten, außerhalb des Zeitraums nichts", () => {
    expect(aufBahn(punkte, -5)).toEqual({ x: 5, y: 0, z: 0 });
    expect(aufBahn(punkte, 0)).toEqual({ x: 10, y: 0, z: 0 });
    expect(aufBahn([[0, 1, 1, 1], [5, 2, 2, 2], [5, 9, 9, 9], [6, 3, 3, 3]], 5)).toEqual({ x: 9, y: 9, z: 9 });      // doppelte Zeit: der spätere Punkt
    expect(aufBahn(punkte, 7.5)).toEqual({ x: 10, y: 15, z: 0 });
    expect(aufBahn(punkte, 11)).toBeNull();
    expect(aufBahn([], 0)).toBeNull();
    expect([aufBahn(punkte, -10), aufBahn(punkte, 10)]).toEqual([{ x: 0, y: 0, z: 0 }, { x: 10, y: 20, z: 0 }]);     // Ränder gehören dazu
    expect(aufBahn([[0, 1, 2, 3], [4, 5, 10, -5]], 1)).toEqual({ x: 2, y: 4, z: 1 });
  });
});
