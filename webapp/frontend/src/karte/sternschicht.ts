// Die Sterne: ihre Daten, das Zeichnen (Punkte und Detektor-Ringe), ihr Ort zur gezeigten Zeit und das Finden unter der Maus.

import { MARKER_FARBEN } from "../ansicht";
import { Sternnummern } from "../nummern";
import * as THREE from "three";
import type { SternFeld } from "../api";
import type { Kraftfeld, Sonnenlage } from "../bahnfeld";
import { fokusAnteil, sterneImKreis } from "../belichtung";
import { hexZuRgb } from "../farben";
import { GpuPicker, PICK_FRAGMENT } from "../picking";
import { Zeitachse } from "../zeitachse";
import { PC_PRO_JAHR_PRO_KMS, PICK_VERTEX, RING_FRAGMENT, STERN_FRAGMENT, STERN_VERTEX } from "./shader";
import { projektion, type Projektion } from "./zubehoer";

export type ZeitModus = "nah" | "kosmisch";
export interface SternTreffer { index: number; abstand2: number }

const WEIT_WEG = -1e6;                  // Mausposition, wenn der Zeiger nicht über der Karte ist

/** Stellgrößen der Shader. Sterne, Ringe und Picking teilen sich diese Objekte und sind darum immer synchron. */
export const neueRegler = (pixelRatio: number) => ({
  uZeit: { value: 0 }, uPixelRatio: { value: pixelRatio }, uGroesse: { value: 1.0 }, uRef: { value: 25 },
  uHell: { value: 1.0 }, uMinPx: { value: 1.1 }, uRingPx: { value: 15 }, uRingDeckkraft: { value: 0.9 },
  uFokusPx: { value: 0 }, uFokusAnteil: { value: 1 }, uMaus: { value: new THREE.Vector2(WEIT_WEG, WEIT_WEG) },
  uAufloesung: { value: new THREE.Vector2(1, 1) }, uModus: { value: 0 }, uOrte: { value: null as THREE.Texture | null },
  uMarkerFarben: { value: MARKER_FARBEN.map(() => new THREE.Color()) },
});

export class Sternschicht {
  readonly regler: ReturnType<typeof neueRegler>;
  private material: THREE.ShaderMaterial;
  private ringMaterial: THREE.ShaderMaterial;
  private punkte: THREE.Points | null = null;
  private ringe: THREE.Points | null = null;      // nur die markierten Sterne (eigener Durchgang)
  private picker: GpuPicker | null = null;         // null -> Rückfall auf die CPU-Suche
  private zeitachse: Zeitachse | null = null;      // kosmische Zeitachse (null, solange das Kraftfeld fehlt)
  private modus: ZeitModus = "nah";
  private pos: Float32Array = new Float32Array(0);
  private vel: Float32Array = new Float32Array(0);
  private sicht: Float32Array = new Float32Array(0);
  private marker: Float32Array = new Float32Array(0);
  private hell: Float32Array = new Float32Array(0);
  private ids = new Sternnummern(new BigInt64Array(0));
  anzahl = 0;
  zeitJahre = 0;

  constructor(private szene: THREE.Scene, private renderer: THREE.WebGLRenderer) {
    this.regler = neueRegler(renderer.getPixelRatio());
    this.material = new THREE.ShaderMaterial({
      vertexShader: STERN_VERTEX, fragmentShader: STERN_FRAGMENT, uniforms: this.regler,
      transparent: true, depthWrite: false, blending: THREE.AdditiveBlending,
    });
    const geteilt = () => ({ ...this.regler, uFokusPx: { value: 0 } });      // nur der Fokus gilt Ringen und Picking nicht
    this.ringMaterial = new THREE.ShaderMaterial({
      vertexShader: STERN_VERTEX, fragmentShader: RING_FRAGMENT, uniforms: geteilt(),
      transparent: true, depthWrite: false, depthTest: false, blending: THREE.NormalBlending,
    });
    try {
      this.picker = new GpuPicker(renderer, new THREE.ShaderMaterial({
        vertexShader: PICK_VERTEX, fragmentShader: PICK_FRAGMENT, uniforms: geteilt(),
        depthTest: true, depthWrite: true, blending: THREE.NoBlending,
      }));
    } catch (fehler) {
      console.warn("GPU-Picking nicht verfügbar, nutze CPU-Suche:", fehler);
    }
  }

