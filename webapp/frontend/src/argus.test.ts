import { expect, test } from "vitest";
import type { ArgusFrage, ArgusStern } from "./api";
import { abweichungText, auffaelligerAls, balken, begruendungText, merkmalName, urteilHtml, vergleichText } from "./argus";

const frage = (id: string, mehr: Partial<ArgusFrage> = {}): ArgusFrage => ({ id, beurteilbar: true, gemeldet: false, anteil: 0.4, platz: null, begruendung: null, ...mehr });
const stern = (mehr: Partial<ArgusStern> = {}): ArgusStern => ({ vorhanden: true, beurteilt: true, gruende: [], stoerungen: [],
  fragen: ["Staub", "Infrarot", "Licht", "Bewegung", "Seltenheit"].map((f) => frage(f)), ...mehr });
const W3 = { merkmal: "g_w3", gemessen: 5.715, erwartet: 12.136, von: 12.105, bis: 12.163, hoeher: true, verdeckt: ["g_w3"] };
const titel = (n: string) => n;

test("Anteil wird nie auf glatte 100 % gerundet", () => {
  expect(auffaelligerAls(0.4)).toBe("60");
  expect(auffaelligerAls(0.001)).toBe("99,90");
  expect(auffaelligerAls(0.00049)).toBe("99,951");
  for (const a of [1e-2, 1e-3, 1e-4, 1.5e-6, 1e-9, 0]) expect(Number(auffaelligerAls(a).replace(",", "."))).toBeLessThan(100);
  expect(auffaelligerAls(1)).toBe("0");
});

test("Balken: die Meldegrenze liegt genau in der Mitte", () => {
  expect(balken(0.001)).toBeCloseTo(0.5);
  expect(balken(1)).toBe(0.01);
  expect(balken(0)).toBe(1);
});

test("Begründung nennt Messung, Erwartung und Richtung richtig", () => {
  // kleinere Größenklasse = heller
  expect(begruendungText(W3)).toBe("W3 = 5,72 mag, erwartet 12,14 (12,11 bis 12,16): 6,42 mag heller");
  expect(begruendungText({ ...W3, gemessen: 13.136 })).toContain("1,00 mag schwächer");
  expect(begruendungText({ ...W3, merkmal: "bp_rp", gemessen: 1.2, erwartet: 1 })).toContain("0,200 mag röter");
  expect(begruendungText({ ...W3, merkmal: "lg_ruwe", gemessen: 1.1, erwartet: 1.4, von: 1.3, bis: 1.5 })).toContain("0,30 niedriger");
  expect(merkmalName(null)).toBe("");
  expect(begruendungText({ ...W3, merkmal: "farbguete", gemessen: -0.0002, erwartet: 0.001, von: 0, bis: 0.002 })).toBe("Farbgüte C* = 0,000, erwartet 0,001 (0,000 bis 0,002): 0,001 niedriger");
  expect(abweichungText("g_w3", -6.42, 1)).toBe("6,4 mag heller");
  expect(abweichungText("g_w3", 1.97, 1)).toBe("2,0 mag schwächer");
  expect(abweichungText(null, 1)).toBe("");
});

test("nicht beurteilbar ist etwas anderes als gewöhnlich", () => {
  const ohne = urteilHtml(stern({ beurteilt: false, gruende: ["ohne_farbe"], fragen: [] }), [], titel);
  expect(ohne).toContain("Nicht beurteilbar.");
  expect(ohne).toContain("BP−RP fehlt");
  expect(ohne).not.toContain("nichts Auffälliges");
  const staub = urteilHtml(stern({ fragen: [frage("Staub", { beurteilbar: false, anteil: null })] }), [], titel);
  expect(staub).toContain("nicht beurteilbar");
  expect(staub).toContain("W3 und W4 sind nicht gemessen");
  expect(urteilHtml(stern(), [], titel)).toContain("Das heißt nicht, dass der Stern gewöhnlich ist");
});

test("Meldung zeigt Grund und warnt bei möglicher Bildstörung, aber nur bei Infrarotfragen", () => {
  const html = urteilHtml(stern({ stoerungen: ["ausgedehnt"], fragen: [frage("Staub", { gemeldet: true, anteil: 1.5e-6, platz: 1, begruendung: W3 }), frage("Licht")] }), [], titel);
  expect(html).toContain("Platz 1");
  expect(html).toContain("6,42 mag heller");
  expect(html).toContain("ausgedehnt");
  const licht = frage("Licht", { gemeldet: true, anteil: 5e-4, begruendung: { ...W3, merkmal: "abs_g" } });
  expect(urteilHtml(stern({ stoerungen: ["ausgedehnt"], fragen: [licht] }), [], titel)).not.toContain("ausgedehnt");
  // Einschränkung aus der Nachprüfung: nur bei der absoluten Helligkeit
  expect(urteilHtml(stern({ fragen: [licht] }), [], titel)).toContain("nur unzuverlässig");
  expect(urteilHtml(stern({ fragen: [frage("Licht", { gemeldet: true, begruendung: { ...W3, merkmal: "bp_rp" } })] }), [], titel)).not.toContain("nur unzuverlässig");
});

test("Vergleich mit den klassischen Detektoren", () => {
  const staub = [frage("Staub", { gemeldet: true })];
  expect(vergleichText(staub, ["infrarot_ueberschuss"], titel)).toBe("Dasselbe meldet: infrarot_ueberschuss.");
  expect(vergleichText(staub, ["schnelllaeufer"], titel)).toContain("anderen Grund");
  expect(vergleichText(staub, [], titel)).toContain("Kein klassischer Detektor");
  expect(vergleichText([frage("Staub")], ["hr_sonderlinge"], titel)).toContain("Nur der klassische Detektor");
  expect(vergleichText([frage("Staub")], [], titel)).toBe("");
});
