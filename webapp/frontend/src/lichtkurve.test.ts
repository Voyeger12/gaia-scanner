import { describe, expect, it } from "vitest";
import type { Lichtkurve } from "./api";
import { lichtkurveHtml, lichtkurveSvg } from "./lichtkurve";

const ruhig: Lichtkurve = { status: "ruhig", messungen: 3, naechte: 3, streuung: 0.001, dips: [], aufhellungen_bestaetigt: 0,
  punkte: [[2015, 0, 0], [2016, 0.001, -1], [2017, -0.001, 1]] };
const dip: Lichtkurve = { ...ruhig, status: "dips", bestaetigt: 1,
  dips: [{ jahr: 2016, tiefe: 0.1, sigma: 50, tiefe_farben: 0.1, messungen: 1, urteil: "bestaetigt" }],
  punkte: [[2015, 0, 0], [2016, -0.1, 50], [2017, 0.001, -1]] };

describe("Lichtkurve", () => {
  it("zeichnet jede Messung und hebt nur den bestätigten Einbruch hervor", () => {
    expect(lichtkurveSvg(ruhig).match(/<circle/g)).toHaveLength(3);
    expect(lichtkurveSvg(ruhig)).not.toContain('class="dip"');
    expect(lichtkurveSvg(dip).match(/class="dip"/g)).toHaveLength(1);
  });
  it("nennt bei einem Einbruch die natürliche Erklärung, bei zu wenig Daten kein Ergebnis", () => {
    expect(lichtkurveHtml(dip)).toContain("2016.00");
    expect(lichtkurveHtml({ status: "zu_wenig", messungen: 4 })).not.toContain("<svg");
    expect(lichtkurveHtml({ status: "kein_partner" })).toContain("DR4");
  });
});
