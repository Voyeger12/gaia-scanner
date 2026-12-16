// Tests für die reine Logik von GPU-Picking und Belichtungsautomatik (ohne Grafikkarte).
import * as THREE from "three";
import { describe, expect, it } from "vitest";
import { korrigiere, mindestGroesse, MIN_HELLIGKEIT, naehere, stauche, STAUCHUNG, quantil, ringDarstellung, schaetzeBedeckung, zielHelligkeit } from "./belichtung";
import { nachfrageAbstand } from "./nachfragen";
import { fuehreNach, winkelUm } from "./kamera";
import { dekodiereId, MAX_PICK_ID, naechsterTreffer } from "./picking";

/** Nummer -> RGB-Bytes, wie der Fragment-Shader rechnet (Gegenstück zu dekodiereId). */
const kodiereId = (id: number): [number, number, number] => [id & 0xff, (id >> 8) & 0xff, (id >> 16) & 0xff];

describe("Picking: Nummer <-> Farbe", () => {
  it("ist verlustfrei über den ganzen 24-Bit-Bereich", () => {
    for (const id of [0, 1, 255, 256, 65535, 65536, 123456, 388751, MAX_PICK_ID]) {
      expect(dekodiereId(...kodiereId(id))).toBe(id);
    }
  });

  it("findet den Treffer, der der Mitte am nächsten liegt", () => {
    const kante = 5;
    const puffer = new Uint8Array(kante * kante * 4);
    const setze = (x: number, y: number, id: number) => {
      const o = (y * kante + x) * 4;
      [puffer[o], puffer[o + 1], puffer[o + 2]] = kodiereId(id);
      puffer[o + 3] = 255;
    };
    expect(naechsterTreffer(puffer, kante)).toBeNull();      // leer -> nichts
    setze(0, 0, 70000);                                       // Ecke: Stern-Index 69999
    setze(3, 2, 42);                                          // direkt neben der Mitte: Index 41
    expect(naechsterTreffer(puffer, kante)).toEqual({ index: 41, abstand2: 1 });
  });
});

describe("Belichtungsautomatik", () => {
  it("dunkelt erst ab der Zielbedeckung ab, nie unter das Minimum", () => {
    expect(zielHelligkeit(0.1)).toBe(1);
    expect(zielHelligkeit(1.0)).toBeCloseTo(0.5);
    expect(zielHelligkeit(1.9)).toBe(MIN_HELLIGKEIT);        // mäßig dicht: einzelne Sterne bleiben sichtbar
    expect(zielHelligkeit(1e6)).toBe(0.06);                  // extrem dicht: absolute Untergrenze (belichtung.dichteMinimum)
  });

  it("Verdichtung: schwaches Licht bleibt, viel Licht wird hell, aber nie reinweiß", () => {
    expect(stauche(0.2)).toBe(0.2);
    expect(stauche(STAUCHUNG.knie)).toBe(STAUCHUNG.knie);
    expect(stauche(2)).toBeGreaterThan(stauche(1));              // dichter bleibt heller
    expect(stauche(1000)).toBeLessThanOrEqual(STAUCHUNG.grenze);
  });

  it("Helligkeitsregler: verstärkt die Automatik, höchstens volle Helligkeit", () => {
    expect(korrigiere(0.02, 1)).toBeCloseTo(0.02);
    expect(korrigiere(0.02, 8)).toBeCloseTo(0.16);
    expect(korrigiere(0.4, 16)).toBe(1);
  });

  it("nähert sich weich und ohne Überschwingen an", () => {
    let h = 1;
    for (let i = 0; i < 100; i++) h = naehere(h, 0.2, 1 / 60);
    expect(h).toBeGreaterThan(0.2);
    expect(h).toBeLessThan(0.21);
  });

  it("Quantil", () => {
    expect(quantil([], 0.9)).toBe(0);
    expect(quantil([1, 2, 3, 4, 5, 6, 7, 8, 9, 10], 0.9)).toBe(10);
    expect(quantil([1, 2, 3, 4, 5, 6, 7, 8, 9, 10], 0.5)).toBe(6);
  });

  it("erkennt dichte Haufen, auch wenn der Bildschirm im Mittel leer ist", () => {
    const kamera = new THREE.PerspectiveCamera(60, 1, 0.1, 1e5);
    kamera.position.set(0, 0, 100);
    kamera.lookAt(0, 0, 0);
    kamera.updateMatrixWorld();
    const n = 20000;
    const pos = new Float32Array(n * 3);              // alle Sterne in einem kleinen Haufen in der Mitte
    for (let i = 0; i < n; i++) { pos[i * 3] = (i % 100) * 0.02; pos[i * 3 + 1] = Math.floor(i / 100) * 0.0004; }
    const eingabe = {
      pos, hell: new Float32Array(n).fill(1), sicht: new Float32Array(n).fill(1), marker: new Float32Array(n).fill(-1),
      anzahl: n, kamera, uRef: 20, uGroesse: 1, pixelRatio: 1, breite: 800, hoehe: 800,
    };
    const b = schaetzeBedeckung(eingabe);
    expect(b.sterne).toBeGreaterThan(10);             // Haufen ist "überbelichtet" -> wird abgedunkelt
    expect(zielHelligkeit(b.sterne)).toBeLessThan(MIN_HELLIGKEIT);   // sehr dicht -> stärker abgedunkelt
    expect(b.ringe).toBe(0);

    eingabe.marker.fill(0);                           // alle markiert -> Ringe werden kleiner, bleiben aber sichtbar
    const r = ringDarstellung(schaetzeBedeckung(eingabe).ringe);
    expect(r.pixel).toBe(9);
    expect(r.deckkraft).toBe(0.55);
    expect(ringDarstellung(0.1)).toEqual({ pixel: 15, deckkraft: 0.9 });   // wenige Ringe: volle Größe

    // Zeitreise: Der Haufen hat sich verteilt -> geringere Bedeckung -> Sterne wieder heller
    const verteilt = schaetzeBedeckung({ ...eingabe, ort: (i, ziel) => ziel.set((i % 200) - 100, Math.floor(i / 200) - 50, 0) });
    expect(verteilt.sterne).toBeLessThan(schaetzeBedeckung(eingabe).sterne / 3);

    eingabe.sicht.fill(0);                            // alles ausgefiltert -> nichts zu regeln
    expect(schaetzeBedeckung(eingabe).sterne).toBe(0);
  });
});

