// Bahnen ALLER Sterne auf der Grafikkarte: löst für jeden Stern dieselbe Gleichung wie bahnfeld.ts, nur millionenfach nebeneinander.
//
// Jeder Stern ist ein Bildpunkt in zwei Texturen (Ort und Geschwindigkeit, je 4 × 32 Bit). Ein Rechendurchgang liest sie, macht einige
// Zeitschritte und schreibt sie in das zweite Texturpaar; dann werden die Rollen getauscht.
//
// Zeitgitter: Gespeichert ist immer der Zustand zu einem Vielfachen von SCHRITT_MYR. Für die angezeigte Zeit dazwischen gibt es einen
// eigenen letzten Schritt in die Anzeige-Textur. So hängt ein Ort nur von der Zeit ab und nicht davon, wie man den Regler bewegt hat.
//
// Übergaben:  lade(Orte, Geschwindigkeiten)  ->  setzeZeit(Myr)  ->  je Bild rechne()  ->  ortTextur (Kartenkoordinaten, pc)

import * as THREE from "three";
import type { Punkt3 } from "./bahn";
import { FullScreenQuad } from "three/examples/jsm/postprocessing/Pass.js";
import { CHI, LAMBDA, SCHRITT_MYR, XI, rahmen, schreibeStart, type Kraftfeld, type Sonnenlage } from "./bahnfeld";

/** Breite der Texturen; Höhe = so viele Zeilen wie nötig. */
export const TEXTUR_BREITE = 2048;
/** Höchstens so viele Zeitschritte in EINEM Durchgang – längere hielten schwache Grafikkarten für abgestürzt. */
const SCHRITTE_JE_DURCHGANG = 8;

const zahl = (x: number) => { const s = x.toPrecision(12); return /[.e]/.test(s) ? s : `${s}.0`; };

const RECHNE = /* glsl */ `
  precision highp float;
  precision highp sampler2D;
  uniform sampler2D uOrt, uTempo, uFeld;
  uniform float uH;                 // Schrittweite (Myr), negativ = rückwärts
  uniform int uSchritte;
  uniform vec2 uSkala, uGitter;     // Krümmung der Achsen (pc), Zahl der Gitterpunkte (R, |z|)
  uniform float uMaxPc;
  vec4 gewichte(float t) {
    return vec4(-t * (t - 1.0) * (t - 2.0) / 6.0, (t + 1.0) * (t - 1.0) * (t - 2.0) / 2.0,
                -(t + 1.0) * t * (t - 2.0) / 2.0, (t + 1.0) * t * (t - 1.0) / 6.0);
  }
  vec2 tabelle(ivec2 p) {           // jenseits von 0 gespiegelt: a_R wechselt mit R das Vorzeichen, a_z mit z
    vec2 f = texelFetch(uFeld, min(abs(p), ivec2(uGitter) - 1), 0).rg;
    return vec2(p.x < 0 ? -f.x : f.x, p.y < 0 ? -f.y : f.y);
  }
  vec3 beschleunigung(vec3 q) {     // wie beschleunigung() in bahnfeld.ts
    float r = length(q), m = r > uMaxPc ? uMaxPc / r : 1.0, quer = length(q.xy);
    vec2 g = min(asinh(vec2(quer, abs(q.z)) * m / uSkala) / asinh(uMaxPc / uSkala) * (uGitter - 1.0), uGitter - 1.001);
    ivec2 i = ivec2(g);
    vec4 a = gewichte(g.x - float(i.x)), b = gewichte(g.y - float(i.y));
    vec2 f = vec2(0.0);
    for (int k = 0; k < 4; k++) {
      ivec2 p = i + ivec2(-1, k - 1);
      f += b[k] * (a.x * tabelle(p) + a.y * tabelle(p + ivec2(1, 0)) + a.z * tabelle(p + ivec2(2, 0)) + a.w * tabelle(p + ivec2(3, 0)));
    }
    f *= m * m;
    return vec3(q.xy * (f.x / max(quer, 1e-6)), f.y * sign(q.z));
  }
  void schritt(inout vec3 q, inout vec3 w, float h) {
    float aussen = ${zahl((1 - 2 * LAMBDA) / 2)} * h, innen = ${zahl(LAMBDA)} * h;
    q += ${zahl(XI)} * h * w;                      w += aussen * beschleunigung(q);
    q += ${zahl(CHI)} * h * w;                     w += innen * beschleunigung(q);
    q += ${zahl(1 - 2 * (CHI + XI))} * h * w;      w += innen * beschleunigung(q);
    q += ${zahl(CHI)} * h * w;                     w += aussen * beschleunigung(q);
    q += ${zahl(XI)} * h * w;
  }`;

const VERTEX = /* glsl */ `void main() { gl_Position = vec4(position.xy, 0.0, 1.0); }`;

