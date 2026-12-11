import { describe, expect, it } from "vitest";
import { gruppenZeile } from "./gruppenanzeige";

describe("Gruppensuche-Anzeige", () => {
  it("fasst eine Gruppe in einer Zeile zusammen", () => {
    const zeile = gruppenZeile({
      nr: 0, anzahl: 1173, mitte: [-120, 25, -50], entfernung_pc: 135.3, r50_pc: 5.04, streuung_kms: 0.734,
      v_raum: [-6.8, -28.2, -14.2], v_quer: [0, 0, 0], mit_rv: 253, erwartet: 33.4, kontrast: 35.1, cst_sigma: 21.37, sichere_mitglieder: 1102,
      bekannt: "Melotte 22", mitglieder: [],
    });
    expect(zeile).toBe("1.173 Sterne (1.102 sicher) · 135 pc · r50 5,0 pc · Streuung 0,73 km/s · Signifikanz 21,4 σ · Kontrast 35,1×");
  });
});
