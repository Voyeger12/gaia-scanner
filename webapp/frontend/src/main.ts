// Einstiegspunkt der Oberfläche: verbindet Karte, Paneele, Galaxis und die Bedienung.
//
// Zentrale Idee: eine "Ansicht" = ein Satz Sterne + woher Details kommen.
// Die Galaxis liefert sie für echte Daten (DR4) und Demo gleich; Karte, HR-Diagramm,
// Infotafel, Zeitreise und Auswahl funktionieren für alle Quellen identisch.

import "./style.css";
import * as THREE from "three";
import {
  api, type Kandidat, type KandidatQuelle, type Konfig, type LiveDaten, type Objekt, type Planet,
  galaxisApi, kandidatenApi, type Bahn, Lichtkurve, type Haufensuche, type Mitbeweger, type SternDetails, type SternFeld,
} from "./api";
import { gueteHtml } from "./guete";
import { DETEKTOR_FARBEN, MEHRFACH_FARBE, PLANETEN_FARBE, skalenFarbe, sternFarbe } from "./farben";
import { esc, ganz, jahrText, zahl } from "./format";
import { setzeSprache, sprache, t, uebersetzeSeite } from "./i18n";
import { richteAnmeldungEin } from "./anmeldung";
import { liesKraftfeld } from "./bahnfeld";
import KRAFTFELD_URL from "./tabellen/kraftfeld.bin?url";
import { GalaxisModus } from "./galaxis";
import { punktInVieleck } from "./auswahl";
import { EIGENSCHAFTEN, eigenschaft, farbenFuer, groessenFuer, type Bereich } from "./eigenschaften";
import { Lasso } from "./lasso";
import { auswahlTafel, mitbewegerAbschnitt, type WerkzeugKontext } from "./werkzeuge";
import { bahnAbschnitt } from "./bahnanzeige";
import { lichtkurveAbschnitt } from "./lichtkurve";
import { STATISCH, sterneLaden } from "./statisch";
import { gruppenAbschnitt } from "./gruppenanzeige";
import { HrDiagramm } from "./hr";
import { infoKnopf } from "./info";
import { SternKarte, type KameraAnker } from "./karte";
import { OBJEKT_TITEL, zeigeObjekt, zeigePlanet, zeigeStern } from "./panel";
import { PruefUI } from "./pruefung";

// ------------------------------------------------------------------ Kurzwahl für DOM-Elemente
const $ = <T extends HTMLElement = HTMLElement>(sel: string) => document.querySelector<T>(sel)!;
const $$ = <T extends HTMLElement = HTMLElement>(sel: string) => [...document.querySelectorAll<T>(sel)];

// Reihenfolge = Index der Ringfarbe im Shader
export const DETEKTOR_REIHE = ["infrarot_ueberschuss", "unsichtbare_begleiter", "schnelllaeufer", "hr_sonderlinge"];
const MARKER_MEHRFACH = 4, MARKER_PLANET = 5;
/** Bit im Flag-Byte: Messung unzuverlässig (kein Detektor, wie QUALITAET_BIT auf dem Server). */
export const QUALITAET_BIT = 16;
const DETEKTOR_MASKE = 15;
const FARBE_UNZUVERLAESSIG: [number, number, number] = [0.36, 0.34, 0.33];
const SPEICHER_GESTARTET = "gaia-scanner:gestartet";   // Startbildschirm nur beim ersten Besuch

export interface Ansicht {
  art: "galaxis";
  feld: SternFeld;
  planeten: Planet[];
  radius: number;               // Ausdehnung in pc (für Farbskalen)
  demo: boolean;
  release: string;
  stern: (id: string) => Promise<SternDetails>;
  live: (id: string) => Promise<LiveDaten>;
  kandidatQuelle: KandidatQuelle;   // damit die Prüfliste den Stern auf dem Server findet
  mitbeweger: { standard: { radius_pc: number; max_dv_kms: number }; suche: (id: string, radius: number, dv: number) => Promise<Mitbeweger> };
  bahn: (id: string) => Promise<Bahn>;
  lichtkurve: (id: string) => Promise<Lichtkurve>;
  gruppen: { standard: { radius_pc: number; max_radius_pc: number }; suche: (id: string, radius: number) => Promise<Haufensuche> };
}

export interface AnsichtOptionen {
  kamera: boolean;              // true = Kamera + Raster neu setzen, false = Ansicht behalten (Nachladen)
  zentrum?: THREE.Vector3;
  rasterRadius?: number;
  mitRichtungen?: boolean;
}

// ------------------------------------------------------------------ Zustand
const zustand = {
  konfig: null as Konfig | null,
  ansicht: null as Ansicht | null,
  planetenJeStern: new Map<string, Planet[]>(),
  // RUWE ist standardmäßig AUS: ~8 % aller Sterne sind Doppelsterne -> zu viele Ringe,
  // die seltenen Treffer würden darin untergehen. Lässt sich im Reiter "Ebenen" einschalten.
  ebenen: new Set<string>(["infrarot_ueberschuss", "schnelllaeufer", "hr_sonderlinge", "planeten"]),
  nurMarkierte: false,
  unzuverlaessigAus: false,
  hervorgehoben: null as Set<number> | null,      // HR-Rechteck, Lasso oder Mitbeweger
  farbmodus: "stern",
  groessenmodus: "helligkeit",
  auswahl: -1,
  auswahlToken: 0,
  zeitSpielt: false,
};

uebersetzeSeite();                                   // statische Texte (data-i18n) in der gewählten Sprache
$("#sprache-knopf").addEventListener("click", () => setzeSprache(sprache === "de" ? "en" : "de"));

const karte = new SternKarte($("#karte"));
karte.setzeMarkerFarben([...DETEKTOR_REIHE.map((n) => DETEKTOR_FARBEN[n]), MEHRFACH_FARBE, PLANETEN_FARBE]);
const hr = new HrDiagramm($<HTMLCanvasElement>("#hr"));

// ------------------------------------------------------------------ Meldungen
function meldung(text: string, fehler = false, dauerMs = fehler ? 7000 : 4000): void {
  const div = document.createElement("div");
  div.className = `toast${fehler ? " fehler" : ""}`;
  div.textContent = text;
  $("#toasts").appendChild(div);
  div.addEventListener("click", () => div.remove());       // wegklickbar
  setTimeout(() => div.remove(), dauerMs);
}

// Schieberegler: gefüllten Anteil einfärben (CSS-Variable --p)
function reglerFuellung(el: HTMLInputElement): void {
  const p = ((Number(el.value) - Number(el.min)) / (Number(el.max) - Number(el.min))) * 100;
  el.style.setProperty("--p", `${p}%`);
}
$$<HTMLInputElement>('input[type="range"]').forEach((el) => {
  reglerFuellung(el);
  el.addEventListener("input", () => reglerFuellung(el));
});

