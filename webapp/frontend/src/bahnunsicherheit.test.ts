import { expect, it } from "vitest";
import { bahnUnsicherheit } from "./bahnunsicherheit";
import tabelle from "./tabellen/bahnunsicherheit.json";

it("gibt an den gerechneten Zeiten genau die gerechneten Werte", () => {
  tabelle.zeit_myr.forEach((t, i) => {
    expect(bahnUnsicherheit(t * 1e6, true)).toBeCloseTo(tabelle.mit_rv_pc[i], 6);
    expect(bahnUnsicherheit(-t * 1e6, false)).toBeCloseTo(tabelle.ohne_rv_pc[i], 6);
  });
});

it("wächst dazwischen stetig und ist heute null", () => {
  expect(bahnUnsicherheit(0, true)).toBe(0);
  expect(bahnUnsicherheit(5e5, true)).toBeCloseTo(tabelle.mit_rv_pc[0] / 2, 6);
  let vorher = 0;
  for (let t = 1e5; t <= 1e9; t *= 1.1) { const u = bahnUnsicherheit(t, false); expect(u).toBeGreaterThan(vorher); vorher = u; }
  expect(bahnUnsicherheit(2e9, true)).toBeCloseTo(tabelle.mit_rv_pc[tabelle.mit_rv_pc.length - 1], 6);       // weiter rechnet die Zeitachse nicht
});
