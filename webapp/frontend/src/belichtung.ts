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
  /** Position zur aktuellen Animationszeit (Zeitreise). Ohne Angabe gelten die heutigen Positionen. */
  ort?: (i: number, ziel: THREE.Vector3) => THREE.Vector3;
}

/**
 * Schätzt die "Bedeckung" der HELLEN Bildteile: Das Bild wird in ein Raster aus Zellen
 * geteilt; je Zelle: Summe der Leuchtflächen / Zellfläche (1.0 = dort liegt im Schnitt
 * überall ein Stern). Zurück kommt das 97-%-Quantil der Zellen, in denen überhaupt Sterne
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
  const jetzt = new THREE.Vector3();
  for (let i = 0; i < e.anzahl; i += schritt) {
    gezaehlt++;
    if (e.sicht[i] <= 0) continue;
    // Bei der Zeitreise zählen die Positionen von "jetzt": Verteilen sich die Sterne, wird wieder heller
    if (e.ort) e.ort(i, jetzt);
    else jetzt.set(e.pos[i * 3], e.pos[i * 3 + 1], e.pos[i * 3 + 2]);
    const x = jetzt.x, y = jetzt.y, z = jetzt.z;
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
  // die dichtesten Stellen bestimmen die Belichtung
  const q = (z: Float32Array) => quantil(Array.from(z).filter((v) => v > 0).map((v) => v * faktor).sort((a, b) => a - b), 0.97);
  return { sterne: q(zellen), ringe: q(ringZellen) };
}

export interface Bedeckung { sterne: number; ringe: number }

/** Linienfläche eines Detektor-Rings in voller Größe (15 px Durchmesser, ~1,4 px Linie): 2π·6·1,4 ≈ 50 px². */
export const RING_FLAECHE = 50;

/**
 * Ringe sind Markierungen (normale Transparenz, kein Licht) – sie werden nicht weiß, können aber
 * dichte Gegenden zudecken. Darum dort kleiner und durchsichtiger, beim Hineinzoomen wieder voll.
 * Ergebnis: Mindestgröße in Pixeln (7–15) und Deckkraft (0,25–0,9).
 */
export function ringDarstellung(ringBedeckung: number): { pixel: number; deckkraft: number } {
  if (ringBedeckung <= 0.3) return { pixel: 15, deckkraft: 0.9 };
  const f = 0.3 / ringBedeckung;                               // < 1: zu viele Ringe auf der Fläche
  // Untergrenzen: Bei 1,4 Mio. Sternen verschwanden Ringe mit 7 px / 25 % Deckkraft im Sternnebel
  // (Rückmeldung 03.12.2026) – lieber etwas Überdeckung als unsichtbare Markierungen.
  return { pixel: Math.max(RING_MIN_PIXEL, 15 * Math.sqrt(f)), deckkraft: Math.max(RING_MIN_DECKKRAFT, 0.9 * f) };
}
export const RING_MIN_PIXEL = 9;
export const RING_MIN_DECKKRAFT = 0.55;


/** q-Quantil einer aufsteigend sortierten Liste (0 bei leerer Liste). */
export function quantil(sortiert: number[], q: number): number {
  if (!sortiert.length) return 0;
  return sortiert[Math.min(sortiert.length - 1, Math.floor(sortiert.length * q))];
}

/**
 * So dunkel darf ein Stern höchstens werden, damit er EINZELN sichtbar bleibt. Dichte Stellen
 * werden nicht über die Sterne, sondern nachträglich über stauche() gebändigt.
 */
export const MIN_HELLIGKEIT = 0.3;

/** Verdichtungs-Kurve für helle Bildstellen (gleiche Zahlen wie der Shader in karte.ts). */
export const STAUCHUNG = { knie: 0.4, grenze: 0.92, weite: 3.0 };

/**
 * Helligkeit eines Bildpunkts stauchen: bis 'knie' unverändert (einzelne Sterne bleiben, wie sie
 * sind), darüber sanft gegen 'grenze' – hundert übereinanderliegende Sterne werden hell, aber
 * nie reinweiß, und dichtere Stellen bleiben heller als weniger dichte.
 */
export function stauche(l: number, k = STAUCHUNG): number {
  if (l <= k.knie) return l;
  return k.knie + (k.grenze - k.knie) * (1 - Math.exp(-(l - k.knie) / k.weite));
}

/**
 * Ziel-Helligkeit pro Stern aus der Bedeckung. Unterhalb von 'ziel' bleibt alles bei 1
 * (wenige Sterne: volle Helligkeit), darüber wird proportional abgedunkelt.
 */