// ------------------------------------------------------------------ Reiter
$$("[data-reiter]").forEach((knopf) => knopf.addEventListener("click", () => zeigeReiter(knopf.dataset.reiter!)));
function zeigeReiter(name: string): void {
  $$("[data-reiter]").forEach((k) => k.classList.toggle("aktiv", k.dataset.reiter === name));
  $$("[data-inhalt]").forEach((k) => k.classList.toggle("aktiv", k.dataset.inhalt === name));
}

/**
 * Stelle eines Sterns in der aktuellen Ansicht (über die Gaia-Nummer). Bewusst eine Suche statt
 * einer Nachschlagetabelle: Bei Millionen Sternen würde die Tabelle hunderte MB belegen, die
 * Suche dauert nur Millisekunden und wird nur bei Klicks gebraucht.
 */
function indexVon(id: string): number | undefined {
  const i = zustand.ansicht?.feld.id.indexOf(id) ?? -1;
  return i >= 0 ? i : undefined;
}

// ------------------------------------------------------------------ Ansicht anzeigen
function zeigeAnsicht(a: Ansicht, opt: AnsichtOptionen): void {
  const altId = !opt.kamera && zustand.auswahl >= 0 && zustand.ansicht ? zustand.ansicht.feld.id[zustand.auswahl] : null;
  const herkunftNeu = zustand.ansicht?.demo !== a.demo || zustand.ansicht?.release !== a.release;
  zustand.ansicht = a;
  if (herkunftNeu) pruef.ansichtGewechselt();       // Prüfliste passend zur Datenquelle filtern
  const d = a.feld;
  zustand.planetenJeStern = new Map();
  for (const p of a.planeten) {
    const liste = zustand.planetenJeStern.get(p.stern_id) ?? [];
    liste.push(p);
    zustand.planetenJeStern.set(p.stern_id, liste);
  }
  karte.ladeSterne(d, a.radius, berechneFarben(), groessenFuer(d, zustand.groessenmodus), opt.kamera);
  zustand.hervorgehoben = null;
  karte.zeigeVerbindungen(null);
  karte.zeigeBahn(null);
  $("#hr-reset").classList.add("versteckt");
  aktualisiereMarker();
  hr.setzeDaten(d, (i) => hrFarbe(d.bp_rp[i], d.flags[i]));

  if (opt.kamera) {
    karte.setzeZentrum(opt.zentrum ?? new THREE.Vector3(), opt.rasterRadius ?? a.radius, opt.mitRichtungen ?? true);
    schliessePanel();
    setzeZeit(0);
  } else {
    zustand.auswahl = -1;
    const neu = altId ? indexVon(altId) : undefined;
    if (neu !== undefined) {
      zustand.auswahl = neu;
      karte.waehle(neu);
      hr.setzeAuswahl(neu);
      const ps = zustand.planetenJeStern.get(altId!);
      if (ps?.length) karte.zeigeSystem(neu, ps, sternFarbe(d.bp_rp[neu]));
    }
  }
  $("#willkommen").classList.add("versteckt");
  document.body.classList.remove("ohne-daten");
  $("#hr-karte").classList.remove("versteckt");
  $("#zeitleiste").classList.remove("versteckt");
  $<HTMLInputElement>("#suchfeld").disabled = false;
  let ohneRv = 0;
  for (let i = 0; i < d.anzahl; i++) if (!d.rv_bekannt[i]) ohneRv++;
  zeitHinweisNah = t("zeit.hinweisNah", { p: Math.round((ohneRv / Math.max(1, d.anzahl)) * 100) });
  zeigeZeitHinweis();
  baueEbenen();
}

// ------------------------------------------------------------------ Galaxis
const galaxis = new GalaxisModus({
  karte,
  zeigeAnsicht,
  waehleStern: (i, fliegen, planet) => waehleStern(i, fliegen, planet),
  waehleObjekt: (o, fliegen) => waehleObjekt(o, fliegen),
  indexVon,
  meldung,
  plakette: (html, demo) => setzePlakette(html, demo),
  aktiv: () => true,
});

// Kandidaten-Prüfung (Reiter "Prüfung" + Abschnitt in der Infotafel)
const pruef = new PruefUI({
  herkunft: () => zustand.ansicht ? { demo: zustand.ansicht.demo, release: zustand.ansicht.release } : null,
  irTreffer: () => {
    const a = zustand.ansicht;
    if (!a) return null;
    const ids: string[] = [];
    for (let i = 0; i < a.feld.anzahl; i++) if (a.feld.flags[i] & 1) ids.push(a.feld.id[i]);   // Bit 1 = Infrarot
    return { ids, quelle: a.kandidatQuelle };
  },
  waehleId: (id) => {
    const i = indexVon(id);
    if (i === undefined) return false;
    waehleStern(i, true);
    return true;
  },
  zeigeOrt: (k: Kandidat) => {
    const w = k.werte as Record<string, number>;
    if (typeof w.x === "number") {
      const pos = new THREE.Vector3(w.x, w.y, w.z);
      karte.zeigeOrt(pos, k.name ?? k.source_id);
      karte.fliegeZuPunkt(pos, Math.max(pos.length() * 0.05, 5));
    }
    meldung(t("meldung.kandidatNichtGeladen"));
  },
  meldung,
  detektorTitel: (n) => zustand.konfig?.detektoren[n]?.titel ?? n,
});

function starteGalaxis(): Promise<void> {
  try { localStorage.setItem(SPEICHER_GESTARTET, "1"); } catch { /* privates Fenster */ }
  $("#willkommen").classList.add("versteckt");
  spielen(false);
  schliessePanel();
  zeigeReiter("g-daten");
  karte.zeigeSgrA(true, galaxis.sgraPosition);
  const laden = galaxis.aktivieren();
  aktualisiereExport();
  return laden;
}

function setzePlakette(html: string, demo: boolean, leer = false): void {
  const p = $("#status-plakette");
  p.classList.toggle("leer", leer);
  p.classList.toggle("demo", demo);
  p.innerHTML = html;
}

function aktualisiereExport(): void {
  const exp = $<HTMLAnchorElement>("#export-knopf");
  if (zustand.ansicht) {
    exp.removeAttribute("href");
    exp.onclick = (e) => { e.preventDefault(); galaxis.exportieren(); };
    exp.classList.remove("deaktiviert");
  } else {
    exp.classList.add("deaktiviert");
  }
}

// ------------------------------------------------------------------ Farben & Markierungen
function berechneFarben(): Float32Array {
  const d = zustand.ansicht!.feld;
  const { farben, bereich } = farbenFuer(d, zustand.farbmodus);
  for (let i = 0; i < d.anzahl; i++) if (d.flags[i] & QUALITAET_BIT) farben.set(FARBE_UNZUVERLAESSIG, i * 3);   // grau
  zeigeLegende(bereich);
  return farben;
}

