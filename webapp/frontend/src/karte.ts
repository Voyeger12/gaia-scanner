// Die interaktive 3D-Karte (Three.js).
//
// Koordinaten: galaktisch, SONNE im Ursprung, Einheit Parsec.
//   x -> Milchstraßenzentrum (l=0°), y -> Drehrichtung (l=90°), z -> galaktischer Nordpol.
// Darum zeigt bei der Kamera "oben" in z-Richtung (camera.up = 0,0,1).
// Im Galaxis-Modus dreht sich die Kamera wahlweise um Sgr A* – die Daten bleiben dabei
// unverändert sonnenzentriert (keine Umrechnung = keine zusätzlichen Fehler).

import * as THREE from "three";
import { OrbitControls } from "three/examples/jsm/controls/OrbitControls.js";
import { EffectComposer } from "three/examples/jsm/postprocessing/EffectComposer.js";
import { RenderPass } from "three/examples/jsm/postprocessing/RenderPass.js";
import { UnrealBloomPass } from "three/examples/jsm/postprocessing/UnrealBloomPass.js";
import { ShaderPass } from "three/examples/jsm/postprocessing/ShaderPass.js";
import { GpuPicker, PICK_FRAGMENT } from "./picking";
import { fuehreNach, winkelUm } from "./kamera";
import { aufBahn, bahnParameter, bahnPunkt, type Bahnmodell as BahnDaten } from "./bahn";
import { bloomStaerke, fokusAnteil, korrigiere, mindestGroesse, NAEHE_MAX, NAEHE_MIN, naehere, sterneImKreis, ringDarstellung, schaetzeBedeckung, STAUCHUNG, zielHelligkeit } from "./belichtung";
import { OutputPass } from "three/examples/jsm/postprocessing/OutputPass.js";
import { CSS2DRenderer, CSS2DObject } from "three/examples/jsm/renderers/CSS2DRenderer.js";
import type { Objekt, Planet, SternFeld } from "./api";
import { hexZuRgb, planetenFarbe } from "./farben";
import { gebietsschema, t } from "./i18n";

/** 1 km/s entspricht 1.0227e-6 Parsec pro Jahr (= 1,0227 pc pro Million Jahre). */
const PC_PRO_JAHR_PRO_KMS = 1.0227e-6;

/** Parameter des Bahnmodells (siehe bahn.ts); das Zentrum als three.js-Vektor. */
export interface Bahnmodell extends BahnDaten { sgra: THREE.Vector3 }
/** Ende einer Verbindungslinie: geladener Stern (index) oder feste Position. */
export interface Linienpunkt { index: number | null; pos: [number, number, number] }

export type ZeitModus = "nah" | "kosmisch";
/**
 * Was die Kamera bei laufender Zeit tut:
 *  mitfliegen – bewegt sich mit dem Anker (ausgewählter Stern, sonst die Sonne) mit
 *  mitdrehen  – zusätzlich mit dem Umlauf um das Zentrum gedreht: der Anker steht still im Bild,
 *               die Milchstraße dreht sich vorbei (ruhige Aufnahmen für Videos)
 *  fest       – Kamera bleibt im Raum stehen (Ruhesystem der Milchstraße)
 */
export type KameraAnker = "mitfliegen" | "mitdrehen" | "fest";

export type PickErgebnis =
  | { typ: "stern"; index: number }
  | { typ: "planet"; planet: Planet }
  | { typ: "objekt"; objekt: Objekt }
  | null;

// Form der Objekt-Symbole im Shader (Index = Form-Nummer)
export const OBJEKT_FORMEN: Record<string, number> = {
  sternhaufen: 0, kugelsternhaufen: 1, maser: 2, pulsar: 3, planetensystem: 4,
};

// ------------------------------------------------------------------ Shader
const STERN_VERTEX = /* glsl */ `
  uniform float uZeit;        // Jahre relativ zur Gaia-Epoche 2017,5
  uniform float uRingPx;      // Mindestgröße markierter Sterne (Ring), siehe belichtung.ringDarstellung
  uniform float uPixelRatio;
  uniform float uMinPx;       // Mindestgröße eines Sterns (siehe belichtung.mindestGroesse)
  uniform float uFokusPx;     // Radius des Fokus unter der Maus in Gerätepixeln (0 = aus)
  uniform vec2 uMaus;         // Mausposition in Gerätepixeln (Ursprung unten links)
  uniform vec2 uAufloesung;   // Bildgröße in Gerätepixeln
  uniform float uFokusAnteil; // in dichten Feldern nur ein Teil der Sterne (sonst weißer Fleck)
  varying float vFokus;
  uniform float uGroesse;     // Regler "Sterngröße"
  uniform float uRef;         // Bezugsabstand (wächst mit dem Kamera-Abstand)
  uniform float uModus;       // 0 = "nah" (geradlinig, Ruhesystem der Sonne), 1 = "kosmisch" (Bahnmodell)
  uniform float uZeitMyr;     // Zeit in Millionen Jahren (für das Bahnmodell)
  uniform vec3 uSgra;         // Position des galaktischen Zentrums
  uniform float uZSonne;      // Höhe der Sonne über der Mittelebene (die Ebene ist leicht gekippt)
  uniform vec2 uAusblenden;   // nicht darstellbare Bahnen zwischen diesen Zeiten (Myr) ausblenden
  attribute vec3 aVel;        // km/s
  attribute vec4 aBahnA;      // Rg, Winkel des Führungszentrums, Omega (mit Drehsinn), kappa
  attribute vec4 aBahnB;      // a, b (radiale Schwingung), z0, zv (vertikale Schwingung)
  attribute vec3 aBahnC;      // vertikale Frequenz, gamma (tangentiale/radiale Auslenkung), darstellbar (1/0)
  attribute vec3 aFarbe;
  attribute float aHell;      // Grundgröße aus der absoluten Helligkeit
  attribute float aMarker;    // -1 = kein Ring, sonst Index der Ringfarbe
  attribute float aSicht;     // 0 = versteckt, 0.1 = abgedunkelt, 1 = normal
  varying vec3 vFarbe;
  varying float vMarker;
  varying float vKern;
  varying float vSicht;
  void main() {
    vec3 p;
    float sicht = aSicht;
    if (uModus > 0.5) {
      // Halo-/rückläufige Sterne: die Näherung gilt nicht -> lieber ausblenden als falsch zeigen
      if (aBahnC.z < 0.5) sicht *= 1.0 - smoothstep(uAusblenden.x, uAusblenden.y, abs(uZeitMyr));
      // Epizykel-Näherung (gleiche Formeln wie physik.epizykel_position)
      float kt = aBahnA.w * uZeitMyr;
      float xr = aBahnB.x * cos(kt) + aBahnB.y * sin(kt);
      float yr = -aBahnC.y * (aBahnB.x * sin(kt) - aBahnB.y * cos(kt));
      float R = aBahnA.x + xr;
      float phi = aBahnA.y + aBahnA.z * uZeitMyr + sign(aBahnA.z) * yr / aBahnA.x;
      float nt = aBahnC.x * uZeitMyr;
      float gx = R * cos(phi) + uSgra.x;
      float mitte = -uZSonne + gx * (uSgra.z + uZSonne) / uSgra.x;      // Mittelebene an dieser Stelle
      p = vec3(gx, R * sin(phi) + uSgra.y, aBahnB.z * cos(nt) + aBahnB.w * sin(nt) + mitte);
    } else {
      p = position + aVel * (uZeit * ${PC_PRO_JAHR_PRO_KMS.toExponential()});
    }
    vec4 mv = modelViewMatrix * vec4(p, 1.0);
    gl_Position = projectionMatrix * mv;
    float abstand = max(-mv.z, 1e-6);
    float kern = max(aHell * uGroesse * clamp(uRef / abstand, ${NAEHE_MIN.toFixed(2)}, ${NAEHE_MAX.toFixed(2)}), uMinPx);
    float gesamt = kern * 2.4;
    if (aMarker >= 0.0) gesamt = max(gesamt, uRingPx);
    // Fokus: Sterne rund um den Mauszeiger werden größer und bekommen einen feinen Ring
    vFokus = 0.0;
    bool ausgewaehlt = fract(float(gl_VertexID) * 0.6180339887) <= uFokusAnteil;    // feste Auswahl, flimmert nicht
    if (uFokusPx > 0.0 && gl_Position.w > 0.0 && sicht >= 0.5 && ausgewaehlt) {
      vec2 schirm = (gl_Position.xy / gl_Position.w * 0.5 + 0.5) * uAufloesung;
      vFokus = 1.0 - smoothstep(0.55 * uFokusPx, uFokusPx, distance(schirm, uMaus));
      kern = mix(kern, max(kern, 3.2), vFokus);
      gesamt = mix(gesamt, max(gesamt, 12.0), vFokus);
    }
    vKern = kern / gesamt;
    vFarbe = aFarbe; vMarker = aMarker; vSicht = sicht;
    gl_PointSize = gesamt * uPixelRatio;
    if (sicht <= 0.001) { gl_PointSize = 0.0; gl_Position = vec4(2.0, 2.0, 2.0, 1.0); }
  }`;

// Für das GPU-Picking (picking.ts): exakt dieselbe Position wie beim Zeichnen, dazu die
// Stern-Nummer (gl_VertexID + 1). Fangbereich: mindestens 4 px, markierte Sterne 8 px.
// Abgedunkelte (gefilterte) Sterne sind nicht anklickbar – wie bisher.
const PICK_VERTEX = STERN_VERTEX
  .replace("void main() {", "varying float vPickId;\n  void main() {")
  .replace("if (sicht <= 0.001) {",
    "vPickId = float(gl_VertexID) + 1.0;\n    gl_PointSize = max(kern, aMarker >= 0.0 ? 8.0 : 4.0) * uPixelRatio;\n    if (sicht < 0.5) {");

