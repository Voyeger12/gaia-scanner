// Kamera-Nachführung für die Zeitachse (reine Rechnung, ohne Grafik – darum testbar).
//
// Idee: Pro Bild wird nur die ÄNDERUNG des Ankers (Stern oder Sonne) angewendet. Eigene
// Kamerabewegungen mit der Maus bleiben dadurch als Versatz zum Anker erhalten.

import type * as THREE from "three";

export interface AnkerStand {
  pos: THREE.Vector3;      // Position des Ankers im letzten Bild
  winkel: number;          // sein Winkel um das galaktische Zentrum (rad)
}

/**
 * Verschiebt (und dreht bei 'drehen') Kamera und Blickziel so, dass der Anker relativ zur
 * Kamera an derselben Stelle bleibt.
 *   drehen = false: nur verschieben (Kamera fliegt parallel mit)
 *   drehen = true : zusätzlich um die senkrechte Achse durch 'zentrum' mitdrehen
 *                   -> der Anker steht still im Bild, die Milchstraße dreht sich vorbei
 * 'alt.pos' wird dabei mitgedreht (nur intern benutzt).
 */
export function fuehreNach(ziel: THREE.Vector3, kamera: THREE.Vector3, alt: AnkerStand,
  neuPos: THREE.Vector3, neuWinkel: number, zentrum: THREE.Vector3, drehen: boolean): void {
  if (drehen) {
    const dphi = neuWinkel - alt.winkel;
    const c = Math.cos(dphi), s = Math.sin(dphi);
    const drehe = (v: THREE.Vector3) => {
      const x = v.x - zentrum.x, y = v.y - zentrum.y;
      v.set(zentrum.x + c * x - s * y, zentrum.y + s * x + c * y, v.z);
    };
    drehe(ziel); drehe(kamera); drehe(alt.pos);
  }
  const delta = neuPos.clone().sub(alt.pos);     // was die Drehung nicht erklärt (radiale Schwingung, Höhe)
  ziel.add(delta);
  kamera.add(delta);
}

/** Winkel eines Punktes um das Zentrum (in der Ebene der Milchstraße). */
export function winkelUm(p: THREE.Vector3, zentrum: THREE.Vector3): number {
  return Math.atan2(p.y - zentrum.y, p.x - zentrum.x);
}
