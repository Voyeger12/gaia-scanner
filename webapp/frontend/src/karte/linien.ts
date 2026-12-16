// Linien in der Karte: genaue Bahn eines Sterns, Fächer der möglichen Bahnen und Verbindungen zu Mitbewegern.

import * as THREE from "three";
import { aufBahn } from "../bahn";

/** Ende einer Verbindungslinie: geladener Stern (index) oder feste Position. */
export interface Linienpunkt { index: number | null; pos: [number, number, number] }

/** Was die Linien von den Sternen wissen müssen (liefert die Sternschicht). */
export interface Sternorte {
  readonly anzahl: number;
  readonly kosmisch: boolean;
  readonly bildJahre: number;
  positionVon(i: number, ziel?: THREE.Vector3): THREE.Vector3;
}

export class Linien {
  private verbindungen: { linien: THREE.LineSegments; mitte: Linienpunkt; andere: Linienpunkt[] } | null = null;
  private genaueBahn: { linie: THREE.Line; punkt: THREE.Points; punkte: number[][] } | null = null;
  private faecher: THREE.Group | null = null;
  private verbindungsZeit = NaN;

  constructor(private szene: THREE.Scene, private quelle: Sternorte) {}

  /** Je Bild: alles an die gezeigte Zeit anpassen. */
  fuehreNach(): void {
    if (this.verbindungsZeit !== this.quelle.bildJahre) { this.verbindungsZeit = this.quelle.bildJahre; this.fuehreVerbindungenNach(); }
    this.fuehreBahnPunktNach();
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
    const p = this.quelle.kosmisch ? aufBahn(b.punkte, this.quelle.bildJahre / 1e6) : null;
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
    const ort = (q: Linienpunkt) => (q.index !== null && q.index < this.quelle.anzahl ? this.quelle.positionVon(q.index) : new THREE.Vector3(...q.pos));
    const start = ort(v.mitte);
    v.andere.forEach((q, n) => {
      const ende = ort(q);
      a.setXYZ(2 * n, start.x, start.y, start.z);
      a.setXYZ(2 * n + 1, ende.x, ende.y, ende.z);
    });
    a.needsUpdate = true;
  }
}
