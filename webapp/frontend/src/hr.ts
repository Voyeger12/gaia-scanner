// Hertzsprung-Russell-Diagramm (Farbe gegen absolute Helligkeit) – mit der 3D-Karte verknüpft:
//  - Klick auf einen Punkt wählt den Stern aus
//  - Rechteck ziehen markiert eine Gruppe -> in der 3D-Karte bleiben nur diese hell

import type { SternFeld } from "./api";

const FARBE_MIN = -0.6, FARBE_MAX = 4.6;    // BP-RP
const HELL_MIN = -3, HELL_MAX = 17;         // M_G (oben hell, unten lichtschwach)

const MAX_PUNKTE = 150_000;      // höchstens so viele normale Punkte zeichnen
const MAX_MARKIERTE = 40_000;    // höchstens so viele markierte

export class HrDiagramm {
  private ctx: CanvasRenderingContext2D;
  private daten: SternFeld | null = null;
  private farbeVon: (i: number) => string = () => "#fff";
  private gruppe: Set<number> | null = null;
  private hintergrund: HTMLCanvasElement | null = null;   // vorgezeichnete Punktwolke
  private auswahl = -1;
  private rechteck: { x0: number; y0: number; x1: number; y1: number } | null = null;
  private rand = { links: 34, rechts: 8, oben: 8, unten: 24 };

  onWaehle: (index: number) => void = () => {};
  onBereich: (indizes: Set<number> | null) => void = () => {};

  constructor(private canvas: HTMLCanvasElement) {
    this.ctx = canvas.getContext("2d")!;
    this.verbindeMaus();
    new ResizeObserver(() => { this.vorzeichnen(); this.zeichne(); }).observe(canvas);
  }

  setzeDaten(d: SternFeld, farbeVon: (i: number) => string): void {
    this.gruppe = null;
    this.daten = d; this.farbeVon = farbeVon;
    this.rechteck = null;
    this.vorzeichnen(); this.zeichne();
  }

  setzeAuswahl(i: number): void { this.auswahl = i; this.zeichne(); }

  /** Eine Gruppe (Lasso, Mitbeweger) im Diagramm hervorheben; null = aufheben. */
  setzeHervorhebung(menge: Set<number> | null): void { this.gruppe = menge; this.zeichne(); }

  bereichLoeschen(): void { this.rechteck = null; this.zeichne(); this.onBereich(null); }

  // ---------------------------------------------------------------- Umrechnung
  private get b(): number { return this.canvas.clientWidth; }
  private get h(): number { return this.canvas.clientHeight; }
  private xVon(farbe: number): number {
    const r = this.rand;
    return r.links + ((farbe - FARBE_MIN) / (FARBE_MAX - FARBE_MIN)) * (this.b - r.links - r.rechts);
  }
  private yVon(hell: number): number {
    const r = this.rand;
    return r.oben + ((hell - HELL_MIN) / (HELL_MAX - HELL_MIN)) * (this.h - r.oben - r.unten);
  }

  // ---------------------------------------------------------------- Zeichnen
  private vorzeichnen(): void {
    const dpr = Math.min(window.devicePixelRatio, 2);
    this.canvas.width = Math.max(1, this.b * dpr);
    this.canvas.height = Math.max(1, this.h * dpr);
    if (!this.daten) return;
    const c = document.createElement("canvas");
    c.width = this.canvas.width; c.height = this.canvas.height;
    const g = c.getContext("2d")!;
    g.scale(dpr, dpr);

    // Achsen und Beschriftung
    g.strokeStyle = "rgba(160,170,185,0.10)"; g.fillStyle = "rgba(150,160,175,0.7)";
    g.font = "10px 'IBM Plex Mono', monospace"; g.lineWidth = 1;
    for (let f = 0; f <= 4; f++) {
      const x = this.xVon(f);
      g.beginPath(); g.moveTo(x, this.rand.oben); g.lineTo(x, this.h - this.rand.unten); g.stroke();
      if (f < 4) g.fillText(String(f), x - 3, this.h - 8);   // bei 4 steht die Achsenbeschriftung
    }
    for (let m = 0; m <= 15; m += 5) {
      const y = this.yVon(m);
      g.beginPath(); g.moveTo(this.rand.links, y); g.lineTo(this.b - this.rand.rechts, y); g.stroke();
      g.fillText(String(m), 6, y + 3);
    }
    g.fillText("BP−RP →", this.b - 58, this.h - 8);

    // Punkte: zuerst alle normalen, danach die markierten oben drauf
    const d = this.daten;
    const markiert: number[] = [];
    g.globalAlpha = 0.55;
    // Das Diagramm ist nur wenige hundert Pixel groß: Bei Millionen Sternen reicht jeder n-te
    // (die Liste ist zufällig gemischt). Klick und Rechteck-Auswahl prüfen weiterhin ALLE.
    const schritt = Math.max(1, Math.ceil(d.anzahl / MAX_PUNKTE));
    for (let i = 0; i < d.anzahl; i++) {
      const f = d.bp_rp[i], m = d.abs_g[i];
      if (!Number.isFinite(f) || !Number.isFinite(m)) continue;
      // Nur SELTENE Treffer groß zeichnen (Infrarot, Schnellläufer, HR = Bits 1, 4, 8).
      // RUWE (Bit 2) ist so häufig, dass große Punkte alles verdecken würden.
      if (d.flags[i] & 0b1101) { markiert.push(i); continue; }
      if (i % schritt) continue;
      g.fillStyle = this.farbeVon(i);
      g.fillRect(this.xVon(f), this.yVon(m), 1.2, 1.2);
    }
    g.globalAlpha = 1;
    const schrittM = Math.max(1, Math.ceil(markiert.length / MAX_MARKIERTE));
    for (let k = 0; k < markiert.length; k += schrittM) {
      const i = markiert[k];
      g.fillStyle = this.farbeVon(i);
      g.beginPath(); g.arc(this.xVon(d.bp_rp[i]), this.yVon(d.abs_g[i]), 2.1, 0, Math.PI * 2); g.fill();
    }
    this.hintergrund = c;
  }