const STERN_FRAGMENT = /* glsl */ `
  uniform float uHell;        // Helligkeit der Sterne (Belichtungsautomatik, siehe belichtung.ts)
  varying float vFokus;
  varying vec3 vFarbe;
  varying float vMarker;
  varying float vKern;
  varying float vSicht;
  void main() {
    float r = length(gl_PointCoord - 0.5) * 2.0;      // 0 = Mitte, 1 = Rand
    if (r > 1.0) discard;
    float rk = r / vKern;
    float kern = exp(-rk * rk * 2.0);                  // heller Kern
    float glow = exp(-r * r * 10.0) * 0.10;            // kleiner Schein (sonst Nebel bei vielen Sternen)
    vec3 farbe = (vFarbe * (kern * 1.1 + glow) + vec3(pow(kern, 4.0) * 0.3)) * uHell;
    float alpha = clamp(kern * 0.85 + glow, 0.0, 1.0) * uHell;
    if (vFokus > 0.0) {
      float kreis = smoothstep(0.13, 0.0, abs(r - 0.78));
      farbe += (vFarbe * kern * 0.45 + vec3(0.45, 0.75, 0.85) * kreis * 0.45) * vFokus;
      alpha = max(alpha, (kern * 0.8 + kreis * 0.6) * vFokus);
    }
    gl_FragColor = vec4(farbe * vSicht, alpha * vSicht);
  }`;

// Detektor-Ringe: eigener Zeichendurchgang mit NORMALER Transparenz (nicht additiv).
// Ringe sind Markierungen, kein Licht: Überlappen sie, liegen sie übereinander statt sich zu
// einem weißen Fleck zu addieren. Darum brauchen sie keine Abdunklung und bleiben immer gut sichtbar.
// Positionen/Größen kommen aus demselben Vertex-Shader wie die Sterne (gleiche Geometrie-Daten).
const RING_FRAGMENT = /* glsl */ `
  uniform vec3 uMarkerFarben[6];
  uniform float uRingDeckkraft;
  varying float vMarker;
  varying float vSicht;
  void main() {
    if (vMarker < 0.0) discard;
    float r = length(gl_PointCoord - 0.5) * 2.0;
    float ring = smoothstep(0.10, 0.0, abs(r - 0.80));
    // dunkler Saum innen und außen: hebt den farbigen Ring auch vor dichtem, hellem Sternfeld ab
    float saum = smoothstep(0.22, 0.10, abs(r - 0.80)) * (1.0 - ring);
    if (ring + saum < 0.02) discard;
    vec3 farbe = uMarkerFarben[int(vMarker + 0.5)] * ring / max(ring + saum * 0.6, 1e-3);
    gl_FragColor = vec4(farbe, (ring + saum * 0.6) * uRingDeckkraft * vSicht);
  }`;

// Objekte: Symbol je Typ (Ring, Doppelring, Kreuz, Raute, Ring mit Punkt)
const OBJEKT_VERTEX = /* glsl */ `
  uniform float uPixelRatio;
  uniform float uRef;         // wie bei den Sternen: Symbole schrumpfen mit der Entfernung
  attribute vec3 aFarbe;
  attribute float aForm;
  attribute float aSicht;
  attribute float aGroesse;
  varying vec3 vFarbe;
  varying float vForm;
  void main() {
    vec4 mv = modelViewMatrix * vec4(position, 1.0);
    gl_Position = projectionMatrix * mv;
    vFarbe = aFarbe; vForm = aForm;
    float abstand = max(-mv.z, 1e-6);
    gl_PointSize = aGroesse * clamp(uRef / abstand * 1.5, 0.45, 1.4) * uPixelRatio;
    if (aSicht <= 0.0) { gl_PointSize = 0.0; gl_Position = vec4(2.0, 2.0, 2.0, 1.0); }
  }`;

const OBJEKT_FRAGMENT = /* glsl */ `
  varying vec3 vFarbe;
  varying float vForm;
  void main() {
    vec2 c = (gl_PointCoord - 0.5) * 2.0;
    float r = length(c);
    float a = 0.0;
    int form = int(vForm + 0.5);
    if (form == 0) a = smoothstep(0.16, 0.0, abs(r - 0.72));                                  // Ring
    else if (form == 1) a = max(smoothstep(0.14, 0.0, abs(r - 0.78)), smoothstep(0.45, 0.0, r)); // Ring + Kern
    else if (form == 2) a = max(smoothstep(0.16, 0.0, abs(c.x)), smoothstep(0.16, 0.0, abs(c.y))) * step(r, 0.95); // Kreuz
    else if (form == 3) a = smoothstep(0.16, 0.0, abs(abs(c.x) + abs(c.y) - 0.7));            // Raute
    else a = max(smoothstep(0.14, 0.0, abs(r - 0.75)), smoothstep(0.3, 0.1, r));            // Ring + Punkt
    if (a < 0.02) discard;
    gl_FragColor = vec4(vFarbe, a * 0.7);
  }`;

// Schematisches Modell der Milchstraße (KEINE Messung!): Balken + 4 Spiralarme.
// Liegt in der galaktischen Ebene, Mittelpunkt Sgr A*. Koordinaten in pc relativ zum Zentrum.
const MODELL_VERTEX = /* glsl */ `
  varying vec2 vP;
  void main() { vP = position.xy; gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.0); }`;

const MODELL_FRAGMENT = /* glsl */ `
  uniform float uStaerke;
  varying vec2 vP;
  void main() {
    float R = length(vP);
    float phi = atan(vP.y, vP.x);
    // Spiralarme: logarithmische Spiralen, Steigung 12°, nachlaufend (wie in der Demo-Galaxis)
    float arm = pow(0.5 + 0.5 * cos(4.0 * (phi - log(max(R, 1.0) / 3000.0) / tan(radians(12.0)))), 6.0);
    float scheibe = exp(-R / 3500.0) * smoothstep(16000.0, 11000.0, R);
    // Balken (−27° zur Linie Sonne–Zentrum; das nahe Ende zeigt zu positivem l)
    float w = radians(-27.0);
    vec2 b = vec2(cos(w) * vP.x + sin(w) * vP.y, -sin(w) * vP.x + cos(w) * vP.y);
    // Quadrat als Multiplikation: pow(x, 2.0) ist in GLSL für negative x UNDEFINIERT (je nach
    // Grafikkarte NaN -> schwarze Flecken, die der Bloom-Effekt zu Vielecken verschmiert)
    vec2 bq = b / vec2(2300.0, 700.0);
    float balken = exp(-dot(bq, bq));
    float kern = exp(-R / 600.0);
    vec3 farbe = vec3(0.35, 0.5, 0.95) * arm * scheibe * 1.4 + vec3(1.0, 0.82, 0.55) * (balken * 0.9 + kern * 1.2);
    float alpha = clamp((arm * scheibe * 0.8 + balken * 0.7 + kern + scheibe * 0.12) * uStaerke, 0.0, 1.0);
    gl_FragColor = vec4(farbe, alpha);
  }`;

// Hintergrund: das Band der Milchstraße liegt genau in der galaktischen Ebene (b = 0),
// zum galaktischen Zentrum (l = 0) hin heller. So sieht man sofort, wohin man blickt.
const HIMMEL_VERTEX = /* glsl */ `
  varying vec3 vRichtung;
  void main() {
    vRichtung = normalize(position);
    vec4 p = projectionMatrix * modelViewMatrix * vec4(position, 1.0);
    // Tiefe fest in die Mitte legen: Beim Hineinzoomen ist near/far bis 1 : 25 Mio. – dann rundet
    // die Tiefe der Himmelskugel auf die ferne Grenze, und die GPU schneidet ganze Dreiecke weg
    // (schwarze Vielecke). Der Himmel wird ohne Tiefentest gezeichnet, die Tiefe ist also egal.
    gl_Position = vec4(p.xy, 0.0, p.w);
  }`;

const HIMMEL_FRAGMENT = /* glsl */ `
  uniform float uStaerke;
  varying vec3 vRichtung;
  float hash(vec3 p) { p = fract(p * 0.3183099 + 0.1); p *= 17.0; return fract(p.x * p.y * p.z * (p.x + p.y + p.z)); }
  float rauschen(vec3 x) {
    vec3 i = floor(x); vec3 f = fract(x); f = f * f * (3.0 - 2.0 * f);
    return mix(mix(mix(hash(i), hash(i + vec3(1,0,0)), f.x), mix(hash(i + vec3(0,1,0)), hash(i + vec3(1,1,0)), f.x), f.y),
               mix(mix(hash(i + vec3(0,0,1)), hash(i + vec3(1,0,1)), f.x), mix(hash(i + vec3(0,1,1)), hash(i + vec3(1,1,1)), f.x), f.y), f.z);
  }
  float fbm(vec3 p) { float s = 0.0, a = 0.5; for (int i = 0; i < 5; i++) { s += a * rauschen(p); p *= 2.03; a *= 0.5; } return s; }
  void main() {
    vec3 d = normalize(vRichtung);
    float b = asin(clamp(d.z, -1.0, 1.0));
    float l = atan(d.y, d.x);
    float bb = b / 0.17;                        // nicht pow(b/0.17, 2.0): b ist unter der Ebene negativ
    float band = exp(-bb * bb);
    float zentrum = 0.45 + 0.55 * pow(0.5 + 0.5 * cos(l), 2.0);
    float wolken = fbm(d * 5.0);
    float bs = b / 0.05;
    float staub = smoothstep(0.48, 0.78, fbm(d * 13.0 + 4.0)) * exp(-bs * bs);
    float hell = band * zentrum * (0.45 + 0.75 * wolken) * (1.0 - 0.7 * staub);
    vec3 kalt = vec3(0.22, 0.27, 0.48), warm = vec3(0.95, 0.80, 0.62);
    vec3 farbe = mix(kalt, warm, clamp(zentrum * band * 1.2, 0.0, 1.0));
    vec3 grund = vec3(0.006, 0.008, 0.02) + vec3(0.018, 0.010, 0.035) * fbm(d * 2.2);
    gl_FragColor = vec4(grund + farbe * hell * uStaerke, 1.0);
  }`;

