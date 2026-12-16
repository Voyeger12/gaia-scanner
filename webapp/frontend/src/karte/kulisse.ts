// Alles um die Sterne herum: Himmel mit Milchstraßenband, Raster, Sonne, Sgr A*, schematisches Galaxis-Modell und Ortsmarke.

import * as THREE from "three";
import { t } from "../i18n";
import { HIMMEL_FRAGMENT, HIMMEL_VERTEX, MODELL_FRAGMENT, MODELL_VERTEX } from "./shader";
import { beschriftung, entfernungText, kreisTextur, raeumeAuf, rasterSchritt } from "./zubehoer";

/** Leuchtender Punkt mit fester Bildgröße und Namen daneben. */
function leuchtpunkt(innen: string, aussen: string, groesse: number, name: string, versatz: number): THREE.Group {
  const schein = new THREE.Sprite(new THREE.SpriteMaterial({
    map: kreisTextur(innen, aussen), blending: THREE.AdditiveBlending, depthWrite: false, transparent: true, sizeAttenuation: false,
  }));
  schein.scale.setScalar(groesse);
  const text = beschriftung(name, "label label-sonne");
  text.center.set(versatz, 0.5);
  return new THREE.Group().add(schein, text);
}

export class Kulisse {
  private himmel: THREE.Mesh;
  private modell: THREE.Mesh;
  private raster = new THREE.Group();
  private sonne = leuchtpunkt("rgba(255,236,170,1)", "rgba(255,180,60,0)", 0.035, t("ebenen.sonne"), -0.15);
  private sgra = leuchtpunkt("rgba(255,210,150,1)", "rgba(255,120,60,0)", 0.03, t("karte.sgra"), -0.08);
  private ortMarke = new THREE.Group();
  /** Steht das Raster um die Sonne? Dann wandert es auf der Zeitachse mit ihr. */
  folgtSonne = true;

  constructor(szene: THREE.Scene) {
    // Hintergrund-Himmel (folgt der Kamera -> wirkt unendlich weit weg)
    this.himmel = new THREE.Mesh(
      new THREE.SphereGeometry(1, 64, 32),
      new THREE.ShaderMaterial({
        vertexShader: HIMMEL_VERTEX, fragmentShader: HIMMEL_FRAGMENT,
        uniforms: { uStaerke: { value: 0.35 } }, side: THREE.BackSide, depthWrite: false, depthTest: false,
      }),
    );
    this.himmel.renderOrder = -10;
    this.himmel.frustumCulled = false;
    // Schematisches Galaxis-Modell (anfangs aus)
    this.modell = new THREE.Mesh(
      new THREE.CircleGeometry(16000, 128),
      new THREE.ShaderMaterial({
        vertexShader: MODELL_VERTEX, fragmentShader: MODELL_FRAGMENT, uniforms: { uStaerke: { value: 0.5 } },
        transparent: true, depthWrite: false, side: THREE.DoubleSide, blending: THREE.AdditiveBlending,
      }));
    this.modell.visible = false;
    this.modell.renderOrder = -5;
    const modellText = beschriftung(t("karte.schema"), "label label-hinweis");
    modellText.position.set(0, -15500, 0);
    this.modell.add(modellText);
    this.sgra.visible = false;
    szene.add(this.himmel, this.raster, this.modell, this.sonne, this.sgra, this.ortMarke);
  }

  /** Je Bild: Himmel zur Kamera, Sonne (und ihr Raster) an ihren Ort zur gezeigten Zeit. */
  fuehreNach(kamera: THREE.PerspectiveCamera, sonne: THREE.Vector3): void {
    this.himmel.position.copy(kamera.position);
    this.himmel.scale.setScalar(kamera.far * 0.5);
    this.sonne.position.copy(sonne);
    if (this.folgtSonne) this.raster.position.copy(sonne);
  }