  private zeichne(): void {
    const g = this.ctx;
    const dpr = this.canvas.width / Math.max(1, this.b);
    g.setTransform(1, 0, 0, 1, 0, 0);
    g.clearRect(0, 0, this.canvas.width, this.canvas.height);
    if (this.hintergrund) {
      g.globalAlpha = this.gruppe ? 0.3 : 1;
      g.drawImage(this.hintergrund, 0, 0);
      g.globalAlpha = 1;
    }
    g.scale(dpr, dpr);
    if (this.gruppe && this.daten) {
      g.fillStyle = "#f2a93b";
      const schritt = Math.max(1, Math.ceil(this.gruppe.size / 20_000));
      let n = 0;
      for (const i of this.gruppe) {
        if (n++ % schritt) continue;
        const f = this.daten.bp_rp[i], m = this.daten.abs_g[i];
        if (Number.isFinite(f) && Number.isFinite(m)) g.fillRect(this.xVon(f) - 1, this.yVon(m) - 1, 2.2, 2.2);
      }
    }

    if (this.rechteck) {
      const { x0, y0, x1, y1 } = this.rechteck;
      g.fillStyle = "rgba(242,169,59,0.08)"; g.strokeStyle = "rgba(242,169,59,0.9)";
      g.setLineDash([4, 3]);
      g.fillRect(Math.min(x0, x1), Math.min(y0, y1), Math.abs(x1 - x0), Math.abs(y1 - y0));
      g.strokeRect(Math.min(x0, x1), Math.min(y0, y1), Math.abs(x1 - x0), Math.abs(y1 - y0));
      g.setLineDash([]);
    }
    const d = this.daten;
    if (d && this.auswahl >= 0 && Number.isFinite(d.bp_rp[this.auswahl]) && Number.isFinite(d.abs_g[this.auswahl])) {
      const x = this.xVon(d.bp_rp[this.auswahl]), y = this.yVon(d.abs_g[this.auswahl]);
      g.strokeStyle = "#5ec8e5"; g.lineWidth = 1.5;
      g.beginPath(); g.arc(x, y, 6, 0, Math.PI * 2); g.stroke();
      g.beginPath();
      g.moveTo(x - 12, y); g.lineTo(x - 8, y); g.moveTo(x + 8, y); g.lineTo(x + 12, y);
      g.moveTo(x, y - 12); g.lineTo(x, y - 8); g.moveTo(x, y + 8); g.lineTo(x, y + 12);
      g.stroke();
    }
  }

  // ---------------------------------------------------------------- Maus
  private verbindeMaus(): void {
    let start: { x: number; y: number } | null = null;
    const lokal = (e: PointerEvent) => {
      const r = this.canvas.getBoundingClientRect();
      return { x: e.clientX - r.left, y: e.clientY - r.top };
    };
    this.canvas.addEventListener("pointerdown", (e) => {
      start = lokal(e);
      this.canvas.setPointerCapture(e.pointerId);
    });
    this.canvas.addEventListener("pointermove", (e) => {
      if (!start) return;
      const p = lokal(e);
      if (Math.hypot(p.x - start.x, p.y - start.y) > 4) {
        this.rechteck = { x0: start.x, y0: start.y, x1: p.x, y1: p.y };
        this.zeichne();
      }
    });
    this.canvas.addEventListener("pointerup", (e) => {
      if (!start) return;
      const p = lokal(e);
      if (this.rechteck) this.bereichAuswerten();
      else this.klick(p.x, p.y);
      start = null;
    });
  }

  private klick(x: number, y: number): void {
    const d = this.daten;
    if (!d) return;
    let beste = -1, bester = 64;   // max. 8 Pixel entfernt
    for (let i = 0; i < d.anzahl; i++) {
      const f = d.bp_rp[i], m = d.abs_g[i];
      if (!Number.isFinite(f) || !Number.isFinite(m)) continue;
      const dx = this.xVon(f) - x, dy = this.yVon(m) - y;
      const d2 = dx * dx + dy * dy - (d.flags[i] ? 12 : 0);   // markierte leicht bevorzugen
      if (d2 < bester) { bester = d2; beste = i; }
    }
    if (beste >= 0) this.onWaehle(beste);
  }

  private bereichAuswerten(): void {
    const d = this.daten;
    if (!d || !this.rechteck) return;
    const { x0, y0, x1, y1 } = this.rechteck;
    const [xa, xb] = [Math.min(x0, x1), Math.max(x0, x1)];
    const [ya, yb] = [Math.min(y0, y1), Math.max(y0, y1)];
    const drin = new Set<number>();
    for (let i = 0; i < d.anzahl; i++) {
      const f = d.bp_rp[i], m = d.abs_g[i];
      if (!Number.isFinite(f) || !Number.isFinite(m)) continue;
      const x = this.xVon(f), y = this.yVon(m);
      if (x >= xa && x <= xb && y >= ya && y <= yb) drin.add(i);
    }
    this.onBereich(drin);
  }
}
