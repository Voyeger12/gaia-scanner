import { describe, expect, it } from "vitest";
import * as THREE from "three";
import {
  FOKUS_STERNE, MIN_HELLIGKEIT, RING_FLAECHE, RING_MIN_DECKKRAFT, RING_MIN_PIXEL, STAUCHUNG, bloomStaerke, dichteMinimum, fokusAnteil, korrigiere,
  mindestGroesse, naehere, quantil, ringDarstellung, schaetzeBedeckung, stauche, sterneImKreis, zielHelligkeit, type BelichtungsEingabe,
} from "./belichtung";

describe("Belichtung bei sehr vielen Sternen", () => {
  it("lässt einzelne Sterne hell und dunkelt nur sehr dichte Ansichten stärker ab", () => {
    expect(zielHelligkeit(0.3)).toBe(1);
    expect(zielHelligkeit(1.9)).toBeCloseTo(MIN_HELLIGKEIT);           // wie bisher: Untergrenze 0,3
    expect(dichteMinimum(8)).toBeCloseTo(0.15);                          // 0,3 · √(2/8)
    expect(zielHelligkeit(50)).toBeCloseTo(0.06);                        // nie dunkler als 0,06
    expect(zielHelligkeit(1000)).toBeCloseTo(0.06);
  });

  it("hält Ringe auch in dichten Gegenden sichtbar", () => {
    expect(ringDarstellung(0.1)).toEqual({ pixel: 15, deckkraft: 0.9 });
    const dicht = ringDarstellung(100);
    expect(dicht.pixel).toBe(RING_MIN_PIXEL);
    expect(dicht.deckkraft).toBe(RING_MIN_DECKKRAFT);
    expect(ringDarstellung(0.4).pixel).toBeCloseTo(15 * Math.sqrt(0.75), 9);        // dazwischen: gleiche Gesamtfläche wie an der Grenze 0,3
    expect(ringDarstellung(0.4).deckkraft).toBeCloseTo(0.9 * 0.75, 9);
  });

  it("schwächt den Leucht-Effekt in dichten Ansichten", () => {
    expect(bloomStaerke(0.5)).toBe(0.6);
    expect(bloomStaerke(4)).toBeCloseTo(0.3);
    expect(bloomStaerke(400)).toBe(0.15);
    expect(bloomStaerke(4, 1.0)).toBeCloseTo(0.5);                       // Regler "Leuchten" bleibt die Grundlage
  });
});

// Kamera schräg im Raum: Eine Verwechslung von Achsen oder Vorzeichen fällt so auf. Verglichen wird mit der Projektion von three.js selbst.
const BREITE = 1200, HOEHE = 800;
function kamera(): THREE.PerspectiveCamera {
  const k = new THREE.PerspectiveCamera(55, BREITE / HOEHE, 0.01, 1e5);
  k.up.set(0, 0, 1); k.position.set(-70, -95, 60); k.lookAt(10, 5, -3);
  k.updateMatrixWorld(); k.updateProjectionMatrix();
  return k;
}
/** Ort im Raum, der auf dem Bildpunkt (px, py) in der angegebenen Entfernung vor der Kamera liegt (negativ = hinter ihr). */
function ortZu(k: THREE.PerspectiveCamera, px: number, py: number, tiefe: number): THREE.Vector3 {
  const strahl = new THREE.Vector3((2 * px) / BREITE - 1, 1 - (2 * py) / HOEHE, 0.5).unproject(k).sub(k.position);
  return k.position.clone().addScaledVector(strahl, tiefe / strahl.dot(k.getWorldDirection(new THREE.Vector3())));
}
function eingabe(k: THREE.PerspectiveCamera, orte: THREE.Vector3[], mehr: Partial<BelichtungsEingabe> = {}): BelichtungsEingabe {
  const n = orte.length;
  return { pos: new Float32Array(orte.flatMap((o) => [o.x, o.y, o.z])), hell: new Float32Array(n).fill(2), sicht: new Float32Array(n).fill(1),
    marker: new Float32Array(n).fill(-1), anzahl: n, kamera: k, uRef: 50, uGroesse: 1.5, pixelRatio: 1, breite: BREITE, hoehe: HOEHE, ...mehr };
}
const ZELLE = (BREITE * HOEHE) / (24 * 16);              // 24 Spalten, 16 Zeilen