function hrFarbe(bpRp: number, flags: number): string {
  if (flags & QUALITAET_BIT) return "rgb(105,100,96)";
  // RUWE (k = 1) bekommt keine eigene Farbe – zu häufig, würde das Diagramm einfärben
  for (let k = 0; k < DETEKTOR_REIHE.length; k++) {
    if (k !== 1 && flags & (1 << k)) return DETEKTOR_FARBEN[DETEKTOR_REIHE[k]];
  }
  const [r, g, b] = sternFarbe(bpRp);
  return `rgb(${Math.round(r * 220)},${Math.round(g * 220)},${Math.round(b * 235)})`;
}

function zeigeLegende(bereich: Bereich | null): void {
  const el = $("#legende"), e = eigenschaft(zustand.farbmodus);
  if (!e || !bereich) {
    el.innerHTML = `<div class="balken" style="background:linear-gradient(90deg,#9bb0ff,#fff,#ffd27a,#ff8a3c,#ff5a3a)"></div><div class="achse"><span>${t("legende.heiss")}</span><span>${t("legende.kuehl")}</span></div>`;
    return;
  }
  const stops = Array.from({ length: 6 }, (_, i) => { const [r, g, b] = skalenFarbe(i / 5); return `rgb(${r * 255},${g * 255},${b * 255})`; });
  const stellen = Math.abs(bereich.bis) >= 100 ? 0 : 2;
  el.innerHTML = `<div class="balken" style="background:linear-gradient(90deg,${stops.join(",")})"></div>
    <div class="achse"><span>${zahl(bereich.von, stellen)} ${e.einheit}</span><span>${e.log ? t("legende.log") : ""}</span><span>${zahl(bereich.bis, stellen)} ${e.einheit}</span></div>
    <p class="kleingedruckt">${esc(e.titel)} · ${t("legende.unbekannt")}</p>`;
}

/** Ringe (welcher Detektor) und Sichtbarkeit (Filter) für jeden Stern berechnen. */
function aktualisiereMarker(): void {
  const d = zustand.ansicht?.feld;
  if (!d) return;
  const marker = new Float32Array(d.anzahl);
  const sicht = new Float32Array(d.anzahl);
  const aktiveBits = DETEKTOR_REIHE.reduce((s, n, k) => (zustand.ebenen.has(n) ? s | (1 << k) : s), 0);
  for (let i = 0; i < d.anzahl; i++) {
    const f = d.flags[i] & aktiveBits;
    let m = -1;
    if (f) m = (f & (f - 1)) ? MARKER_MEHRFACH : Math.log2(f);   // mehr als ein Bit -> "mehrfach"
    else if (zustand.ebenen.has("planeten") && d.planeten[i] > 0) m = MARKER_PLANET;
    marker[i] = m;
    let s = 1;
    if (zustand.hervorgehoben) s = zustand.hervorgehoben.has(i) ? 1 : 0.1;
    else if (zustand.nurMarkierte) s = m >= 0 ? 1 : 0.1;
    if (zustand.unzuverlaessigAus && d.flags[i] & QUALITAET_BIT) s = 0;
    sicht[i] = s;
  }
  karte.setzeMarker(marker, sicht);
}

// ------------------------------------------------------------------ Erklärungen auf Wunsch (ⓘ)
document.addEventListener("click", (ev) => {
  const knopf = (ev.target as HTMLElement).closest<HTMLElement>(".info-knopf");
  if (!knopf) return;
  ev.preventDefault();
  ev.stopPropagation();                    // vor dem Klick auf die Zeile abfangen – sonst schaltet ⓘ die Ebene um
  const ziel = knopf.dataset.infoZiel ? document.getElementById(knopf.dataset.infoZiel) : null;
  const auf = ziel ? (ziel.hidden = !ziel.hidden, !ziel.hidden) : knopf.closest(".ebene")!.classList.toggle("info-auf");
  knopf.setAttribute("aria-expanded", String(auf));
}, true);

// ------------------------------------------------------------------ Ebenen-Reiter
function baueEbenen(): void {
  const k = zustand.konfig, d = zustand.ansicht?.feld;
  if (!k || !d) return;
  const anzahl = (bit: number) => { let n = 0; for (let i = 0; i < d.anzahl; i++) if (d.flags[i] & bit) n++; return n; };
  const mehrfach = (() => { let n = 0; for (let i = 0; i < d.anzahl; i++) { const f = d.flags[i] & DETEKTOR_MASKE; if (f & (f - 1)) n++; } return n; })();
  const eintraege = [
    ...DETEKTOR_REIHE.map((n, b) => ({ id: n, titel: k.detektoren[n].titel, farbe: DETEKTOR_FARBEN[n], anzahl: anzahl(1 << b), info: k.detektoren[n].natuerlich })),
    { id: "planeten", titel: t("ebenen.planeten"), farbe: PLANETEN_FARBE, anzahl: zustand.planetenJeStern.size, info: t("ebenen.planetenInfo") },
  ];
  $("#ebenen-liste").innerHTML = eintraege.map((e) => `
    <div class="ebene ${zustand.ebenen.has(e.id) ? "" : "aus"}" data-ebene="${e.id}">
      <span class="farbpunkt" style="color:${e.farbe}"></span><span>${esc(e.titel)}</span>
      <span class="anzahl">${ganz(e.anzahl)}</span>${infoKnopf()}
      <label class="schalter"><input type="checkbox" ${zustand.ebenen.has(e.id) ? "checked" : ""}/><span></span></label>
      <div class="ebene-info">${t("ebenen.natuerlichMeist")} ${esc(e.info)}</div>
    </div>`).join("")
    + `<div class="ebene" style="cursor:default"><span class="farbpunkt" style="color:${MEHRFACH_FARBE}"></span><span>${t("ebenen.mehrfach")}</span><span class="anzahl">${ganz(mehrfach)}</span>${infoKnopf()}<span></span>
       <div class="ebene-info">${t("ebenen.mehrfachInfo")}</div></div>`
    + `<div class="ebene" style="cursor:default"><span class="farbpunkt" style="color:#8f8780"></span><span>${t("ebenen.unzuverlaessig")}</span><span class="anzahl">${ganz(anzahl(QUALITAET_BIT))}</span>${infoKnopf()}<span></span>
       <div class="ebene-info">${t("ebenen.unzuverlaessigInfo")}</div></div>`
    + `<div id="ebenen-guete"></div>`;
  galaxisApi.validierung()
    .then((v) => { const el = document.querySelector("#ebenen-guete"); const html = gueteHtml(v, (n) => k.detektoren[n]?.titel ?? n);
      // Messergebnisse eingeklappt: wichtig, aber nichts für den ersten Blick
      if (el && html) el.innerHTML = `<details class="erweitert"><summary>${t("guete.titel")}</summary>${html}</details>`; })
    .catch(() => { /* ohne Messung kein Abschnitt */ });
  $$("[data-ebene]").forEach((el) => el.addEventListener("click", (ev) => {
    ev.preventDefault();
    const id = el.dataset.ebene!;
    if (zustand.ebenen.has(id)) zustand.ebenen.delete(id); else zustand.ebenen.add(id);
    el.classList.toggle("aus", !zustand.ebenen.has(id));
    el.querySelector<HTMLInputElement>("input")!.checked = zustand.ebenen.has(id);
    aktualisiereMarker();
  }));
}