export class BahnRechner {
  private feld: THREE.DataTexture;
  private paare: THREE.WebGLRenderTarget[] = [];
  private anzeige: THREE.WebGLRenderTarget | null = null;
  private aktiv = 0;
  private k = 0;                        // Gitterpunkt, zu dem das aktive Paar gehört
  private zeit = 0;                     // gewünschte Zeit (Myr)
  private angezeigt = NaN;              // Zeit (Myr), die in der Anzeige-Textur steht
  private budget = 32;                  // Zeitschritte je Bild, passt sich der Grafikkarte an
  private quad: FullScreenQuad;
  private weiter: THREE.ShaderMaterial;
  private zeige: THREE.ShaderMaterial;
  private start: { ort: THREE.DataTexture; tempo: THREE.DataTexture } | null = null;
  private anzahl = 0;
  private einer = new Float32Array(4);

  /** Kann diese Grafikkarte in 32-Bit-Texturen rechnen? */
  static moeglich(renderer: THREE.WebGLRenderer): boolean { return renderer.extensions.has("EXT_color_buffer_float"); }

  constructor(private renderer: THREE.WebGLRenderer, private kraft: Kraftfeld, private sonne: Sonnenlage) {
    this.feld = new THREE.DataTexture(kraft.werte, kraft.nr, kraft.nz, THREE.RGFormat, THREE.FloatType);
    this.feld.needsUpdate = true;
    const gemeinsam = () => ({ uOrt: { value: null }, uTempo: { value: null }, uFeld: { value: this.feld }, uH: { value: 0 }, uSchritte: { value: 1 },
      uSkala: { value: new THREE.Vector2(kraft.skalaR, kraft.skalaZ) }, uGitter: { value: new THREE.Vector2(kraft.nr, kraft.nz) }, uMaxPc: { value: kraft.maxPc } });
    const still = { vertexShader: VERTEX, glslVersion: THREE.GLSL3, depthTest: false, depthWrite: false, blending: THREE.NoBlending };
    this.weiter = new THREE.ShaderMaterial({ ...still, uniforms: gemeinsam(), fragmentShader: `${RECHNE}
  layout(location = 0) out vec4 aOrt;
  layout(location = 1) out vec4 aTempo;
  void main() {
    ivec2 p = ivec2(gl_FragCoord.xy);
    vec3 q = texelFetch(uOrt, p, 0).xyz, w = texelFetch(uTempo, p, 0).xyz;
    for (int n = 0; n < uSchritte; n++) schritt(q, w, uH);
    aOrt = vec4(q, 1.0); aTempo = vec4(w, 1.0);
  }` });
    const r = rahmen(kraft, sonne);
    this.zeige = new THREE.ShaderMaterial({ ...still, uniforms: { ...gemeinsam(), uRahmen: { value: new THREE.Vector3(r.abstand, r.cos, r.sin) } }, fragmentShader: `${RECHNE}
  uniform vec3 uRahmen;
  layout(location = 0) out vec4 aOrt;
  void main() {
    ivec2 p = ivec2(gl_FragCoord.xy);
    vec3 q = texelFetch(uOrt, p, 0).xyz, w = texelFetch(uTempo, p, 0).xyz;
    if (uH != 0.0) schritt(q, w, uH);
    aOrt = vec4(uRahmen.x - (uRahmen.y * q.x + uRahmen.z * q.z), q.y, -uRahmen.z * q.x + uRahmen.y * q.z, 1.0);   // wie kartenOrt()
  }` });
    this.quad = new FullScreenQuad(this.weiter);
  }

  /** Sterne übernehmen (Kartenkoordinaten in pc, km/s; je 3 Zahlen). Danach steht die Zeit auf 0. */
  lade(pos: Float32Array, tempo: Float32Array): void {
    this.anzahl = pos.length / 3;
    const b = TEXTUR_BREITE, h = Math.max(1, Math.ceil(this.anzahl / b));
    if (h > this.renderer.capabilities.maxTextureSize) throw new Error("Zu viele Sterne für die Grafikkarte.");
    const ort = new Float32Array(b * h * 4), v = new Float32Array(b * h * 4);
    const r = rahmen(this.kraft, this.sonne);
    for (let i = 0, a = 0, o = 0; i < this.anzahl; i++, a += 3, o += 4) {
      schreibeStart(r, pos[a], pos[a + 1], pos[a + 2], tempo[a], tempo[a + 1], tempo[a + 2], ort, o, v, o);
    }
    this.entsorgeSterne();
    const textur = (d: Float32Array) => { const t = new THREE.DataTexture(d, b, h, THREE.RGBAFormat, THREE.FloatType); t.needsUpdate = true; return t; };
    const einstellung = { type: THREE.FloatType, format: THREE.RGBAFormat, minFilter: THREE.NearestFilter, magFilter: THREE.NearestFilter, depthBuffer: false } as const;
    this.start = { ort: textur(ort), tempo: textur(v) };
    this.paare = [0, 1].map(() => new THREE.WebGLRenderTarget(b, h, { ...einstellung, count: 2 }));
    this.anzeige = new THREE.WebGLRenderTarget(b, h, einstellung);
    this.zurueckAufHeute();
  }

