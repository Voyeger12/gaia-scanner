// Dynamische Helligkeit ("Belichtungsautomatik") für die Sternkarte.
//
// Problem: Sterne werden additiv gezeichnet (Licht addiert sich). Zoomt man in eine dichte
// Gegend, liegen Tausende Punkte übereinander -> alles wird weiß.
// Lösung wie bei einer Kamera: Wir schätzen, wie viel Bildfläche gerade von Sternlicht
// bedeckt ist, und regeln die Helligkeit pro Stern so, dass das Bild nicht "ausbrennt".
// Die Anpassung passiert weich über ~0,5 s – wie ein Auge, das sich an Helligkeit gewöhnt.

import * as THREE from "three";

/** Gleiche Größenformel wie im Stern-Shader (karte.ts), hier auf der CPU. */
export const NAEHE_MAX = 3.0;      // so stark wächst ein Stern beim Heranfliegen höchstens
export const NAEHE_MIN = 0.12;

export interface BelichtungsEingabe {
  pos: Float32Array;        // x,y,z je Stern
  hell: Float32Array;       // Grundgröße je Stern (aHell)
  sicht: Float32Array;      // 0 = versteckt
  marker: Float32Array;     // >= 0: Stern hat einen Detektor-Ring
  anzahl: number;
  kamera: THREE.PerspectiveCamera;
  uRef: number;
  uGroesse: number;
  pixelRatio: number;
  breite: number;           // Bildgröße in CSS-Pixeln
  hoehe: number;
}

/**
 * Schätzt die "Bedeckung" der HELLEN Bildteile: Das Bild wird in ein Raster aus Zellen
 * geteilt; je Zelle: Summe der Leuchtflächen / Zellfläche (1.0 = dort liegt im Schnitt
 * überall ein Stern). Zurück kommt das 90-%-Quantil der Zellen, in denen überhaupt Sterne
 * liegen. Warum nicht der Mittelwert über das ganze Bild? Sterne ballen sich (z. B. in der
 * Scheibe): Der Mittelwert wäre klein, obwohl ein Teil des Bildes längst weiß ist.
 * Für Geschwindigkeit wird nur eine Stichprobe (höchstens 'stichprobe' Sterne) projiziert.
 */
export function schaetzeBedeckung(e: BelichtungsEingabe, stichprobe = 8000, raster = 24): Bedeckung {
  if (!e.anzahl || !e.breite || !e.hoehe) return { sterne: 0, ringe: 0 };
  const rx = raster, ry = Math.max(1, Math.round(raster * e.hoehe / e.breite));
  const zellen = new Float32Array(rx * ry);
  const ringZellen = new Float32Array(rx * ry);
  const schritt = Math.max(1, Math.floor(e.anzahl / stichprobe));
  const ansicht = e.kamera.matrixWorldInverse.elements;
  const proj = e.kamera.projectionMatrix.elements;
  let gezaehlt = 0;
  for (let i = 0; i < e.anzahl; i += schritt) {
    gezaehlt++;
    if (e.sicht[i] <= 0) continue;
    const x = e.pos[i * 3], y = e.pos[i * 3 + 1], z = e.pos[i * 3 + 2];
    // Kamera-Koordinaten (nur z und die Bildposition werden gebraucht)
    const vx = ansicht[0] * x + ansicht[4] * y + ansicht[8] * z + ansicht[12];
    const vy = ansicht[1] * x + ansicht[5] * y + ansicht[9] * z + ansicht[13];
    const vz = ansicht[2] * x + ansicht[6] * y + ansicht[10] * z + ansicht[14];
    const abstand = -vz;
    if (abstand <= 0) continue;                                 // hinter der Kamera
    const sx = (proj[0] * vx) / abstand, sy = (proj[5] * vy) / abstand;
    if (sx < -1 || sx > 1 || sy < -1 || sy > 1) continue;      // außerhalb des Bildes
    const kern = Math.max(e.hell[i] * e.uGroesse * Math.min(Math.max(e.uRef / abstand, NAEHE_MIN), NAEHE_MAX), 1.1);
    const cx = Math.min(rx - 1, Math.floor((sx + 1) / 2 * rx));
    const cy = Math.min(ry - 1, Math.floor((sy + 1) / 2 * ry));
    zellen[cy * rx + cx] += kern * kern;                        // Leuchtfläche ~ Kern² (in Pixeln²)
    if (e.marker[i] >= 0) ringZellen[cy * rx + cx] += RING_FLAECHE;
  }
  if (!gezaehlt) return { sterne: 0, ringe: 0 };
  const faktor = (e.anzahl / gezaehlt) / (e.breite * e.hoehe / (rx * ry));   // hochrechnen, je Zellfläche
  const q80 = (z: Float32Array) => quantil(Array.from(z).filter((v) => v > 0).map((v) => v * faktor).sort((a, b) => a - b), 0.9);
  return { sterne: q80(zellen), ringe: q80(ringZellen) };
}

/**
 * Leuchtfläche eines Detektor-Rings in Pixeln² (Ring mit ~15 px Durchmesser, Linie ~1,4 px):
 * 2π · 0,8 · 7,5 px · 1,4 px ≈ 50 px² – also etwa 40-mal so viel wie ein ferner Stern.
 * Darum brauchen die Ringe eine eigene Belichtung, sonst werden dichte Gegenden weiß.
 */
export const RING_FLAECHE = 50;

export interface Bedeckung { sterne: number; ringe: number }

/** q-Quantil einer aufsteigend sortierten Liste (0 bei leerer Liste). */
export function quantil(sortiert: number[], q: number): number {
  if (!sortiert.length) return 0;
  return sortiert[Math.min(sortiert.length - 1, Math.floor(sortiert.length * q))];
}

/**
 * Ziel-Helligkeit pro Stern aus der Bedeckung. Unterhalb von 'ziel' bleibt alles bei 1
 * (wenige Sterne: volle Helligkeit), darüber wird proportional abgedunkelt.
 */
export function zielHelligkeit(bedeckung: number, ziel = 0.5, minimum = 0.03): number {
  if (bedeckung <= ziel) return 1;
  return Math.max(minimum, ziel / bedeckung);
}

/**
 * Ringe werden nie ganz ausgeblendet (Mindestwert), sonst wären Auffälligkeiten in dichten
 * Gegenden unsichtbar – sie sollen dort nur nicht mehr das Bild überstrahlen.
 */
export function zielRingHelligkeit(ringBedeckung: number): number {
  return zielHelligkeit(ringBedeckung, 0.6, 0.12);
}

/** Weiche Annäherung an den Zielwert (dt in Sekunden, 'traegheit' = Zeitkonstante). */
export function naehere(aktuell: number, ziel: number, dt: number, traegheit = 0.35): number {
  const k = 1 - Math.exp(-dt / traegheit);
  return aktuell + (ziel - aktuell) * k;
}
