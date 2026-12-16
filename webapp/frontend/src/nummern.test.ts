import { describe, expect, it } from "vitest";
import { Sternnummern } from "./nummern";

describe("Gaia-Nummern", () => {
  // Nummern, die sich nur in der letzten Stelle, nur in der unteren bzw. nur in der oberen Hälfte der 64 Bit unterscheiden
  const texte = ["6412595290592307841", "6412595290592307840", "6412595294887275136", "42", "4294967338", "9223372036854775807", "0"];
  const n = Sternnummern.aus(texte);

  it("behält alle 19 Stellen", () => {
    expect(n.length).toBe(texte.length);
    expect(texte.map((_, i) => n.at(i))).toEqual(texte);
  });

  it("findet jede Nummer an ihrer Stelle und nur diese", () => {
    texte.forEach((t, i) => expect(n.indexOf(t)).toBe(i));
    for (const fremd of ["6412595290592307842", "43", "", "abc", "4.2e1", "-42", "42 ", "99999999999999999999"]) expect(n.indexOf(fremd)).toBe(-1);
    expect([...n.stellen(["42", "gibtsnicht", "6412595290592307841", "42"])].sort((a, b) => a[1] - b[1])).toEqual([["6412595290592307841", 0], ["42", 3]]);
  });

  it("liest auch ein Stück mitten aus der Antwort des Servers", () => {
    const puffer = new ArrayBuffer(40);
    new BigInt64Array(puffer, 16, 2).set([7n, 6412595290592307841n]);
    const teil = new Sternnummern(new BigInt64Array(puffer, 16, 2));
    expect([teil.length, teil.at(0), teil.indexOf("6412595290592307841")]).toEqual([2, "7", 1]);
  });

  it("hängt weitere Sterne an", () => {
    const mehr = n.ergaenzt(Sternnummern.aus(["5", "6", "8"]), [2, 0]);
    expect([mehr.length, mehr.at(0), mehr.at(7), mehr.at(8)]).toEqual([9, texte[0], "8", "5"]);
  });
});
