// Einstiegspunkt der Oberfläche: verbindet Karte, Paneele, beide Modi und die Bedienung.
//
// Zentrale Idee: eine "Ansicht" = ein Satz Sterne + woher Details kommen.
// Der Nachbarschafts-Scan und die Galaxis liefern je eine Ansicht; Karte, HR-Diagramm,
// Infotafel, Zeitreise und Auswahl funktionieren für beide gleich.

import "./style.css";
import * as THREE from "three";
import {
  api, ausScan, type Kandidat, type KandidatQuelle, type Konfig, type KandidatenListe, type LiveDaten, type Objekt, type Planet,
  type ScanParameter, type ScanStatus, type SternDetails, type SternFeld,
} from "./api";
import { DETEKTOR_FARBEN, MEHRFACH_FARBE, PLANETEN_FARBE, skalenFarbe, sternFarbe } from "./farben";
import { esc, ganz, jahrText, LICHTJAHRE_PRO_PC, zahl } from "./format";
import { richteAnmeldungEin } from "./anmeldung";
import { GalaxisModus } from "./galaxis";
import { HrDiagramm } from "./hr";
import { SternKarte } from "./karte";
import { OBJEKT_TITEL, schoenerName, zeigeObjekt, zeigePlanet, zeigeStern } from "./panel";
import { PruefUI } from "./pruefung";

// ------------------------------------------------------------------ Kurzwahl für DOM-Elemente
const $ = <T extends HTMLElement = HTMLElement>(sel: string) => document.querySelector<T>(sel)!;
const $$ = <T extends HTMLElement = HTMLElement>(sel: string) => [...document.querySelectorAll<T>(sel)];

// Reihenfolge = Index der Ringfarbe im Shader
export const DETEKTOR_REIHE = ["infrarot_ueberschuss", "unsichtbare_begleiter", "schnelllaeufer", "hr_sonderlinge"];
const MARKER_MEHRFACH = 4, MARKER_PLANET = 5;
const SPEICHER_SCAN = "gaia-scanner:letzter-scan";
const SPEICHER_MODUS = "gaia-scanner:modus";

export interface Ansicht {
  art: "scan" | "galaxis";
  feld: SternFeld;
  planeten: Planet[];
  radius: number;               // Ausdehnung in pc (für Farbskalen)
  demo: boolean;
  release: string;
  stern: (id: string) => Promise<SternDetails>;
  live: (id: string) => Promise<LiveDaten>;
  kandidatQuelle: KandidatQuelle;   // damit die Prüfliste den Stern auf dem Server findet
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
  modus: "scan" as "scan" | "galaxis",
  release: "dr3",
  ansicht: null as Ansicht | null,
  scanAnsicht: null as Ansicht | null,          // gemerkt beim Moduswechsel
  scan: null as ScanStatus | null,
  kandidaten: {} as Record<string, KandidatenListe>,
  idZuIndex: new Map<string, number>(),
  planetenJeStern: new Map<string, Planet[]>(),
  // RUWE ist standardmäßig AUS: ~8 % aller Sterne sind Doppelsterne -> zu viele Ringe,
  // die seltenen Treffer würden darin untergehen. Lässt sich im Reiter "Ebenen" einschalten.
  ebenen: new Set<string>(["infrarot_ueberschuss", "schnelllaeufer", "hr_sonderlinge", "planeten"]),
  nurMarkierte: false,
  hrBereich: null as Set<number> | null,
  farbmodus: "stern",
  auswahl: -1,
  auswahlToken: 0,
  zeitSpielt: false,
};

const karte = new SternKarte($("#karte"));
karte.setzeMarkerFarben([...DETEKTOR_REIHE.map((n) => DETEKTOR_FARBEN[n]), MEHRFACH_FARBE, PLANETEN_FARBE]);
const hr = new HrDiagramm($<HTMLCanvasElement>("#hr"));