  /** Raster um einen Mittelpunkt. 'mitRichtungen' = Beschriftung der Himmelsrichtungen (nur um die Sonne sinnvoll). */
  baueRaster(radius: number, zentrum: THREE.Vector3, mitRichtungen: boolean): void {
    raeumeAuf(this.raster); this.raster.clear();
    this.raster.position.copy(zentrum);
    this.folgtSonne = zentrum.lengthSq() < 1e-6;
    const schritt = rasterSchritt(radius);
    const linie = new THREE.LineBasicMaterial({ color: 0x7b8594, transparent: true, opacity: 0.16, depthWrite: false });
    const stark = new THREE.LineBasicMaterial({ color: 0xa3adbb, transparent: true, opacity: 0.3, depthWrite: false });
    for (let r = schritt; r <= radius + 1e-6; r += schritt) {
      const punkte = Array.from({ length: 161 }, (_, i) => {
        const w = (i / 160) * Math.PI * 2;
        return new THREE.Vector3(Math.cos(w) * r, Math.sin(w) * r, 0);
      });
      this.raster.add(new THREE.Line(new THREE.BufferGeometry().setFromPoints(punkte),
        Math.abs(r - radius) < schritt * 0.5 ? stark : linie));
      const text = beschriftung(entfernungText(r), "label label-raster");
      text.position.set(Math.cos(-0.6) * r, Math.sin(-0.6) * r, 0);
      this.raster.add(text);
    }
    for (let l = 0; l < 360; l += 30) {        // Speichen alle 30°
      const w = (l * Math.PI) / 180;
      const geo = new THREE.BufferGeometry().setFromPoints([
        new THREE.Vector3(Math.cos(w) * schritt * 0.5, Math.sin(w) * schritt * 0.5, 0),
        new THREE.Vector3(Math.cos(w) * radius, Math.sin(w) * radius, 0)]);
      this.raster.add(new THREE.Line(geo, linie));
    }
    if (mitRichtungen) {
      const richtungen: [number, string][] = [
        [0, t("karte.zentrum")], [90, t("karte.drehrichtung")],
        [180, t("karte.antizentrum")], [270, "l = 270°"]];
      for (const [l, text] of richtungen) {
        const w = (l * Math.PI) / 180;
        const lab = beschriftung(text, "label label-richtung");
        lab.position.set(Math.cos(w) * radius * 1.08, Math.sin(w) * radius * 1.08, 0);
        this.raster.add(lab);
      }
    }
    const achse = new THREE.Line(new THREE.BufferGeometry().setFromPoints([
      new THREE.Vector3(0, 0, -radius * 0.6), new THREE.Vector3(0, 0, radius * 0.6)]), linie);
    this.raster.add(achse);
    const pol = beschriftung(t("karte.nordpol"), "label label-raster");
    pol.position.set(0, 0, radius * 0.62);
    this.raster.add(pol);
  }

  zeigeRaster(an: boolean): void { this.raster.visible = an; }
  setzeMilchstrasse(f: number): void { (this.himmel.material as THREE.ShaderMaterial).uniforms.uStaerke.value = f; }

  zeigeSgrA(an: boolean, position?: THREE.Vector3): void {
    this.sgra.visible = an;
    if (position) { this.sgra.position.copy(position); this.modell.position.copy(position); }
  }

  zeigeModell(an: boolean, staerke: number): void {
    this.modell.visible = an;
    (this.modell.material as THREE.ShaderMaterial).uniforms.uStaerke.value = staerke;
  }

  /** Markiert einen Ort (z. B. Suchergebnis, das nicht im Katalog ist). null = entfernen. */
  zeigeOrt(position: THREE.Vector3 | null, name: string): void {
    raeumeAuf(this.ortMarke); this.ortMarke.clear();
    if (!position) return;
    const ring = new THREE.Sprite(new THREE.SpriteMaterial({ map: kreisTextur("#f2a93b", "", true), sizeAttenuation: false, depthTest: false }));
    ring.scale.setScalar(0.05);
    const text = beschriftung(name, "label label-ort");
    text.center.set(-0.1, 0.5);
    this.ortMarke.add(ring, text);
    this.ortMarke.position.copy(position);
  }
}
