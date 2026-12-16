import { readFileSync } from "node:fs";
import { describe, expect, it } from "vitest";
import { REITER, liesAdresse, schreibeAdresse } from "./adresse";

describe("teilbare Links", () => {
  it("Schreiben und Lesen sind Gegenstücke", () => {
    const link = schreibeAdresse({ quelle: "dr4", zentrum: "sgra", sprache: "en", suche: "5401795662560500352", zeitmodus: "kosmisch", zeit: -1.5e8, reiter: "ebenen", drehen: false });
    expect(liesAdresse(`?${link}`)).toEqual({ quelle: "dr4", zentrum: "sgra", suche: "5401795662560500352", zeitmodus: "kosmisch", zeit: -1.5e8,
      reiter: "ebenen", ohnePanel: false, drehen: false });
    expect(link).toContain("lang=en");
  });

  it("Sonderzeichen in der Suche bleiben erhalten", () => {
    const link = schreibeAdresse({ quelle: "demo", zentrum: "sonne", sprache: "de", suche: "Cl* NGC 188 & V=1?", zeitmodus: "nah", zeit: 0, reiter: "g-daten", drehen: true });
    expect(liesAdresse(link)).toMatchObject({ suche: "Cl* NGC 188 & V=1?", quelle: "demo", zeit: undefined, reiter: undefined, drehen: undefined });
  });

  it("ohne Angaben normaler Start, alte Links bleiben gültig", () => {
    expect(liesAdresse("")).toBeNull();
    expect(liesAdresse("?lang=en")).toBeNull();
    expect(liesAdresse("?quelle=dr3")?.quelle).toBe("dr4");
    expect(liesAdresse("?demo=1")?.quelle).toBe("demo");
    expect(liesAdresse("?modus=galaxis")).not.toBeNull();
  });

  it("unerwartete Werte aus fremden Links werden verworfen", () => {
    const a = liesAdresse(`?zentrum=xyz&zeitmodus=__proto__&zeit=1e999&reiter=${encodeURIComponent('"><img>')}&suche=${"A".repeat(5000)}`)!;
    expect([a.zentrum, a.zeitmodus, a.zeit, a.reiter]).toEqual([undefined, undefined, undefined, undefined]);
    expect(a.suche).toHaveLength(200);
  });

  it("kennt genau die Reiter der Seite", () => {
    const html = new TextDecoder().decode(readFileSync(new URL("../index.html", import.meta.url)));
    expect([...html.matchAll(/data-reiter="([^"]+)"/g)].map((m) => m[1])).toEqual([...REITER]);
  });
});