  nummer(i: number): string { return this.ids.at(i); }
  indexVon(nummer: string): number { return this.ids.indexOf(nummer); }

  // ---------------------------------------------------------------- Daten
  lade(d: SternFeld, farben: Float32Array, hell: Float32Array): void {
    const n = d.anzahl;
    this.ids = d.id; this.anzahl = n; this.hell = hell;
    this.pos = new Float32Array(n * 3); this.vel = new Float32Array(n * 3);
    for (let i = 0; i < n; i++) {
      this.pos[i * 3] = d.x[i]; this.pos[i * 3 + 1] = d.y[i]; this.pos[i * 3 + 2] = d.z[i];
      // fehlende Geschwindigkeit (NaN) -> 0, sonst würde der Stern verschwinden
      this.vel[i * 3] = d.vx[i] || 0; this.vel[i * 3 + 1] = d.vy[i] || 0; this.vel[i * 3 + 2] = d.vz[i] || 0;
    }
    this.sicht = new Float32Array(n).fill(1);
    this.marker = new Float32Array(n).fill(-1);
    this.zeitachse?.setzeSterne(this.pos, this.vel);

    const geo = new THREE.BufferGeometry();
    const setze = (name: string, werte: Float32Array, je: number) => geo.setAttribute(name, new THREE.BufferAttribute(werte, je));
    setze("position", this.pos, 3); setze("aVel", this.vel, 3); setze("aFarbe", farben, 3);
    setze("aHell", hell, 1); setze("aMarker", this.marker, 1); setze("aSicht", this.sicht, 1);
    // Ring-Geometrie: TEILT alle Datenpuffer mit den Sternen, zeichnet aber über eine
    // Index-Liste nur die markierten (kein doppelter Speicher, Änderungen wirken sofort).
    const ringGeo = new THREE.BufferGeometry();
    for (const [name, attr] of Object.entries(geo.attributes)) ringGeo.setAttribute(name, attr);
    ringGeo.setIndex([]);

    for (const p of [this.punkte, this.ringe]) if (p) { this.szene.remove(p); p.geometry.dispose(); }
    this.punkte = new THREE.Points(geo, this.material);
    this.ringe = new THREE.Points(ringGeo, this.ringMaterial);
    this.ringe.renderOrder = 5;                    // nach den Sternen
    for (const p of [this.punkte, this.ringe]) { p.frustumCulled = false; this.szene.add(p); }
    this.picker?.setzeGeometrie(geo);
  }

  private attribut(name: string): THREE.BufferAttribute | undefined { return this.punkte?.geometry.getAttribute(name) as THREE.BufferAttribute | undefined; }

  setzeFarben(farben: Float32Array): void {
    const a = this.attribut("aFarbe");
    if (a) { (a.array as Float32Array).set(farben); a.needsUpdate = true; }
  }

  /** Größe je Stern (Werkzeug "Größe nach …"). */
  setzeGroessen(groessen: Float32Array): void {
    const a = this.attribut("aHell");
    if (a && groessen.length === this.anzahl) { this.hell.set(groessen); a.needsUpdate = true; }
  }

  setzeMarker(marker: Float32Array, sicht: Float32Array): void {
    if (!this.punkte || !this.ringe) return;
    this.marker.set(marker); this.sicht.set(sicht);
    for (const n of ["aMarker", "aSicht"]) this.attribut(n)!.needsUpdate = true;
    // Nur sichtbare, markierte Sterne kommen in den Ring-Durchgang
    const idx: number[] = [];
    for (let i = 0; i < marker.length; i++) if (marker[i] >= 0 && sicht[i] > 0) idx.push(i);
    this.ringe.geometry.setIndex(new THREE.BufferAttribute(Uint32Array.from(idx), 1));
  }

