// Die interaktive 3D-Karte (Three.js): setzt die Teile aus karte/ zusammen und ist die EINZIGE Schnittstelle für den Rest der Oberfläche.
//
// Aufgaben der Teile:
//   sternschicht     Sterne: Daten, Zeichnen, Ort zur gezeigten Zeit, Finden unter der Maus
//   objektschicht    Objektkataloge als Symbole          planetensystem    schematische Planetenbahnen
//   linien           Bahnen und Verbindungslinien        kulisse           Himmel, Raster, Sonne, Sgr A*, Modell, Ortsmarke
//   kamerafuehrung   Flüge und Mitfliegen                belichtungsregler dynamische Helligkeit
// Reihenfolge je Bild (zeichne): Orte rechnen -> Kamera -> alles andere nachführen -> zeichnen.
//
// Koordinaten: galaktisch, SONNE im Ursprung, Einheit Parsec.
//   x -> Milchstraßenzentrum (l=0°), y -> Drehrichtung (l=90°), z -> galaktischer Nordpol.
// Darum zeigt bei der Kamera "oben" in z-Richtung (camera.up = 0,0,1).
// Im Galaxis-Modus dreht sich die Kamera wahlweise um Sgr A* – die Daten bleiben dabei
// unverändert sonnenzentriert (keine Umrechnung = keine zusätzlichen Fehler).

import * as THREE from "three";
import { OrbitControls } from "three/examples/jsm/controls/OrbitControls.js";
import { EffectComposer } from "three/examples/jsm/postprocessing/EffectComposer.js";
import { OutputPass } from "three/examples/jsm/postprocessing/OutputPass.js";
import { RenderPass } from "three/examples/jsm/postprocessing/RenderPass.js";
import { ShaderPass } from "three/examples/jsm/postprocessing/ShaderPass.js";
import { UnrealBloomPass } from "three/examples/jsm/postprocessing/UnrealBloomPass.js";
import { CSS2DRenderer } from "three/examples/jsm/renderers/CSS2DRenderer.js";
import type { Objekt, Planet, SternFeld } from "./api";
import type { Kraftfeld, Sonnenlage } from "./bahnfeld";
import { Belichtungsregler } from "./karte/belichtungsregler";
import { Kamerafuehrung, type KameraAnker } from "./karte/kamerafuehrung";
import { Kulisse } from "./karte/kulisse";
import { Linien, type Linienpunkt } from "./karte/linien";
import { Objektschicht } from "./karte/objektschicht";
import { Planetensystem } from "./karte/planetensystem";
import { STAUCH_SHADER } from "./karte/shader";
import { Sternschicht, type ZeitModus } from "./karte/sternschicht";
import { kreisTextur, projektion } from "./karte/zubehoer";

export type { KameraAnker } from "./karte/kamerafuehrung";

export type PickErgebnis =
  | { typ: "stern"; index: number }
  | { typ: "planet"; planet: Planet }
  | { typ: "objekt"; objekt: Objekt }
  | null;

function zielring(farbe: string, deckkraft = 1): THREE.Sprite {
  const ring = new THREE.Sprite(new THREE.SpriteMaterial({
    map: kreisTextur(farbe, "", true), sizeAttenuation: false, depthTest: false, transparent: true, opacity: deckkraft,
  }));
  ring.renderOrder = 10;
  ring.visible = false;
  return ring;
}

export class SternKarte {
  readonly renderer: THREE.WebGLRenderer;
  readonly kamera = new THREE.PerspectiveCamera(55, 1, 0.005, 20000);
  private steuerung: OrbitControls;
  private szene = new THREE.Scene();
  private komposition: EffectComposer;
  private beschriftungen = new CSS2DRenderer();
  private letztesBild = performance.now();

  private kulisse: Kulisse;
  private sterne: Sternschicht;
  private objekte: Objektschicht;
  private linien: Linien;
  private system: Planetensystem;
  private fuehrung: Kamerafuehrung;
  private belichtung: Belichtungsregler;
  private auswahlRing = zielring("#5ec8e5");
  private hoverRing = zielring("#ffffff", 0.55);

  private radius = 60;
  private auswahl = -1;
  private auswahlObjekt: Objekt | null = null;
  private hover = -1;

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
    this.beschriftungen.domElement.className = "label-ebene";
    behaelter.append(this.renderer.domElement, this.beschriftungen.domElement);
    this.kamera.up.set(0, 0, 1);
    this.kamera.position.set(-70, -95, 60);