// ------------------------------------------------------------------ Auswahl & Details
function sternTitel(i: number): string {
  const a = zustand.ansicht!;
  const ps = zustand.planetenJeStern.get(a.feld.id[i]);
  return ps?.length ? ps[0].hostname : `Gaia ${a.release.toUpperCase()} ${a.feld.id[i]}`;
}

async function waehleStern(i: number, fliegen: boolean, planetName?: string): Promise<void> {
  const a = zustand.ansicht;
  if (!a || i < 0) { schliessePanel(); return; }
  const d = a.feld;
  zustand.auswahl = i;
  const token = ++zustand.auswahlToken;   // schützt vor "veralteten" Antworten bei schnellem Klicken
  karte.waehle(i);
  hr.setzeAuswahl(i);
  $$(".zeile").forEach((z) => z.classList.toggle("aktiv", z.dataset.id === d.id[i]));

  const planeten = zustand.planetenJeStern.get(d.id[i]) ?? [];
  if (planeten.length) karte.zeigeSystem(i, planeten, sternFarbe(d.bp_rp[i]));
  else karte.versteckeSystem();
  if (fliegen) karte.fliegeZu(i, planeten.length ? karte.systemGroesse * 3 : undefined);

  const panel = oeffnePanel();
  panel.innerHTML = `<div class="kopfbereich"><div class="objekt-art">${t("panel.stern")}</div><div class="objekt-name">${esc(sternTitel(i))}</div><div class="lade-text">${t("panel.ladeDetails")}</div></div>`;

  try {
    const details = await a.stern(d.id[i]);
    if (token !== zustand.auswahlToken) return;
    const setzeLive = zeigeStern(panel, details, sternTitel(i), {
      schliessen: schliessePanel,
      fliegen: () => karte.fliegeZu(i),
      planet: (p) => waehlePlanet(p),
    });
    if (STATISCH) zeigeWerkzeugeNurLokal(panel);
    else zeigeWerkzeuge(panel, d, i, token, a, details.treffer.length > 0);
    if (planetName) {
      const p = planeten.find((x) => x.pl_name.toLowerCase() === planetName.toLowerCase());
      if (p) waehlePlanet(p);
    }
    a.live(d.id[i])
      .then((live) => { if (token === zustand.auswahlToken) setzeLive(live); })
      .catch((e) => { if (token === zustand.auswahlToken) setzeLive(e as Error); });
  } catch (e) {
    if (token === zustand.auswahlToken) panel.innerHTML = `<div class="kopfbereich"><div class="fehlerbox">${esc((e as Error).message)}</div></div>`;
  }
}

/** Online-Demo: Werkzeuge, die auf dem Server rechnen, durch einen Hinweis ersetzen. */
function zeigeWerkzeugeNurLokal(panel: HTMLElement): void {
  ["#p-pruefung", "#p-gruppen", "#p-bahn"].forEach((s) => panel.querySelector(s)?.remove());
  const mb = panel.querySelector<HTMLElement>("#p-mitbeweger");
  if (mb) mb.innerHTML = `<h3>${t("mb.titel")} · ${t("gr.titel")} · ${t("bahn.titel")}</h3><p class="hinweis">${t("statisch.nurLokal")}</p>`;
}

/** Prüfung, Mitbeweger, Gruppensuche und Bahn in der Infotafel einrichten. */
function zeigeWerkzeuge(panel: HTMLElement, d: SternFeld, i: number, token: number, a: Ansicht, hatTreffer: boolean): void {
    pruef.imPanel(panel.querySelector<HTMLElement>("#p-pruefung"), d.id[i], hatTreffer, a.kandidatQuelle);
    const werkzeug: WerkzeugKontext = {
      hebeHervor, meldung,
      verbinde: (mitte, andere) => karte.zeigeVerbindungen({ mitte, andere }),
      waehleStern: (j) => waehleStern(j, true),
      zeigeOrt: (pos, name, abstand) => {
        const v = new THREE.Vector3(...pos); karte.zeigeOrt(v, name); karte.fliegeZuPunkt(v, abstand ?? Math.max(v.length() * 0.05, 3));
      },
    };
    const mb = panel.querySelector<HTMLElement>("#p-mitbeweger");
    if (mb) mitbewegerAbschnitt(mb, d, i, { standard: a.mitbeweger.standard, suche: (r, dv) => a.mitbeweger.suche(d.id[i], r, dv) }, werkzeug);
    const gr = panel.querySelector<HTMLElement>("#p-gruppen");
    if (gr) gruppenAbschnitt(gr, d, {
      standard: a.gruppen.standard, suche: (r) => a.gruppen.suche(d.id[i], r), aktiv: () => token === zustand.auswahlToken,
    }, werkzeug);
    const lk = panel.querySelector<HTMLElement>("#p-lichtkurve");
    if (lk && !a.demo) lichtkurveAbschnitt(lk, () => a.lichtkurve(d.id[i]), () => token === zustand.auswahlToken);
    const bahnEl = panel.querySelector<HTMLElement>("#p-bahn");
    if (bahnEl) bahnAbschnitt(bahnEl, () => a.bahn(d.id[i]), {
      zeige: (punkte) => karte.zeigeBahn(punkte),
      zeigeFaecher: (spuren) => karte.zeigeFaecher(spuren),
      aktiv: () => token === zustand.auswahlToken,
    });
}

function waehlePlanet(p: Planet): void {
  const i = indexVon(p.stern_id);
  if (i === undefined) return;
  if (zustand.auswahl !== i) { waehleStern(i, true, p.pl_name); return; }
  zustand.auswahlToken++;
  karte.hebePlanetHervor(p.pl_name);
  zeigePlanet(oeffnePanel(), p, sternTitel(i), {
    schliessen: schliessePanel,
    fliegen: () => karte.fliegeZu(i),
    planet: waehlePlanet,
    zurueck: () => { karte.hebePlanetHervor(null); waehleStern(i, false); },
  });
}

