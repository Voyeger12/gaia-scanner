// Kosmische Zeitachse: verbindet die Bahnrechnung mit der Karte.
//
// Aufgaben:
//   - alle Sterne:     BahnRechner (bahngpu.ts) auf der Grafikkarte; der Vertex-Shader der Karte liest die Orte aus 'textur'
//   - die Sonne:       BahnVerfolger (bahnfeld.ts), sie ist kein Stern des Katalogs
//   - Orte für Auswahl, Kamera, Linien, Lasso und Belichtung: zurückgelesen von der Grafikkarte, also genau die gezeichneten
// Alles gilt immer für dieselbe Zeit: 'sichtbareZeit'.

import * as THREE from "three";
import type { Punkt3 } from "./bahn";
import { BahnVerfolger, rahmen, startZustand, type Kraftfeld, type Sonnenlage } from "./bahnfeld";
import { BahnRechner } from "./bahngpu";

export class Zeitachse {
  private rechner: BahnRechner;
  private sonneBahn: BahnVerfolger;
  private einzeln = new Map<number, Punkt3>();   // schon gelesene Orte zur Zeit 'einzelnZeit'
  private einzelnZeit = NaN;
  private pos: Float32Array = new Float32Array(0);
  private vel: Float32Array = new Float32Array(0);
  private geladen = false;
  private orte: { zeit: number; werte: Float32Array } | null = null;
  private liest = false;
  private stand = 0;                    // zählt die geladenen Sternfelder (verspätete Antworten der Grafikkarte verwerfen)
  /** Drehachse der Milchstraße in Kartenkoordinaten (pc). */
  readonly zentrum: THREE.Vector3;

  static moeglich(renderer: THREE.WebGLRenderer): boolean { return BahnRechner.moeglich(renderer); }

  constructor(renderer: THREE.WebGLRenderer, feld: Kraftfeld, lage: Sonnenlage) {
    this.rechner = new BahnRechner(renderer, feld, lage);
    this.sonneBahn = new BahnVerfolger(feld, lage, startZustand(feld, lage, 0, 0, 0, 0, 0, 0));
    this.zentrum = new THREE.Vector3(rahmen(feld, lage).abstand, 0, 0);
  }

  /** Neues Sternfeld (je 3 Zahlen, pc und km/s). Auf die Grafikkarte kommt es erst, wenn die Zeitachse gebraucht wird. */
  setzeSterne(pos: Float32Array, vel: Float32Array): void {
    this.pos = pos; this.vel = vel; this.geladen = false; this.orte = null; this.stand++;
    this.einzeln.clear();
  }

  setzeZeit(tMyr: number): void { this.rechner.setzeZeit(tMyr); }

  /** Einmal je Bild, vor dem Zeichnen. true = die gewünschte Zeit ist erreicht. */
  rechne(dtBild: number): boolean {
    if (!this.pos.length) return true;
    if (!this.geladen) { this.rechner.lade(this.pos, this.vel); this.geladen = true; }
    return this.rechner.rechne(dtBild);
  }

  get textur(): THREE.Texture | null { return this.rechner.ortTextur; }
  get sichtbareZeit(): number { return this.rechner.sichtbareZeit; }

  sonne(): Punkt3 { return this.sonneBahn.ort(this.sichtbareZeit); }

  /** Ort EINES Sterns: von der Grafikkarte gelesen, damit Ring, Kamera und Linien genau auf dem gezeichneten Stern sitzen. */
  ort(i: number): Punkt3 {
    if (!this.geladen) { const p = this.pos, o = i * 3; return { x: p[o], y: p[o + 1], z: p[o + 2] }; }
    if (this.einzelnZeit !== this.sichtbareZeit) { this.einzeln.clear(); this.einzelnZeit = this.sichtbareZeit; }
    let p = this.einzeln.get(i);
    if (!p) { p = this.rechner.liesOrt(i); this.einzeln.set(i, p); }
    return p;
  }

  /** Orte ALLER Sterne zur sichtbaren Zeit (je 4 Zahlen). Wartet auf die Grafikkarte – für einzelne Aktionen wie das Lasso. */
  alleOrte(): Float32Array {
    if (!this.geladen) this.rechne(0);
    if (this.orte?.zeit !== this.sichtbareZeit) this.orte = { zeit: this.sichtbareZeit, werte: this.rechner.liesOrte() };
    return this.orte.werte;
  }

  /** Orte von vor höchstens ein paar Bildern, ohne zu warten – für die Schätzung der Belichtung. null = noch keine da. */
  letzteOrte(): Float32Array | null {
    if (this.geladen && this.orte?.zeit !== this.sichtbareZeit && !this.liest) {
      const zeit = this.sichtbareZeit, stand = this.stand;
      this.liest = true;
      this.rechner.liesOrteNebenbei()
        .then((werte) => { if (stand === this.stand) this.orte = { zeit, werte }; })
        .catch((f) => console.warn("Orte konnten nicht gelesen werden:", f))
        .finally(() => { this.liest = false; });
    }
    return this.orte?.werte ?? null;
  }

  entsorge(): void { this.rechner.entsorge(); }
}