describe("Kamera-Anker (Zeitachse)", () => {
  const zentrum = new THREE.Vector3(8000, 0, 0);
  const aufKreis = (phi: number) => new THREE.Vector3(8000 + 8000 * Math.cos(phi), 8000 * Math.sin(phi), 20);

  it("mitfliegen: Abstand und Blickrichtung zum Anker bleiben gleich", () => {
    const a0 = aufKreis(Math.PI), ziel = a0.clone(), kam = a0.clone().add(new THREE.Vector3(0, -300, 100));
    const a1 = aufKreis(Math.PI + 0.3);
    fuehreNach(ziel, kam, { pos: a0.clone(), winkel: winkelUm(a0, zentrum) }, a1, winkelUm(a1, zentrum), zentrum, false);
    expect(ziel.distanceTo(a1)).toBeCloseTo(0, 6);
    expect(kam.clone().sub(a1).toArray()).toEqual([expect.closeTo(0, 6), expect.closeTo(-300, 6), expect.closeTo(100, 6)]);
  });

  it("mitdrehen: der Anker bleibt im Bild stehen (Versatz dreht mit dem Umlauf)", () => {
    const a0 = aufKreis(Math.PI), ziel = a0.clone(), kam = a0.clone().add(new THREE.Vector3(0, -300, 100));
    const a1 = aufKreis(Math.PI + 0.3);
    fuehreNach(ziel, kam, { pos: a0.clone(), winkel: winkelUm(a0, zentrum) }, a1, winkelUm(a1, zentrum), zentrum, true);
    expect(ziel.distanceTo(a1)).toBeCloseTo(0, 6);
    expect(kam.distanceTo(a1)).toBeCloseTo(Math.hypot(300, 100), 6);   // gleicher Abstand
    // Versatz ist um denselben Winkel gedreht wie der Anker -> gleiche Lage relativ zur Bahn
    const v = kam.clone().sub(a1);
    const erwartet = new THREE.Vector3(0, -300, 100).applyAxisAngle(new THREE.Vector3(0, 0, 1), 0.3);
    expect(v.distanceTo(erwartet)).toBeCloseTo(0, 6);
  });
});

describe("Nahansicht und Nachfragen", () => {
  it("wenige Sterne werden größer gezeichnet, dichte Ansichten bleiben fein", () => {
    expect(mindestGroesse(0)).toBeCloseTo(2.6);
    expect(mindestGroesse(5)).toBeCloseTo(1.1);
    expect(mindestGroesse(0.2)).toBeLessThan(2.6);
  });

  it("die Statusabfrage hört nie auf, auch nicht nach einem Server-Neustart", () => {
    expect(nachfrageAbstand(true, false)).toBe(2000);
    expect(nachfrageAbstand(false, false)).toBe(15000);
    expect(nachfrageAbstand(true, true)).toBe(5000);
  });
});
