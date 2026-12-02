// GPU-Picking ("Color Picking"): Welcher Stern liegt unter dem Mauszeiger?
//
// Idee: Wir zeichnen die Sterne ein zweites Mal – aber nur einen winzigen Ausschnitt
// (z. B. 21 × 21 Pixel) um den Mauszeiger und in eine unsichtbare Zeichenfläche.
// Jeder Stern bekommt dabei statt seiner Farbe seine NUMMER als Farbe:
//     Nummer = Rot + 256 · Grün + 65 536 · Blau     (24 Bit -> bis 16,7 Mio. Sterne)
// Danach lesen wir die paar hundert Pixel zurück und nehmen den Stern, der der Mitte
// am nächsten liegt. Vorteile gegenüber dem Durchrechnen aller Sterne auf der CPU:
//  - Aufwand auf dem Hauptprozessor fast unabhängig von der Sternzahl (die GPU rechnet ohnehin)
//  - exakt das, was man sieht: gleiche Position (auch im Bahnmodell), gleiche Punktgröße,
//    gleiche Filter; verdeckte Sterne verlieren über den Tiefenpuffer.

import * as THREE from "three";

/** Größte darstellbare Nummer (24 Bit, 0 = "kein Stern"). */
export const MAX_PICK_ID = 0xffffff;

/** Nummer -> RGB-Bytes (so rechnet auch der Fragment-Shader). */
export function kodiereId(id: number): [number, number, number] {
  return [id & 0xff, (id >> 8) & 0xff, (id >> 16) & 0xff];
}

/** RGB-Bytes -> Nummer (0 = kein Stern). */
export function dekodiereId(r: number, g: number, b: number): number {
  return r + g * 256 + b * 65536;
}

/**
 * Sucht im zurückgelesenen Ausschnitt (RGBA, Kantenlänge 'kante') den belegten Pixel,
 * der der Mitte am nächsten liegt. Ergebnis: Stern-Index (Nummer − 1) und Abstand² in Pixeln.
 */
export function naechsterTreffer(puffer: Uint8Array, kante: number): { index: number; abstand2: number } | null {
  const mitte = (kante - 1) / 2;
  let beste = -1, besterAbstand = Infinity;
  for (let y = 0; y < kante; y++) {
    for (let x = 0; x < kante; x++) {
      const o = (y * kante + x) * 4;
      if (puffer[o + 3] === 0) continue;                 // leer (Alpha 0)
      const id = dekodiereId(puffer[o], puffer[o + 1], puffer[o + 2]);
      if (id === 0) continue;
      const d2 = (x - mitte) ** 2 + (y - mitte) ** 2;
      if (d2 < besterAbstand) { besterAbstand = d2; beste = id - 1; }
    }
  }
  return beste >= 0 ? { index: beste, abstand2: besterAbstand } : null;
}

/** Fragment-Shader: runde Punkte, Farbe = Nummer. Keine Mischung, kein Glühen. */
export const PICK_FRAGMENT = /* glsl */ `
  varying float vPickId;
  void main() {
    if (length(gl_PointCoord - 0.5) > 0.5) discard;
    float id = vPickId;
    gl_FragColor = vec4(mod(id, 256.0), mod(floor(id / 256.0), 256.0), floor(id / 65536.0), 255.0) / 255.0;
  }`;

export class GpuPicker {
  private ziel: THREE.WebGLRenderTarget;
  private szene = new THREE.Scene();
  private punkte: THREE.Points | null = null;
  private puffer: Uint8Array;
  private kante: number;
  private alteFarbe = new THREE.Color();

  /**
   * material: Shader mit gleicher Positionsberechnung wie die Sterne (teilt deren Uniforms)
   * fangRadiusPx: halbe Fensterbreite in CSS-Pixeln (wie weit neben dem Zeiger noch "getroffen" wird)
   */
  constructor(private renderer: THREE.WebGLRenderer, private material: THREE.ShaderMaterial, fangRadiusPx = 10) {
    this.kante = 2 * Math.ceil(fangRadiusPx * renderer.getPixelRatio()) + 1;   // ungerade -> echte Mitte
    this.ziel = new THREE.WebGLRenderTarget(this.kante, this.kante, {
      minFilter: THREE.NearestFilter, magFilter: THREE.NearestFilter, depthBuffer: true,
      type: THREE.UnsignedByteType, format: THREE.RGBAFormat, generateMipmaps: false,
    });
    this.puffer = new Uint8Array(this.kante * this.kante * 4);
  }

  /** Gleiche Geometrie (Positionen, Bahnen, Sichtbarkeit) wie die sichtbaren Sterne. */
  setzeGeometrie(geo: THREE.BufferGeometry | null): void {
    if (this.punkte) this.szene.remove(this.punkte);
    this.punkte = null;
    if (!geo) return;
    if (geo.getAttribute("position").count > MAX_PICK_ID) throw new Error("Zu viele Sterne für 24-Bit-Picking.");
    this.punkte = new THREE.Points(geo, this.material);
    this.punkte.frustumCulled = false;
    this.szene.add(this.punkte);
  }

  /** Stern unter dem Punkt (x, y) in CSS-Pixeln relativ zur Zeichenfläche; Abstand² in CSS-Pixeln. */
  finde(kamera: THREE.PerspectiveCamera, x: number, y: number, breite: number, hoehe: number): { index: number; abstand2: number } | null {
    if (!this.punkte) return null;
    const pr = this.renderer.getPixelRatio();
    const k = this.kante;
    // Nur den kleinen Ausschnitt um den Zeiger zeichnen (Kamera "zoomt" per View-Offset hinein)
    kamera.setViewOffset(Math.round(breite * pr), Math.round(hoehe * pr),
      Math.round(x * pr - (k - 1) / 2), Math.round(y * pr - (k - 1) / 2), k, k);
    const altesZiel = this.renderer.getRenderTarget();
    const alteAlpha = this.renderer.getClearAlpha();
    this.renderer.getClearColor(this.alteFarbe);
    try {
      this.renderer.setRenderTarget(this.ziel);
      this.renderer.setClearColor(0x000000, 0);
      this.renderer.clear(true, true, false);
      this.renderer.render(this.szene, kamera);
      this.renderer.readRenderTargetPixels(this.ziel, 0, 0, k, k, this.puffer);
    } finally {
      this.renderer.setRenderTarget(altesZiel);
      this.renderer.setClearColor(this.alteFarbe, alteAlpha);
      kamera.clearViewOffset();
    }
    const t = naechsterTreffer(this.puffer, k);
    return t ? { index: t.index, abstand2: t.abstand2 / (pr * pr) } : null;
  }

  entsorge(): void { this.ziel.dispose(); }
}
