import { describe, expect, it } from "vitest";
import { links, werteVon, entpacke, gleicherName } from "./statisch";

describe("Online-Demo: Stern-Details im Browser", () => {
  const bestand = {
    kopf: {
      anzahl: 2, gesamt: 2, zufall_grenze: 1, rest_vorhanden: false, quelle: "dr4", detail: false, spalten: [],
      codes: { rv_quelle: ["", "apogee_dr17", "gaia"], auf_hauptreihe: ["", "False", "True"] },
      regeln: { wd_steigung: 5.0, wd_achsenabschnitt: 0.0, min_vertrauen: 0.5 },
    },
    spalten: {
      id: BigInt64Array.from([4667368899326729856n, 42n]), dr3_id: BigInt64Array.from([4667368899326729857n, 0n]),
      ra: Float64Array.from([65.9509, 10]), dec: Float64Array.from([-4.2339, 20]),
      abs_g: Float32Array.from([19.3, 4.8]), bp_rp: Float32Array.from([3.0, 1.2]),
      fidelity: Float32Array.from([1.0, 0.2]), radial_velocity: Float32Array.from([NaN, 12.5]),
      rv_quelle: Uint8Array.from([0, 1]), auf_hauptreihe: Uint8Array.from([2, 0]), flags: Uint8Array.from([9, 0]),
    },
    index: new Map([["4667368899326729856", 0], ["42", 1]]),
  };

  it("liest Zahlen, Kennziffern und abgeleitete Werte wie der Server", () => {
    const a = werteVon(bestand, 0), b = werteVon(bestand, 1);
    expect(a.source_id).toBe("4667368899326729856");             // alle 19 Stellen exakt
    expect(a.radial_velocity).toBeNull();                          // NaN -> null (wie json_wert auf dem Server)
    expect(a.rv_quelle).toBeNull();
    expect(b.rv_quelle).toBe("apogee_dr17");
    expect(a.auf_hauptreihe).toBe(true);
    expect(b.auf_hauptreihe).toBeNull();
    expect(a.ist_weisser_zwerg).toBe(true);                        // 19,3 > 5 · 3,0
    expect(b.ist_weisser_zwerg).toBe(false);                       // 4,8 < 5 · 1,2
    expect(b.unzuverlaessig).toBe(true);                           // Vertrauen 0,2 < 0,5
    expect(a.l).toBeNull();                                        // nicht geliefert -> leer statt "undefined"
  });

  it("baut die Links wie webapp/dienst.links", () => {
    const l = links(werteVon(bestand, 0));
    expect(l.SIMBAD).toContain("Gaia+DR3+4667368899326729857");        // SIMBAD kennt nur die alte Nummer, alle Stellen exakt
    expect(links(werteVon(bestand, 1)).SIMBAD).toBeUndefined();        // ohne alte Nummer kein falscher Link
    expect(l.ESASky).toContain("65.950900%20-4.233900");
  });
});

describe("Online-Demo: Laden", () => {
  it("merkt sich keinen Fehlschlag – der nächste Zugriff lädt neu", async () => {
    const { vi } = await import("vitest");
    const { statischeAntwort } = await import("./statisch");
    let aufrufe = 0;
    vi.stubGlobal("fetch", async () => {
      aufrufe += 1;
      return aufrufe === 1 ? new Response("", { status: 503 }) : new Response(JSON.stringify({ objekte: [] }), { status: 200 });
    });
    await expect(statischeAntwort("/api/galaxis/objekte")).rejects.toThrow("503");
    await expect(statischeAntwort("/api/galaxis/objekte")).resolves.toEqual({ objekte: [] });
    expect(aufrufe).toBe(2);
    vi.unstubAllGlobals();
  });
});

describe("Gepackte Sterndatei", () => {
  const daten = Uint8Array.from({ length: 5000 }, (_, i) => (i * 7) % 251);
  it("wird Byte für Byte wiederhergestellt", async () => {
    const gepackt = await new Response(new Blob([daten]).stream().pipeThrough(new CompressionStream("gzip"))).arrayBuffer();
    expect(gepackt.byteLength).toBeLessThan(2000);
    expect(new Uint8Array(await entpacke(gepackt))).toEqual(daten);
  });
  it("bleibt unverändert, wenn der Server sie schon ausgepackt hat", async () => {
    expect(new Uint8Array(await entpacke(daten.slice().buffer))).toEqual(daten);
    expect((await entpacke(new ArrayBuffer(0))).byteLength).toBe(0);
  });
  it("beschädigte Dateien fallen auf", async () => {
    const kaputt = Uint8Array.of(0x1f, 0x8b, 1, 2, 3, 4).buffer;
    await expect(entpacke(kaputt)).rejects.toThrow();
  });
});

it("Suche: Unterstrich, Leerzeichen und Großschreibung sind gleichwertig, leere Namen passen nie", () => {
  expect(gleicherName("Melotte_25", "melotte 25")).toBe(true);
  expect(gleicherName("NGC 5139", "ngc5139")).toBe(true);
  expect(gleicherName("TRAPPIST-1", "TRAPPIST 1")).toBe(false);
  expect(gleicherName(undefined, "")).toBe(false);
});