function waehleObjekt(o: Objekt, fliegen: boolean): void {
  zustand.auswahl = -1;
  zustand.auswahlToken++;
  karte.versteckeSystem();
  karte.waehleObjekt(o);
  hr.setzeAuswahl(-1);
  const pos = new THREE.Vector3(o.x, o.y, o.z);
  const abstand = Math.max(o.distanz_pc * 0.05, 15);
  if (fliegen) karte.fliegeZuPunkt(pos, abstand);
  zeigeObjekt(oeffnePanel(), o, galaxis.r0, { schliessen: schliessePanel, fliegen: () => karte.fliegeZuPunkt(pos, abstand) });
}

function oeffnePanel(): HTMLElement {
  const panel = $("#rechts");
  panel.classList.remove("versteckt");
  document.body.classList.remove("rechts-zu");
  return panel;
}

function schliessePanel(): void {
  pruef.panelGeschlossen();
  zustand.auswahl = -1;
  zustand.auswahlToken++;
  karte.waehle(-1);
  karte.zeigeBahn(null);
  karte.versteckeSystem();
  hr.setzeAuswahl(-1);
  $("#rechts").classList.add("versteckt");
  document.body.classList.add("rechts-zu");
  $$(".zeile").forEach((z) => z.classList.remove("aktiv"));
}

// ------------------------------------------------------------------ Karte: Maus
const tooltip = $("#tooltip");
function zeigeTooltip(html: string, x: number, y: number): void {
  tooltip.innerHTML = html;
  tooltip.classList.remove("versteckt");
  const b = tooltip.offsetWidth, h = tooltip.offsetHeight;
  tooltip.style.left = `${Math.min(x + 16, innerWidth - b - 8)}px`;
  tooltip.style.top = `${Math.min(y + 16, innerHeight - h - 8)}px`;
}

karte.onHover = (i, x, y) => {
  const d = zustand.ansicht?.feld;
  if (i < 0 || !d) { tooltip.classList.add("versteckt"); return; }
  const treffer = DETEKTOR_REIHE.filter((_, k) => d.flags[i] & (1 << k))
    .map((n) => `<span style="color:${DETEKTOR_FARBEN[n]}">● ${esc(zustand.konfig!.detektoren[n].titel)}</span>`).join("<br>");
  const dist = d.dist[i] >= 1000 ? `${zahl(d.dist[i] / 1000, 2)} kpc` : `${zahl(d.dist[i], 1)} pc`;
  zeigeTooltip(`<b>${esc(sternTitel(i))}</b><br>
    <span class="mono">${dist} · M<sub>G</sub> ${zahl(d.abs_g[i], 1)} · BP−RP ${zahl(d.bp_rp[i], 2)}</span>
    ${d.planeten[i] ? `<br><span style="color:${PLANETEN_FARBE}">● ${t(d.planeten[i] > 1 ? "tooltip.planeten" : "tooltip.planet", { n: d.planeten[i] })}</span>` : ""}
    ${treffer ? "<br>" + treffer : ""}`, x, y);
};
karte.onHoverPlanet = (p, x, y) => {
  if (!p) return;
  zeigeTooltip(`<b>${esc(p.pl_name)}</b><br><span class="mono">${zahl(p.pl_orbsmax, 3)} ${t("einheit.ae")} · ${zahl(p.pl_orbper, 1)} ${t("einheit.tage")} · ${zahl(p.pl_rade, 1)} R⊕</span>`, x, y);
};
karte.onHoverObjekt = (o, x, y) => {
  if (!o) return;
  const d = o.distanz_pc >= 1000 ? `${zahl(o.distanz_pc / 1000, 2)} kpc` : `${zahl(o.distanz_pc, 0)} pc`;
  zeigeTooltip(`<b>${esc(o.name)}</b><br><span class="mono">${esc(OBJEKT_TITEL[o.typ] ?? o.typ)} · ${d}</span>`, x, y);
};
karte.onKlick = (t) => {
  if (!t) return;
  if (t.typ === "planet") { waehlePlanet(t.planet); return; }
  if (t.typ === "objekt") { waehleObjekt(t.objekt, false); return; }
  // Sterne mit Planeten: hinfliegen, sonst wäre das (kleine) Planetensystem nicht zu sehen
  const hatPlaneten = (zustand.ansicht?.feld.planeten[t.index] ?? 0) > 0;
  waehleStern(t.index, hatPlaneten);
};
karte.renderer.domElement.addEventListener("dblclick", () => {
  if (zustand.auswahl >= 0) karte.fliegeZu(zustand.auswahl);
});
karte.onInteraktion = () => {
  // Bei der ersten Bewegung durch den Nutzer: Auto-Rotation beenden
  if ($<HTMLInputElement>("#s-rotation").checked) {
    $<HTMLInputElement>("#s-rotation").checked = false;
    karte.setzeAutoRotation(false);
  }
};
karte.onKameraRuhe = () => { galaxis.kameraRuhe(); };
hr.onWaehle = (i) => waehleStern(i, true);
hr.onBereich = (menge) => {
  hebeHervor(menge && menge.size ? menge : null);
  if (menge?.size) meldung(t("meldung.hrBereich", { n: ganz(menge.size) }));
};
/** Eine Gruppe in Karte und HR-Diagramm hervorheben (HR-Rechteck, Lasso, Mitbeweger); null = alles zeigen. */
function hebeHervor(menge: Set<number> | null): void {
  zustand.hervorgehoben = menge;
  if (!menge) karte.zeigeVerbindungen(null);
  $("#hr-reset").classList.toggle("versteckt", !menge);
  hr.setzeHervorhebung(menge);
  aktualisiereMarker();
}
$("#hr-reset").addEventListener("click", () => { hr.bereichLoeschen(); hebeHervor(null); });
$("#hr-klein").addEventListener("click", () => {
  const k = $("#hr-karte").classList.toggle("klein");
  $("#hr-klein").textContent = k ? "+" : "–";
});

// ------------------------------------------------------------------ Darstellung
$<HTMLInputElement>("#s-unzuverlaessig").addEventListener("change", (e) => { zustand.unzuverlaessigAus = (e.target as HTMLInputElement).checked; aktualisiereMarker(); });
$<HTMLInputElement>("#nur-markierte").addEventListener("change", (e) => { zustand.nurMarkierte = (e.target as HTMLInputElement).checked; aktualisiereMarker(); });
$<HTMLSelectElement>("#farbmodus").innerHTML = `<option value="stern">${t("ebenen.sternfarbe")}</option>`
  + EIGENSCHAFTEN.map((e) => `<option value="${e.id}">${esc(e.titel)}</option>`).join("");
$<HTMLSelectElement>("#groessenmodus").innerHTML = `<option value="helligkeit">${t("ebenen.groesseLeuchtkraft")}</option><option value="gleich">${t("ebenen.groesseGleich")}</option>`
  + EIGENSCHAFTEN.filter((e) => e.id !== "leuchtkraft").map((e) => `<option value="${e.id}">${esc(e.titel)}</option>`).join("");