export function zielHelligkeit(bedeckung: number, ziel = 0.5, minimum = MIN_HELLIGKEIT): number {
  if (bedeckung <= ziel) return 1;
  return Math.max(dichteMinimum(bedeckung, minimum), ziel / bedeckung);
}

/**
 * Untergrenze der Helligkeit je nach Dichte. Bis zu einer Bedeckung von 2 gilt 'minimum' (einzelne Sterne
 * bleiben sichtbar). Noch dichter – z. B. die Sonnenumgebung mit 1,4 Mio. Sternen aus der Ferne – liegen
 * ohnehin Hunderte Sterne auf jedem Bildpunkt: Dann darf jeder einzelne dunkler werden (bis 0,06), sonst
 * verschwimmt alles zu einem gleichmäßigen Nebel ohne Struktur.
 */
export function dichteMinimum(bedeckung: number, minimum = MIN_HELLIGKEIT): number {
  return bedeckung <= 2 ? minimum : Math.max(0.06, minimum * Math.sqrt(2 / bedeckung));
}

/** Stärke des Leucht-Effekts (Bloom): in dichten Ansichten schwächer, sonst überstrahlt er alles. */
export function bloomStaerke(bedeckung: number, voll = 0.6): number {
  return bedeckung <= 1 ? voll : Math.max(0.15, voll / Math.sqrt(bedeckung));
}

/** Belichtungskorrektur des Nutzers auf den Automatik-Wert anwenden (nie über volle Helligkeit). */
export function korrigiere(automatik: number, faktor: number): number {
  return Math.min(1, automatik * faktor);
}

/**
 * Mindestgröße eines Sterns in Pixeln: Sind nur wenige im Bild (Nahansicht), werden sie größer
 * gezeichnet, damit man sie sieht; in dichten Ansichten bleiben sie klein.
 */
export function mindestGroesse(bedeckung: number): number {
  const dicht = Math.min(1, Math.max(0, (bedeckung - 0.03) / 0.47));       // 0 = leer, 1 = dicht
  return 2.6 - 1.5 * dicht;
}

/** So viele Sterne hebt der Fokus unter der Maus höchstens hervor. */
export const FOKUS_STERNE = 120;

/**
 * Geschätzte Zahl der Sterne im Kreis um die Maus (CSS-Pixel), hochgerechnet aus einer Stichprobe.
 */
export function sterneImKreis(e: BelichtungsEingabe, mx: number, my: number, radius: number, stichprobe = 12_000): number {
  if (!e.anzahl || !e.breite || !e.hoehe) return 0;
  const schritt = Math.max(1, Math.floor(e.anzahl / stichprobe));
  const ansicht = e.kamera.matrixWorldInverse.elements, proj = e.kamera.projectionMatrix.elements;
  const jetzt = new THREE.Vector3();
  let gezaehlt = 0, drin = 0;
  for (let i = 0; i < e.anzahl; i += schritt) {
    gezaehlt++;
    if (e.sicht[i] < 0.5) continue;
    if (e.ort) e.ort(i, jetzt);
    else jetzt.set(e.pos[i * 3], e.pos[i * 3 + 1], e.pos[i * 3 + 2]);
    const { x, y, z } = jetzt;
    const abstand = -(ansicht[2] * x + ansicht[6] * y + ansicht[10] * z + ansicht[14]);
    if (abstand <= 0) continue;
    const sx = (proj[0] * (ansicht[0] * x + ansicht[4] * y + ansicht[8] * z + ansicht[12])) / abstand;
    const sy = (proj[5] * (ansicht[1] * x + ansicht[5] * y + ansicht[9] * z + ansicht[13])) / abstand;
    if (Math.hypot((sx + 1) / 2 * e.breite - mx, (1 - sy) / 2 * e.hoehe - my) <= radius) drin++;
  }
  return drin * (e.anzahl / gezaehlt);
}

/** Welcher Anteil der Sterne im Fokus wird hervorgehoben? Wenige: alle; dichtes Feld: eine Auswahl. */
export function fokusAnteil(imKreis: number): number {
  return imKreis <= FOKUS_STERNE ? 1 : FOKUS_STERNE / imKreis;
}

/** Weiche Annäherung an den Zielwert (dt in Sekunden, 'traegheit' = Zeitkonstante). */
export function naehere(aktuell: number, ziel: number, dt: number, traegheit = 0.35): number {
  const k = 1 - Math.exp(-dt / traegheit);
  return aktuell + (ziel - aktuell) * k;
}