  setzeMarkerFarben(hex: string[]): void {
    hex.forEach((h, i) => { const [r, g, b] = hexZuRgb(h); this.regler.uMarkerFarben.value[i].setRGB(r, g, b); });
  }

  // ---------------------------------------------------------------- Zeit und Orte
  /** Schaltet die kosmische Zeitachse frei. false = diese Grafikkarte kann nicht in 32-Bit-Texturen rechnen. */
  setzeKraftfeld(feld: Kraftfeld, sonne: Sonnenlage): boolean {
    if (!Zeitachse.moeglich(this.renderer)) return false;
    this.zeitachse?.entsorge();
    this.zeitachse = new Zeitachse(this.renderer, feld, sonne);
    this.zeitachse.setzeSterne(this.pos, this.vel);
    this.zeitachse.setzeZeit(this.zeitJahre / 1e6);
    return true;
  }

  setzeZeitModus(modus: ZeitModus): void { this.modus = modus; this.regler.uModus.value = this.kosmisch ? 1 : 0; }
  setzeZeit(jahre: number): void { this.zeitJahre = jahre; this.regler.uZeit.value = jahre; this.zeitachse?.setzeZeit(jahre / 1e6); }

  get kosmisch(): boolean { return this.modus === "kosmisch" && !!this.zeitachse; }
  /** Drehachse der Milchstraße. */
  get zentrum(): THREE.Vector3 { return this.zeitachse?.zentrum ?? new THREE.Vector3(); }
  /** Zeit, die im Bild zu sehen ist. Nach einem großen Sprung am Regler rechnet die Grafikkarte einige Bilder lang dorthin. */
  get bildJahre(): number { return this.kosmisch ? this.zeitachse!.sichtbareZeit * 1e6 : this.zeitJahre; }

  /** Je Bild, vor allem anderen: Bahnen weiterrechnen, damit alle Orte dieses Bildes zur selben Zeit gehören. */
  rechne(dt: number): void {
    if (!this.kosmisch) return;
    this.zeitachse!.rechne(dt);
    this.regler.uOrte.value = this.zeitachse!.textur;
  }

  /** Ort eines Sterns zur gezeigten Zeit. */
  positionVon(i: number, ziel = new THREE.Vector3()): THREE.Vector3 {
    if (this.kosmisch) { const p = this.zeitachse!.ort(i); return ziel.set(p.x, p.y, p.z); }
    const k = this.zeitJahre * PC_PRO_JAHR_PRO_KMS, o = i * 3;
    return ziel.set(this.pos[o] + this.vel[o] * k, this.pos[o + 1] + this.vel[o + 1] * k, this.pos[o + 2] + this.vel[o + 2] * k);
  }

  /** Wo steht die Sonne zur gezeigten Zeit? (im Modus "nah" immer im Ursprung) */
  sonnePosition(ziel = new THREE.Vector3()): THREE.Vector3 {
    if (!this.kosmisch) return ziel.set(0, 0, 0);
    const p = this.zeitachse!.sonne();
    return ziel.set(p.x, p.y, p.z);
  }

  /** Ortsfunktion für Schleifen über viele Sterne. genau = auf die Grafikkarte warten, sonst gelten Orte von vor ein paar Bildern. */
  private ortVieler(genau: boolean): (i: number, ziel: THREE.Vector3) => THREE.Vector3 {
    if (!this.kosmisch) return (i, ziel) => this.positionVon(i, ziel);
    const orte = genau ? this.zeitachse!.alleOrte() : this.zeitachse!.letzteOrte();
    return orte ? (i, ziel) => ziel.fromArray(orte, i * 4) : (i, ziel) => ziel.fromArray(this.pos, i * 3);      // noch nichts gelesen: heutige Orte
  }

  // ---------------------------------------------------------------- Bild
  setzePixelRatio(pr: number): void { this.regler.uPixelRatio.value = pr; }