$<HTMLSelectElement>("#farbmodus").addEventListener("change", (e) => {
  zustand.farbmodus = (e.target as HTMLSelectElement).value;
  if (zustand.ansicht) karte.setzeFarben(berechneFarben()); else zeigeLegende(null);
});
$<HTMLSelectElement>("#groessenmodus").addEventListener("change", (e) => {
  zustand.groessenmodus = (e.target as HTMLSelectElement).value;
  if (zustand.ansicht) karte.setzeGroessen(groessenFuer(zustand.ansicht.feld, zustand.groessenmodus));
});
// Fokus-Lupe: zuschaltbar. Ohne sie bleibt der einfache Klick auf einen Stern die Auswahl (wie immer).
let fokusAn = false;
function schalteFokus(an: boolean): void {
  fokusAn = an;
  karte.setzeFokus(an);
  const knopf = $("#fokus-knopf");
  knopf.classList.toggle("aktiv", an);
  knopf.setAttribute("aria-pressed", String(an));
}
$("#fokus-knopf").addEventListener("click", () => schalteFokus(!fokusAn));
/** Adresse, die genau diese Ansicht wiederherstellt (Gegenstück zu ansichtAusAdresse). */
function ansichtsLink(): string {
  const a = zustand.ansicht, s = galaxis.stand;
  const p = new URLSearchParams({ lang: sprache, quelle: s.quelle, zentrum: s.zentrum });
  if (a && zustand.auswahl >= 0) p.set("suche", a.feld.id[zustand.auswahl].toString());
  if (zeitModus !== "nah") p.set("zeitmodus", zeitModus);
  if (karte.zeitJahre) p.set("zeit", String(Math.round(karte.zeitJahre)));
  const reiter = $$("[data-reiter]").find((b) => b.classList.contains("aktiv"))?.dataset.reiter;
  if (reiter && reiter !== "g-daten") p.set("reiter", reiter);
  if (!$<HTMLInputElement>("#s-rotation").checked) p.set("drehen", "0");
  return `${location.origin}${location.pathname}?${p}`;
}
async function kopiereLink(): Promise<void> {
  const url = ansichtsLink();
  try { await navigator.clipboard.writeText(url); meldung(t("werkzeug.linkKopiert")); }
  catch { meldung(t("werkzeug.linkFehler", { url })); }          // ohne Berechtigung für die Zwischenablage
}
$("#link-knopf").addEventListener("click", kopiereLink);
const lasso = new Lasso($("#buehne"), $("#lasso-knopf"), (vieleck) => {
  const a = zustand.ansicht;
  if (!a) return;
  const indizes = karte.sterneIm((x, y) => punktInVieleck(x, y, vieleck));
  if (!indizes.length) { meldung(t("meldung.lassoLeer")); return; }
  schliessePanel();
  hebeHervor(new Set(indizes));
  auswahlTafel(oeffnePanel(), a.feld, indizes, {
    unzuverlaessigBit: QUALITAET_BIT,
    titelVon: (b) => ({ id: DETEKTOR_REIHE[b], titel: zustand.konfig?.detektoren[DETEKTOR_REIHE[b]]?.titel ?? DETEKTOR_REIHE[b] }),
    zurPruefliste: async (ids) => {
      try {
        const r = await kandidatenApi.hinzufuegen(ids, a.kandidatQuelle);
        meldung(t(r.vorhanden ? "meldung.prueflisteNeuVorhanden" : "meldung.prueflisteNeu", { neu: r.neu, vorhanden: r.vorhanden }));
        await pruef.laden();
      } catch (e) { meldung((e as Error).message, true); }
    },
    aufheben: () => { hebeHervor(null); schliessePanel(); },
  });
});
$<HTMLInputElement>("#r-helligkeit").addEventListener("input", (e) => karte.setzeHelligkeit(Number((e.target as HTMLInputElement).value)));
$<HTMLInputElement>("#r-groesse").addEventListener("input", (e) => karte.setzeGroesse(Number((e.target as HTMLInputElement).value)));
$<HTMLInputElement>("#r-leuchten").addEventListener("input", (e) => karte.setzeLeuchten(Number((e.target as HTMLInputElement).value)));
$<HTMLInputElement>("#r-milchstrasse").addEventListener("input", (e) => karte.setzeMilchstrasse(Number((e.target as HTMLInputElement).value)));
$<HTMLInputElement>("#s-raster").addEventListener("change", (e) => karte.setzeRaster((e.target as HTMLInputElement).checked));
$<HTMLInputElement>("#s-rotation").addEventListener("change", (e) => karte.setzeAutoRotation((e.target as HTMLInputElement).checked));
karte.setzeGroesse(1.1);
karte.setzeAutoRotation(true);
zeigeLegende(null);

// ------------------------------------------------------------------ Zeitachse
// Zwei Modi:
//   "nah"      ±300 000 Jahre, jeder Stern geradlinig (genau; Ruhesystem der Sonne)
//   "kosmisch" ±1 Mrd. Jahre, Bahnen um das galaktische Zentrum (numerisch im Potential von McMillan 2017, siehe bahnfeld.ts)
// Beide Regler sind LINEAR: gleiche Strecke = gleiche Zeit. (Früher war der kosmische Regler
// logarithmisch – beim Abspielen sprang der Knopf in der ersten Sekunde auf die halbe Strecke
// und kroch dann; das sah nach "viel zu schnell vorspulen" aus, obwohl die Zeit gleichmäßig lief.)
// Kosmisch: Reglerwert = Millionen Jahre (−1000 … +1000). Kurze Zeiten deckt der Modus "nah" ab.
const ZEIT_MODI = {
  nah: {
    max: 3e5, standard: 1e4,
    tempi: [[2e3, t("zeit.tempoNah", { n: ganz(2000) })], [1e4, t("zeit.tempoNah", { n: ganz(10000) })], [4e4, t("zeit.tempoNah", { n: ganz(40000) })]] as [number, string][],
    skala: [`−${ganz(300000)}`, `−${ganz(150000)}`, "0", `+${ganz(150000)}`, `+${ganz(300000)}`],
    bezug: t("zeit.bezugNah"),
  },
  kosmisch: {
    max: 1e9, standard: 1e7,
    tempi: [[1e6, t("zeit.tempoMio", { n: 1 })], [1e7, t("zeit.tempoMio", { n: 10 })], [5e7, t("zeit.tempoMio", { n: 50 })]] as [number, string][],
    skala: [t("zeit.skalaMrd", { v: "−1" }), t("zeit.skalaMio", { v: "−500" }), "0", t("zeit.skalaMio", { v: "+500" }), t("zeit.skalaMrd", { v: "+1" })],
    bezug: t("zeit.bezugKosmisch"),
  },
};
let zeitModus: "nah" | "kosmisch" = "nah";
const zeitRegler = $<HTMLInputElement>("#zeit");
const JAHRE_PRO_SCHRITT = { nah: 1, kosmisch: 1e6 };   // Regler "kosmisch" zählt in Mio. Jahren

