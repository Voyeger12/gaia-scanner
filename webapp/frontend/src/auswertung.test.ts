import { describe, expect, it } from "vitest";
import { detektorWarnung, fehlalarmZeilen, vertrauenZeile } from "./galaxis";

describe("Auswertungs-Zeilen", () => {
  const detektoren = { infrarot_ueberschuss: { titel: "Infrarot-Überschuss" } } as never;
  it("zeigt einen abgebrochenen Detektor deutlich an (0 Treffer ≠ nichts gefunden)", () => {
    const html = detektorWarnung({ treffer: { infrarot_ueberschuss: 0 }, fehlgeschlagen: { infrarot_ueberschuss: "TypeError" } } as never, detektoren);
    expect(html).toContain("abgebrochen: Infrarot-Überschuss");
  });
  it("zeigt die erwarteten Fehlalarme", () => {
    const html = fehlalarmZeilen({ treffer: { infrarot_ueberschuss: 100 }, fehlalarme: { infrarot_ueberschuss: { erwartet: 4, methode: "efron_lfdr" } } } as never, detektoren);
    expect(html).toContain("~4 von 100");
    expect(html).not.toContain("abgebrochen");
    expect(html).not.toContain("Galaxien");                          // ältere Auswertung ohne diese Rechnung
  });
  it("nennt DR4-Sterne nicht „ungeprüft“, nur weil es keinen Vertrauenswert gibt", () => {
    const zeile = (sterne: number, ohne: number) => vertrauenZeile({ sterne, unzuverlaessig: 3, ohne_vertrauenswert: ohne } as never);
    expect(zeile(1000, 1000)).toContain("schon beim Laden aussortiert");
    expect(zeile(1000, 1000)).not.toContain("ungeprüft");
    expect(zeile(1000, 10)).toContain("3 unzuverlässige Messungen");          // Demo: Wert fehlt nur einzelnen Sternen
    expect(zeile(1000, 10)).toContain("10 noch ungeprüft");
    expect(vertrauenZeile({ sterne: 5 } as never)).toBe("");
  });
  it("nennt die Zahl zufälliger Hintergrundgalaxien mit Fehler", () => {
    const html = fehlalarmZeilen({ treffer: { infrarot_ueberschuss: 491 }, fehlalarme: { infrarot_ueberschuss:
      { erwartet: 19.2, methode: "efron_lfdr", hintergrund_erwartet: 81.6, hintergrund_fehler: 12.3 } } } as never, detektoren);
    expect(html).toContain("82 ± 12 durch Galaxien");
  });
});
