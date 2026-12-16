import * as THREE from "three";
import { describe, expect, it } from "vitest";
import { fuehreNach, winkelUm } from "./kamera";

const ZENTRUM = new THREE.Vector3(8210, 0, 0);
/** Punkt auf einer Kreisbahn um das Zentrum (Winkel in Grad, Höhe in pc). */
const aufKreis = (grad: number, radius: number, z: number) =>
  new THREE.Vector3(ZENTRUM.x + radius * Math.cos((grad * Math.PI) / 180), ZENTRUM.y + radius * Math.sin((grad * Math.PI) / 180), z);

/** Führt die Kamera in 'schritte' Bildern mit einem Anker mit, der von alt nach neu wandert. */
function fahre(von: [number, number, number], nach: [number, number, number], drehen: boolean, schritte: number) {
  const ort = (t: number) => aufKreis(von[0] + t * (nach[0] - von[0]), von[1] + t * (nach[1] - von[1]), von[2] + t * (nach[2] - von[2]));
  let anker = ort(0);
  const ziel = anker.clone().add(new THREE.Vector3(3, -2, 1)), kamera = anker.clone().add(new THREE.Vector3(-40, 25, 60));
  const vorher = { ziel: ziel.clone().sub(anker), kamera: kamera.clone().sub(anker), anker };
  for (let n = 1; n <= schritte; n++) {
    const neu = ort(n / schritte);
    fuehreNach(ziel, kamera, { pos: anker.clone(), winkel: winkelUm(anker, ZENTRUM) }, neu, winkelUm(neu, ZENTRUM), ZENTRUM, drehen);
    anker = neu;
  }
  return { vorher, nachher: { ziel: ziel.clone().sub(anker), kamera: kamera.clone().sub(anker), anker } };
}

describe("Kamera bei laufender Zeit", () => {
  it("Mitfliegen: Kamera und Blickziel behalten ihren Versatz zum Anker genau", () => {
    const { vorher, nachher } = fahre([180, 8210, 20], [260, 7900, -35], false, 40);
    expect(nachher.anker.distanceTo(vorher.anker)).toBeGreaterThan(5000);             // der Anker ist wirklich weit gewandert
    expect(nachher.ziel.distanceTo(vorher.ziel)).toBeLessThan(1e-6);
    expect(nachher.kamera.distanceTo(vorher.kamera)).toBeLessThan(1e-6);
  });

  it("Mitdrehen: der Versatz dreht sich um genau den Umlaufwinkel, der Anker steht still im Bild", () => {
    for (const umlauf of [35, 80, -120]) {
      const { vorher, nachher } = fahre([180, 8210, 20], [180 + umlauf, 7900, -35], true, 50);
      const achse = new THREE.Vector3(0, 0, 1), winkel = (umlauf * Math.PI) / 180;
      expect(nachher.kamera.distanceTo(vorher.kamera.clone().applyAxisAngle(achse, winkel))).toBeLessThan(1e-6);
      expect(nachher.ziel.distanceTo(vorher.ziel.clone().applyAxisAngle(achse, winkel))).toBeLessThan(1e-6);
    }
  });

  it("Mitdrehen: von der Kamera aus liegt das Zentrum immer in derselben Richtung", () => {
    const { vorher, nachher } = fahre([180, 8210, 0], [290, 8210, 0], true, 30);
    const winkelZumZentrum = (s: typeof vorher) => new THREE.Vector3().copy(s.kamera).setZ(0).angleTo(ZENTRUM.clone().sub(s.anker).setZ(0));
    expect(winkelZumZentrum(nachher)).toBeCloseTo(winkelZumZentrum(vorher), 9);
  });

  it("Winkel um das Zentrum", () => {
    expect(winkelUm(aufKreis(90, 5000, 7), ZENTRUM)).toBeCloseTo(Math.PI / 2, 12);
    expect(winkelUm(aufKreis(-30, 5000, 7), ZENTRUM)).toBeCloseTo(-Math.PI / 6, 12);
    expect(winkelUm(new THREE.Vector3(1, 3, 0), new THREE.Vector3(0, 2, 0))).toBeCloseTo(Math.PI / 4, 12);
  });
});