function jahreAusRegler(s: number): number { return s * JAHRE_PRO_SCHRITT[zeitModus]; }
function reglerAusJahre(j: number): number { return j / JAHRE_PRO_SCHRITT[zeitModus]; }

function setzeZeit(jahre: number): void {
  const max = ZEIT_MODI[zeitModus].max;
  jahre = Math.max(-max, Math.min(max, jahre));
  karte.setzeZeit(jahre);
  zeitRegler.value = String(reglerAusJahre(jahre));
  reglerFuellung(zeitRegler);
  $("#zeit-wert").textContent = jahrText(jahre);
}
zeitRegler.addEventListener("input", () => setzeZeit(jahreAusRegler(Number(zeitRegler.value))));

function setzeZeitModus(modus: "nah" | "kosmisch"): void {
  zeitModus = modus;
  const m = ZEIT_MODI[modus];
  karte.setzeZeitModus(modus);
  $$("[data-zeitmodus]").forEach((b) => b.classList.toggle("aktiv", b.dataset.zeitmodus === modus));
  $("#zeitleiste").classList.toggle("kosmisch", modus === "kosmisch");
  if (modus === "nah") { zeitRegler.min = "-300000"; zeitRegler.max = "300000"; zeitRegler.step = "500"; }
  else { zeitRegler.min = "-1000"; zeitRegler.max = "1000"; zeitRegler.step = "1"; }
  $("#zeit-tempo").innerHTML = m.tempi.map(([w, t]) => `<option value="${w}" ${w === m.standard ? "selected" : ""}>${t}</option>`).join("");
  $("#zeit-skala").innerHTML = m.skala.map((s) => `<span>${s}</span>`).join("");
  $("#zeit-bezug").textContent = m.bezug;
  spielen(false);
  setzeZeit(0);
  zeigeZeitHinweis();
}

let zeitHinweisNah = "";
function zeigeZeitHinweis(): void {
  // Kurz in der Leiste, vollständig beim Überfahren bzw. nach Antippen (als Meldung)
  const kosmisch = zeitModus === "kosmisch";
  const el = $("#zeit-hinweis");
  el.textContent = kosmisch ? t("zeit.hinweisKosmischKurz") : zeitHinweisNah;
  el.title = kosmisch ? t("zeit.hinweisKosmisch") : zeitHinweisNah;
}
$("#zeit-hinweis").addEventListener("click", () => { if (zeitModus === "kosmisch") meldung(t("zeit.hinweisKosmisch"), false, 14000); });
$$("[data-zeitmodus]").forEach((b) => b.addEventListener("click", () => setzeZeitModus(b.dataset.zeitmodus as "nah" | "kosmisch")));
setzeZeitModus("nah");
function spielen(an: boolean): void {
  zustand.zeitSpielt = an;
  $("#zeit-play").classList.toggle("spielt", an);
}
$("#zeit-play").addEventListener("click", () => spielen(!zustand.zeitSpielt));
$("#zeit-null").addEventListener("click", () => { spielen(false); setzeZeit(0); });
$<HTMLSelectElement>("#zeit-kamera").addEventListener("change", (e) =>
  karte.setzeKameraAnker((e.target as HTMLSelectElement).value as KameraAnker));
let letzteZeit = performance.now();
function zeitSchleife(t: number): void {
  // höchstens 0,5 s pro Bild: schützt vor Sprüngen (z. B. nach einem Tab-Wechsel), lässt die
  // Zeit aber auch bei langsamen Grafikkarten (unter 10 Bildern/s) im gewählten Tempo laufen
  const dt = Math.min((t - letzteZeit) / 1000, 0.5);
  letzteZeit = t;
  if (zustand.zeitSpielt) {
    const tempo = Number($<HTMLSelectElement>("#zeit-tempo").value);
    const neu = karte.zeitJahre + tempo * dt;
    if (Math.abs(neu) >= ZEIT_MODI[zeitModus].max) spielen(false);
    setzeZeit(neu);
  }
  requestAnimationFrame(zeitSchleife);
}
requestAnimationFrame(zeitSchleife);

// ------------------------------------------------------------------ Suche
$<HTMLInputElement>("#suchfeld").addEventListener("keydown", async (e) => {
  if (e.key !== "Enter" || !zustand.ansicht) return;
  const feld = e.target as HTMLInputElement;
  const text = feld.value.trim();
  if (!text) return;
  feld.disabled = true;
  try {
    await suche(text);
  } finally {
    feld.disabled = false;
    feld.focus();
  }
});

async function suche(text: string): Promise<void> {
  try {
    await galaxis.suche(text);
  } catch (err) {
    meldung((err as Error).message, true);
  }
}

// ------------------------------------------------------------------ Tastatur & Hilfe
const hilfe = $("#hilfe");
$("#hilfe-knopf").addEventListener("click", () => hilfe.classList.remove("versteckt"));
hilfe.addEventListener("click", (e) => {
  if (e.target === hilfe || (e.target as HTMLElement).dataset.schliessen !== undefined) hilfe.classList.add("versteckt");
});
document.addEventListener("keydown", (e) => {
  const imFeld = (e.target as HTMLElement).matches("input:not([type=range]):not([type=checkbox]), select, textarea");
  if (e.key === "Escape") {
    if (!$("#anmeldung").classList.contains("versteckt")) $("#anmeldung").classList.add("versteckt");
    else if (!hilfe.classList.contains("versteckt")) hilfe.classList.add("versteckt");
    else if (lasso.aktiv) lasso.schalte(false);
    else if (fokusAn) schalteFokus(false);
    else if (imFeld) (e.target as HTMLElement).blur();
    else schliessePanel();
    return;
  }
  if (imFeld) return;
  if (e.key === "/") { e.preventDefault(); $<HTMLInputElement>("#suchfeld").focus(); }
  else if (e.key === " " && zustand.ansicht) { e.preventDefault(); spielen(!zustand.zeitSpielt); }
  else if (e.key.toLowerCase() === "r" && zustand.ansicht) galaxis.startansicht();
  else if (e.key.toLowerCase() === "h") hilfe.classList.toggle("versteckt");
  else if (e.key.toLowerCase() === "l" && zustand.ansicht) lasso.schalte(!lasso.aktiv);
  else if (e.key.toLowerCase() === "f" && zustand.ansicht) schalteFokus(!fokusAn);
  else if (e.key.toLowerCase() === "c" && !e.ctrlKey && !e.metaKey && zustand.ansicht) kopiereLink();
});

