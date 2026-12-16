// Programme für die Grafikkarte (GLSL) – nur Text, keine Logik. Wer sie benutzt, steht jeweils darüber.

import { MARKER_FARBEN } from "../ansicht";
import { NAEHE_MAX, NAEHE_MIN, STAUCHUNG } from "../belichtung";
import { PC_PRO_MYR_PRO_KMS } from "../bahn";
import { TEXTUR_BREITE } from "../bahngpu";

/** km/s -> Parsec pro Jahr */
export const PC_PRO_JAHR_PRO_KMS = PC_PRO_MYR_PRO_KMS * 1e-6;

// Form der Objekt-Symbole im Shader (Index = Form-Nummer)
export const OBJEKT_FORMEN: Record<string, number> = {
  sternhaufen: 0, kugelsternhaufen: 1, maser: 2, pulsar: 3, planetensystem: 4,
};

export const STERN_VERTEX = /* glsl */ `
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
  uniform float uModus;       // 0 = "nah" (geradlinig, Ruhesystem der Sonne), 1 = "kosmisch" (Orte aus uOrte)
  uniform highp sampler2D uOrte;  // Ort jedes Sterns zur gezeigten Zeit, berechnet in bahngpu.ts
  attribute vec3 aVel;        // km/s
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
      p = texelFetch(uOrte, ivec2(gl_VertexID % ${TEXTUR_BREITE}, gl_VertexID / ${TEXTUR_BREITE}), 0).xyz;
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
export const PICK_VERTEX = STERN_VERTEX
  .replace("void main() {", "varying float vPickId;\n  void main() {")
  .replace("if (sicht <= 0.001) {",
    "vPickId = float(gl_VertexID) + 1.0;\n    gl_PointSize = max(kern, aMarker >= 0.0 ? 8.0 : 4.0) * uPixelRatio;\n    if (sicht < 0.5) {");

export const STERN_FRAGMENT = /* glsl */ `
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
export const RING_FRAGMENT = /* glsl */ `
  uniform vec3 uMarkerFarben[${MARKER_FARBEN.length}];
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
export const OBJEKT_VERTEX = /* glsl */ `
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

export const OBJEKT_FRAGMENT = /* glsl */ `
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
export const MODELL_VERTEX = /* glsl */ `
  varying vec2 vP;
  void main() { vP = position.xy; gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.0); }`;

export const MODELL_FRAGMENT = /* glsl */ `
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
export const HIMMEL_VERTEX = /* glsl */ `
  varying vec3 vRichtung;
  void main() {
    vRichtung = normalize(position);
    vec4 p = projectionMatrix * modelViewMatrix * vec4(position, 1.0);
    // Tiefe fest in die Mitte legen: Beim Hineinzoomen ist near/far bis 1 : 25 Mio. – dann rundet
    // die Tiefe der Himmelskugel auf die ferne Grenze, und die GPU schneidet ganze Dreiecke weg
    // (schwarze Vielecke). Der Himmel wird ohne Tiefentest gezeichnet, die Tiefe ist also egal.
    gl_Position = vec4(p.xy, 0.0, p.w);
  }`;

export const HIMMEL_FRAGMENT = /* glsl */ `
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
export const STAUCH_SHADER = {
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
