import { describe, expect, it } from "vitest";
import { hintergrundText } from "./panel";

describe("Hintergrundgalaxie in der Infotafel", () => {
  const w = { ueberschuss_mag: 0.84, p_hintergrund: 0.0004, hintergrund_faelle: 23.4, hintergrund_treffer: 276, wise_versatz_rang: 0.4, b: -41 };
  it("nennt Zufall je Stern UND die Zahl über alle Sterne", () => {
    const html = hintergrundText(w);
    expect(html).toContain("0,84 mag heller");
    expect(html).toContain("4.0e-2 %");                                // sehr kleine Anteile mit Exponent
    expect(html).toContain("23 der 276");
    expect(html).not.toContain("Milchstraßenebene");
    expect(html).not.toContain("neben dem Stern");
  });
  it("zeigt kleine Zahlen mit einer Nachkommastelle", () => {
    expect(hintergrundText({ ...w, hintergrund_faelle: 1.23, hintergrund_treffer: 3 })).toContain("1,2 der 3");
  });
  it("warnt nahe der Milchstraßenebene und bei auffälligem Versatz", () => {
    const html = hintergrundText({ ...w, b: 3.2, wise_versatz_rang: 0.004 });
    expect(html).toContain("Milchstraßenebene");
    expect(html).toContain("liegt auffällig neben dem Stern");
    expect(html).toContain("(weniger als 1 % der gleich hellen Sterne");
    expect(hintergrundText({ ...w, wise_versatz_rang: 0.032 })).toContain("(nur 3 % der gleich hellen Sterne");
  });
  it("bleibt leer, wenn nichts berechnet wurde", () => {
    expect(hintergrundText({ ueberschuss_mag: null, p_hintergrund: null, b: 10 })).toBe("");
  });
});