// ------------------------------------------------------------------ Meldungen
function meldung(text: string, fehler = false): void {
  const div = document.createElement("div");
  div.className = `toast${fehler ? " fehler" : ""}`;
  div.textContent = text;
  $("#toasts").appendChild(div);
  setTimeout(() => div.remove(), fehler ? 7000 : 4000);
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

// ------------------------------------------------------------------ Ansicht anzeigen (beide Modi)
function zeigeAnsicht(a: Ansicht, opt: AnsichtOptionen): void {
  const altId = !opt.kamera && zustand.auswahl >= 0 && zustand.ansicht ? zustand.ansicht.feld.id[zustand.auswahl] : null;
  const herkunftNeu = zustand.ansicht?.demo !== a.demo || zustand.ansicht?.release !== a.release;
  zustand.ansicht = a;
  if (herkunftNeu) pruef.ansichtGewechselt();       // Prüfliste passend zur Datenquelle filtern
  const d = a.feld;
  zustand.idZuIndex = new Map(d.id.map((id, i) => [id, i]));
  zustand.planetenJeStern = new Map();
  for (const p of a.planeten) {
    const liste = zustand.planetenJeStern.get(p.stern_id) ?? [];
    liste.push(p);
    zustand.planetenJeStern.set(p.stern_id, liste);
  }
  // Größe aus der absoluten Helligkeit: hellere Sterne größer (Leuchtkraft^~0.3)
  const hell = new Float32Array(d.anzahl);
  for (let i = 0; i < d.anzahl; i++) {
    const m = d.abs_g[i];
    hell[i] = Number.isFinite(m) ? Math.min(6, Math.max(0.7, Math.pow(10, -0.12 * (m - 10)))) : 1;
  }
  karte.ladeSterne(d, a.radius, berechneFarben(), hell, opt.kamera);
  zustand.hrBereich = null;
  $("#hr-reset").classList.add("versteckt");
  aktualisiereMarker();
  hr.setzeDaten(d, Array.from(d.bp_rp, (f, i) => hrFarbe(f, d.flags[i])));

  if (opt.kamera) {
    karte.setzeZentrum(opt.zentrum ?? new THREE.Vector3(), opt.rasterRadius ?? a.radius, opt.mitRichtungen ?? true);
    schliessePanel();
    setzeZeit(0);
  } else {
    zustand.auswahl = -1;
    const neu = altId ? zustand.idZuIndex.get(altId) : undefined;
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
  zeitHinweisNah = `${Math.round((ohneRv / Math.max(1, d.anzahl)) * 100)} % der Sterne ohne gemessene Radialgeschwindigkeit – bei ihnen ist nur die Querbewegung enthalten.`;
  zeigeZeitHinweis();
  baueEbenen();
}

// ------------------------------------------------------------------ Modus wechseln
const galaxis = new GalaxisModus({
  karte,
  zeigeAnsicht,
  waehleStern: (i, fliegen, planet) => waehleStern(i, fliegen, planet),
  waehleObjekt: (o, fliegen) => waehleObjekt(o, fliegen),
  indexVon: (id) => zustand.idZuIndex.get(id),
  meldung,
  plakette: (html, demo) => setzePlakette(html, demo),
  aktiv: () => zustand.modus === "galaxis",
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
    const i = zustand.idZuIndex.get(id);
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
    meldung("Dieser Kandidat ist in der aktuellen Ansicht nicht geladen (anderer Scan oder Katalog) – zeige seine Position.");
  },
  meldung,
  detektorTitel: (n) => zustand.konfig?.detektoren[n]?.titel ?? n,
});

function wechsleModus(modus: "scan" | "galaxis"): Promise<void> | void {
  if (zustand.modus === "scan" && zustand.ansicht?.art === "scan") zustand.scanAnsicht = zustand.ansicht;
  zustand.modus = modus;
  try { localStorage.setItem(SPEICHER_MODUS, modus); } catch { /* egal */ }
  document.body.classList.toggle("modus-galaxis", modus === "galaxis");
  document.body.classList.toggle("modus-scan", modus === "scan");
  $$("[data-modus]").forEach((b) => b.classList.toggle("aktiv", b.dataset.modus === modus));
  spielen(false);
  schliessePanel();
  if (modus === "galaxis") {
    zeigeReiter("g-daten");
    karte.zeigeSgrA(true, galaxis.sgraPosition);
    const laden = galaxis.aktivieren();
    aktualisiereExport();
    return laden;
  } else {
    zeigeReiter("scan");
    karte.zeigeSgrA(false);
    karte.zeigeModell(false);
    karte.entferneObjekte();
    karte.zeigeOrt(null);
    if (zustand.scanAnsicht && zustand.scan) {
      zeigeAnsicht(zustand.scanAnsicht, { kamera: true, rasterRadius: zustand.scanAnsicht.radius });
      zeigeScanPlakette(zustand.scan);
    } else {
      setzePlakette("kein Scan geladen – links „Scan starten“", false, true);
      document.body.classList.add("ohne-daten");
      zustand.ansicht = null;
      pruef.ansichtGewechselt();
      $("#hr-karte").classList.add("versteckt");
      $("#zeitleiste").classList.add("versteckt");
    }
  }
  aktualisiereExport();
}
$$("[data-modus]").forEach((b) => b.addEventListener("click", () => {
  $("#willkommen").classList.add("versteckt");
  wechsleModus(b.dataset.modus as "scan" | "galaxis");
}));

function setzePlakette(html: string, demo: boolean, leer = false): void {
  const p = $("#scan-plakette");
  p.classList.toggle("leer", leer);
  p.classList.toggle("demo", demo);
  p.innerHTML = html;
}

function aktualisiereExport(): void {
  const exp = $<HTMLAnchorElement>("#export-knopf");
  if (zustand.modus === "scan" && zustand.scan && zustand.ansicht?.art === "scan") {
    exp.href = api.exportUrl(zustand.scan.id);
    exp.onclick = null;
    exp.classList.remove("deaktiviert");
  } else if (zustand.modus === "galaxis" && zustand.ansicht?.art === "galaxis") {
    exp.removeAttribute("href");
    exp.onclick = (e) => { e.preventDefault(); galaxis.exportieren(); };
    exp.classList.remove("deaktiviert");
  } else {
    exp.classList.add("deaktiviert");
  }
}

// ------------------------------------------------------------------ Scan-Formular
function radiusInfo(): void {
  const r = Number($<HTMLInputElement>("#radius").value);
  $("#radius-wert").textContent = `${r} pc`;
  // Grobe Schätzung: ~0,08 gut gemessene Sterne pro Kubik-Parsec in der Sonnenumgebung
  const schaetzung = 0.08 * (4 / 3) * Math.PI * r ** 3;
  $("#radius-info").innerHTML = `≈ ${ganz(r * LICHTJAHRE_PRO_PC)} Lichtjahre · ca. ${ganz(Math.round(schaetzung / 1000) * 1000 || schaetzung)} Sterne`
    + (r > 100 ? `<br><span style="color:var(--gelb)">Großer Radius: Download und Darstellung können langsam werden.</span>` : "");
}

function formularWerte(demo: boolean): ScanParameter {
  const n = (id: string) => Number($<HTMLInputElement>(id).value);
  return {
    release: zustand.release, demo,
    radius_pc: n("#radius"), min_parallaxe_snr: n("#p-snr"), ir_sigma: n("#p-ir"),
    ruwe_schwelle: n("#p-ruwe"), halo_kms: n("#p-halo"), hr_sigma: n("#p-hr"),
    neu_laden: $<HTMLInputElement>("#p-neu").checked,
  };
}

function baueFormular(k: Konfig): void {
  const s = k.standard;
  const radius = $<HTMLInputElement>("#radius");
  radius.max = String(k.max_radius_pc);
  radius.value = String(s.radius_pc);
  reglerFuellung(radius);
  radius.addEventListener("input", radiusInfo);
  radiusInfo();
  $<HTMLInputElement>("#p-snr").value = String(s.min_parallaxe_snr);
  $<HTMLInputElement>("#p-ir").value = String(s.ir_sigma);
  $<HTMLInputElement>("#p-ruwe").value = String(s.ruwe_schwelle);
  $<HTMLInputElement>("#p-halo").value = String(s.halo_kms);
  $<HTMLInputElement>("#p-hr").value = String(s.hr_sigma);

  const beschreibung: Record<string, string> = { dr3: "2022 · 1,8 Mrd.", dr4: "2026 · neu!" };
  $("#release-wahl").innerHTML = k.releases.map((r) =>
    `<button data-release="${r}" class="${r === zustand.release ? "aktiv" : ""}">${r.toUpperCase()}<small>${beschreibung[r] ?? ""}</small></button>`).join("");
  $$("[data-release]").forEach((b) => b.addEventListener("click", () => {
    zustand.release = b.dataset.release!;
    $$("[data-release]").forEach((x) => x.classList.toggle("aktiv", x === b));
  }));
  $("#w-echt-info").textContent = `Anomalie-Suche · ${s.radius_pc} pc`;
  $("#zitierhinweis").textContent = k.zitierhinweis;
}

// ------------------------------------------------------------------ Scan-Ablauf
let abfrageTimer = 0;

async function starteScan(demo: boolean): Promise<void> {
  $("#willkommen").classList.add("versteckt");
  if (zustand.modus !== "scan") wechsleModus("scan");
  zeigeReiter("scan");
  setzeLaeuft(true);
  $("#scan-fehler").classList.add("versteckt");
  $("#schritte").innerHTML = "";
  try {
    const status = await api.starte(formularWerte(demo));
    verfolgeScan(status.id);
  } catch (e) {
    setzeLaeuft(false);
    zeigeFehler((e as Error).message);
  }
}

function verfolgeScan(id: string): void {
  clearTimeout(abfrageTimer);
  const schritt = async () => {
    let s: ScanStatus;
    try { s = await api.status(id); } catch (e) {
      setzeLaeuft(false); zeigeFehler((e as Error).message); return;
    }
    zeigeSchritte(s);
    if (s.status === "fertig") { await ladeScan(s); setzeLaeuft(false); return; }
    if (s.status === "fehler") { setzeLaeuft(false); zeigeFehler(s.fehler ?? "Unbekannter Fehler"); return; }
    abfrageTimer = window.setTimeout(schritt, 700);
  };
  schritt();
}

function setzeLaeuft(an: boolean): void {
  $<HTMLButtonElement>("#scan-start").disabled = an;
  $<HTMLButtonElement>("#demo-start").disabled = an;
  $("#fortschritt-balken").classList.toggle("an", an);
}

function zeigeSchritte(s: ScanStatus): void {
  const fertig = s.status === "fertig", fehler = s.status === "fehler";
  $("#schritte").innerHTML = s.schritte.map((x, i) => {
    const letzter = i === s.schritte.length - 1;
    const klasse = letzter ? (fehler ? "fehler" : fertig ? "fertig" : "laeuft") : "";
    return `<div class="schritt ${klasse}"><span class="symbol"></span><span>${esc(x.text)}</span><span class="zeit">${esc(x.zeit)}</span></div>`;
  }).join("");
}

function zeigeFehler(text: string): void {
  const box = $("#scan-fehler");
  box.textContent = text;
  box.classList.remove("versteckt");
  meldung("Scan fehlgeschlagen – Details in der Seitenleiste.", true);
}

async function ladeScan(s: ScanStatus): Promise<void> {
  const [sterne, planeten, kandidaten] = await Promise.all([api.sterne(s.id), api.planeten(s.id), api.kandidaten(s.id)]);
  zustand.scan = s; zustand.kandidaten = kandidaten;
  try { localStorage.setItem(SPEICHER_SCAN, s.id); } catch { /* privates Fenster */ }
  const ansicht: Ansicht = {
    art: "scan", feld: ausScan(sterne), planeten, radius: s.parameter.radius_pc,
    demo: s.parameter.demo, release: s.parameter.release,
    stern: (id) => api.stern(s.id, id), live: (id) => api.live(s.id, id),
    kandidatQuelle: { quelle: "scan", scan_id: s.id },
  };
  zustand.scanAnsicht = ansicht;
  if (zustand.modus !== "scan") return;               // Nutzer ist inzwischen in der Galaxis
  zeigeAnsicht(ansicht, { kamera: true, rasterRadius: s.parameter.radius_pc, mitRichtungen: true });
  zeigeScanPlakette(s);
  zeigeScanInfo(s);
  baueKandidatenAuswahl();
  aktualisiereExport();
  meldung(`${ganz(sterne.anzahl)} Sterne geladen${s.parameter.demo ? " (DEMO)" : ""}.`);
}

function zeigeScanPlakette(s: ScanStatus): void {
  setzePlakette(s.parameter.demo
    ? `<span class="punkt" style="background:var(--gelb);box-shadow:0 0 8px var(--gelb)"></span>DEMO · künstliche Daten · <b>${ganz(s.anzahl_sterne)}</b> Sterne`
    : `<span class="punkt"></span>${esc(s.parameter.release.toUpperCase())} · ${esc(s.parameter.radius_pc)} pc · <b>${ganz(s.anzahl_sterne)}</b> Sterne · <b>${ganz(s.anzahl_planeten)}</b> Planeten`,
  s.parameter.demo);
}

function zeigeScanInfo(s: ScanStatus): void {
  const m = s.meta;
  const el = $("#scan-info");
  el.classList.remove("versteckt");
  el.innerHTML = `<dl>
      <dt>Quelle</dt><dd>${esc(m.gaia_tabelle ?? "–")}</dd>
      <dt>Abgefragt</dt><dd>${esc(m.abgefragt_am ? new Date(m.abgefragt_am).toLocaleString("de-DE") : "–")}</dd>
      <dt>Aus Cache</dt><dd>${m.demo ? "–" : m.aus_cache ? "ja" : "nein"}</dd>
      <dt>Sterne</dt><dd>${ganz(s.anzahl_sterne)}</dd>
      <dt>Mehrfach auffällig</dt><dd>${ganz(s.mehrfach)}</dd>
    </dl>
    ${m.adql ? `<details class="erweitert" style="margin-top:12px"><summary>ADQL-Abfrage (reproduzierbar)</summary><pre>${esc(m.adql)}</pre></details>` : ""}`;
}

// ------------------------------------------------------------------ Farben & Markierungen
function berechneFarben(): Float32Array {
  const d = zustand.ansicht!.feld;
  const f = new Float32Array(d.anzahl * 3);
  const radius = zustand.ansicht!.radius;
  for (let i = 0; i < d.anzahl; i++) {
    let rgb: [number, number, number];
    switch (zustand.farbmodus) {
      case "entfernung": rgb = skalenFarbe(Math.log10(1 + d.dist[i]) / Math.log10(1 + radius)); break;
      case "tempo": {
        const v = Math.hypot(d.vx[i] || 0, d.vy[i] || 0, d.vz[i] || 0);
        rgb = skalenFarbe(Math.log10(1 + v) / Math.log10(1 + 250));
        break;
      }
      case "ruwe": rgb = skalenFarbe(((Number.isFinite(d.ruwe[i]) ? d.ruwe[i] : 1) - 0.8) / 2.2); break;
      default: rgb = sternFarbe(d.bp_rp[i]);
    }
    f.set(rgb, i * 3);
  }
  return f;
}

function hrFarbe(bpRp: number, flags: number): string {
  // RUWE (k = 1) bekommt keine eigene Farbe – zu häufig, würde das Diagramm einfärben
  for (let k = 0; k < DETEKTOR_REIHE.length; k++) {
    if (k !== 1 && flags & (1 << k)) return DETEKTOR_FARBEN[DETEKTOR_REIHE[k]];
  }
  const [r, g, b] = sternFarbe(bpRp);
  return `rgb(${Math.round(r * 220)},${Math.round(g * 220)},${Math.round(b * 235)})`;
}

const LEGENDEN: Record<string, [string, string, string]> = {
  entfernung: ["Entfernung (logarithmisch)", "0 pc", "max."],
  tempo: ["Geschwindigkeit (3D, rel. zur Sonne)", "0 km/s", "250 km/s"],
  ruwe: ["RUWE", "0,8", "3,0+"],
};
function zeigeLegende(): void {
  const l = LEGENDEN[zustand.farbmodus];
  const el = $("#legende");
  if (!l) {
    el.innerHTML = `<div class="balken" style="background:linear-gradient(90deg,#9bb0ff,#fff,#ffd27a,#ff8a3c,#ff5a3a)"></div><div class="achse"><span>heiß · blau</span><span>kühl · rot</span></div>`;
    return;
  }
  const stops = Array.from({ length: 6 }, (_, i) => { const [r, g, b] = skalenFarbe(i / 5); return `rgb(${r * 255},${g * 255},${b * 255})`; });
  el.innerHTML = `<div class="balken" style="background:linear-gradient(90deg,${stops.join(",")})"></div><div class="achse"><span>${l[1]}</span><span>${l[0]}</span><span>${l[2]}</span></div>`;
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
    if (zustand.hrBereich) s = zustand.hrBereich.has(i) ? 1 : 0.1;
    else if (zustand.nurMarkierte) s = m >= 0 ? 1 : 0.1;
    sicht[i] = s;
  }
  karte.setzeMarker(marker, sicht);
}

