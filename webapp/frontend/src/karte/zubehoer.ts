// Kleine Bausteine, die mehrere Teile der Karte brauchen.

import * as THREE from "three";
import { CSS2DObject } from "three/examples/jsm/renderers/CSS2DRenderer.js";
import { gebietsschema } from "../i18n";

/** Schreibt den Bildpunkt (CSS-Pixel) und die Tiefe w von (x, y, z) nach 'aus'. false = hinter der Kamera. */
export type Projektion = (x: number, y: number, z: number, aus: Float64Array) => boolean;

export function projektion(kamera: THREE.PerspectiveCamera, breite: number, hoehe: number): Projektion {
  kamera.updateMatrixWorld();
  const m = new THREE.Matrix4().multiplyMatrices(kamera.projectionMatrix, kamera.matrixWorldInverse).elements;
  return (x, y, z, aus) => {
    const w = m[3] * x + m[7] * y + m[11] * z + m[15];
    if (w <= 0) return false;
    aus[0] = (((m[0] * x + m[4] * y + m[8] * z + m[12]) / w + 1) * breite) / 2;
    aus[1] = ((1 - (m[1] * x + m[5] * y + m[9] * z + m[13]) / w) * hoehe) / 2;
    aus[2] = w;
    return true;
  };
}

/** Entfernt ein Objekt samt Kindern: Beschriftungen aus der Seite, Speicher auf der Grafikkarte freigeben. */
export function raeumeAuf(wurzel: THREE.Object3D): void {
  wurzel.traverse((o) => {
    if (o instanceof CSS2DObject) o.element.remove();
    if (o instanceof THREE.Mesh || o instanceof THREE.Line || o instanceof THREE.Points || o instanceof THREE.Sprite) {
      if (!(o instanceof THREE.Sprite)) o.geometry.dispose();          // alle Sprites teilen sich EINE Geometrie von three.js
      for (const m of [o.material].flat() as (THREE.Material & { map?: THREE.Texture | null })[]) { m.map?.dispose(); m.dispose(); }
    }
  });
}

export function kreisTextur(innen: string, aussen: string, ring = false): THREE.CanvasTexture {
  const c = document.createElement("canvas");
  c.width = c.height = 128;
  const g = c.getContext("2d")!;
  if (ring) {
    g.strokeStyle = innen; g.lineWidth = 5;
    g.shadowColor = innen; g.shadowBlur = 12;
    g.beginPath(); g.arc(64, 64, 46, 0, Math.PI * 2); g.stroke();
    for (let k = 0; k < 4; k++) {                // vier kleine Zielstriche
      const w = (k * Math.PI) / 2;
      g.beginPath();
      g.moveTo(64 + Math.cos(w) * 52, 64 + Math.sin(w) * 52);
      g.lineTo(64 + Math.cos(w) * 62, 64 + Math.sin(w) * 62);
      g.stroke();
    }
  } else {
    const v = g.createRadialGradient(64, 64, 0, 64, 64, 64);
    v.addColorStop(0, innen); v.addColorStop(0.25, innen); v.addColorStop(1, aussen);
    g.fillStyle = v; g.fillRect(0, 0, 128, 128);
  }
  const t = new THREE.CanvasTexture(c);
  t.colorSpace = THREE.SRGBColorSpace;
  return t;
}

export function beschriftung(text: string, klasse: string): CSS2DObject {
  const div = document.createElement("div");
  div.className = klasse;
  div.textContent = text;
  return new CSS2DObject(div);
}

export function glatt(t: number): number { return t < 0.5 ? 4 * t * t * t : 1 - Math.pow(-2 * t + 2, 3) / 2; }

/** "Schöne" Rasterweite: 1, 2, 2.5 oder 5 mal Zehnerpotenz. */
export function rasterSchritt(radius: number): number {
  const roh = radius / 5;
  const p = Math.pow(10, Math.floor(Math.log10(roh)));
  for (const f of [1, 2, 2.5, 5, 10]) if (f * p >= roh) return f * p;
  return 10 * p;
}

export function entfernungText(pc: number): string {
  return pc >= 1000 ? `${(pc / 1000).toLocaleString(gebietsschema(), { maximumFractionDigits: 1 })} kpc` : `${pc.toLocaleString(gebietsschema())} pc`;
}