  /** Alles, was die Schätzungen über das Bild brauchen (belichtung.ts). */
  belichtungsEingabe(kamera: THREE.PerspectiveCamera, breite: number, hoehe: number) {
    kamera.updateMatrixWorld();
    const u = this.regler;
    return { pos: this.pos, hell: this.hell, sicht: this.sicht, marker: this.marker, anzahl: this.anzahl, kamera,
      uRef: u.uRef.value, uGroesse: u.uGroesse.value, pixelRatio: u.uPixelRatio.value, breite, hoehe, ort: this.ortVieler(false) };
  }

  /** Fokus unter der Maus (Radius in CSS-Pixeln, 0 = aus). */
  setzeFokus(radiusPx: number): void { this.regler.uFokusPx.value = radiusPx * this.renderer.getPixelRatio(); }

  /** Mausposition (CSS-Pixel in der Zeichenfläche) für den Fokus. */
  setzeMaus(x: number, y: number, breite: number, hoehe: number, kamera: THREE.PerspectiveCamera): void {
    const u = this.regler, pr = this.renderer.getPixelRatio();
    u.uMaus.value.set(x * pr, (hoehe - y) * pr);
    u.uAufloesung.value.set(breite * pr, hoehe * pr);
    if (u.uFokusPx.value > 0 && this.anzahl) {
      u.uFokusAnteil.value = fokusAnteil(sterneImKreis(this.belichtungsEingabe(kamera, breite, hoehe), x, y, u.uFokusPx.value / pr));
    }
  }
  mausWeg(): void { this.regler.uMaus.value.set(WEIT_WEG, WEIT_WEG); }

  // ---------------------------------------------------------------- Finden
  /** Alle sichtbaren Sterne, deren Bildpunkt (CSS-Pixel) die Bedingung erfüllt – für das Lasso. */
  sterneIm(kamera: THREE.PerspectiveCamera, breite: number, hoehe: number, enthalten: (x: number, y: number) => boolean): number[] {
    const projiziere = projektion(kamera, breite, hoehe), ort = this.ortVieler(true);
    const p = new THREE.Vector3(), b = new Float64Array(3), gefunden: number[] = [];
    for (let i = 0; i < this.anzahl; i++) {
      if (this.sicht[i] < 0.5) continue;
      ort(i, p);
      if (projiziere(p.x, p.y, p.z, b) && b[0] >= 0 && b[1] >= 0 && b[0] <= breite && b[1] <= hoehe && enthalten(b[0], b[1])) gefunden.push(i);
    }
    return gefunden;
  }

  /** Stern unter dem Zeiger: auf der GPU (schnell, pixelgenau), sonst CPU-Rückfall. */
  finde(kamera: THREE.PerspectiveCamera, mx: number, my: number, breite: number, hoehe: number): SternTreffer | null {
    if (this.picker && this.punkte) {
      try {
        const t = this.picker.finde(kamera, mx, my, breite, hoehe);
        return t && t.index < this.anzahl ? t : null;
      } catch (fehler) {
        console.warn("GPU-Picking fehlgeschlagen, wechsle auf CPU-Suche:", fehler);
        this.picker = null;
      }
    }
    return this.findeCpu(mx, my, projektion(kamera, breite, hoehe));
  }

  /** Rückfall: alle Sterne auf den Bildschirm projizieren (Aufwand wächst mit der Sternzahl). */
  private findeCpu(mx: number, my: number, projiziere: Projektion): SternTreffer | null {
    const p = new THREE.Vector3(), b = new Float64Array(3), ort = this.ortVieler(true);
    let beste = -1, besteWert = Infinity;
    for (let i = 0; i < this.anzahl; i++) {
      if (this.sicht[i] < 0.5) continue;
      ort(i, p);
      if (!projiziere(p.x, p.y, p.z, b)) continue;
      const d2 = (b[0] - mx) ** 2 + (b[1] - my) ** 2;
      const grenze = this.marker[i] >= 0 ? 196 : 100;       // markierte Sterne: größerer Fangradius
      const wert = d2 + b[2] * 1e-6;                          // bei gleichem Abstand gewinnt der nähere Stern
      if (d2 < grenze && wert < besteWert) { besteWert = wert; beste = i; }
    }
    return beste >= 0 ? { index: beste, abstand2: besteWert } : null;
  }
}
