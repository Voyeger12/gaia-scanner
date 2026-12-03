import { describe, expect, it } from "vitest";
import { dauerText } from "./format";

describe("Restzeit lesbar", () => {
  it("Minuten, Stunden, Tage", () => {
    expect(dauerText(30)).toBe("1 min");
    expect(dauerText(45 * 60)).toBe("45 min");
    expect(dauerText(200 * 60)).toBe("3 h 20 min");
    expect(dauerText(327_464)).toBe("3 Tage 18 h");           // früher: "noch ca. 5458 min"
    expect(dauerText(25 * 3600)).toBe("1 Tag 1 h");
    expect(dauerText(NaN)).toBe("–");
  });
});