// ------------------------------------------------------------------ Ebenen-Reiter
function baueEbenen(): void {
  const k = zustand.konfig, d = zustand.ansicht?.feld;
  if (!k || !d) return;
  const anzahl = (bit: number) => { let n = 0; for (let i = 0; i < d.anzahl; i++) if (d.flags[i] & bit) n++; return n; };
  const mehrfach = (() => { let n = 0; for (let i = 0; i < d.anzahl; i++) { const f = d.flags[i]; if (f & (f - 1)) n++; } return n; })();
  const eintraege = [
    ...DETEKTOR_REIHE.map((n, b) => ({ id: n, titel: k.detektoren[n].titel, farbe: DETEKTOR_FARBEN[n], anzahl: anzahl(1 << b), info: k.detektoren[n].natuerlich })),
    { id: "planeten", titel: "Sterne mit Planeten", farbe: PLANETEN_FARBE, anzahl: zustand.planetenJeStern.size, info: "Bekannte Exoplaneten aus dem NASA Exoplanet Archive." },
  ];
  $("#ebenen-liste").innerHTML = eintraege.map((e) => `
    <div class="ebene ${zustand.ebenen.has(e.id) ? "" : "aus"}" data-ebene="${e.id}" title="${esc(e.info)}">
      <span class="farbpunkt" style="color:${e.farbe}"></span><span>${esc(e.titel)}</span>
      <span class="anzahl">${ganz(e.anzahl)}</span>
      <label class="schalter"><input type="checkbox" ${zustand.ebenen.has(e.id) ? "checked" : ""}/><span></span></label>
      <div class="ebene-info">Natürlich meist: ${esc(e.info)}</div>
    </div>`).join("")
    + `<div class="ebene" style="cursor:default"><span class="farbpunkt" style="color:${MEHRFACH_FARBE}"></span><span>Mehrfach auffällig</span><span class="anzahl">${ganz(mehrfach)}</span><span></span>
       <div class="ebene-info">Weißer Ring: mehrere eingeschaltete Detektoren gleichzeitig.</div></div>`
    + (zustand.ansicht?.art === "galaxis" ? `<p class="kleingedruckt">Zahlen = Treffer unter den gerade geladenen Sternen. Detektoren laufen nur in der Schicht „Nachbarschaft“ (genaue Entfernungen + Infrarot) – alle Treffer zeigt Filter → „Nur Auffällige“.</p>` : "");
  $$("[data-ebene]").forEach((el) => el.addEventListener("click", (ev) => {
    ev.preventDefault();
    const id = el.dataset.ebene!;
    if (zustand.ebenen.has(id)) zustand.ebenen.delete(id); else zustand.ebenen.add(id);
    el.classList.toggle("aus", !zustand.ebenen.has(id));
    el.querySelector<HTMLInputElement>("input")!.checked = zustand.ebenen.has(id);
    aktualisiereMarker();
  }));
}

