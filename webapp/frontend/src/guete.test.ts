import { describe, expect, it } from "vitest";
import { gueteHtml } from "./guete";

describe("Abschnitt 'Wie gut sind die Detektoren?'", () => {
  it("bleibt leer ohne Messung", () => {
    expect(gueteHtml(null, (n) => n)).toBe("");
    expect(gueteHtml({}, (n) => n)).toBe("");
  });

  it("zeigt Grundrate, 50-%-Schwelle, Karte, Goldstandard und Gruppensuche", () => {
    const html = gueteHtml({
      empfindlichkeit: {
        sterne: 150000, anzahl_je_stufe: 300,
        arten: {
          schnelllaeufer: { grundrate: 0.0029, schwelle_50: 194.8, stufen: [],
            karte: { staerke: 250, zeilen: ["(0, 25]"], spalten: ["heiß (A/F)"], quote: [[0.9]], anzahl: [[12]] } },
          hr_sonderlinge: { grundrate: 0.0018, schwelle_50: null, stufen: [] },
        },
      },
      goldstandard: { zusammenfassung: { schnelllaeufer: { gefunden: 4, geprueft: 5, fehlalarme: 0, gegenproben: 3 } },
        bahnloesungen: { geprueft: 100, gefunden: 80, quote: 0.8, ueber_hauptreihe: 40 } },
      gruppensuche: { haufen: 20, gefunden: 15, nach_entfernung_pc: { "(0, 50]": { anzahl: 2, quote: 1 } } },
    }, (n) => (n === "schnelllaeufer" ? "Schnellläufer" : n));
    expect(html).toContain("Schnellläufer");
    expect(html).toContain("Grundrate 0,29 % · 50 % wiedergefunden ab 195 km/s");
    expect(html).toContain("nie (bis zur stärksten Testgröße)");
    expect(html).toContain(">90</td>");
    expect(html).toContain("4 von 5 gefunden · 0 Fehlalarme bei 3 Gegenproben");
    expect(html).toContain("80 von 100 gemeldet (80 %)");
    expect(html).toContain("15 von 20 bekannten Haufen");
  });

  it("nennt DR4-Doppelsternbahnen nicht als unabhängigen Test", () => {
    const mit = (unabhaengig?: boolean) => gueteHtml({ goldstandard: { zusammenfassung: {},
      bahnloesungen: { geprueft: 100, gefunden: 99, quote: 0.99, ueber_hauptreihe: 40, unabhaengig } } }, (n) => n);
    expect(mit(false)).toContain("99 von 100");
    expect(mit(false)).toContain("Kein unabhängiger Test");
    expect(mit(true)).not.toContain("Kein unabhängiger Test");
    expect(mit(undefined)).not.toContain("Kein unabhängiger Test");
  });
});
