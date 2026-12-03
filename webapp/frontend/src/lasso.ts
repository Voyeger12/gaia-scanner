// Lasso: eine Gruppe in der 3D-Karte frei umkreisen. Zeichnet nur die Linie und meldet das
// Vieleck – welche Sterne darin liegen, rechnet die Karte (siehe karte.sterneImVieleck).

import type { Punkt } from "./auswahl";

export class Lasso {
  private flaeche: HTMLCanvasElement;
  private weg: Punkt[] = [];
  private zeichnet = false;
  private an = false;

  constructor(behaelter: HTMLElement, private knopf: HTMLElement, private onFertig: (vieleck: Punkt[]) => void) {
    this.flaeche = document.createElement("canvas");
    this.flaeche.id = "lasso-flaeche";
    this.flaeche.className = "versteckt";
    behaelter.appendChild(this.flaeche);
    knopf.addEventListener("click", () => this.schalte(!this.an));
    this.flaeche.addEventListener("pointerdown", (e) => {
      this.zeichnet = true;
      this.weg = [this.ort(e)];
      this.flaeche.setPointerCapture(e.pointerId);
    });
    this.flaeche.addEventListener("pointermove", (e) => {
      if (!this.zeichnet) return;
      this.weg.push(this.ort(e));
      this.male();
    });
    this.flaeche.addEventListener("pointerup", () => {
      if (!this.zeichnet) return;
      this.zeichnet = false;
      const weg = this.weg;
      this.schalte(false);
      if (weg.length > 2) this.onFertig(weg);
    });
  }

  get aktiv(): boolean { return this.an; }

  schalte(an: boolean): void {
    this.an = an;
    this.zeichnet = false;
    this.weg = [];
    this.knopf.classList.toggle("aktiv", an);
    this.flaeche.classList.toggle("versteckt", !an);
    if (an) {
      this.flaeche.width = this.flaeche.clientWidth;
      this.flaeche.height = this.flaeche.clientHeight;
    }
    this.male();
  }

  private ort(e: PointerEvent): Punkt {
    const r = this.flaeche.getBoundingClientRect();
    return [e.clientX - r.left, e.clientY - r.top];
  }

  private male(): void {
    const g = this.flaeche.getContext("2d");
    if (!g) return;
    g.clearRect(0, 0, this.flaeche.width, this.flaeche.height);
    if (this.weg.length < 2) return;
    g.beginPath();
    g.moveTo(...this.weg[0]);
    for (const p of this.weg) g.lineTo(...p);
    g.closePath();
    g.fillStyle = "rgba(242,169,59,0.10)";
    g.strokeStyle = "rgba(242,169,59,0.95)";
    g.setLineDash([5, 4]);
    g.fill();
    g.stroke();
  }
}
