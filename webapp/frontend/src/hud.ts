// Anzeigen über der Karte wie bei einem Messinstrument: Zielpunkt, Abstand, Blickrichtung, Maßstab; dazu Uhr und Epoche in der Kopfleiste.

import type * as THREE from "three";
import { $ } from "./dom";
import { ganz, jahrText, zahl } from "./format";
import { t } from "./i18n";
import type { SternKarte } from "./karte";

function entfernungText(pc: number): string {
  const stellen = (v: number) => (Number.isInteger(Math.round(v * 100) / 100) ? 0 : v >= 10 ? 1 : 2);
  if (pc >= 1000) return `${zahl(pc / 1000, stellen(pc / 1000))} kpc`;
  if (pc >= 1) return `${zahl(pc, pc >= 100 ? 0 : stellen(pc))} pc`;
  return `${ganz(pc * 206265)} ${t("einheit.ae")}`;          // 1 pc = 206 265 Astronomische Einheiten
}
function richtungLB(v: THREE.Vector3): [number, number] {
  const r = v.length() || 1;
  return [((Math.atan2(v.y, v.x) * 180) / Math.PI + 360) % 360, (Math.asin(v.z / r) * 180) / Math.PI];
}

/** Startet die laufende Anzeige. sgra() = Ort von Sgr A* in Kartenkoordinaten. */
export function starteHud(karte: SternKarte, sgra: () => THREE.Vector3): void {
  const hud = {
    ziel: $("#hud-ziel"), abstand: $("#hud-abstand"), l: $("#hud-l"), b: $("#hud-b"),
    balken: $("#hud-massstab-balken"), text: $("#hud-massstab-text"),
  };
  let hudZaehler = 0;
  function hudSchleife(): void {
    requestAnimationFrame(hudSchleife);
    if (++hudZaehler % 6 || document.body.classList.contains("ohne-daten")) return;   // ~10× pro Sekunde reicht
    const ziel = karte.ziel, abstand = karte.kameraAbstand;
    const d = ziel.length();
    const zentrum = sgra();
    if (d < 1e-3) hud.ziel.textContent = t("hud.sonne");
    else if (ziel.distanceTo(zentrum) < 1) hud.ziel.textContent = "SGR A*";
    else { const [l, b] = richtungLB(ziel); hud.ziel.textContent = `l ${zahl(l, 2)}° b ${zahl(b, 2)}° · ${entfernungText(d)}`; }
    hud.abstand.textContent = entfernungText(abstand);
    const [bl, bb] = richtungLB(ziel.clone().sub(karte.kamera.position));
    hud.l.textContent = `${zahl(bl, 1)}°`;
    hud.b.textContent = `${zahl(bb, 1)}°`;
    // Maßstab: wie viele Parsec entspricht ein Pixel in der Zielentfernung?
    const hoehe = $("#buehne").clientHeight || 1;
    const pcProPixel = (2 * abstand * Math.tan(((karte.kamera.fov / 2) * Math.PI) / 180)) / hoehe;
    const roh = pcProPixel * 110;
    const p10 = Math.pow(10, Math.floor(Math.log10(roh)));
    const schoen = [5, 2, 1].map((f) => f * p10).find((v) => v <= roh) ?? p10;
    hud.balken.style.width = `${Math.round(schoen / pcProPixel)}px`;
    hud.text.textContent = entfernungText(schoen);
  }
  requestAnimationFrame(hudSchleife);

  // Uhr (UTC) und Epoche in der Kopfleiste
  setInterval(() => {
    $("#st-utc").textContent = new Date().toISOString().slice(11, 19);
    const jahre = karte.zeitJahre;
    // Jahreszahl ohne Tausenderpunkt (J2017.5 = Bezugszeitpunkt von Gaia DR4); große Zeiträume als Abstand dazu
    $("#st-epoche").textContent = jahre === 0 ? "J2017.5" : Math.abs(jahre) < 1e5 ? `J${Math.round(2017.5 + jahre)}` : `J2017.5 ${jahrText(jahre, true)}`;
  }, 250);
}