    this.steuerung = new OrbitControls(this.kamera, this.renderer.domElement);
    this.steuerung.enableDamping = true;
    this.steuerung.dampingFactor = 0.07;
    this.steuerung.rotateSpeed = 0.6;
    this.steuerung.zoomSpeed = 1.15;
    this.steuerung.minDistance = 0.05;
    this.steuerung.autoRotateSpeed = 0.35;
    this.steuerung.addEventListener("start", () => { this.fuehrung.brichFlugAb(); this.onInteraktion(); });
    let ruheTimer = 0;
    this.steuerung.addEventListener("end", () => {
      clearTimeout(ruheTimer);
      ruheTimer = window.setTimeout(() => this.onKameraRuhe(), 700);
    });

    this.kulisse = new Kulisse(this.szene);
    this.sterne = new Sternschicht(this.szene, this.renderer);
    this.objekte = new Objektschicht(this.szene);
    this.linien = new Linien(this.szene, this.sterne);
    this.system = new Planetensystem(this.szene);
    this.fuehrung = new Kamerafuehrung(this.kamera, this.steuerung, this.sterne);
    this.fuehrung.onAngekommen = () => this.onKameraRuhe();
    this.szene.add(this.auswahlRing, this.hoverRing);

    // Nachbearbeitung: "Bloom" lässt helle Sterne leuchten
    this.komposition = new EffectComposer(this.renderer);
    this.komposition.addPass(new RenderPass(this.szene, this.kamera));
    this.komposition.addPass(new ShaderPass(STAUCH_SHADER));      // vor dem Leuchten, sonst überstrahlt es
    const bloom = new UnrealBloomPass(new THREE.Vector2(256, 256), 0.6, 0.4, 0.55);
    this.komposition.addPass(bloom);
    this.komposition.addPass(new OutputPass());
    this.belichtung = new Belichtungsregler(this.sterne.regler, bloom);

