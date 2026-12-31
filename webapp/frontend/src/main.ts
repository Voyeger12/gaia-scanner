// Einstiegspunkt der Oberfläche: verbindet Karte, Paneele, Galaxis und die Bedienung.
//
// Zentrale Idee: eine "Ansicht" = ein Satz Sterne + woher Details kommen.
// Die Galaxis liefert sie für echte Daten (DR4) und Demo gleich; Karte, HR-Diagramm,
// Infotafel, Zeitreise und Auswahl funktionieren für alle Quellen identisch.

import "./style.css";
import * as THREE from "three";
import { liesAdresse, schreibeAdresse, type Adresse } from "./adresse";
import { EBENEN_BITS, FARBE_UNZUVERLAESSIG, MARKER_FARBEN, QUALITAET_BIT, hrFarbe, markiere, type Ansicht, type AnsichtOptionen } from "./ansicht";
import { api, kandidatenApi, type Kandidat, type Konfig, type Objekt, type Planet, type SternFeld } from "./api";
import { richteStatischEin } from "./demohinweis";
import { ArgusUI } from "./argus";
import { $, $$, meldung, reglerFuellung } from "./dom";
import { baueEbenen, richteInfoKnoepfeEin, zeigeLegende } from "./ebenenreiter";
import { ARGUS_FARBE, DETEKTOR_FARBEN, PLANETEN_FARBE, sternFarbe } from "./farben";
import { esc, ganz, zahl } from "./format";
import { setzeSprache, sprache, t, uebersetzeSeite } from "./i18n";
import { richteAnmeldungEin } from "./anmeldung";
import { liesKraftfeld } from "./bahnfeld";
import KRAFTFELD_URL from "./tabellen/kraftfeld.bin?url";
import { GalaxisModus } from "./galaxis";
import { punktInVieleck } from "./auswahl";
import { EIGENSCHAFTEN, farbenFuer, groessenFuer } from "./eigenschaften";
import { Lasso } from "./lasso";
import { auswahlTafel, mitbewegerAbschnitt, type WerkzeugKontext } from "./werkzeuge";
import { bahnAbschnitt } from "./bahnanzeige";
import { lichtkurveAbschnitt } from "./lichtkurve";
import { STATISCH } from "./statisch";
import { sammleFehler, ueberwacheGrafik } from "./fehlerbericht";
import { starteHud } from "./hud";
import { Zeitleiste } from "./zeitleiste";
import { gruppenAbschnitt } from "./gruppenanzeige";
import { HrDiagramm } from "./hr";
import { SternKarte } from "./karte";
import { OBJEKT_TITEL, zeigeObjekt, zeigePlanet, zeigeStern } from "./panel";
import { PruefUI } from "./pruefung";

// ------------------------------------------------------------------ Zustand
const SPEICHER_GESTARTET = "gaia-scanner:gestartet";   // Startbildschirm nur beim ersten Besuch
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
};

sammleFehler();                                      // zuerst: auch Fehler beim Aufbau der Karte sollen sichtbar werden
uebersetzeSeite();                                   // statische Texte (data-i18n) in der gewählten Sprache
$("#sprache-knopf").addEventListener("click", () => setzeSprache(sprache === "de" ? "en" : "de"));

const karte = new SternKarte($("#karte"));
ueberwacheGrafik(karte.renderer.domElement);
karte.setzeMarkerFarben(MARKER_FARBEN);
const zeit = new Zeitleiste(karte);
const hr = new HrDiagramm($<HTMLCanvasElement>("#hr"));

$$<HTMLInputElement>('input[type="range"]').forEach((el) => {
  reglerFuellung(el);
  el.addEventListener("input", () => reglerFuellung(el));
});
richteInfoKnoepfeEin();

