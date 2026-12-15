import { describe, expect, it } from "vitest";
import { detektorWarnung, fehlalarmZeilen } from "./galaxis";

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
  });
});
