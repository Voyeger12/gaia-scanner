// Beide Sprachen müssen vollständig und gleich gebaut sein.
import { describe, expect, it } from "vitest";
import { de } from "./texte/de";
import { en } from "./texte/en";
import { t } from "./i18n";

const platzhalter = (text: string) => [...text.matchAll(/\{(\w+)\}/g)].map((m) => m[1]).sort();
const tags = (text: string) => [...text.matchAll(/<(\/?)(\w+)/g)].map((m) => m[1] + m[2]).sort();

describe("Sprachpaket", () => {
  it("jeder Schlüssel gibt es in beiden Sprachen, keiner ist leer", () => {
    expect(Object.keys(en).sort()).toEqual(Object.keys(de).sort());
    for (const [k, v] of Object.entries(en)) expect(v.trim(), k).not.toBe("");
  });

  it("Platzhalter und HTML-Tags stimmen in beiden Sprachen überein", () => {
    for (const k of Object.keys(de) as (keyof typeof de)[]) {
      expect(platzhalter(en[k]), k).toEqual(platzhalter(de[k]));
      expect(tags(en[k]), k).toEqual(tags(de[k]));
    }
  });

  it("t() setzt Werte ein und lässt unbekannte Platzhalter stehen", () => {
    expect(t("mb.anzahl", { n: 132 }, "de")).toBe("132 Mitbeweger");
    expect(t("mb.anzahl", { n: 132 }, "en")).toBe("132 co-moving stars");
    expect(t("mb.anzahl", {}, "en")).toBe("{n} co-moving stars");
  });
});
