import { describe, expect, it } from "vitest";
import { aufBahn } from "./bahn";

describe("Position auf der genauen Bahn (galpy)", () => {
  const punkte = [[-10, 0, 0, 0], [0, 10, 0, 0], [10, 10, 20, 0]];
  it("linear zwischen Nachbarpunkten, außerhalb des Zeitraums nichts", () => {
    expect(aufBahn(punkte, -5)).toEqual({ x: 5, y: 0, z: 0 });
    expect(aufBahn(punkte, 0)).toEqual({ x: 10, y: 0, z: 0 });
    expect(aufBahn(punkte, 7.5)).toEqual({ x: 10, y: 15, z: 0 });
    expect(aufBahn(punkte, 11)).toBeNull();
    expect(aufBahn([], 0)).toBeNull();
  });
});