  private zurueckAufHeute(): void {
    this.k = 0; this.angezeigt = NaN;
    this.male(this.weiter, this.paare[this.aktiv], this.start!.ort, this.start!.tempo, 0, 0);
  }

  private male(m: THREE.ShaderMaterial, ziel: THREE.WebGLRenderTarget, ort: THREE.Texture, tempo: THREE.Texture, h: number, schritte: number): void {
    const vorher = this.renderer.getRenderTarget();
    m.uniforms.uOrt.value = ort; m.uniforms.uTempo.value = tempo; m.uniforms.uH.value = h; m.uniforms.uSchritte.value = schritte;
    this.quad.material = m;
    this.renderer.setRenderTarget(ziel);
    this.quad.render(this.renderer);
    this.renderer.setRenderTarget(vorher);
  }

  setzeZeit(tMyr: number): void { this.zeit = tMyr; }

  /** Ein Stück weiterrechnen. dtBild: Dauer des letzten Bildes (s). Rückgabe: true, wenn die Anzeige die gewünschte Zeit erreicht hat. */
  rechne(dtBild: number): boolean {
    if (!this.start || !this.anzeige) return true;
    if (this.angezeigt === this.zeit) return true;
    const ziel = Math.trunc(this.zeit / SCHRITT_MYR);
    // Zurück nach heute: Startwerte nehmen, statt den ganzen Weg zurückzurechnen
    if (Math.abs(ziel) < Math.abs(ziel - this.k)) this.zurueckAufHeute();
    if (ziel !== this.k) this.budget = Math.min(1024, Math.max(8, Math.round(this.budget * (dtBild < 0.02 ? 1.5 : dtBild > 0.04 ? 0.6 : 1))));
    let uebrig = this.budget;
    while (ziel !== this.k && uebrig > 0) {
      const n = Math.min(SCHRITTE_JE_DURCHGANG, Math.abs(ziel - this.k), uebrig), richtung = Math.sign(ziel - this.k);
      const [ort, tempo] = this.paare[this.aktiv].textures;
      this.aktiv = 1 - this.aktiv;
      this.male(this.weiter, this.paare[this.aktiv], ort, tempo, richtung * SCHRITT_MYR, n);
      this.k += richtung * n; uebrig -= n;
    }
    const da = ziel === this.k, rest = da ? this.zeit - ziel * SCHRITT_MYR : 0;
    const [ort, tempo] = this.paare[this.aktiv].textures;
    this.male(this.zeige, this.anzeige, ort, tempo, rest, 1);
    this.angezeigt = da ? this.zeit : this.k * SCHRITT_MYR;
    return da;
  }

  /** Zeit (Myr), die gerade zu sehen ist – beim Aufholen noch nicht die gewünschte. */
  get sichtbareZeit(): number { return this.angezeigt || 0; }
  get ortTextur(): THREE.Texture | null { return this.anzeige?.texture ?? null; }

  /** Orte aller Sterne in den Arbeitsspeicher holen (je 4 Zahlen). Wartet auf die Grafikkarte. */
  liesOrte(): Float32Array {
    const z = this.anzeige!, puffer = new Float32Array(z.width * z.height * 4);
    this.renderer.readRenderTargetPixels(z, 0, 0, z.width, z.height, puffer);
    return puffer;
  }
  /** Ort EINES Sterns, genau so, wie er gezeichnet wird. */
  liesOrt(i: number): Punkt3 {
    this.renderer.readRenderTargetPixels(this.anzeige!, i % TEXTUR_BREITE, Math.floor(i / TEXTUR_BREITE), 1, 1, this.einer);
    return { x: this.einer[0], y: this.einer[1], z: this.einer[2] };
  }
  /** Orte aller Sterne, ohne das Zeichnen anzuhalten. */
  async liesOrteNebenbei(): Promise<Float32Array> {
    const z = this.anzeige!, puffer = new Float32Array(z.width * z.height * 4);
    await this.renderer.readRenderTargetPixelsAsync(z, 0, 0, z.width, z.height, puffer);
    return puffer;
  }

  private entsorgeSterne(): void {
    this.paare.forEach((p) => p.dispose()); this.anzeige?.dispose();
    this.start?.ort.dispose(); this.start?.tempo.dispose();
    this.paare = []; this.anzeige = null; this.start = null; this.aktiv = 0;
  }
  entsorge(): void { this.entsorgeSterne(); this.feld.dispose(); this.weiter.dispose(); this.zeige.dispose(); this.quad.dispose(); }
}