// ------------------------------------------------------------------ Reiter
$$("[data-reiter]").forEach((knopf) => knopf.addEventListener("click", () => zeigeReiter(knopf.dataset.reiter!)));
function zeigeReiter(name: string): void {
  $$("[data-reiter]").forEach((k) => k.classList.toggle("aktiv", k.dataset.reiter === name));
  $$("[data-inhalt]").forEach((k) => k.classList.toggle("aktiv", k.dataset.inhalt === name));
  if (name === "argus") argus.geoeffnet();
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
  const altId = !opt.kamera && zustand.auswahl >= 0 && zustand.ansicht ? zustand.ansicht.feld.id.at(zustand.auswahl) : null;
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
    zeit.setzeZeit(0);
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
  zeit.setzeOhneRv(Math.round((ohneRv / Math.max(1, d.anzahl)) * 100));
  zeigeEbenen();
}

function zeigeEbenen(): void {
  const d = zustand.ansicht?.feld;
  if (d) baueEbenen(zustand.konfig!, d, zustand.planetenJeStern.size, zustand.ebenen, aktualisiereMarker, argus.vorhanden);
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
    for (let i = 0; i < a.feld.anzahl; i++) if (a.feld.flags[i] & 1) ids.push(a.feld.id.at(i));   // Bit 1 = Infrarot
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

// Argus (Reiter "Argus" + Abschnitt in der Infotafel)
const argus = new ArgusUI({
  oeffne: async (id) => {
    const i = indexVon(id);
    if (i !== undefined) await waehleStern(i, true); else await suche(id);      // nicht in der Ansicht (Filter): über die Suche nachladen
  },
  hebeHervor: (ids) => {
    const d = zustand.ansicht?.feld;
    if (!d) return 0;
    const gesucht = new Set(ids.map(BigInt)), menge = new Set<number>();
    for (let i = 0; i < d.anzahl && menge.size < gesucht.size; i++) if (gesucht.has(d.id.werte[i])) menge.add(i);
    if (menge.size) hebeHervor(menge);
    return menge.size;
  },
  ebene: {
    an: () => zustand.ebenen.has("argus"),
    schalte: (an) => { if (an) zustand.ebenen.add("argus"); else zustand.ebenen.delete("argus"); zeigeEbenen(); aktualisiereMarker(); },
  },
  demo: () => zustand.ansicht?.demo === true,
  detektorTitel: (n) => zustand.konfig?.detektoren[n]?.titel ?? n,
  meldung,
});

function starteGalaxis(): Promise<void> {
  try { localStorage.setItem(SPEICHER_GESTARTET, "1"); } catch { /* privates Fenster */ }
  $("#willkommen").classList.add("versteckt");
  zeit.spiele(false);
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
  zeigeLegende(zustand.farbmodus, bereich);
  return farben;
}

function aktualisiereMarker(): void {
  if (!zustand.ansicht) return;
  const { marker, sicht } = markiere(zustand.ansicht.feld, zustand);
  karte.setzeMarker(marker, sicht);
}

// ------------------------------------------------------------------ Auswahl & Details
function sternTitel(i: number): string {
  const a = zustand.ansicht!;
  const ps = zustand.planetenJeStern.get(a.feld.id.at(i));
  return ps?.length ? ps[0].hostname : `Gaia ${a.release.toUpperCase()} ${a.feld.id.at(i)}`;
}

async function waehleStern(i: number, fliegen: boolean, planetName?: string): Promise<void> {
  const a = zustand.ansicht;
  if (!a || i < 0) { schliessePanel(); return; }
  const d = a.feld;
  zustand.auswahl = i;
  const token = ++zustand.auswahlToken;   // schützt vor "veralteten" Antworten bei schnellem Klicken
  karte.waehle(i);
  hr.setzeAuswahl(i);
  $$(".zeile").forEach((z) => z.classList.toggle("aktiv", z.dataset.id === d.id.at(i)));

  const planeten = zustand.planetenJeStern.get(d.id.at(i)) ?? [];
  if (planeten.length) karte.zeigeSystem(i, planeten, sternFarbe(d.bp_rp[i]));
  else karte.versteckeSystem();
  if (fliegen) karte.fliegeZu(i, planeten.length ? karte.systemGroesse * 3 : undefined);

  const panel = oeffnePanel();
  panel.innerHTML = `<div class="kopfbereich"><div class="objekt-art">${t("panel.stern")}</div><div class="objekt-name">${esc(sternTitel(i))}</div><div class="lade-text">${t("panel.ladeDetails")}</div></div>`;

  const urteil = STATISCH ? null : argus.lade(d.id.at(i), a.demo ? "demo" : "dr4");
  try {
    const details = await a.stern(d.id.at(i));
    if (token !== zustand.auswahlToken) return;
    const setzeLive = zeigeStern(panel, details, sternTitel(i), {
      schliessen: schliessePanel,
      fliegen: () => karte.fliegeZu(i),
      planet: (p) => waehlePlanet(p),
    });
    if (STATISCH) zeigeWerkzeugeNurLokal(panel);
    else {
      argus.imPanel(panel.querySelector<HTMLElement>("#p-argus"), d.id.at(i), urteil, details.treffer.map((x) => x.detektor), () => token === zustand.auswahlToken, d);
      zeigeWerkzeuge(panel, d, i, token, a, details.treffer.length > 0);
    }
    if (planetName) {
      const p = planeten.find((x) => x.pl_name.toLowerCase() === planetName.toLowerCase());
      if (p) waehlePlanet(p);
    }
    a.live(d.id.at(i))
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
    pruef.imPanel(panel.querySelector<HTMLElement>("#p-pruefung"), d.id.at(i), hatTreffer, a.kandidatQuelle);
    const werkzeug: WerkzeugKontext = {
      hebeHervor, meldung,
      verbinde: (mitte, andere) => karte.zeigeVerbindungen({ mitte, andere }),
      waehleStern: (j) => waehleStern(j, true),
      zeigeOrt: (pos, name, abstand) => {
        const v = new THREE.Vector3(...pos); karte.zeigeOrt(v, name); karte.fliegeZuPunkt(v, abstand ?? Math.max(v.length() * 0.05, 3));
      },
    };
    const mb = panel.querySelector<HTMLElement>("#p-mitbeweger");
    if (mb) mitbewegerAbschnitt(mb, d, i, { standard: a.mitbeweger.standard, suche: (r, dv) => a.mitbeweger.suche(d.id.at(i), r, dv) }, werkzeug);
    const gr = panel.querySelector<HTMLElement>("#p-gruppen");
    if (gr) gruppenAbschnitt(gr, d, {
      standard: a.gruppen.standard, suche: (r) => a.gruppen.suche(d.id.at(i), r), aktiv: () => token === zustand.auswahlToken,
    }, werkzeug);
    const lk = panel.querySelector<HTMLElement>("#p-lichtkurve");
    if (lk && !a.demo) lichtkurveAbschnitt(lk, () => a.lichtkurve(d.id.at(i)), () => token === zustand.auswahlToken);
    const bahnEl = panel.querySelector<HTMLElement>("#p-bahn");
    if (bahnEl) bahnAbschnitt(bahnEl, () => a.bahn(d.id.at(i)), {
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
  const treffer = EBENEN_BITS.filter(([, bit]) => d.flags[i] & bit)
    .map(([n]) => `<span style="color:${DETEKTOR_FARBEN[n]}">● ${esc(zustand.konfig!.detektoren[n].titel)}</span>`).join("<br>");
  const dist = d.dist[i] >= 1000 ? `${zahl(d.dist[i] / 1000, 2)} kpc` : `${zahl(d.dist[i], 1)} pc`;
  zeigeTooltip(`<b>${esc(sternTitel(i))}</b><br>
    <span class="mono">${dist} · M<sub>G</sub> ${zahl(d.abs_g[i], 1)} · BP−RP ${zahl(d.bp_rp[i], 2)}</span>
    ${d.planeten[i] ? `<br><span style="color:${PLANETEN_FARBE}">● ${t(d.planeten[i] > 1 ? "tooltip.planeten" : "tooltip.planet", { n: d.planeten[i] })}</span>` : ""}
    ${treffer ? `<br>${treffer}` : ""}${d.argus[i] && zustand.ebenen.has("argus") ? `<br><span style="color:${ARGUS_FARBE}">● ${t("argus.gemeldet")}</span>` : ""}`, x, y);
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
  hebeHervor(menge?.size ? menge : null);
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
  if (zustand.ansicht) karte.setzeFarben(berechneFarben()); else zeigeLegende(zustand.farbmodus, null);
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
/** Adresse, die genau diese Ansicht wiederherstellt. */
function ansichtsLink(): string {
  const { quelle, zentrum } = galaxis.stand;
  return `${location.origin}${location.pathname}?${schreibeAdresse({
    quelle, zentrum, sprache,
    suche: zustand.ansicht && zustand.auswahl >= 0 ? zustand.ansicht.feld.id.at(zustand.auswahl) : null,
    zeitmodus: zeit.modus, zeit: karte.zeitJahre,
    reiter: $$("[data-reiter]").find((b) => b.classList.contains("aktiv"))?.dataset.reiter ?? null,
    drehen: $<HTMLInputElement>("#s-rotation").checked,
  })}`;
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
    datenlage: galaxis.datenlage,
    titelVon: (b) => ({ id: EBENEN_BITS[b][0], titel: zustand.konfig?.detektoren[EBENEN_BITS[b][0]]?.titel ?? EBENEN_BITS[b][0] }),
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
zeigeLegende(zustand.farbmodus, null);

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
  else if (e.key === " " && zustand.ansicht) { e.preventDefault(); zeit.schalteUm(); }
  else if (e.key.toLowerCase() === "r" && zustand.ansicht) galaxis.startansicht();
  else if (e.key.toLowerCase() === "h") hilfe.classList.toggle("versteckt");
  else if (e.key.toLowerCase() === "l" && zustand.ansicht) lasso.schalte(!lasso.aktiv);
  else if (e.key.toLowerCase() === "f" && zustand.ansicht) schalteFokus(!fokusAn);
  else if (e.key.toLowerCase() === "c" && !e.ctrlKey && !e.metaKey && zustand.ansicht) kopiereLink();
});

starteHud(karte, () => galaxis.sgraPosition);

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
    await Promise.all([pruef.init(), argus.init()]);
  }

  const adresse = liesAdresse(location.search);      // teilbare Ansicht, z. B.  ?quelle=demo&zentrum=sgra&suche=Hyades
  if (adresse) { await ansichtAusAdresse(adresse); return; }
  let gestartet: string | null = null;
  try { gestartet = localStorage.getItem(SPEICHER_GESTARTET); } catch { /* egal */ }
  if (gestartet) starteGalaxis();          // Startbildschirm nur beim allerersten Besuch
})();

/** Stellt die Ansicht aus der Adresse her (für Links und Screenshots), siehe adresse.ts. */
async function ansichtAusAdresse(a: Adresse): Promise<void> {
  if (a.quelle) galaxis.setzeQuelle(a.quelle);
  if (a.zentrum) galaxis.setzeZentrum(a.zentrum);
  await starteGalaxis();
  if (a.zeitmodus) zeit.setzeModus(a.zeitmodus);
  if (a.zeit) zeit.setzeZeit(a.zeit);
  if (a.suche && zustand.ansicht) await suche(a.suche);
  if (a.ohnePanel) schliessePanel();
  if (a.reiter) zeigeReiter(a.reiter);
  if (a.drehen === false) { $<HTMLInputElement>("#s-rotation").checked = false; karte.setzeAutoRotation(false); }
}
