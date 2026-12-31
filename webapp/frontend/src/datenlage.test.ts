import { expect, it } from "vitest";
import { type Datenlage, dateiZusatz, datenlageHtml, eingeschraenkt } from "./datenlage";

const lage = (zustand: Datenlage["zustand"], text = "2 Kacheln fehlen."): Datenlage =>
  ({ zustand, titel: "Unvollständige Datengrundlage", festgestellt_am: "2026-12-31T00:00:00+00:00", gruende: zustand === "vollstaendig" ? [] : [{ art: "kachel_fehlt", text, auswirkung: "Anzahlen sind zu klein.", auswirkung_bekannt: true }] });

it("vollständig: kein Kasten, kein Zusatz im Dateinamen", () => {
  expect(datenlageHtml(lage("vollstaendig"))).toBe("");
  expect(dateiZusatz("vollstaendig") + dateiZusatz(null) + dateiZusatz(undefined)).toBe("");
  expect(datenlageHtml(undefined)).toBe("");
});

it("unvollständig: nennt Ursache UND Auswirkung, und der Dateiname trägt den Zustand in beiden Sprachen", () => {
  const h = datenlageHtml(lage("unvollstaendig"));
  expect(h).toContain("2 Kacheln fehlen.");
  expect(h).toContain("Anzahlen sind zu klein.");
  expect(eingeschraenkt(lage("nicht_auswertbar"))).toBe(true);
  expect(dateiZusatz("unvollstaendig")).toBe("_UNVOLLSTAENDIG_INCOMPLETE");
});

it("Texte vom Server werden nie als HTML ausgeführt", () => {
  expect(datenlageHtml(lage("unvollstaendig", "<img src=x onerror=alert(1)>"))).not.toContain("<img");
});