    this.verbindeMaus();
    new ResizeObserver(() => this.groesseAnpassen()).observe(behaelter);
    this.groesseAnpassen();
    this.renderer.setAnimationLoop(() => this.zeichne());
  }

  // ---------------------------------------------------------------- Sterne
  /** Sterne laden. kameraZuruecksetzen=false beim Nachladen (Ansicht bleibt, Auswahl bleibt per ID). */
  ladeSterne(d: SternFeld, radius: number, farben: Float32Array, hell: Float32Array, kameraZuruecksetzen = true): void {
    this.radius = radius;
    const stelleFolgeHer = this.fuehrung.merkeFolge(!kameraZuruecksetzen);
    this.sterne.lade(d, farben, hell);
    stelleFolgeHer();
    this.steuerung.maxDistance = Math.max(radius * 8, 60000);
    this.belichtung.neuSchaetzen(true);
    this.waehle(-1);                               // alte Indizes gelten nicht mehr
    this.setzeHover(-1);
    if (kameraZuruecksetzen) this.system.verstecke();
  }
  setzeFarben(farben: Float32Array): void { this.sterne.setzeFarben(farben); }
  setzeGroessen(groessen: Float32Array): void { this.sterne.setzeGroessen(groessen); this.belichtung.neuSchaetzen(); }
  setzeMarker(marker: Float32Array, sicht: Float32Array): void { this.sterne.setzeMarker(marker, sicht); }
  setzeMarkerFarben(hex: string[]): void { this.sterne.setzeMarkerFarben(hex); }
  /** Alle sichtbaren Sterne, deren Bildpunkt (CSS-Pixel) die Bedingung erfüllt – für das Lasso. */
  sterneIm(enthalten: (x: number, y: number) => boolean): number[] {
    const e = this.renderer.domElement;
    return this.sterne.sterneIm(this.kamera, e.clientWidth, e.clientHeight, enthalten);
  }

  // ---------------------------------------------------------------- Zeit
  /** Schaltet die kosmische Zeitachse frei. false = diese Grafikkarte kann nicht in 32-Bit-Texturen rechnen. */
  setzeKraftfeld(feld: Kraftfeld, sonne: Sonnenlage): boolean { return this.sterne.setzeKraftfeld(feld, sonne); }
  setzeZeitModus(modus: ZeitModus): void { this.sterne.setzeZeitModus(modus); }
  setzeZeit(jahre: number): void { this.sterne.setzeZeit(jahre); }
  get zeitJahre(): number { return this.sterne.zeitJahre; }

  // ---------------------------------------------------------------- Objekte, Linien, Planeten
  ladeObjekte(liste: Objekt[], farbeVon: (o: Objekt) => string): void { this.objekte.lade(liste, farbeVon); }
  setzeObjektSichtbar(typen: Set<string>): void { this.objekte.setzeSichtbar(typen); }
  zeigeBahn(punkte: number[][] | null): void { this.linien.zeigeBahn(punkte); }
  zeigeFaecher(spuren: number[][][] | null): void { this.linien.zeigeFaecher(spuren); }
  zeigeVerbindungen(v: { mitte: Linienpunkt; andere: Linienpunkt[] } | null): void { this.linien.zeigeVerbindungen(v); }
  zeigeSystem(i: number, planeten: Planet[], sternFarbe: [number, number, number]): void { this.system.zeige(i, planeten, sternFarbe, this.systemGroesse); }
  versteckeSystem(): void { this.system.verstecke(); }
  hebePlanetHervor(name: string | null): void { this.system.hebeHervor(name); }
  /** Größe der (schematischen) Planetenbahnen in pc: an der Szene orientiert, aber nie riesig –
   *  in der Galaxis-Ansicht wären es sonst ~12 pc und die Bahnen würden Nachbarsterne überdecken. */
  get systemGroesse(): number { return Math.min(Math.max(this.radius * 0.012, 0.35), 1.5); }

  // ---------------------------------------------------------------- Kulisse und Einstellungen
  zeigeSgrA(an: boolean, position?: THREE.Vector3): void { this.kulisse.zeigeSgrA(an, position); }
  zeigeModell(an: boolean, staerke = 0.5): void { this.kulisse.zeigeModell(an, staerke); }
  zeigeOrt(position: THREE.Vector3 | null, name = ""): void { this.kulisse.zeigeOrt(position, name); }
  setzeRaster(an: boolean): void { this.kulisse.zeigeRaster(an); }
  setzeMilchstrasse(f: number): void { this.kulisse.setzeMilchstrasse(f); }
  setzeGroesse(f: number): void { this.sterne.regler.uGroesse.value = f; }
  setzeLeuchten(f: number): void { this.belichtung.setzeLeuchten(f); }
  setzeHelligkeit(stufen: number): void { this.belichtung.setzeHelligkeit(stufen); }
  setzeFokus(an: boolean, radiusPx = 70): void { this.sterne.setzeFokus(an ? radiusPx : 0); }
  setzeAutoRotation(an: boolean): void { this.steuerung.autoRotate = an; }

  // ---------------------------------------------------------------- Auswahl und Kamera
  waehle(i: number): void { this.auswahl = i; this.auswahlObjekt = null; this.auswahlRing.visible = i >= 0; }
  waehleObjekt(o: Objekt | null): void { this.auswahl = -1; this.auswahlObjekt = o; this.auswahlRing.visible = !!o; }
  private setzeHover(i: number): void { this.hover = i; this.hoverRing.visible = i >= 0 && i !== this.auswahl; }

  get ziel(): THREE.Vector3 { return this.steuerung.target.clone(); }
  get kameraAbstand(): number { return this.fuehrung.abstand; }
  setzeKameraAnker(anker: KameraAnker): void { this.fuehrung.setzeAnker(anker); }

  /** Mittelpunkt der Ansicht setzen: Raster, Modell und Kamera-Drehpunkt. */
  setzeZentrum(zentrum: THREE.Vector3, rasterRadius: number, mitRichtungen: boolean, fliegen = true): void {
    this.kulisse.baueRaster(rasterRadius, zentrum, mitRichtungen);
    const r = rasterRadius;
    if (fliegen) this.fuehrung.fliege(zentrum.clone().add(new THREE.Vector3(-1.05 * r, -1.45 * r, 0.85 * r)), zentrum.clone(), 2000);
  }

  /** Fliegt zum Stern i; danach folgt die Kamera ihm (auch während der Zeitreise). */
  fliegeZu(i: number, abstand?: number): void {
    this.fliegeZuPunkt(this.sterne.positionVon(i), abstand ?? Math.max(Math.min(this.kameraAbstand, this.radius) * 0.06, 1.2), i);
  }
  fliegeZuPunkt(ziel: THREE.Vector3, abstand: number, folgen = -1): void { this.fuehrung.fliegeZuPunkt(ziel, abstand, folgen); }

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
      const r = el.getBoundingClientRect();
      this.sterne.setzeMaus(e.clientX - r.left, e.clientY - r.top, r.width, r.height, this.kamera);
      if (geplant || e.buttons) return;
      geplant = true;
      requestAnimationFrame(() => {
        geplant = false;
        const t = this.waehleBei(letzte.x, letzte.y);
        this.onHoverPlanet(t?.typ === "planet" ? t.planet : null, letzte.x, letzte.y);
        this.onHoverObjekt(t?.typ === "objekt" ? t.objekt : null, letzte.x, letzte.y);
        this.setzeHover(t?.typ === "stern" ? t.index : -1);
        el.style.cursor = t ? "pointer" : "";
        if (t?.typ !== "planet" && t?.typ !== "objekt") this.onHover(this.hover, letzte.x, letzte.y);
      });
    });
    el.addEventListener("pointerleave", () => {
      this.sterne.mausWeg();
      this.setzeHover(-1);
      this.onHover(-1, 0, 0); this.onHoverPlanet(null, 0, 0); this.onHoverObjekt(null, 0, 0);
    });
  }

  /** Was liegt unter dem Mauszeiger? Reihenfolge: Planet > Objekt > Stern. */
  private waehleBei(clientX: number, clientY: number): PickErgebnis {
    const { left, top, width, height } = this.renderer.domElement.getBoundingClientRect();
    const mx = clientX - left, my = clientY - top;
    const planet = this.system.finde(new THREE.Vector2((mx / width) * 2 - 1, -(my / height) * 2 + 1), this.kamera);
    if (planet) return { typ: "planet", planet };
    const objekt = this.objekte.finde(mx, my, projektion(this.kamera, width, height));
    const stern = this.sterne.finde(this.kamera, mx, my, width, height);
    // Objekt gewinnt, wenn es mindestens so nah am Zeiger liegt wie der beste Stern
    if (objekt && objekt.abstand2 <= (stern?.abstand2 ?? Infinity)) return { typ: "objekt", objekt: objekt.objekt };
    return stern ? { typ: "stern", index: stern.index } : null;
  }

  // ---------------------------------------------------------------- Zeichnen
  private groesseAnpassen(): void {
    const b = this.behaelter.clientWidth, h = this.behaelter.clientHeight;
    if (!b || !h) return;
    this.kamera.aspect = b / h;
    this.kamera.updateProjectionMatrix();
    for (const z of [this.renderer, this.komposition, this.beschriftungen]) z.setSize(b, h);
    const pr = this.renderer.getPixelRatio();
    this.sterne.setzePixelRatio(pr); this.objekte.setzePixelRatio(pr);
  }

  private zeichne(): void {
    const jetzt = performance.now(), dt = Math.min((jetzt - this.letztesBild) / 1000, 0.1);
    this.letztesBild = jetzt;
    this.sterne.rechne(dt);
    this.fuehrung.bewege(jetzt, this.kulisse.folgtSonne);

    // Sichtweite an den Zoom anpassen: nah ran = feine Auflösung, weit weg = große Reichweite
    const abstand = this.kameraAbstand, bezug = Math.max(abstand * 0.2, 0.05);
    this.kamera.near = Math.max(abstand * 0.0005, 1e-4);
    this.kamera.far = Math.max(abstand * 200, 1e5);
    this.kamera.updateProjectionMatrix();

    this.sterne.regler.uRef.value = bezug;
    this.belichtung.regle(jetzt, dt, () => this.sterne.belichtungsEingabe(this.kamera, this.behaelter.clientWidth, this.behaelter.clientHeight));
    this.objekte.fuehreNach(bezug, this.sterne.bildJahre, this.sterne.kosmisch);
    this.linien.fuehreNach();
    this.kulisse.fuehreNach(this.kamera, this.sterne.sonnePosition());
    this.fuehreRingeNach(jetzt, dt);
    if (this.system.stern >= 0) this.system.bewege(this.sterne.positionVon(this.system.stern), dt);

    this.komposition.render();
    this.beschriftungen.render(this.szene, this.kamera);
  }

  private fuehreRingeNach(jetzt: number, dt: number): void {
    const o = this.auswahlObjekt;
    if (o) this.auswahlRing.position.set(o.x, o.y, o.z);
    else if (this.auswahl >= 0) this.sterne.positionVon(this.auswahl, this.auswahlRing.position);
    this.auswahlRing.scale.setScalar(0.045 + Math.sin(jetzt / 260) * 0.004);        // pulsiert leicht
    this.auswahlRing.material.rotation += dt * 0.6;
    if (this.hover >= 0) { this.sterne.positionVon(this.hover, this.hoverRing.position); this.hoverRing.scale.setScalar(0.032); }
  }
}
