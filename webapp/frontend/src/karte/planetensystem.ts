// Planetenbahnen um einen Stern – SCHEMATISCH (echte Bahnen wären auf dieser Karte winzig).

import * as THREE from "three";
import { CSS2DObject } from "three/examples/jsm/renderers/CSS2DRenderer.js";
import type { Planet } from "../api";
import { planetenFarbe } from "../farben";
import { t } from "../i18n";
import { beschriftung, kreisTextur, raeumeAuf } from "./zubehoer";

interface SystemPlanet { planet: Planet; mesh: THREE.Mesh; treffer: THREE.Mesh; a: number; b: number; c: number; phase: number; omega: number; }

export class Planetensystem {
  private gruppe = new THREE.Group();
  private planeten: SystemPlanet[] = [];
  private zeit = 0;
  /** Index des Sterns, um den die Bahnen liegen; -1 = keine Anzeige. */
  stern = -1;

  constructor(szene: THREE.Scene) { szene.add(this.gruppe); }

  /** Zeigt die Planetenbahnen um Stern i. groesse = äußerste Bahn in pc. */
  zeige(i: number, planeten: Planet[], sternFarbe: [number, number, number], groesse: number): void {
    this.verstecke();
    if (!planeten.length) return;
    this.stern = i;
    const sortiert = [...planeten].sort((p, q) => (p.pl_orbsmax ?? 1) - (q.pl_orbsmax ?? 1));
    const aMax = Math.max(...sortiert.map((p) => p.pl_orbsmax ?? 1));
    const skala = (a: number) => groesse * (0.18 + 0.82 * Math.log10(1 + a / 0.01) / Math.log10(1 + aMax / 0.01));

    const stern = new THREE.Sprite(new THREE.SpriteMaterial({
      map: kreisTextur(`rgb(${sternFarbe.map((v) => Math.round(v * 255)).join(",")})`, "rgba(0,0,0,0)"),
      blending: THREE.AdditiveBlending, transparent: true, depthWrite: false,
    }));
    stern.scale.setScalar(groesse * 0.22);
    this.gruppe.add(stern);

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
      this.gruppe.add(bahn);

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
      this.gruppe.add(mesh);
      // Darstellungs-Umlaufzeit: innen schnell, außen langsam (logarithmisch gestaucht)
      const periode = 3 + 5 * Math.log10(1 + (p.pl_orbper ?? 365) / 3);
      this.planeten.push({ planet: p, mesh, treffer, a, b, c, phase: Math.random() * Math.PI * 2, omega: (Math.PI * 2) / periode });
    });
    const hinweis = beschriftung(t("karte.planetenSchema"), "label label-hinweis");
    hinweis.position.set(0, -groesse * 1.15, 0);
    this.gruppe.add(hinweis);
  }

  verstecke(): void {
    raeumeAuf(this.gruppe);
    this.gruppe.clear();
    this.planeten = [];
    this.stern = -1;
  }

  hebeHervor(name: string | null): void {
    for (const sp of this.planeten) {
      sp.mesh.scale.setScalar(sp.planet.pl_name === name ? 1.8 : 1);
      (sp.mesh.children.find((c) => c instanceof CSS2DObject) as CSS2DObject | undefined)
        ?.element.classList.toggle("aktiv", sp.planet.pl_name === name);
    }
  }

  /** Je Bild: Planeten weiterlaufen lassen, Gruppe an den Ort des Sterns. */
  bewege(ort: THREE.Vector3, dt: number): void {
    this.gruppe.position.copy(ort);
    this.zeit += dt;
    for (const sp of this.planeten) {
      const w = sp.phase + sp.omega * this.zeit;
      sp.mesh.position.set(sp.a * Math.cos(w) - sp.c, sp.b * Math.sin(w), 0);
    }
  }

  /** Planet unter dem Bildpunkt (−1 … 1 in beiden Richtungen). */
  finde(punkt: THREE.Vector2, kamera: THREE.PerspectiveCamera): Planet | null {
    if (!this.planeten.length) return null;
    const strahl = new THREE.Raycaster();
    strahl.setFromCamera(punkt, kamera);
    const treffer = strahl.intersectObjects(this.planeten.flatMap((p) => [p.mesh, p.treffer]), false);
    return treffer.length ? (treffer[0].object.userData.planet as Planet) : null;
  }
}