// ------------------------------------------------------------------ HUD über der Karte
// Zeigt wie ein Messinstrument: Zielpunkt, Abstand, Blickrichtung und einen Maßstab.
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
  const sgra = galaxis.sgraPosition;
  if (d < 1e-3) hud.ziel.textContent = t("hud.sonne");
  else if (ziel.distanceTo(sgra) < 1) hud.ziel.textContent = "SGR A*";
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

// ------------------------------------------------------------------ Online-Demo (ohne Server)
/** Alles ausblenden, was den Python-Server braucht (Klasse "nur-lokal"); kurzer, schließbarer Hinweis in der Karte
 *  und eine dauerhafte Infokarte im Reiter „Daten“. */
const DEMO_HINWEIS_ZU = "gaia-scanner:demo-hinweis-zu";
function richteStatischEin(): void {
  document.body.classList.add("statisch");
  const quelle = "https://github.com/Voyeger12/gaia-scanner#readme";
  sterneLaden().then(({ kopf }) => {
    const stand = kopf.stand as { erstellt_am: string };
    const werte = { n: ganz(kopf.anzahl), datum: new Date(stand.erstellt_am).toLocaleDateString(sprache === "en" ? "en-GB" : "de-DE") };
    const karte = document.createElement("div");
    karte.className = "demo-karte";
    karte.innerHTML = `<b>${esc(t("statisch.titel"))}</b> · ${esc(t("statisch.karte", werte))}
      <a href="${quelle}" target="_blank" rel="noopener">${esc(t("statisch.lokal"))} ↗</a>`;
    $('[data-inhalt="g-daten"]').prepend(karte);
    let zu = false;
    try { zu = localStorage.getItem(DEMO_HINWEIS_ZU) === "1"; } catch { /* privater Modus: Hinweis einfach zeigen */ }
    if (zu) return;
    const hinweis = document.createElement("div");
    hinweis.className = "statisch-hinweis";
    hinweis.setAttribute("role", "status");
    hinweis.innerHTML = `<span><b>${esc(t("statisch.titel"))}</b> · ${esc(t("statisch.hinweis", werte))}</span>
      <button type="button" aria-label="${esc(t("statisch.schliessen"))}" title="${esc(t("statisch.schliessen"))}">×</button>`;
    const weg = (): void => { hinweis.classList.add("weg"); setTimeout(() => hinweis.remove(), 450); };
    hinweis.querySelector("button")!.addEventListener("click", () => {
      try { localStorage.setItem(DEMO_HINWEIS_ZU, "1"); } catch { /* dann erscheint er beim nächsten Besuch wieder */ }
      weg();
    });
    $("#buehne").appendChild(hinweis);
    setTimeout(weg, 9000);
  }).catch((e) => meldung((e as Error).message, true));
}

/** Kraftfeld der Milchstraße laden und die kosmische Zeitachse freischalten; sonst Knopf sperren und den Grund zeigen. */
async function ladeZeitachse(): Promise<void> {
  const knopf = $('[data-zeitmodus="kosmisch"]');
  try {
    const antwort = await fetch(KRAFTFELD_URL);
    if (!antwort.ok) throw new Error(`HTTP ${antwort.status}`);
    const lage = galaxis.sonnenlage;
    if (lage && karte.setzeKraftfeld(liesKraftfeld(await antwort.arrayBuffer()), lage)) return;
    knopf.title = t("zeit.grafikFehlt");
  } catch (e) {
    knopf.title = t("zeit.feldFehlt", { fehler: (e as Error).message });
  }
  knopf.setAttribute("disabled", "");
}

// ------------------------------------------------------------------ Start
$("#w-galaxis").addEventListener("click", () => starteGalaxis());
$("#w-demo").addEventListener("click", () => { galaxis.setzeQuelle("demo"); starteGalaxis(); });
document.body.classList.add("rechts-zu", "modus-galaxis", "ohne-daten");
if (STATISCH) document.body.classList.add("statisch");      // Server-Knöpfe sofort ausblenden, nicht erst nach dem Laden

(async () => {
  try {
    zustand.konfig = await api.konfig();
  } catch (e) {
    meldung(t("meldung.serverWeg", { fehler: (e as Error).message }), true);
    return;
  }
  $("#zitierhinweis").textContent = zustand.konfig.zitierhinweis;
  await galaxis.init(zustand.konfig.detektoren);
  await ladeZeitachse();
  if (STATISCH) {
    richteStatischEin();
  } else {
    // Nach An-/Abmeldung NUR den Status auffrischen – vorher wurde hier die ganze Ansicht
    // neu geladen und die Kamera sprang zurück (Fehler aus der Code-Prüfung).
    richteAnmeldungEin(() => { galaxis.statusAuffrischen(); }, meldung);
    await pruef.init();
  }

  // Teilbare Ansicht über die Adresse, z. B.  ?quelle=demo&zentrum=sgra&suche=Hyades
  const url = new URLSearchParams(location.search);
  if (["modus", "quelle", "zentrum", "suche", "reiter", "zeit", "zeitmodus", "demo"].some((n) => url.has(n))) {
    await ansichtAusAdresse(url);
    return;
  }
  let gestartet: string | null = null;
  try { gestartet = localStorage.getItem(SPEICHER_GESTARTET); } catch { /* egal */ }
  if (gestartet) starteGalaxis();          // Startbildschirm nur beim allerersten Besuch
})();

/**
 * Stellt eine Ansicht aus Adress-Parametern her (für Links und Screenshots).
 *   quelle=dr4|demo   zentrum=sonne|sgra   demo=1 (= quelle=demo)
 *   suche=TEXT   reiter=NAME   zeitmodus=nah|kosmisch   zeit=JAHRE   panel=0 (Infotafel schließen)
 *   (modus=… aus älteren Links wird ignoriert – es gibt nur noch die Galaxis)
 */
async function ansichtAusAdresse(url: URLSearchParams): Promise<void> {
  const quelle = url.get("demo") === "1" ? "demo" : url.get("quelle");
  if (quelle) galaxis.setzeQuelle(quelle as "dr4" | "demo");
  if (url.get("zentrum")) galaxis.setzeZentrum(url.get("zentrum") as "sonne" | "sgra");
  await starteGalaxis();
  if (url.get("zeitmodus") === "kosmisch" || url.get("zeitmodus") === "nah") setzeZeitModus(url.get("zeitmodus") as "nah" | "kosmisch");
  if (url.get("zeit")) setzeZeit(Number(url.get("zeit")));
  if (url.get("suche") && zustand.ansicht) await suche(url.get("suche")!);
  if (url.get("panel") === "0") schliessePanel();
  if (url.get("reiter")) zeigeReiter(url.get("reiter")!);
  if (url.get("drehen") === "0") { $<HTMLInputElement>("#s-rotation").checked = false; karte.setzeAutoRotation(false); }
}
