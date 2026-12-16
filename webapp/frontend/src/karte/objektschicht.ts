// Objektkataloge (Sternhaufen, Pulsare, Maser, Planetensysteme) als Symbole.

import * as THREE from "three";
import type { Objekt } from "../api";
import { hexZuRgb } from "../farben";
import { OBJEKT_FORMEN, OBJEKT_FRAGMENT, OBJEKT_VERTEX } from "./shader";
import type { Projektion } from "./zubehoer";

/** Fangradius der Maus: 12 Pixel (hier als Quadrat). */
const FANG2 = 144;

export class Objektschicht {
  private punkte: THREE.Points | null = null;
  private objekte: Objekt[] = [];
  private sicht = new Float32Array(0);
  private material = new THREE.ShaderMaterial({
    vertexShader: OBJEKT_VERTEX, fragmentShader: OBJEKT_FRAGMENT, uniforms: { uPixelRatio: { value: 1 }, uRef: { value: 25 } },
    // Normale Transparenz (nicht additiv): tausende Symbole übereinander werden sonst weiß
    transparent: true, depthWrite: false, depthTest: false, blending: THREE.NormalBlending,
  });

  constructor(private szene: THREE.Scene) {}

  lade(liste: Objekt[], farbeVon: (o: Objekt) => string): void {
    this.objekte = liste;
    const n = liste.length;
    const pos = new Float32Array(n * 3), farbe = new Float32Array(n * 3);
    const form = new Float32Array(n), groesse = new Float32Array(n);
    this.sicht = new Float32Array(n).fill(1);
    liste.forEach((o, i) => {
      pos.set([o.x, o.y, o.z], i * 3);
      farbe.set(hexZuRgb(farbeVon(o)), i * 3);
      form[i] = OBJEKT_FORMEN[o.typ] ?? 0;
      // Größe: Kugelsternhaufen groß, Sternhaufen nach Mitgliederzahl, Rest fest
      const mitglieder = Number(o.extra.N ?? 0);
      groesse[i] = o.typ === "kugelsternhaufen" ? 16 : o.typ === "sternhaufen" ? 8 + Math.min(8, Math.log2(1 + mitglieder / 20) * 2) : 10;
    });
    const geo = new THREE.BufferGeometry();
    geo.setAttribute("position", new THREE.BufferAttribute(pos, 3));
    geo.setAttribute("aFarbe", new THREE.BufferAttribute(farbe, 3));
    geo.setAttribute("aForm", new THREE.BufferAttribute(form, 1));
    geo.setAttribute("aGroesse", new THREE.BufferAttribute(groesse, 1));
    geo.setAttribute("aSicht", new THREE.BufferAttribute(this.sicht, 1));
    if (this.punkte) { this.szene.remove(this.punkte); this.punkte.geometry.dispose(); }
    this.punkte = new THREE.Points(geo, this.material);
    this.punkte.frustumCulled = false;
    this.punkte.renderOrder = 5;
    this.szene.add(this.punkte);
  }

  setzeSichtbar(typen: Set<string>): void {
    if (!this.punkte) return;
    this.objekte.forEach((o, i) => (this.sicht[i] = typen.has(o.typ) ? 1 : 0));
    (this.punkte.geometry.getAttribute("aSicht") as THREE.BufferAttribute).needsUpdate = true;
  }

  setzePixelRatio(pr: number): void { this.material.uniforms.uPixelRatio.value = pr; }

  /** Je Bild. Die Kataloge enthalten keine Geschwindigkeiten: ab 1 Mio. Jahren ausblenden, sonst blieben die Symbole falsch stehen. */
  fuehreNach(bezugsabstand: number, jahre: number, kosmisch: boolean): void {
    this.material.uniforms.uRef.value = bezugsabstand;
    if (this.punkte) this.punkte.visible = !(kosmisch && Math.abs(jahre) > 1e6);
  }

  /** Nächstes sichtbares Objekt am Bildpunkt (mx, my). */
  finde(mx: number, my: number, projiziere: Projektion): { objekt: Objekt; abstand2: number } | null {
    if (!this.punkte?.visible) return null;
    const p = new Float64Array(3);
    let beste = -1, wert = FANG2;
    this.objekte.forEach((o, i) => {
      if (!this.sicht[i] || !projiziere(o.x, o.y, o.z, p)) return;
      const d2 = (p[0] - mx) ** 2 + (p[1] - my) ** 2;
      if (d2 < wert) { wert = d2; beste = i; }
    });
    return beste >= 0 ? { objekt: this.objekte[beste], abstand2: wert } : null;
  }
}