describe("Schätzung der Bedeckung", () => {
  const k = kamera();
  it("ein Stern: Leuchtfläche durch Zellfläche, Größe nach Entfernung zwischen den Grenzen", () => {
    const flaeche = (tiefe: number) => schaetzeBedeckung(eingabe(k, [ortZu(k, 700, 300, tiefe)])).sterne * ZELLE;
    expect(flaeche(50)).toBeCloseTo((2 * 1.5) ** 2, 3);                              // Bezugsabstand: Grundgröße · Regler
    expect(flaeche(25)).toBeCloseTo((2 * 1.5 * 2) ** 2, 3);                          // halb so weit: doppelt so groß
    expect(flaeche(1)).toBeCloseTo((2 * 1.5 * 3) ** 2, 3);                           // höchstens 3-fach
    expect(flaeche(5000)).toBeCloseTo(1.1 ** 2, 3);                                  // nie kleiner als 1,1 Pixel
  });

  it("zählt nur, was im Bild ist: nicht hinter der Kamera, nicht daneben, nicht versteckt", () => {
    const drin = ortZu(k, 600, 400, 50), nichts = { sterne: 0, ringe: 0 };
    expect(schaetzeBedeckung(eingabe(k, [drin])).sterne).toBeGreaterThan(0);
    expect(schaetzeBedeckung(eingabe(k, [ortZu(k, 600, 400, -50)]))).toEqual(nichts);
    for (const [x, y] of [[-30, 400], [1230, 400], [600, -30], [600, 830]]) expect(schaetzeBedeckung(eingabe(k, [ortZu(k, x, y, 50)]))).toEqual(nichts);
    for (const [x, y] of [[5, 5], [1195, 5], [5, 795], [1195, 795]]) expect(schaetzeBedeckung(eingabe(k, [ortZu(k, x, y, 50)])).sterne).toBeGreaterThan(0);
    expect(schaetzeBedeckung(eingabe(k, [drin], { sicht: Float32Array.of(0) }))).toEqual(nichts);
    expect(schaetzeBedeckung(eingabe(k, [drin], { breite: 0 }))).toEqual(nichts);
  });

  it("gleiche Zelle addiert sich, verschiedene Zellen nicht; Ringe zählen getrennt", () => {
    const a = ortZu(k, 610, 410, 50), b = ortZu(k, 620, 420, 50), weg = ortZu(k, 100, 700, 50);
    const einer = schaetzeBedeckung(eingabe(k, [a])).sterne;
    expect(schaetzeBedeckung(eingabe(k, [a, b])).sterne).toBeCloseTo(2 * einer, 6);
    expect(schaetzeBedeckung(eingabe(k, [a, weg])).sterne).toBeCloseTo(einer, 6);
    for (const [x, y] of [[910, 410], [610, 110], [610, 790], [1190, 410]]) {            // gleiche Zeile bzw. gleiche Spalte, andere Zelle
      expect(schaetzeBedeckung(eingabe(k, [a, ortZu(k, x, y, 50)])).sterne).toBeCloseTo(einer, 6);
    }
    expect(schaetzeBedeckung(eingabe(k, [a, b, weg], { marker: Float32Array.of(0, 2, -1) })).ringe * ZELLE).toBeCloseTo(2 * RING_FLAECHE, 3);
  });

  it("Stichprobe wird richtig hochgerechnet", () => {
    const orte = Array.from({ length: 4000 }, (_, i) => ortZu(k, 605 + (i % 40), 405 + (i % 37), 50));
    const ganz = schaetzeBedeckung(eingabe(k, orte), 8000).sterne;
    expect(ganz * ZELLE).toBeCloseTo(4000 * 9, -1);
    expect(schaetzeBedeckung(eingabe(k, orte), 400).sterne / ganz).toBeCloseTo(1, 6);
  });

  it("auf der Zeitachse gelten die Orte von jetzt", () => {
    const e = eingabe(k, [ortZu(k, 600, 400, 50)], { ort: (_, z) => z.copy(ortZu(k, 600, 400, -50)) });
    expect(schaetzeBedeckung(e).sterne).toBe(0);
  });
});

describe("Fokus unter der Maus", () => {
  it("zählt genau die Sterne im Kreis", () => {
    const k = kamera();
    const orte = [[300, 200], [340, 200], [300, 245], [300, 260], [361, 200]].map(([x, y]) => ortZu(k, x, y, 80));       // Abstände 0, 40, 45, 60, 61
    expect(sterneImKreis(eingabe(k, orte), 300, 200, 50)).toBe(3);
    expect(sterneImKreis(eingabe(k, orte), 300, 200, 60.5)).toBe(4);
    expect(sterneImKreis(eingabe(k, orte, { sicht: Float32Array.of(0.1, 1, 1, 1, 1) }), 300, 200, 50)).toBe(2);
    expect(sterneImKreis(eingabe(k, [ortZu(k, 300, 200, -80)]), 300, 200, 50)).toBe(0);
    expect(sterneImKreis(eingabe(k, orte, { hoehe: 0 }), 300, 200, 50)).toBe(0);
  });
  it("hebt in dichten Feldern höchstens die festgelegte Zahl hervor", () => {
    expect(fokusAnteil(FOKUS_STERNE)).toBe(1);
    expect(fokusAnteil(4 * FOKUS_STERNE)).toBe(0.25);
  });
});

describe("Kurven", () => {
  it("Verdichtung: einzelne Sterne unverändert, danach stetig und nie über der Grenze", () => {
    expect(STAUCHUNG).toEqual({ knie: 0.4, grenze: 0.92, weite: 3 });               // dieselben Zahlen stehen im Shader
    expect([0, 0.2, 0.4].map((l) => stauche(l))).toEqual([0, 0.2, 0.4]);
    expect(stauche(3.4)).toBeCloseTo(0.4 + 0.52 * (1 - 1 / Math.E), 9);
    expect(stauche(0.4001) - 0.4).toBeLessThan(0.0001);
    expect(stauche(1000)).toBeCloseTo(0.92, 9);
  });
  it("Mindestgröße, Korrektur, Annäherung, Quantil", () => {
    expect([0, 0.03, 0.5, 9].map((b) => Math.round(mindestGroesse(b) * 1000) / 1000)).toEqual([2.6, 2.6, 1.1, 1.1]);
    expect(mindestGroesse(0.265)).toBeCloseTo(1.85, 9);
    expect([korrigiere(0.3, 2), korrigiere(0.8, 2)]).toEqual([0.6, 1]);
    expect(naehere(1, 3, 0.35)).toBeCloseTo(3 - 2 / Math.E, 9);
    expect(naehere(1, 3, 0)).toBe(1);
    expect([quantil([], 0.5), quantil([1, 2, 3, 4], 0.5), quantil([1, 2, 3, 4], 1)]).toEqual([0, 3, 4]);
  });
});
