// Kamera: Flüge zu einem Ziel und das Mitfliegen mit Stern oder Sonne bei laufender Zeit.

import type * as THREE from "three";
import type { OrbitControls } from "three/examples/jsm/controls/OrbitControls.js";
import { fuehreNach, winkelUm } from "../kamera";
import { glatt } from "./zubehoer";

/**
 * Was die Kamera bei laufender Zeit tut:
 *  mitfliegen – bewegt sich mit dem Anker (ausgewählter Stern, sonst die Sonne) mit
 *  mitdrehen  – zusätzlich mit dem Umlauf um das Zentrum gedreht: der Anker steht still im Bild,
 *               die Milchstraße dreht sich vorbei (ruhige Aufnahmen für Videos)
 *  fest       – Kamera bleibt im Raum stehen (Ruhesystem der Milchstraße)
 */
export type KameraAnker = "mitfliegen" | "mitdrehen" | "fest";

/** Wo ein Stern oder die Sonne zur gezeigten Zeit steht (liefert die Sternschicht). */
export interface Ankerorte {
  readonly kosmisch: boolean;
  readonly zentrum: THREE.Vector3;
  positionVon(i: number, ziel?: THREE.Vector3): THREE.Vector3;
  sonnePosition(ziel?: THREE.Vector3): THREE.Vector3;
  nummer(i: number): string;
  indexVon(nummer: string): number;
}

interface Flug { von: THREE.Vector3; nach: THREE.Vector3; zielVon: THREE.Vector3; zielNach: THREE.Vector3; t0: number; dauer: number; folgen: number }

export class Kamerafuehrung {
  private flug: Flug | null = null;
  private folge = -1;                   // Kamera folgt diesem Stern (bei Zeitreise)
  private anker: KameraAnker = "mitfliegen";
  private ankerAlt: { schluessel: string; pos: THREE.Vector3; winkel: number } | null = null;
  onAngekommen: () => void = () => {};

  constructor(private kamera: THREE.PerspectiveCamera, private steuerung: OrbitControls, private orte: Ankerorte) {}

  get abstand(): number { return this.kamera.position.distanceTo(this.steuerung.target); }

  /** Anker-Zustand NICHT zurücksetzen: sonst würde ein Zeitsprung direkt nach dem Umschalten (z. B. "Heute") nicht mehr mitgeführt.
   *  Von "fest" kommend rastet er von selbst neu ein. */
  setzeAnker(anker: KameraAnker): void { this.anker = anker; }

  fliege(nach: THREE.Vector3, zielNach: THREE.Vector3, dauer: number, folgen = -1): void {
    this.flug = { von: this.kamera.position.clone(), nach, zielVon: this.steuerung.target.clone(), zielNach, t0: performance.now(), dauer, folgen };
    this.folge = -1;
  }

  /** Aus der jetzigen Blickrichtung an einen Punkt heranfliegen; 'folgen' = diesem Stern danach folgen. */
  fliegeZuPunkt(ziel: THREE.Vector3, abstand: number, folgen = -1): void {
    const richtung = this.kamera.position.clone().sub(this.steuerung.target).normalize();
    this.fliege(ziel.clone().add(richtung.multiplyScalar(abstand)), ziel.clone(), 1500, folgen);
  }

  brichFlugAb(): void { this.flug = null; }

  /** Vor dem Laden neuer Sterne aufrufen, das Ergebnis danach: Indizes ändern sich, die Gaia-Nummer des gefolgten Sterns nicht. */
  merkeFolge(behalten: boolean): () => void {
    const nummer = behalten && this.folge >= 0 ? this.orte.nummer(this.folge) : null;
    return () => {
      this.folge = nummer !== null ? this.orte.indexVon(nummer) : -1;
      if (this.flug) this.flug.folgen = -1;
    };
  }

  /** Je Bild: Flug fortsetzen oder dem Anker folgen, dann die Maussteuerung. */
  bewege(jetzt: number, rasterFolgtSonne: boolean): void {
    if (this.flug) this.setzeFlugFort(this.flug, jetzt);
    else this.folgeAnker(rasterFolgtSonne);
    this.steuerung.update();
  }

  private setzeFlugFort(flug: Flug, jetzt: number): void {
    const f = Math.min(1, (jetzt - flug.t0) / flug.dauer), g = glatt(f);
    const zielNach = flug.folgen >= 0 ? this.orte.positionVon(flug.folgen) : flug.zielNach;
    const versatz = flug.nach.clone().sub(flug.zielNach);
    this.steuerung.target.lerpVectors(flug.zielVon, zielNach, g);
    this.kamera.position.lerpVectors(flug.von, zielNach.clone().add(versatz), g);
    if (f >= 1) { this.folge = flug.folgen; this.flug = null; this.onAngekommen(); }
  }

  /** Es wird nur die ÄNDERUNG des Ankers seit dem letzten Bild angewendet – eigene Drehungen/Zooms mit der Maus bleiben also als
   *  Versatz erhalten. Anker: gefolgter Stern, sonst die Sonne, wenn sie der Bezugspunkt ist. */
  private folgeAnker(rasterFolgtSonne: boolean): void {
    if (this.anker === "fest" || (this.folge < 0 && !rasterFolgtSonne)) { this.ankerAlt = null; return; }
    const pos = this.folge >= 0 ? this.orte.positionVon(this.folge) : this.orte.sonnePosition();
    const schluessel = this.folge >= 0 ? `stern:${this.orte.nummer(this.folge)}` : "sonne";
    const zentrum = this.orte.zentrum, winkel = winkelUm(pos, zentrum);
    if (this.ankerAlt?.schluessel === schluessel) {
      fuehreNach(this.steuerung.target, this.kamera.position, this.ankerAlt, pos, winkel, zentrum, this.anker === "mitdrehen" && this.orte.kosmisch);
    }
    this.ankerAlt = { schluessel, pos, winkel };
  }
}
