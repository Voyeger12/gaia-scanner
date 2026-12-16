import { describe, expect, it } from "vitest";
import { LICHTJAHRE_PRO_PC, dauerText, esc, ganz, jahrText, prozentZahl, zahl } from "./format";

describe("Restzeit lesbar", () => {
  it("Minuten, Stunden, Tage", () => {
    expect(dauerText(30)).toBe("1 min");
    expect(dauerText(45 * 60)).toBe("45 min");
    expect([dauerText(3600), dauerText(-5)]).toEqual(["1 h 0 min", "–"]);
    expect(dauerText(200 * 60)).toBe("3 h 20 min");
    expect(dauerText(327_464)).toBe("3 Tage 18 h");           // früher: "noch ca. 5458 min"
    expect(dauerText(25 * 3600)).toBe("1 Tag 1 h");
    expect(dauerText(NaN)).toBe("–");
  });
});

describe("prozentZahl", () => {
  it("behauptet nie genau 0 oder 100 Prozent", () => {
    const punkt = (s: string) => s.replace(",", ".");
    expect([0, 0.0004, 0.5, 0.9995, 1].map((x) => punkt(prozentZahl(x)))).toEqual(["< 0.1", "< 0.1", "50.0", "> 99.9", "> 99.9"]);
    expect(prozentZahl(NaN)).toBe("–");
  });
});

describe("Zeitangaben", () => {
  it("in jeder Größenordnung, lang und kurz", () => {
    expect([-1.25e9, 6e7, 1.5e6, -20_000, 0].map((j) => jahrText(j))).toEqual(["−1,25 Mrd. Jahre", "+60 Mio. Jahre", "+1,5 Mio. Jahre", "−20.000 Jahre", "±0 Jahre"]);
    expect([-1.25e9, 6e7, 1.5e6, -20_000].map((j) => jahrText(j, true))).toEqual(["−1,25 Mrd.", "+60 Mio.", "+1,5 Mio.", "−20.000"]);
  });
});

describe("Zahlen und Texte", () => {
  it("fehlende Werte werden als Strich gezeigt, nie als 0 oder NaN", () => {
    for (const v of [null, undefined, NaN, Infinity, "12", {}]) { expect(zahl(v)).toBe("–"); expect(ganz(v)).toBe("–"); }
    expect([zahl(1234.567, 2), zahl(-0.5, 1), zahl(0), ganz(1_234_567)]).toEqual(["1.234,57", "-0,5", zahl(0), "1.234.567"]);
    expect(zahl(0)).not.toBe("–");
  });

  it("esc: Namen aus fremden Katalogen können kein HTML einschleusen", () => {
    expect(esc(`<img src=x onerror="alert('x')"> & Co`)).toBe("&lt;img src=x onerror=&quot;alert(&#39;x&#39;)&quot;&gt; &amp; Co");
    expect(esc(null)).toBe("");
    expect(esc("HD 25825")).toBe("HD 25825");
  });

  it("1 Parsec = 3,26156 Lichtjahre (IAU)", () => expect(LICHTJAHRE_PRO_PC).toBeCloseTo(3.261563777, 8));
  it("genau 1 Million und 1 Milliarde Jahre", () => expect([1e6, 1e9].map((j) => jahrText(j))).toEqual(["+1 Mio. Jahre", "+1 Mrd. Jahre"]));
});