// ------------------------------------------------------------------ Kandidaten-Reiter (Scan)
function baueKandidatenAuswahl(): void {
  const wahl = $<HTMLSelectElement>("#kandidaten-wahl");
  const k = zustand.kandidaten;
  wahl.innerHTML = DETEKTOR_REIHE.map((n) => `<option value="${n}">${esc(k[n]?.titel ?? n)} (${ganz(k[n]?.gesamt ?? 0)})</option>`).join("")
    + `<option value="planeten">Planetensysteme (${ganz(zustand.planetenJeStern.size)})</option>`;
  wahl.onchange = zeigeKandidaten;
  zeigeKandidaten();
}

function zeigeKandidaten(): void {
  const name = $<HTMLSelectElement>("#kandidaten-wahl").value;
  const liste = $("#kandidaten-liste");
  const d = zustand.ansicht!.feld;
  if (name === "planeten") {
    $("#kandidaten-text").textContent = "Sterne mit bekannten Exoplaneten, nach Entfernung sortiert.";
    const zeilen = [...zustand.planetenJeStern.entries()]
      .map(([id, ps]) => ({ id, ps, i: zustand.idZuIndex.get(id) ?? -1 }))
      .filter((z) => z.i >= 0).sort((a, b) => d.dist[a.i] - d.dist[b.i]);
    liste.innerHTML = zeilen.map((z) => `
      <div class="zeile" data-id="${z.id}"><span>${esc(z.ps[0].hostname)}</span><span class="wert">${z.ps.length} PL</span>
      <span class="neben">${zahl(d.dist[z.i], 2)} pc · ${z.ps.map((p) => esc(p.pl_name.replace(z.ps[0].hostname, "").trim())).join(", ")}</span></div>`).join("");
  } else {
    const k = zustand.kandidaten[name];
    $("#kandidaten-text").innerHTML = `${esc(k.bedeutung)}<br><b style="color:var(--text-2)">Natürlich meist:</b> ${esc(k.natuerlich)}`
      + (k.gesamt > k.zeilen.length ? `<br>Top ${k.zeilen.length} von ${ganz(k.gesamt)} (alle im Export).` : "");
    liste.innerHTML = k.zeilen.map((z) => {
      const wert = name === "infrarot_ueberschuss" ? `${zahl(z.staerke_sigma, 1)} σ`
        : name === "unsichtbare_begleiter" ? `RUWE ${zahl(z.ruwe, 2)}`
        : name === "schnelllaeufer" ? `${ganz(z.v_tan_kms)} km/s` : `${zahl(z.hr_z, 1)} σ`;
      const neben = name === "infrarot_ueberschuss" ? (z.auf_hauptreihe ? "Hauptreihe" : "nicht Hauptreihe")
        : name === "schnelllaeufer" ? String(z.kategorie) : name === "hr_sonderlinge" ? String(z.richtung) : "";
      return `<div class="zeile" data-id="${z.source_id}"><span class="id">${esc(z.source_id)}</span><span class="wert">${wert}</span>
        <span class="neben">${zahl(z.distanz_pc, 2)} pc${neben ? " · " + esc(neben) : ""}</span></div>`;
    }).join("") || `<p class="kleingedruckt">Keine Treffer.</p>`;
  }
  liste.querySelectorAll<HTMLElement>(".zeile").forEach((z) => z.addEventListener("click", () => {
    const i = zustand.idZuIndex.get(z.dataset.id!);
    if (i !== undefined) waehleStern(i, true);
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
  panel.innerHTML = `<div class="kopfbereich"><div class="objekt-art">Stern</div><div class="objekt-name">${esc(sternTitel(i))}</div><div class="lade-text">lade Details …</div></div>`;

  try {
    const details = await a.stern(d.id[i]);
    if (token !== zustand.auswahlToken) return;
    const setzeLive = zeigeStern(panel, details, sternTitel(i), {
      schliessen: schliessePanel,
      fliegen: () => karte.fliegeZu(i),
      planet: (p) => waehlePlanet(p),
    });
    pruef.imPanel(panel.querySelector<HTMLElement>("#p-pruefung"), d.id[i], details.treffer.length > 0, a.kandidatQuelle);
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

function waehlePlanet(p: Planet): void {
  const i = zustand.idZuIndex.get(p.stern_id);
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
    ${d.planeten[i] ? `<br><span style="color:${PLANETEN_FARBE}">● ${d.planeten[i]} Planet${d.planeten[i] > 1 ? "en" : ""}</span>` : ""}
    ${treffer ? "<br>" + treffer : ""}`, x, y);
};
karte.onHoverPlanet = (p, x, y) => {
  if (!p) return;
  zeigeTooltip(`<b>${esc(p.pl_name)}</b><br><span class="mono">${zahl(p.pl_orbsmax, 3)} AE · ${zahl(p.pl_orbper, 1)} Tage · ${zahl(p.pl_rade, 1)} R⊕</span>`, x, y);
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
karte.onKameraRuhe = () => { if (zustand.modus === "galaxis") galaxis.kameraRuhe(); };
hr.onWaehle = (i) => waehleStern(i, true);
hr.onBereich = (menge) => {
  zustand.hrBereich = menge && menge.size ? menge : null;
  $("#hr-reset").classList.toggle("versteckt", !zustand.hrBereich);
  aktualisiereMarker();
  if (zustand.hrBereich) meldung(`${ganz(zustand.hrBereich.size)} Sterne im HR-Bereich hervorgehoben.`);
};
$("#hr-reset").addEventListener("click", () => hr.bereichLoeschen());
$("#hr-klein").addEventListener("click", () => {
  const k = $("#hr-karte").classList.toggle("klein");
  $("#hr-klein").textContent = k ? "+" : "–";
});

// ------------------------------------------------------------------ Darstellung
$<HTMLInputElement>("#nur-markierte").addEventListener("change", (e) => { zustand.nurMarkierte = (e.target as HTMLInputElement).checked; aktualisiereMarker(); });
$<HTMLSelectElement>("#farbmodus").addEventListener("change", (e) => {
  zustand.farbmodus = (e.target as HTMLSelectElement).value;
  zeigeLegende();
  if (zustand.ansicht) karte.setzeFarben(berechneFarben());
});
$<HTMLInputElement>("#r-groesse").addEventListener("input", (e) => karte.setzeGroesse(Number((e.target as HTMLInputElement).value)));
$<HTMLInputElement>("#r-leuchten").addEventListener("input", (e) => karte.setzeLeuchten(Number((e.target as HTMLInputElement).value)));
$<HTMLInputElement>("#r-milchstrasse").addEventListener("input", (e) => karte.setzeMilchstrasse(Number((e.target as HTMLInputElement).value)));
$<HTMLInputElement>("#s-raster").addEventListener("change", (e) => karte.setzeRaster((e.target as HTMLInputElement).checked));
$<HTMLInputElement>("#s-rotation").addEventListener("change", (e) => karte.setzeAutoRotation((e.target as HTMLInputElement).checked));
karte.setzeGroesse(1.1);
karte.setzeAutoRotation(true);
zeigeLegende();

// ------------------------------------------------------------------ Zeitachse
// Zwei Modi:
//   "nah"      ±300 000 Jahre, jeder Stern geradlinig (genau; Ruhesystem der Sonne)
//   "kosmisch" ±1 Mrd. Jahre, Bahnen um das galaktische Zentrum (Epizykel-Modell, siehe physik.py)
// Beide Regler sind LINEAR: gleiche Strecke = gleiche Zeit. (Früher war der kosmische Regler
// logarithmisch – beim Abspielen sprang der Knopf in der ersten Sekunde auf die halbe Strecke
// und kroch dann; das sah nach "viel zu schnell vorspulen" aus, obwohl die Zeit gleichmäßig lief.)
// Kosmisch: Reglerwert = Millionen Jahre (−1000 … +1000). Kurze Zeiten deckt der Modus "nah" ab.
const ZEIT_MODI = {
  nah: {
    max: 3e5, standard: 1e4,
    tempi: [[2e3, "2 000 J/s"], [1e4, "10 000 J/s"], [4e4, "40 000 J/s"]] as [number, string][],
    skala: ["−300 000", "−150 000", "0", "+150 000", "+300 000"],
    bezug: "relativ zu J2016.0 · Ruhesystem der Sonne",
  },
  kosmisch: {
    max: 1e9, standard: 1e7,
    tempi: [[1e6, "1 Mio. J/s"], [1e7, "10 Mio. J/s"], [5e7, "50 Mio. J/s"]] as [number, string][],
    skala: ["−1 Mrd.", "−500 Mio.", "0", "+500 Mio.", "+1 Mrd."],
    bezug: "Ruhesystem der Milchstraße · Bahnmodell",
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
  $("#zeit-hinweis").textContent = zeitModus === "kosmisch"
    ? "Modell: Kreisbahn + Epizykel (flache Rotationskurve 230 km/s), ohne Spiralarme/Balken – zeigt die differentielle Rotation, keine exakte Vorhersage. Objekte ohne Bewegungsdaten werden ab 1 Mio. Jahren ausgeblendet."
    : zeitHinweisNah;
}
$$("[data-zeitmodus]").forEach((b) => b.addEventListener("click", () => setzeZeitModus(b.dataset.zeitmodus as "nah" | "kosmisch")));
setzeZeitModus("nah");
function spielen(an: boolean): void {
  zustand.zeitSpielt = an;
  $("#zeit-play").classList.toggle("spielt", an);
}
$("#zeit-play").addEventListener("click", () => spielen(!zustand.zeitSpielt));
$("#zeit-null").addEventListener("click", () => { spielen(false); setzeZeit(0); });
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
    if (zustand.modus === "galaxis") {
      await galaxis.suche(text);
    } else if (zustand.scan) {
      const r = await api.suche(zustand.scan.id, text);
      const i = r.gefunden && r.source_id ? zustand.idZuIndex.get(r.source_id) : undefined;
      if (i !== undefined) {
        await waehleStern(i, true, r.planet ?? undefined);
        if (r.name) meldung(`Gefunden: ${schoenerName(r.name)}`);
      } else {
        meldung(r.meldung ?? "Nichts gefunden.", true);
      }
    }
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
    else if (imFeld) (e.target as HTMLElement).blur();
    else schliessePanel();
    return;
  }
  if (imFeld) return;
  if (e.key === "/") { e.preventDefault(); $<HTMLInputElement>("#suchfeld").focus(); }
  else if (e.key === " " && zustand.ansicht) { e.preventDefault(); spielen(!zustand.zeitSpielt); }
  else if (e.key.toLowerCase() === "r" && zustand.ansicht) {
    if (zustand.modus === "galaxis") galaxis.startansicht();
    else karte.setzeZentrum(new THREE.Vector3(), zustand.ansicht.radius, true);
  }
  else if (e.key.toLowerCase() === "h") hilfe.classList.toggle("versteckt");
});

// ------------------------------------------------------------------ HUD über der Karte
// Zeigt wie ein Messinstrument: Zielpunkt, Abstand, Blickrichtung und einen Maßstab.
function entfernungText(pc: number): string {
  const stellen = (v: number) => (Number.isInteger(Math.round(v * 100) / 100) ? 0 : v >= 10 ? 1 : 2);
  if (pc >= 1000) return `${zahl(pc / 1000, stellen(pc / 1000))} kpc`;
  if (pc >= 1) return `${zahl(pc, pc >= 100 ? 0 : stellen(pc))} pc`;
  return `${ganz(pc * 206265)} AE`;          // 1 pc = 206 265 Astronomische Einheiten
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
  if (d < 1e-3) hud.ziel.textContent = "SONNE";
  else if (zustand.modus === "galaxis" && ziel.distanceTo(sgra) < 1) hud.ziel.textContent = "SGR A*";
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
  const t = karte.zeitJahre;
  // Jahreszahl ohne Tausenderpunkt (J2016.0); große Zeiträume als Abstand zu 2016
  $("#st-epoche").textContent = t === 0 ? "J2016.0" : Math.abs(t) < 1e5 ? `J${Math.round(2016 + t)}` : `J2016 ${jahrText(t).replace(" Jahre", "")}`;
}, 250);

// ------------------------------------------------------------------ Start
$("#scan-start").addEventListener("click", () => starteScan(false));
$("#demo-start").addEventListener("click", () => starteScan(true));
$("#w-echt").addEventListener("click", () => starteScan(false));
$("#w-demo").addEventListener("click", () => starteScan(true));
$("#w-galaxis").addEventListener("click", () => { $("#willkommen").classList.add("versteckt"); wechsleModus("galaxis"); });
document.body.classList.add("rechts-zu", "modus-scan", "ohne-daten");

(async () => {
  try {
    zustand.konfig = await api.konfig();
  } catch (e) {
    meldung(`Server nicht erreichbar: ${(e as Error).message}`, true);
    return;
  }
  baueFormular(zustand.konfig);
  await galaxis.init(zustand.konfig.detektoren);
  const bahnmodell = galaxis.bahnmodell;
  if (bahnmodell) karte.setzeBahnmodell(bahnmodell);
  else $('[data-zeitmodus="kosmisch"]').setAttribute("disabled", "");
  // Nach An-/Abmeldung NUR den Status auffrischen – vorher wurde hier die ganze Ansicht
  // neu geladen und die Kamera sprang zurück (Fehler aus der Code-Prüfung).
  richteAnmeldungEin(() => { galaxis.statusAuffrischen(); }, meldung);
  await pruef.init();

  let gespeicherterModus: string | null = null, letzterScan: string | null = null;
  try { gespeicherterModus = localStorage.getItem(SPEICHER_MODUS); letzterScan = localStorage.getItem(SPEICHER_SCAN); } catch { /* egal */ }

  // Letzten Scan im Hintergrund wiederherstellen (falls der Server ihn noch hat)
  if (letzterScan) {
    try {
      const s = await api.status(letzterScan);
      if (s.status === "fertig") await ladeScan(s);
    } catch { /* Scan existiert nicht mehr */ }
  }
  // Teilbare Ansicht über die Adresse, z. B.  ?modus=galaxis&quelle=demo&zentrum=sgra&suche=Hyades
  const url = new URLSearchParams(location.search);
  if (url.has("modus")) {
    await ansichtAusAdresse(url);
    return;
  }
  if (gespeicherterModus === "galaxis") { $("#willkommen").classList.add("versteckt"); wechsleModus("galaxis"); }
  else if (zustand.scanAnsicht) $("#willkommen").classList.add("versteckt");
})();

/** Wartet, bis eine Bedingung erfüllt ist (höchstens 'max_ms'). */
async function warteBis(bedingung: () => boolean, max_ms = 60000): Promise<boolean> {
  const ende = Date.now() + max_ms;
  while (Date.now() < ende) {
    if (bedingung()) return true;
    await new Promise((r) => setTimeout(r, 150));
  }
  return false;
}

/**
 * Stellt eine Ansicht aus Adress-Parametern her (für Links und Screenshots).
 *   modus=galaxis|scan   quelle=dr3|dr4|demo   zentrum=sonne|sgra   demo=1 (Scan mit Demo-Daten)
 *   suche=TEXT   reiter=NAME   zeitmodus=nah|kosmisch   zeit=JAHRE   panel=0 (Infotafel schließen)
 */
async function ansichtAusAdresse(url: URLSearchParams): Promise<void> {
  $("#willkommen").classList.add("versteckt");
  const modus = url.get("modus") === "galaxis" ? "galaxis" : "scan";
  if (modus === "galaxis") {
    if (url.get("quelle")) galaxis.setzeQuelle(url.get("quelle") as "dr3" | "dr4" | "demo");
    if (url.get("zentrum")) galaxis.setzeZentrum(url.get("zentrum") as "sonne" | "sgra");
    await wechsleModus("galaxis");
  } else {
    wechsleModus("scan");
    if (url.get("demo") === "1") {
      await starteScan(true);
      await warteBis(() => zustand.ansicht?.art === "scan");
    }
  }
  if (url.get("zeitmodus") === "kosmisch" || url.get("zeitmodus") === "nah") setzeZeitModus(url.get("zeitmodus") as "nah" | "kosmisch");
  if (url.get("zeit")) setzeZeit(Number(url.get("zeit")));
  if (url.get("suche") && zustand.ansicht) await suche(url.get("suche")!);
  if (url.get("panel") === "0") schliessePanel();
  if (url.get("reiter")) zeigeReiter(url.get("reiter")!);
  if (url.get("drehen") === "0") { $<HTMLInputElement>("#s-rotation").checked = false; karte.setzeAutoRotation(false); }
}