// Verdichtung heller Bildstellen (wie belichtung.stauche): läuft nach dem Zeichnen der Sterne auf
// dem Gesamtbild. Der hellste Farbkanal bestimmt den Faktor -> die Farbe bleibt erhalten.
const STAUCH_SHADER = {
  uniforms: { tDiffuse: { value: null }, uKnie: { value: STAUCHUNG.knie }, uGrenze: { value: STAUCHUNG.grenze }, uWeite: { value: STAUCHUNG.weite } },
  vertexShader: /* glsl */ `
    varying vec2 vUv;
    void main() { vUv = uv; gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.0); }`,
  fragmentShader: /* glsl */ `
    uniform sampler2D tDiffuse; uniform float uKnie; uniform float uGrenze; uniform float uWeite;
    varying vec2 vUv;
    void main() {
      vec4 c = texture2D(tDiffuse, vUv);
      float l = max(c.r, max(c.g, c.b));
      if (l > uKnie) c.rgb *= (uKnie + (uGrenze - uKnie) * (1.0 - exp(-(l - uKnie) / uWeite))) / l;
      gl_FragColor = c;
    }`,
};

// ------------------------------------------------------------------ Hilfen
function kreisTextur(innen: string, aussen: string, ring = false): THREE.CanvasTexture {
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

function beschriftung(text: string, klasse: string): CSS2DObject {
  const div = document.createElement("div");
  div.className = klasse;
  div.textContent = text;
  return new CSS2DObject(div);
}

function glatt(t: number): number { return t < 0.5 ? 4 * t * t * t : 1 - Math.pow(-2 * t + 2, 3) / 2; }

/** "Schöne" Rasterweite: 1, 2, 2.5 oder 5 mal Zehnerpotenz. */
function rasterSchritt(radius: number): number {
  const roh = radius / 5;
  const p = Math.pow(10, Math.floor(Math.log10(roh)));
  for (const f of [1, 2, 2.5, 5, 10]) if (f * p >= roh) return f * p;
  return 10 * p;
}

function entfernungText(pc: number): string {
  return pc >= 1000 ? `${(pc / 1000).toLocaleString(gebietsschema(), { maximumFractionDigits: 1 })} kpc` : `${pc.toLocaleString(gebietsschema())} pc`;
}

interface SystemPlanet { planet: Planet; mesh: THREE.Mesh; treffer: THREE.Mesh; a: number; b: number; c: number; phase: number; omega: number; }

// ------------------------------------------------------------------ Karte
export class SternKarte {
  readonly renderer: THREE.WebGLRenderer;
  readonly kamera: THREE.PerspectiveCamera;
  readonly steuerung: OrbitControls;
  private szene = new THREE.Scene();
  private komposition: EffectComposer;
  private bloom: UnrealBloomPass;
  private beschriftungen: CSS2DRenderer;
  private himmel: THREE.Mesh;
  private raster = new THREE.Group();
  private sonne = new THREE.Group();
  private sgra = new THREE.Group();
  private modell: THREE.Mesh;
  private punkte: THREE.Points | null = null;
  private ringe: THREE.Points | null = null;          // nur die markierten Sterne (eigener Durchgang)
  private ringMaterial!: THREE.ShaderMaterial;
  private material: THREE.ShaderMaterial;
  private objektPunkte: THREE.Points | null = null;
  private objektMaterial: THREE.ShaderMaterial;
  private picker: GpuPicker | null = null;     // null -> Rückfall auf die CPU-Suche
  private auswahlRing: THREE.Sprite;
  private hoverRing: THREE.Sprite;
  private ortMarke = new THREE.Group();
  private system = new THREE.Group();
  private systemPlaneten: SystemPlanet[] = [];
  private systemIndex = -1;

  // Kopien der Daten für die Auswahl per Maus (CPU-Seite)
  private pos = new Float32Array(0);
  private vel = new Float32Array(0);
  private bahnA = new Float32Array(0);
  private bahnB = new Float32Array(0);
  private bahnC = new Float32Array(0);
  private bahnmodell: Bahnmodell | null = null;
  zeitModus: ZeitModus = "nah";
  private sonneBahn: { a: Float32Array; b: Float32Array; c: Float32Array } | null = null;
  private rasterFolgtSonne = true;
  private sicht = new Float32Array(0);
  private marker = new Float32Array(0);
  private hell: Float32Array = new Float32Array(0);
  // Belichtungsautomatik: Ziel wird ab und zu geschätzt, die Helligkeit folgt weich
  private belichtungZiel = 1;
  private belichtungKorrektur = 1;     // Regler "Helligkeit" (1 = reine Automatik)
  private belichtungZeit = 0;
  private belichtungSofort = true;
  private ringZiel = { pixel: 15, deckkraft: 0.9 };
  private verbindungen: { linien: THREE.LineSegments; mitte: Linienpunkt; andere: Linienpunkt[] } | null = null;
  private verbindungsZeit = 0;
  private genaueBahn: { linie: THREE.Line; punkt: THREE.Points; punkte: number[][] } | null = null;
  private faecher: THREE.Group | null = null;
  private minZiel = 1.1;     // nach dem Laden: Zielwert direkt setzen (kein weißes Aufblitzen)
  private leuchten = 0.6;    // Grundstärke des Leucht-Effekts (Regler)
  private bloomZiel = 0.6;
  private letzteBedeckung = 0;
  private anzahl = 0;
  private radius = 60;
  private objekte: Objekt[] = [];
  private objektSicht = new Float32Array(0);

  zeitJahre = 0;
  private auswahl = -1;
  private auswahlObjekt: Objekt | null = null;
  private hover = -1;
  private flug: { von: THREE.Vector3; nach: THREE.Vector3; zielVon: THREE.Vector3; zielNach: THREE.Vector3; t0: number; dauer: number; folgen: number } | null = null;
  private folgeIndex = -1;          // Kamera folgt diesem Stern (bei Zeitreise)
  private ids: string[] = [];       // Gaia-Nummern der geladenen Sterne (Folgen über Neuladen hinweg)
  private kameraAnker: KameraAnker = "mitfliegen";
  private ankerAlt: { schluessel: string; pos: THREE.Vector3; winkel: number } | null = null;
  private uhr = new THREE.Clock();
  private systemZeit = 0;

  onHover: (index: number, x: number, y: number) => void = () => {};
  onHoverPlanet: (planet: Planet | null, x: number, y: number) => void = () => {};
  onHoverObjekt: (objekt: Objekt | null, x: number, y: number) => void = () => {};
  onKlick: (ergebnis: PickErgebnis) => void = () => {};
  onInteraktion: () => void = () => {};
  onKameraRuhe: () => void = () => {};   // Kamera hat aufgehört sich zu bewegen (für Nachladen)

  constructor(private behaelter: HTMLElement) {
    this.renderer = new THREE.WebGLRenderer({ antialias: true, powerPreference: "high-performance" });
    this.renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2));
    // Tonwert-Abbildung (wie bei HDR-Fotos): Sehr helle, dichte Gegenden werden weich
    // zusammengedrückt statt weiß abgeschnitten. "Neutral" (Khronos PBR Neutral) erhält dabei
    // die Farbe – ACES würde helle Stellen absichtlich ins Weiße ziehen.
    this.renderer.toneMapping = THREE.NeutralToneMapping;
    this.renderer.toneMappingExposure = 1.0;
    behaelter.appendChild(this.renderer.domElement);

    this.beschriftungen = new CSS2DRenderer();
    this.beschriftungen.domElement.className = "label-ebene";
    behaelter.appendChild(this.beschriftungen.domElement);

    this.kamera = new THREE.PerspectiveCamera(55, 1, 0.005, 20000);
    this.kamera.up.set(0, 0, 1);
    this.kamera.position.set(-70, -95, 60);

    this.steuerung = new OrbitControls(this.kamera, this.renderer.domElement);
    this.steuerung.enableDamping = true;
    this.steuerung.dampingFactor = 0.07;
    this.steuerung.rotateSpeed = 0.6;
    this.steuerung.zoomSpeed = 1.15;
    this.steuerung.minDistance = 0.05;
    this.steuerung.autoRotateSpeed = 0.35;
    this.steuerung.addEventListener("start", () => { this.flug = null; this.onInteraktion(); });
    let ruheTimer = 0;
    this.steuerung.addEventListener("end", () => {
      clearTimeout(ruheTimer);
      ruheTimer = window.setTimeout(() => this.onKameraRuhe(), 700);
    });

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
    this.szene.add(this.himmel);

    this.material = new THREE.ShaderMaterial({
      vertexShader: STERN_VERTEX, fragmentShader: STERN_FRAGMENT,
      uniforms: {
        uZeit: { value: 0 }, uPixelRatio: { value: this.renderer.getPixelRatio() },
        uGroesse: { value: 1.0 }, uRef: { value: 25 }, uHell: { value: 1.0 }, uMinPx: { value: 1.1 },
        uFokusPx: { value: 0 }, uFokusAnteil: { value: 1 }, uMaus: { value: new THREE.Vector2(-1e6, -1e6) }, uAufloesung: { value: new THREE.Vector2(1, 1) }, uRingPx: { value: 15 }, uRingDeckkraft: { value: 0.9 },
        uModus: { value: 0 }, uZeitMyr: { value: 0 }, uSgra: { value: new THREE.Vector3(8178, -8, -6.6) }, uZSonne: { value: 20.8 }, uAusblenden: { value: new THREE.Vector2(2, 8) },
        uMarkerFarben: { value: Array.from({ length: 6 }, () => new THREE.Color()) },
      },
      transparent: true, depthWrite: false, blending: THREE.AdditiveBlending,
    });
    // Ringe: gleiche Uniform-Objekte wie die Sterne (Zeit, Modus, Größe, Farben) -> immer synchron
    {
      const u = this.material.uniforms;
      this.ringMaterial = new THREE.ShaderMaterial({
        vertexShader: STERN_VERTEX, fragmentShader: RING_FRAGMENT,
        uniforms: { uZeit: u.uZeit, uPixelRatio: u.uPixelRatio, uGroesse: u.uGroesse, uRef: u.uRef,
          uModus: u.uModus, uZeitMyr: u.uZeitMyr, uSgra: u.uSgra, uZSonne: u.uZSonne, uAusblenden: u.uAusblenden, uMarkerFarben: u.uMarkerFarben,
          uRingPx: u.uRingPx, uMinPx: u.uMinPx, uRingDeckkraft: u.uRingDeckkraft,
          uFokusPx: { value: 0 }, uFokusAnteil: u.uFokusAnteil, uMaus: u.uMaus, uAufloesung: u.uAufloesung },
        transparent: true, depthWrite: false, depthTest: false, blending: THREE.NormalBlending,
      });
    }
    // GPU-Picking: teilt die Uniform-Objekte mit dem Stern-Material (Zeit, Modus, Größe …)
    try {
      const u = this.material.uniforms;
      this.picker = new GpuPicker(this.renderer, new THREE.ShaderMaterial({
        vertexShader: PICK_VERTEX, fragmentShader: PICK_FRAGMENT,
        uniforms: { uZeit: u.uZeit, uPixelRatio: u.uPixelRatio, uGroesse: u.uGroesse, uRef: u.uRef,
          uModus: u.uModus, uZeitMyr: u.uZeitMyr, uSgra: u.uSgra, uZSonne: u.uZSonne, uAusblenden: u.uAusblenden, uRingPx: u.uRingPx, uMinPx: u.uMinPx,
          uFokusPx: { value: 0 }, uFokusAnteil: u.uFokusAnteil, uMaus: u.uMaus, uAufloesung: u.uAufloesung },
        depthTest: true, depthWrite: true, blending: THREE.NoBlending,
      }));
    } catch (fehler) {
      console.warn("GPU-Picking nicht verfügbar, nutze CPU-Suche:", fehler);
      this.picker = null;
    }
    this.objektMaterial = new THREE.ShaderMaterial({
      vertexShader: OBJEKT_VERTEX, fragmentShader: OBJEKT_FRAGMENT,
      uniforms: { uPixelRatio: { value: this.renderer.getPixelRatio() }, uRef: { value: 25 } },
      // Normale Transparenz (nicht additiv): tausende Symbole übereinander werden sonst weiß
      transparent: true, depthWrite: false, depthTest: false, blending: THREE.NormalBlending,
    });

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

    this.baueSonne();
    this.baueSgrA();
    this.szene.add(this.raster, this.system, this.modell, this.ortMarke);

    this.auswahlRing = new THREE.Sprite(new THREE.SpriteMaterial({
      map: kreisTextur("#5ec8e5", "", true), sizeAttenuation: false, depthTest: false, transparent: true,
    }));
    this.auswahlRing.renderOrder = 10;
    this.auswahlRing.visible = false;
    this.hoverRing = new THREE.Sprite(new THREE.SpriteMaterial({
      map: kreisTextur("#ffffff", "", true), sizeAttenuation: false, depthTest: false, transparent: true, opacity: 0.55,
    }));
    this.hoverRing.visible = false;
    this.szene.add(this.auswahlRing, this.hoverRing);

    // Nachbearbeitung: "Bloom" lässt helle Sterne leuchten
    this.komposition = new EffectComposer(this.renderer);
    this.komposition.addPass(new RenderPass(this.szene, this.kamera));
    this.komposition.addPass(new ShaderPass(STAUCH_SHADER));      // vor dem Leuchten, sonst überstrahlt es
    this.bloom = new UnrealBloomPass(new THREE.Vector2(256, 256), 0.6, 0.4, 0.55);
    this.komposition.addPass(this.bloom);
    this.komposition.addPass(new OutputPass());

    this.verbindeMaus();
    new ResizeObserver(() => this.groesseAnpassen()).observe(behaelter);
    this.groesseAnpassen();
    this.renderer.setAnimationLoop(() => this.zeichne());
  }

  // ---------------------------------------------------------------- Aufbau
  private baueSonne(): void {
    const schein = new THREE.Sprite(new THREE.SpriteMaterial({
      map: kreisTextur("rgba(255,236,170,1)", "rgba(255,180,60,0)"), blending: THREE.AdditiveBlending,
      depthWrite: false, transparent: true, sizeAttenuation: false,
    }));
    schein.scale.setScalar(0.035);
    this.sonne.add(schein);
    const name = beschriftung(t("ebenen.sonne"), "label label-sonne");
    name.center.set(-0.15, 0.5);
    this.sonne.add(name);
    this.szene.add(this.sonne);
  }

  private baueSgrA(): void {
    const schein = new THREE.Sprite(new THREE.SpriteMaterial({
      map: kreisTextur("rgba(255,210,150,1)", "rgba(255,120,60,0)"), blending: THREE.AdditiveBlending,
      depthWrite: false, transparent: true, sizeAttenuation: false,
    }));
    schein.scale.setScalar(0.03);
    this.sgra.add(schein);
    const name = beschriftung(t("karte.sgra"), "label label-sonne");
    name.center.set(-0.08, 0.5);
    this.sgra.add(name);
    this.sgra.visible = false;
    this.szene.add(this.sgra);
  }

  /** Raster um einen Mittelpunkt. 'mitRichtungen' = Beschriftung der Himmelsrichtungen (nur um die Sonne sinnvoll). */
  private baueRaster(radius: number, zentrum: THREE.Vector3, mitRichtungen: boolean): void {
    this.raster.clear();
    this.raster.position.copy(zentrum);
    this.rasterFolgtSonne = zentrum.lengthSq() < 1e-6;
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

  /** Mittelpunkt der Ansicht setzen: Raster, Modell und Kamera-Drehpunkt. */
  setzeZentrum(zentrum: THREE.Vector3, rasterRadius: number, mitRichtungen: boolean, fliegen = true): void {
    this.baueRaster(rasterRadius, zentrum, mitRichtungen);
    if (fliegen) {
      const r = rasterRadius;
      this.fliege(zentrum.clone().add(new THREE.Vector3(-1.05 * r, -1.45 * r, 0.85 * r)), zentrum.clone(), 2000);
    }
  }

  zeigeSgrA(an: boolean, position?: THREE.Vector3): void {
    this.sgra.visible = an;
    if (position) { this.sgra.position.copy(position); this.modell.position.copy(position); }
  }

  zeigeModell(an: boolean, staerke = 0.5): void {
    this.modell.visible = an;
    (this.modell.material as THREE.ShaderMaterial).uniforms.uStaerke.value = staerke;
  }

  // ---------------------------------------------------------------- Sterne
  /** Sterne laden. kameraZuruecksetzen=false beim Nachladen (Ansicht bleibt, Auswahl bleibt per ID). */
  ladeSterne(d: SternFeld, radius: number, farben: Float32Array, hell: Float32Array, kameraZuruecksetzen = true): void {
    this.radius = radius;
    // Folgte die Kamera einem Stern, nach dem Neuladen demselben Stern (gleiche Gaia-Nummer) weiter folgen
    const folgeId = !kameraZuruecksetzen && this.folgeIndex >= 0 ? this.ids[this.folgeIndex] : null;
    this.ids = d.id;
    this.anzahl = d.anzahl;
    this.pos = new Float32Array(d.anzahl * 3);
    this.vel = new Float32Array(d.anzahl * 3);
    for (let i = 0; i < d.anzahl; i++) {
      this.pos[i * 3] = d.x[i]; this.pos[i * 3 + 1] = d.y[i]; this.pos[i * 3 + 2] = d.z[i];
      // fehlende Geschwindigkeit (NaN) -> 0, sonst würde der Stern verschwinden
      this.vel[i * 3] = d.vx[i] || 0; this.vel[i * 3 + 1] = d.vy[i] || 0; this.vel[i * 3 + 2] = d.vz[i] || 0;
    }
    this.sicht = new Float32Array(d.anzahl).fill(1);
    this.marker = new Float32Array(d.anzahl).fill(-1);
    this.hell = hell;

    const geo = new THREE.BufferGeometry();
    geo.setAttribute("position", new THREE.BufferAttribute(this.pos, 3));
    geo.setAttribute("aVel", new THREE.BufferAttribute(this.vel, 3));
    this.berechneBahnen();
    geo.setAttribute("aBahnA", new THREE.BufferAttribute(this.bahnA, 4));
    geo.setAttribute("aBahnB", new THREE.BufferAttribute(this.bahnB, 4));
    geo.setAttribute("aBahnC", new THREE.BufferAttribute(this.bahnC, 3));
    geo.setAttribute("aFarbe", new THREE.BufferAttribute(farben, 3));
    geo.setAttribute("aHell", new THREE.BufferAttribute(hell, 1));
    geo.setAttribute("aMarker", new THREE.BufferAttribute(this.marker, 1));
    geo.setAttribute("aSicht", new THREE.BufferAttribute(this.sicht, 1));

    if (this.punkte) { this.szene.remove(this.punkte); this.punkte.geometry.dispose(); }
    this.punkte = new THREE.Points(geo, this.material);
    this.picker?.setzeGeometrie(geo);
    this.punkte.frustumCulled = false;
    this.szene.add(this.punkte);
    // Ring-Geometrie: TEILT alle Datenpuffer mit den Sternen, zeichnet aber über eine
    // Index-Liste nur die markierten (kein doppelter Speicher, Änderungen wirken sofort).
    if (this.ringe) { this.szene.remove(this.ringe); this.ringe.geometry.dispose(); }
    const ringGeo = new THREE.BufferGeometry();
    for (const [name, attr] of Object.entries(geo.attributes)) ringGeo.setAttribute(name, attr);
    ringGeo.setIndex([]);
    this.ringe = new THREE.Points(ringGeo, this.ringMaterial);
    this.ringe.frustumCulled = false;
    this.ringe.renderOrder = 5;                       // nach den Sternen
    this.szene.add(this.ringe);
    this.steuerung.maxDistance = Math.max(radius * 8, 60000);
    // Helligkeit regelt ab jetzt die Belichtungsautomatik (siehe belichtung.ts) – sofort neu schätzen
    this.belichtungZeit = 0;
    this.belichtungSofort = true;
    // Alte Indizes gelten nicht mehr; einem gefolgten Stern über seine Nummer weiter folgen
    this.folgeIndex = folgeId !== null ? d.id.indexOf(folgeId) : -1;
    if (this.flug) this.flug.folgen = -1;
    this.hover = -1; this.hoverRing.visible = false;
    this.auswahl = -1; this.auswahlRing.visible = false;

    if (kameraZuruecksetzen) {
      this.waehle(-1);
      this.versteckeSystem();
    }
  }

  // ---------------------------------------------------------------- Bahnmodell
  setzeBahnmodell(m: Bahnmodell): void {
    this.bahnmodell = m;
    this.material.uniforms.uSgra.value.copy(m.sgra);
    this.material.uniforms.uZSonne.value = m.zSonne;
    (this.material.uniforms.uAusblenden.value as THREE.Vector2).set(m.ausblenden[0], m.ausblenden[1]);
    if (this.punkte) {
      this.berechneBahnen();
      for (const n of ["aBahnA", "aBahnB", "aBahnC"]) {
        const attr = this.punkte.geometry.getAttribute(n) as THREE.BufferAttribute;
        (attr.array as Float32Array).set(n === "aBahnA" ? this.bahnA : n === "aBahnB" ? this.bahnB : this.bahnC);
        attr.needsUpdate = true;
      }
    }
  }

  /** Bahnparameter je Stern (bahn.ts – identisch zu physik.epizykel_parameter, dort getestet). */
  private berechneBahnen(): void {
    const n = this.anzahl;
    this.bahnA = new Float32Array(n * 4);
    this.bahnB = new Float32Array(n * 4);
    this.bahnC = new Float32Array(n * 3);
    const m = this.bahnmodell;
    if (!m) return;
    for (let i = 0; i < n; i++) {
      const q = bahnParameter(m, this.pos[i * 3], this.pos[i * 3 + 1], this.pos[i * 3 + 2],
        this.vel[i * 3], this.vel[i * 3 + 1], this.vel[i * 3 + 2]);
      this.bahnA.set(q.slice(0, 4), i * 4);
      this.bahnB.set(q.slice(4, 8), i * 4);
      this.bahnC.set(q.slice(8, 11), i * 3);
    }
    // Die Sonne selbst (Position 0, Geschwindigkeit 0 relativ zu sich) bewegt sich mit
    const sq = bahnParameter(m, 0, 0, 0, 0, 0, 0);
    this.sonneBahn = { a: Float32Array.from(sq.slice(0, 4)), b: Float32Array.from(sq.slice(4, 8)), c: Float32Array.from(sq.slice(8, 11)) };
  }

  setzeKameraAnker(anker: KameraAnker): void {
    // Anker-Zustand NICHT zurücksetzen: sonst würde ein Zeitsprung direkt nach dem Umschalten
    // (z. B. "Heute") nicht mehr mitgeführt. Von "fest" kommend rastet er von selbst neu ein.
    this.kameraAnker = anker;
  }

  /**
   * Kamera mit dem Anker mitführen. Es wird nur die ÄNDERUNG des Ankers seit dem letzten Bild
   * angewendet – eigene Drehungen/Zooms mit der Maus bleiben also als Versatz erhalten.
   * Anker: ausgewählter (gefolgter) Stern, sonst die Sonne, wenn sie der Bezugspunkt ist.
   */
  private fuehreKameraNach(): void {
    if (this.kameraAnker === "fest") { this.ankerAlt = null; return; }
    const a = new THREE.Vector3();
    let schluessel: string;
    if (this.folgeIndex >= 0) {
      schluessel = `stern:${this.ids[this.folgeIndex]}`;
      this.positionVon(this.folgeIndex, a);
    } else if (this.rasterFolgtSonne) {
      schluessel = "sonne";
      this.sonnePosition(a);
    } else {
      this.ankerAlt = null;
      return;
    }
    const zentrum = this.bahnmodell?.sgra ?? new THREE.Vector3();
    const winkel = winkelUm(a, zentrum);
    const alt = this.ankerAlt;
    if (alt && alt.schluessel === schluessel) {
      fuehreNach(this.steuerung.target, this.kamera.position, alt, a, winkel, zentrum,
        this.kameraAnker === "mitdrehen" && this.kosmisch);
    }
    this.ankerAlt = { schluessel, pos: a, winkel };
  }

  setzeZeitModus(modus: ZeitModus): void {
    this.zeitModus = modus;
    this.material.uniforms.uModus.value = modus === "kosmisch" && this.bahnmodell ? 1 : 0;
  }

  private get kosmisch(): boolean { return this.zeitModus === "kosmisch" && !!this.bahnmodell; }

  /** Wo steht die Sonne zur aktuellen Zeit? (im Modus "nah" immer im Ursprung) */
  sonnePosition(ziel = new THREE.Vector3()): THREE.Vector3 {
    if (!this.kosmisch || !this.sonneBahn) return ziel.set(0, 0, 0);
    const p = bahnPunkt(this.sonneBahn.a, this.sonneBahn.b, 0, this.sonneBahn.c, 0, this.zeitJahre / 1e6, this.bahnmodell!);
    return ziel.set(p.x, p.y, p.z);
  }

  setzeFarben(farben: Float32Array): void {
    if (!this.punkte) return;
    const a = this.punkte.geometry.getAttribute("aFarbe") as THREE.BufferAttribute;
    (a.array as Float32Array).set(farben);
    a.needsUpdate = true;
  }

  /** Größe je Stern neu setzen (Werkzeug "Größe nach …"). */
  setzeGroessen(groessen: Float32Array): void {
    if (!this.punkte || groessen.length !== this.anzahl) return;
    const a = this.punkte.geometry.getAttribute("aHell") as THREE.BufferAttribute;
    (a.array as Float32Array).set(groessen);
    this.hell = a.array as Float32Array;
    a.needsUpdate = true;
    this.belichtungZeit = 0;
  }

  /** Fokus unter der Maus ein-/ausschalten (Radius in CSS-Pixeln). */
  setzeFokus(an: boolean, radiusPx = 70): void {
    this.material.uniforms.uFokusPx.value = an ? radiusPx * this.renderer.getPixelRatio() : 0;
  }

  private setzeMaus(clientX: number, clientY: number): void {
    const r = this.renderer.domElement.getBoundingClientRect(), pr = this.renderer.getPixelRatio();
    (this.material.uniforms.uMaus.value as THREE.Vector2).set((clientX - r.left) * pr, (r.height - (clientY - r.top)) * pr);
    (this.material.uniforms.uAufloesung.value as THREE.Vector2).set(r.width * pr, r.height * pr);
    const u = this.material.uniforms;
    if (u.uFokusPx.value > 0 && this.anzahl) {
      this.kamera.updateMatrixWorld();
      u.uFokusAnteil.value = fokusAnteil(sterneImKreis(this.belichtungsEingabe(), clientX - r.left, clientY - r.top, u.uFokusPx.value / pr));
    }
  }

  /** Alles, was die Schätzungen über das Bild brauchen. */
  private belichtungsEingabe() {
    const u = this.material.uniforms;
    return {
      pos: this.pos, hell: this.hell, sicht: this.sicht, marker: this.marker, anzahl: this.anzahl, kamera: this.kamera,
      uRef: u.uRef.value, uGroesse: u.uGroesse.value, pixelRatio: u.uPixelRatio.value,
      breite: this.behaelter.clientWidth, hoehe: this.behaelter.clientHeight,
      ort: this.zeitJahre !== 0 ? (i: number, ziel: THREE.Vector3) => this.positionVon(i, ziel) : undefined,
    };
  }

  /** Alle sichtbaren Sterne, deren Bildpunkt (CSS-Pixel) die Bedingung erfüllt – für das Lasso. */
  sterneIm(enthalten: (x: number, y: number) => boolean): number[] {
    const breite = this.renderer.domElement.clientWidth, hoehe = this.renderer.domElement.clientHeight;
    this.kamera.updateMatrixWorld();
    const m = new THREE.Matrix4().multiplyMatrices(this.kamera.projectionMatrix, this.kamera.matrixWorldInverse).elements;
    const p = new THREE.Vector3(), gefunden: number[] = [];
    for (let i = 0; i < this.anzahl; i++) {
      if (this.sicht[i] < 0.5) continue;
      this.positionVon(i, p);
      const w = m[3] * p.x + m[7] * p.y + m[11] * p.z + m[15];
      if (w <= 0) continue;
      const x = ((m[0] * p.x + m[4] * p.y + m[8] * p.z + m[12]) / w + 1) * breite / 2;
      const y = (1 - (m[1] * p.x + m[5] * p.y + m[9] * p.z + m[13]) / w) * hoehe / 2;
      if (x >= 0 && y >= 0 && x <= breite && y <= hoehe && enthalten(x, y)) gefunden.push(i);
    }
    return gefunden;
  }

  /** Genaue Bahn (galpy) als Linie: blau = Vergangenheit, orange = Zukunft. null = entfernen. */
  zeigeBahn(punkte: number[][] | null): void {
    this.zeigeFaecher(null);                 // ein alter Fächer gehört zur alten Bahn
    if (this.genaueBahn) {
      for (const o of [this.genaueBahn.linie, this.genaueBahn.punkt]) { this.szene.remove(o); o.geometry.dispose(); }
      this.genaueBahn = null;
    }
    if (!punkte || punkte.length < 2) return;
    const pos = new Float32Array(punkte.length * 3), farbe = new Float32Array(punkte.length * 3);
    const t0 = punkte[0][0], t1 = punkte[punkte.length - 1][0];
    punkte.forEach((q, n) => {
      pos.set([q[1], q[2], q[3]], n * 3);
      const zukunft = q[0] >= 0, s = zukunft ? q[0] / (t1 || 1) : q[0] / (t0 || -1);    // 0 heute … 1 Rand
      const hell = 1 - 0.65 * s;                                                        // zum Rand hin blasser
      farbe.set(zukunft ? [1.0 * hell, 0.62 * hell, 0.25 * hell] : [0.35 * hell, 0.62 * hell, 1.0 * hell], n * 3);
    });
    const geo = new THREE.BufferGeometry();
    geo.setAttribute("position", new THREE.BufferAttribute(pos, 3));
    geo.setAttribute("color", new THREE.BufferAttribute(farbe, 3));
    const linie = new THREE.Line(geo, new THREE.LineBasicMaterial({ vertexColors: true, transparent: true, opacity: 0.85, depthTest: false }));
    const pgeo = new THREE.BufferGeometry();
    pgeo.setAttribute("position", new THREE.BufferAttribute(new Float32Array(3), 3));
    const punkt = new THREE.Points(pgeo, new THREE.PointsMaterial({ color: 0xffffff, size: 9, sizeAttenuation: false, depthTest: false }));
    for (const o of [linie, punkt]) { o.frustumCulled = false; o.renderOrder = 9; this.szene.add(o); }
    this.genaueBahn = { linie, punkt, punkte };
    this.fuehreBahnPunktNach();
  }

  /** Bahnfächer: mögliche Bahnen innerhalb der Messfehler (Monte-Carlo), blasse Linien. null = entfernen. */
  zeigeFaecher(spuren: number[][][] | null): void {
    if (this.faecher) {
      this.szene.remove(this.faecher);
      this.faecher.children.forEach((c) => (c as THREE.Line).geometry.dispose());
      this.faecher = null;
    }
    if (!spuren?.length) return;
    const gruppe = new THREE.Group();
    const material = new THREE.LineBasicMaterial({ color: 0xbfd4ff, transparent: true, opacity: 0.22, depthTest: false });
    for (const spur of spuren) {
      const geo = new THREE.BufferGeometry();
      geo.setAttribute("position", new THREE.BufferAttribute(new Float32Array(spur.flat()), 3));
      const linie = new THREE.Line(geo, material);
      linie.frustumCulled = false;
      linie.renderOrder = 8;
      gruppe.add(linie);
    }
    this.szene.add(gruppe);
    this.faecher = gruppe;
  }

  /** Weißer Punkt = genaue Position zur gewählten Zeit (nur auf der kosmischen Zeitachse sinnvoll). */
  private fuehreBahnPunktNach(): void {
    const b = this.genaueBahn;
    if (!b) return;
    const p = this.kosmisch ? aufBahn(b.punkte, this.zeitJahre / 1e6) : null;
    b.punkt.visible = !!p;
    if (p) {
      (b.punkt.geometry.getAttribute("position") as THREE.BufferAttribute).setXYZ(0, p.x, p.y, p.z);
      b.punkt.geometry.getAttribute("position").needsUpdate = true;
    }
  }

  /** Linien von einem Stern zu anderen (Mitbeweger). null = entfernen. Läuft mit der Zeitachse mit. */
  zeigeVerbindungen(v: { mitte: Linienpunkt; andere: Linienpunkt[] } | null): void {
    if (this.verbindungen) {
      this.szene.remove(this.verbindungen.linien);
      this.verbindungen.linien.geometry.dispose();
      this.verbindungen = null;
    }
    if (!v || !v.andere.length) return;
    const geo = new THREE.BufferGeometry();
    geo.setAttribute("position", new THREE.BufferAttribute(new Float32Array(v.andere.length * 6), 3));
    const linien = new THREE.LineSegments(geo, new THREE.LineBasicMaterial({ color: 0x5ec8e5, transparent: true, opacity: 0.55, depthTest: false }));
    linien.frustumCulled = false;
    linien.renderOrder = 8;
    this.szene.add(linien);
    this.verbindungen = { linien, ...v };
    this.fuehreVerbindungenNach();
  }

  private fuehreVerbindungenNach(): void {
    const v = this.verbindungen;
    if (!v) return;
    const a = v.linien.geometry.getAttribute("position") as THREE.BufferAttribute;
    const ort = (q: Linienpunkt) => (q.index !== null && q.index < this.anzahl ? this.positionVon(q.index) : new THREE.Vector3(...q.pos));
    const start = ort(v.mitte);
    v.andere.forEach((q, n) => {
      const ende = ort(q);
      a.setXYZ(2 * n, start.x, start.y, start.z);
      a.setXYZ(2 * n + 1, ende.x, ende.y, ende.z);
    });
    a.needsUpdate = true;
  }

  setzeMarker(marker: Float32Array, sicht: Float32Array): void {
    if (!this.punkte) return;
    this.marker.set(marker); this.sicht.set(sicht);
    (this.punkte.geometry.getAttribute("aMarker") as THREE.BufferAttribute).needsUpdate = true;
    (this.punkte.geometry.getAttribute("aSicht") as THREE.BufferAttribute).needsUpdate = true;
    // Nur sichtbare, markierte Sterne kommen in den Ring-Durchgang
    if (this.ringe) {
      const idx: number[] = [];
      for (let i = 0; i < marker.length; i++) if (marker[i] >= 0 && sicht[i] > 0) idx.push(i);
      this.ringe.geometry.setIndex(new THREE.BufferAttribute(Uint32Array.from(idx), 1));
    }
  }

  setzeMarkerFarben(hex: string[]): void {
    const u = this.material.uniforms.uMarkerFarben.value as THREE.Color[];
    hex.forEach((h, i) => { const [r, g, b] = hexZuRgb(h); u[i].setRGB(r, g, b); });
  }

  // ---------------------------------------------------------------- Objekte
  ladeObjekte(liste: Objekt[], farbeVon: (o: Objekt) => string): void {
    this.objekte = liste;
    const n = liste.length;
    const pos = new Float32Array(n * 3), farbe = new Float32Array(n * 3);
    const form = new Float32Array(n), groesse = new Float32Array(n);
    this.objektSicht = new Float32Array(n).fill(1);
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
    geo.setAttribute("aSicht", new THREE.BufferAttribute(this.objektSicht, 1));
    if (this.objektPunkte) { this.szene.remove(this.objektPunkte); this.objektPunkte.geometry.dispose(); }
    this.objektPunkte = new THREE.Points(geo, this.objektMaterial);
    this.objektPunkte.frustumCulled = false;
    this.objektPunkte.renderOrder = 5;
    this.szene.add(this.objektPunkte);
  }

  setzeObjektSichtbar(typen: Set<string>): void {
    if (!this.objektPunkte) return;
    this.objekte.forEach((o, i) => (this.objektSicht[i] = typen.has(o.typ) ? 1 : 0));
    (this.objektPunkte.geometry.getAttribute("aSicht") as THREE.BufferAttribute).needsUpdate = true;
  }

  entferneObjekte(): void {
    if (this.objektPunkte) { this.szene.remove(this.objektPunkte); this.objektPunkte.geometry.dispose(); }
    this.objektPunkte = null; this.objekte = []; this.objektSicht = new Float32Array(0);
  }

  // ---------------------------------------------------------------- Einstellungen
  setzeGroesse(f: number): void { this.material.uniforms.uGroesse.value = f; }
  /** Regler "Leuchten": Grundstärke; in dichten Ansichten regelt die Belichtung sie weiter herunter. */
  setzeLeuchten(f: number): void { this.leuchten = f; this.bloomZiel = bloomStaerke(this.letzteBedeckung, f); }
  /** Belichtungskorrektur in Blendenstufen: 0 = Automatik, +1 = doppelt so hell, −1 = halb. */
  setzeHelligkeit(stufen: number): void { this.belichtungKorrektur = 2 ** stufen; this.belichtungSofort = true; this.belichtungZeit = 0; }
  setzeRaster(an: boolean): void { this.raster.visible = an; }
  setzeMilchstrasse(f: number): void { (this.himmel.material as THREE.ShaderMaterial).uniforms.uStaerke.value = f; }
  setzeAutoRotation(an: boolean): void { this.steuerung.autoRotate = an; }
  setzeZeit(jahre: number): void {
    this.zeitJahre = jahre;
    this.material.uniforms.uZeit.value = jahre;
    this.material.uniforms.uZeitMyr.value = jahre / 1e6;
  }
  get ziel(): THREE.Vector3 { return this.steuerung.target.clone(); }
  get kameraAbstand(): number { return this.kamera.position.distanceTo(this.steuerung.target); }

  /** Position eines Sterns zur aktuellen Animationszeit. */
  positionVon(i: number, ziel = new THREE.Vector3()): THREE.Vector3 {
    if (this.kosmisch) {
      const p = bahnPunkt(this.bahnA, this.bahnB, i * 4, this.bahnC, i * 3, this.zeitJahre / 1e6, this.bahnmodell!);
      return ziel.set(p.x, p.y, p.z);
    }
    const k = this.zeitJahre * PC_PRO_JAHR_PRO_KMS;
    return ziel.set(this.pos[i * 3] + this.vel[i * 3] * k,
      this.pos[i * 3 + 1] + this.vel[i * 3 + 1] * k,
      this.pos[i * 3 + 2] + this.vel[i * 3 + 2] * k);
  }

  // ---------------------------------------------------------------- Auswahl & Kamera
  waehle(i: number): void {
    this.auswahl = i;
    this.auswahlObjekt = null;
    this.auswahlRing.visible = i >= 0;
  }

  waehleObjekt(o: Objekt | null): void {
    this.auswahl = -1;
    this.auswahlObjekt = o;
    this.auswahlRing.visible = !!o;
  }

  /** Fliegt zum Stern i; danach folgt die Kamera ihm (auch während der Zeitreise). */
  fliegeZu(i: number, abstand?: number): void {
    const ziel = this.positionVon(i);
    const d = abstand ?? Math.max(Math.min(this.kameraAbstand, this.radius) * 0.06, 1.2);
    this.fliegeZuPunkt(ziel, d, i);
  }

  fliegeZuPunkt(ziel: THREE.Vector3, abstand: number, folgen = -1): void {
    const richtung = this.kamera.position.clone().sub(this.steuerung.target).normalize();
    this.fliege(ziel.clone().add(richtung.multiplyScalar(abstand)), ziel.clone(), 1500, folgen);
  }

  private fliege(nach: THREE.Vector3, zielNach: THREE.Vector3, dauer: number, folgen = -1): void {
    this.flug = { von: this.kamera.position.clone(), nach, zielVon: this.steuerung.target.clone(),
      zielNach, t0: performance.now(), dauer, folgen };
    this.folgeIndex = -1;
  }

  /** Markiert einen Ort (z. B. Suchergebnis, das nicht im Katalog ist). */
  zeigeOrt(position: THREE.Vector3 | null, name = ""): void {
    this.ortMarke.traverse((o) => { if (o instanceof CSS2DObject) o.element.remove(); });
    this.ortMarke.clear();
    if (!position) return;
    const ring = new THREE.Sprite(new THREE.SpriteMaterial({ map: kreisTextur("#f2a93b", "", true), sizeAttenuation: false, depthTest: false }));
    ring.scale.setScalar(0.05);
    const text = beschriftung(name, "label label-ort");
    text.center.set(-0.1, 0.5);
    this.ortMarke.add(ring, text);
    this.ortMarke.position.copy(position);
  }

  // ---------------------------------------------------------------- Planetensystem
  /** Zeigt die Planetenbahnen um Stern i – SCHEMATISCH (echte Bahnen wären winzig). */
  zeigeSystem(i: number, planeten: Planet[], sternFarbe: [number, number, number]): void {
    this.versteckeSystem();
    if (!planeten.length) return;
    this.systemIndex = i;
    const groesse = this.systemGroesse;   // äußerste Bahn in pc
    const sortiert = [...planeten].sort((p, q) => (p.pl_orbsmax ?? 1) - (q.pl_orbsmax ?? 1));
    const aMax = Math.max(...sortiert.map((p) => p.pl_orbsmax ?? 1));
    const skala = (a: number) => groesse * (0.18 + 0.82 * Math.log10(1 + a / 0.01) / Math.log10(1 + aMax / 0.01));

    const stern = new THREE.Sprite(new THREE.SpriteMaterial({
      map: kreisTextur(`rgb(${sternFarbe.map((v) => Math.round(v * 255)).join(",")})`, "rgba(0,0,0,0)"),
      blending: THREE.AdditiveBlending, transparent: true, depthWrite: false,
    }));
    stern.scale.setScalar(groesse * 0.22);
    this.system.add(stern);

    sortiert.forEach((p, k) => {
      const a = skala(p.pl_orbsmax ?? 0.1 * (k + 1));
      const e = Math.min(p.pl_orbeccen ?? 0, 0.9);
      const b = a * Math.sqrt(1 - e * e);
      const c = a * e;   // Abstand Mittelpunkt–Brennpunkt (Stern sitzt im Brennpunkt)
      const farbe = planetenFarbe(p.pl_eqt);
      const bahn = new THREE.Line(
        new THREE.BufferGeometry().setFromPoints(Array.from({ length: 160 }, (_, j) => {
          const w = (j / 159) * Math.PI * 2;
          return new THREE.Vector3(a * Math.cos(w) - c, b * Math.sin(w), 0);
        })),
        new THREE.LineBasicMaterial({ color: farbe, transparent: true, opacity: 0.45 }));
      this.system.add(bahn);

      const r = groesse * (0.018 + 0.016 * Math.log10(1 + (p.pl_rade ?? 2)));
      const mesh = new THREE.Mesh(new THREE.SphereGeometry(r, 24, 16),
        new THREE.MeshBasicMaterial({ color: new THREE.Color(farbe).multiplyScalar(1.6) }));
      // unsichtbare, größere Kugel -> Planet lässt sich leichter anklicken
      const treffer = new THREE.Mesh(new THREE.SphereGeometry(r * 3.5, 8, 6), new THREE.MeshBasicMaterial({ visible: false }));
      mesh.add(treffer);
      mesh.userData.planet = p; treffer.userData.planet = p;
      const name = beschriftung(p.pl_name, "label label-planet");
      name.center.set(-0.12, 0.5);
      mesh.add(name);
      this.system.add(mesh);
      // Darstellungs-Umlaufzeit: innen schnell, außen langsam (logarithmisch gestaucht)
      const periode = 3 + 5 * Math.log10(1 + (p.pl_orbper ?? 365) / 3);
      this.systemPlaneten.push({ planet: p, mesh, treffer, a, b, c, phase: Math.random() * Math.PI * 2, omega: (Math.PI * 2) / periode });
    });
    const hinweis = beschriftung(t("karte.planetenSchema"), "label label-hinweis");
    hinweis.position.set(0, -groesse * 1.15, 0);
    this.system.add(hinweis);
  }

  // Größe der (schematischen) Planetenbahnen: an der Szene orientiert, aber nie riesig –
  // in der Galaxis-Ansicht wären es sonst ~12 pc und die Bahnen würden Nachbarsterne überdecken.
  get systemGroesse(): number { return Math.min(Math.max(this.radius * 0.012, 0.35), 1.5); }

  versteckeSystem(): void {
    this.system.traverse((o) => {
      if (o instanceof CSS2DObject) o.element.remove();
      if (o instanceof THREE.Mesh || o instanceof THREE.Line || o instanceof THREE.Sprite) {
        o.geometry.dispose();
        (o.material as THREE.Material).dispose();
      }
    });
    this.system.clear();
    this.systemPlaneten = [];
    this.systemIndex = -1;
  }

  hebePlanetHervor(name: string | null): void {
    for (const sp of this.systemPlaneten) {
      sp.mesh.scale.setScalar(sp.planet.pl_name === name ? 1.8 : 1);
      (sp.mesh.children.find((c) => c instanceof CSS2DObject) as CSS2DObject | undefined)
        ?.element.classList.toggle("aktiv", sp.planet.pl_name === name);
    }
  }

  // ---------------------------------------------------------------- Maus
  private verbindeMaus(): void {
    const el = this.renderer.domElement;
    let runter: { x: number; y: number } | null = null;
    let geplant = false;
    let letzte = { x: 0, y: 0 };

    el.addEventListener("pointerdown", (e) => { runter = { x: e.clientX, y: e.clientY }; });
    el.addEventListener("pointerup", (e) => {
      if (runter && Math.hypot(e.clientX - runter.x, e.clientY - runter.y) < 5) this.onKlick(this.waehleBei(e.clientX, e.clientY));
      runter = null;
    });
    el.addEventListener("pointermove", (e) => {
      letzte = { x: e.clientX, y: e.clientY };
      this.setzeMaus(e.clientX, e.clientY);
      if (geplant || e.buttons) return;
      geplant = true;
      requestAnimationFrame(() => {
        geplant = false;
        const t = this.waehleBei(letzte.x, letzte.y);
        this.onHoverPlanet(t?.typ === "planet" ? t.planet : null, letzte.x, letzte.y);
        this.onHoverObjekt(t?.typ === "objekt" ? t.objekt : null, letzte.x, letzte.y);
        this.hover = t?.typ === "stern" ? t.index : -1;
        this.hoverRing.visible = this.hover >= 0 && this.hover !== this.auswahl;
        el.style.cursor = t ? "pointer" : "";
        if (t?.typ !== "planet" && t?.typ !== "objekt") this.onHover(this.hover, letzte.x, letzte.y);
      });
    });
    el.addEventListener("pointerleave", () => {
      (this.material.uniforms.uMaus.value as THREE.Vector2).set(-1e6, -1e6);
      this.hover = -1; this.hoverRing.visible = false;
      this.onHover(-1, 0, 0); this.onHoverPlanet(null, 0, 0); this.onHoverObjekt(null, 0, 0);
    });
  }

  /** Was liegt unter dem Mauszeiger? Reihenfolge: Planet > Objekt > Stern. */
  waehleBei(clientX: number, clientY: number): PickErgebnis {
    const rect = this.renderer.domElement.getBoundingClientRect();
    const mx = clientX - rect.left, my = clientY - rect.top;

    if (this.systemPlaneten.length) {
      const strahl = new THREE.Raycaster();
      strahl.setFromCamera(new THREE.Vector2((mx / rect.width) * 2 - 1, -(my / rect.height) * 2 + 1), this.kamera);
      const hits = strahl.intersectObjects(this.systemPlaneten.flatMap((p) => [p.mesh, p.treffer]), false);
      if (hits.length) return { typ: "planet", planet: hits[0].object.userData.planet as Planet };
    }

    // Alle Punkte auf den Bildschirm projizieren und den nächsten zum Mauszeiger nehmen.
    const m = new THREE.Matrix4().multiplyMatrices(this.kamera.projectionMatrix, this.kamera.matrixWorldInverse).elements;
    const halbB = rect.width / 2, halbH = rect.height / 2;
    const bildschirm = (x: number, y: number, z: number): [number, number, number] | null => {
      const w = m[3] * x + m[7] * y + m[11] * z + m[15];
      if (w <= 0) return null;
      return [((m[0] * x + m[4] * y + m[8] * z + m[12]) / w + 1) * halbB, (1 - (m[1] * x + m[5] * y + m[9] * z + m[13]) / w) * halbH, w];
    };

    let besteObjekt = -1, objektWert = 144;     // Objekte: max. 12 Pixel
    const objekteSichtbar = !this.objektPunkte || this.objektPunkte.visible;
    for (let i = 0; objekteSichtbar && i < this.objekte.length; i++) {
      if (!this.objektSicht[i]) continue;
      const o = this.objekte[i];
      const p = bildschirm(o.x, o.y, o.z);
      if (!p) continue;
      const d2 = (p[0] - mx) ** 2 + (p[1] - my) ** 2;
      if (d2 < objektWert) { objektWert = d2; besteObjekt = i; }
    }

    const stern = this.findeStern(mx, my, rect.width, rect.height, bildschirm);
    const beste = stern ? stern.index : -1, besteWert = stern ? stern.abstand2 : Infinity;
    // Objekt gewinnt, wenn es mindestens so nah am Zeiger liegt wie der beste Stern
    if (besteObjekt >= 0 && (beste < 0 || objektWert <= besteWert)) return { typ: "objekt", objekt: this.objekte[besteObjekt] };
    return beste >= 0 ? { typ: "stern", index: beste } : null;
  }

  /** Stern unter dem Zeiger: auf der GPU (schnell, pixelgenau), sonst CPU-Rückfall. */
  private findeStern(mx: number, my: number, breite: number, hoehe: number,
    bildschirm: (x: number, y: number, z: number) => [number, number, number] | null): { index: number; abstand2: number } | null {
    if (this.picker && this.punkte) {
      try {
        const t = this.picker.finde(this.kamera, mx, my, breite, hoehe);
        if (t && t.index < this.anzahl) return t;
        return null;
      } catch (fehler) {
        console.warn("GPU-Picking fehlgeschlagen, wechsle auf CPU-Suche:", fehler);
        this.picker = null;
      }
    }
    return this.findeSternCpu(mx, my, bildschirm);
  }

  /** Alte Methode: alle Sterne auf den Bildschirm projizieren (Aufwand wächst mit der Sternzahl). */
  findeSternCpu(mx: number, my: number,
    bildschirm: (x: number, y: number, z: number) => [number, number, number] | null): { index: number; abstand2: number } | null {
    const hilfe = new THREE.Vector3();
    let beste = -1, besteWert = Infinity;
    for (let i = 0; i < this.anzahl; i++) {
      if (this.sicht[i] < 0.5) continue;
      this.positionVon(i, hilfe);
      const p = bildschirm(hilfe.x, hilfe.y, hilfe.z);
      if (!p) continue;
      const d2 = (p[0] - mx) ** 2 + (p[1] - my) ** 2;
      const grenze = this.marker[i] >= 0 ? 196 : 100;    // markierte Sterne: größerer Fangradius
      if (d2 < grenze) {
        const wert = d2 + p[2] * 1e-6;
        if (wert < besteWert) { besteWert = wert; beste = i; }
      }
    }
    return beste >= 0 ? { index: beste, abstand2: besteWert } : null;
  }

  // ---------------------------------------------------------------- Zeichnen
  private groesseAnpassen(): void {
    const b = this.behaelter.clientWidth, h = this.behaelter.clientHeight;
    if (!b || !h) return;
    this.kamera.aspect = b / h;
    this.kamera.updateProjectionMatrix();
    this.renderer.setSize(b, h);
    this.komposition.setSize(b, h);
    this.beschriftungen.setSize(b, h);
    this.material.uniforms.uPixelRatio.value = this.renderer.getPixelRatio();
    this.objektMaterial.uniforms.uPixelRatio.value = this.renderer.getPixelRatio();
  }

  /**
   * Dynamische Helligkeit: Alle ~0,25 s schätzen, wie viel vom Bild mit Sternlicht bedeckt
   * ist, und die Helligkeit pro Stern weich nachführen – wie die Belichtung einer Kamera.
   */
  private regleBelichtung(jetzt: number, dt: number): void {
    const u = this.material.uniforms;
    if (jetzt - this.belichtungZeit > 250 && this.anzahl) {
      this.belichtungZeit = jetzt;
      this.kamera.updateMatrixWorld();
      const bedeckung = schaetzeBedeckung(this.belichtungsEingabe());
      this.belichtungZiel = korrigiere(zielHelligkeit(bedeckung.sterne), this.belichtungKorrektur);
      this.ringZiel = ringDarstellung(bedeckung.ringe);
      this.minZiel = mindestGroesse(bedeckung.sterne);
      this.letzteBedeckung = bedeckung.sterne;
      this.bloomZiel = bloomStaerke(bedeckung.sterne, this.leuchten);
      if (this.belichtungSofort) {
        this.bloom.strength = this.bloomZiel;
        u.uHell.value = this.belichtungZiel;
        u.uRingPx.value = this.ringZiel.pixel; u.uRingDeckkraft.value = this.ringZiel.deckkraft;
        u.uMinPx.value = this.minZiel;
        this.belichtungSofort = false;
      }
    }
    u.uHell.value = naehere(u.uHell.value, this.belichtungZiel, dt);
    u.uMinPx.value = naehere(u.uMinPx.value, this.minZiel, dt);
    u.uRingPx.value = naehere(u.uRingPx.value, this.ringZiel.pixel, dt);
    u.uRingDeckkraft.value = naehere(u.uRingDeckkraft.value, this.ringZiel.deckkraft, dt);
    this.bloom.strength = naehere(this.bloom.strength, this.bloomZiel, dt);
  }

  private zeichne(): void {
    const dt = Math.min(this.uhr.getDelta(), 0.1);
    const jetzt = performance.now();

    if (this.flug) {
      const f = Math.min(1, (jetzt - this.flug.t0) / this.flug.dauer);
      const g = glatt(f);
      const zielNach = this.flug.folgen >= 0 ? this.positionVon(this.flug.folgen) : this.flug.zielNach;
      const versatz = this.flug.nach.clone().sub(this.flug.zielNach);
      this.steuerung.target.lerpVectors(this.flug.zielVon, zielNach, g);
      this.kamera.position.lerpVectors(this.flug.von, zielNach.clone().add(versatz), g);
      if (f >= 1) { this.folgeIndex = this.flug.folgen; this.flug = null; this.onKameraRuhe(); }
    } else {
      this.fuehreKameraNach();
    }
    this.steuerung.update();

    // Sichtweite an den Zoom anpassen: nah ran = feine Auflösung, weit weg = große Reichweite
    const abstand = this.kameraAbstand;
    this.kamera.near = Math.max(abstand * 0.0005, 1e-4);
    this.kamera.far = Math.max(abstand * 200, 1e5);
    this.kamera.updateProjectionMatrix();
    this.material.uniforms.uRef.value = Math.max(abstand * 0.2, 0.05);
    this.objektMaterial.uniforms.uRef.value = Math.max(abstand * 0.2, 0.05);
    this.himmel.position.copy(this.kamera.position);
    this.regleBelichtung(jetzt, dt);
    if (this.verbindungen && this.verbindungsZeit !== this.zeitJahre) { this.verbindungsZeit = this.zeitJahre; this.fuehreVerbindungenNach(); }
    this.fuehreBahnPunktNach();

    // Kosmische Zeitachse: Sonne wandert um das Zentrum; Objektkataloge haben keine
    // Geschwindigkeiten -> ab 1 Mio. Jahren ausblenden (sie würden sonst falsch stehen bleiben)
    const sonne = this.sonnePosition();
    this.sonne.position.copy(sonne);
    if (this.rasterFolgtSonne) this.raster.position.copy(sonne);
    if (this.objektPunkte) this.objektPunkte.visible = !(this.kosmisch && Math.abs(this.zeitJahre) > 1e6);
    this.himmel.scale.setScalar(this.kamera.far * 0.5);

    const p = new THREE.Vector3();
    if (this.auswahl >= 0 || this.auswahlObjekt) {
      if (this.auswahlObjekt) p.set(this.auswahlObjekt.x, this.auswahlObjekt.y, this.auswahlObjekt.z);
      else this.positionVon(this.auswahl, p);
      this.auswahlRing.position.copy(p);
      this.auswahlRing.scale.setScalar(0.045 + Math.sin(jetzt / 260) * 0.004);
      this.auswahlRing.material.rotation += dt * 0.6;
    }
    if (this.hover >= 0) {
      this.hoverRing.position.copy(this.positionVon(this.hover, p));
      this.hoverRing.scale.setScalar(0.032);
    }
    if (this.systemIndex >= 0) {
      this.system.position.copy(this.positionVon(this.systemIndex, p));
      this.systemZeit += dt;
      for (const sp of this.systemPlaneten) {
        const w = sp.phase + sp.omega * this.systemZeit;
        sp.mesh.position.set(sp.a * Math.cos(w) - sp.c, sp.b * Math.sin(w), 0);
      }
    }
    this.komposition.render();
    this.beschriftungen.render(this.szene, this.kamera);
  }
}
