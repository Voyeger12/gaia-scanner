// Galaxis-Modus: Katalog laden (echt/Demo), Filter, Objekt-Ebenen, Mittelpunkt,
// Nachladen beim Hineinzoomen ("Level of Detail"), Suche und Export.

import { nachfrageAbstand } from "./nachfragen";
import * as THREE from "three";
import {
  galaxisApi, verbinde, type Auswertung, type DetektorInfo, type GalaxisFilter, type GalaxisStatus, type Objekt,
  type Planet, type Quelle, type SternFeld,
} from "./api";
import { PLANETEN_FARBE } from "./farben";
import { dauerText, esc, ganz } from "./format";
import { gebietsschema, t } from "./i18n";
import type { Bahnmodell, SternKarte } from "./karte";
import type { Ansicht, AnsichtOptionen } from "./main";
import { OBJEKT_TITEL } from "./panel";

const $ = <T extends HTMLElement = HTMLElement>(sel: string) => document.querySelector<T>(sel)!;
const $$ = <T extends HTMLElement = HTMLElement>(sel: string) => [...document.querySelectorAll<T>(sel)];

export interface GalaxisKontext {
  karte: SternKarte;
  zeigeAnsicht: (a: Ansicht, o: AnsichtOptionen) => void;
  waehleStern: (i: number, fliegen: boolean, planet?: string) => Promise<void>;
  waehleObjekt: (o: Objekt, fliegen: boolean) => void;
  indexVon: (id: string) => number | undefined;
  meldung: (text: string, fehler?: boolean) => void;
  plakette: (html: string, demo: boolean) => void;
  aktiv: () => boolean;
}

// Farben der Objekttypen; Maser zusätzlich nach Spiralarm eingefärbt
const OBJEKT_FARBEN: Record<string, string> = {
  sternhaufen: "#5fd3ff", kugelsternhaufen: "#ffd27a", maser: "#ff6fae", pulsar: "#b6ff6f", planetensystem: PLANETEN_FARBE,
};
const ARM_FARBEN: Record<string, string> = {
  Per: "#ff8a65", Loc: "#ffe066", LoS: "#ffe066", SgN: "#4dd0e1", SgF: "#4dd0e1", ScN: "#ba68c8", ScF: "#ba68c8",
  Nor: "#81c784", Out: "#e57373", OSC: "#e57373", "3kN": "#fff59d", "3kF": "#fff59d",
};
const farbeVon = (o: Objekt) => (o.typ === "maser" ? ARM_FARBEN[String(o.extra.Arm)] ?? OBJEKT_FARBEN.maser : OBJEKT_FARBEN[o.typ] ?? "#ffffff");

// Filter-Vorlagen: ein Klick setzt typische Suchen
const VORLAGEN: { name: string; filter: GalaxisFilter }[] = [
  { name: t("vorlage.alles"), filter: {} },
  { name: t("vorlage.zwillinge"), filter: { bereiche: { bp_rp: [0.75, 0.88], abs_g: [4.3, 5.2] } } },
  { name: t("vorlage.riesen"), filter: { bereiche: { bp_rp: [1.0, null], abs_g: [null, 2] } } },
  { name: t("vorlage.zwerge"), filter: { schichten: ["nah"], bereiche: { abs_g: [10, null], bp_rp: [null, 0.8] } } },
  { name: t("vorlage.schnell"), filter: { bereiche: { v_tan_kms: [150, null] } } },
  { name: t("vorlage.scheibe"), filter: { bereiche: { z: [-300, 300] } } },
  { name: t("vorlage.kpc"), filter: { bereiche: { distanz_pc: [null, 1000] } } },
  { name: t("vorlage.auffaellige"), filter: { flags_maske: 1 | 4 | 8 } },
];

/** Je Detektor: Treffer und wie viele davon durch Zufall/Messfehler zu erwarten sind (Server: detektoren.py). */
export function fehlalarmZeilen(a: Auswertung, detektoren: Record<string, DetektorInfo>): string {
  // Ein abgebrochener Detektor meldet 0 Treffer – das darf nicht wie „nichts gefunden“ aussehen
  const kaputt = Object.entries(a.fehlgeschlagen ?? {});
  const warnung = kaputt.length
    ? `<div class="hinweis">${t("galaxis.detektorFehler", { namen: kaputt.map(([n]) => esc(detektoren[n]?.titel ?? n)).join(", ") })}</div>`
    : "";
  const eintraege = Object.entries(a.fehlalarme ?? {}).filter(([, f]) => f && f.erwartet !== null && f.erwartet !== undefined);
  if (!eintraege.length) return warnung;
  return warnung + `<div class="kleingedruckt"><b>${t("galaxis.zufallErwartet")}</b> ` + eintraege.map(([n, f]) =>
    t("galaxis.zufallZeile", { titel: esc(detektoren[n]?.titel ?? n), erwartet: ganz(f.erwartet ?? 0), treffer: ganz(a.treffer[n] ?? 0) }))
    .join(" · ") + `</div>`;
}

function leeresFeld(): SternFeld {
  const f = () => new Float32Array(0), u = () => new Uint8Array(0);
  return { anzahl: 0, id: [], x: f(), y: f(), z: f(), vx: f(), vy: f(), vz: f(), bp_rp: f(), abs_g: f(), dist: f(), ruwe: f(), flags: u(), planeten: u(), rv_bekannt: u(), ir_farbe: f(), fidelity: f() };
}

function mb(bytes: number): string { return `${(bytes / 1e6).toLocaleString(gebietsschema(), { maximumFractionDigits: 1 })} MB`; }

/** So lange wird nach neuen Sternen höchstens auf die Detektor-Auswertung gewartet. */
const WARTEN_AUF_AUSWERTUNG_MS = 60_000;

export class GalaxisModus {
  private status: GalaxisStatus | null = null;
  private quelle: Quelle = "dr3";
  private filter: GalaxisFilter = {};
  private global: SternFeld | null = null;
  private grenze: number | null = null;
  private gesamt = 0;
  private neueSterne = 0;                  // seit dem letzten Nachladen dazugekommen
  private neueSterneSeit = 0;
  private serverWeg = false;
  private rest = false;                    // gibt es Sterne, die (noch) nicht gezeigt werden?
  private detailBox: { mitte: THREE.Vector3; halb: number } | null = null;
  private detailToken = 0;
  private objekte: Objekt[] = [];
  private objektTypen = new Set(["sternhaufen", "kugelsternhaufen", "maser", "pulsar", "planetensystem"]);
  private objekteGeladen = false;
  private planeten: Planet[] = [];
  private zentrum: "sonne" | "sgra" = "sonne";
  private ausdehnung = 1000;
  private pollTimer = 0;
  private geladenFuer = "";

  constructor(private k: GalaxisKontext) {}

  get sgraPosition(): THREE.Vector3 {
    const s = this.status?.sgra ?? { x: 8178, y: -8, z: -6.6 };
    return new THREE.Vector3(s.x, s.y, s.z);
  }
  get r0(): number { return this.status?.r0_pc ?? 8178; }

  /** Parameter für die kosmische Zeitachse (null, solange der Server nicht geantwortet hat). */
  get bahnmodell(): Bahnmodell | null {
    const b = this.status?.bahnmodell;
    if (!b) return null;
    return { sgra: this.sgraPosition, vSonne: b.sonne_geschw_kms, vKreis: b.v_kreis_kms,
      steigung: b.steigung_kms_pro_pc ?? 0, zSonne: b.z_sonne_pc ?? 20.8,
      maxHoehe: b.max_hoehe_pc ?? 1000, ausblenden: b.ausblenden_myr ?? [2, 8],
      nuSonne: b.nu_sonne_pro_myr, r0: this.r0, skalenlaenge: b.skalenlaenge_pc };
  }

  /** Für Links mit Parametern (?quelle=…): Datenquelle setzen, bevor die Ansicht geladen wird. */
  setzeQuelle(q: Quelle): void {
    if (!["dr3", "dr4", "demo"].includes(q)) return;
    this.quelle = q;
    this.geladenFuer = "";
    $$("[data-quelle]").forEach((x) => x.classList.toggle("aktiv", x.dataset.quelle === q));
  }

  /** Für Links mit Parametern (?zentrum=sgra): Mittelpunkt setzen, bevor die Ansicht geladen wird. */
  setzeZentrum(z: "sonne" | "sgra"): void {
    if (z !== "sonne" && z !== "sgra") return;
    this.zentrum = z;
    $$("[data-zentrum]").forEach((x) => x.classList.toggle("aktiv", x.dataset.zentrum === z));
    if (z === "sgra") { $<HTMLInputElement>("#s-modell").checked = true; this.k.karte.zeigeModell(true); }
  }

  /** Nur den Daten-Reiter auffrischen (z. B. nach An-/Abmeldung) – ohne Kamera-Sprung. */
  async statusAuffrischen(): Promise<void> { await this.aktualisiereStatus(); }

  // ---------------------------------------------------------------- Aufbau der Bedienelemente
  async init(detektoren: Record<string, DetektorInfo>): Promise<void> {
    try { this.status = await galaxisApi.status(); } catch { return; }
    const st = this.status;
    // Echte Daten bevorzugen (DR3, dann DR4); wenn es keine gibt, aber eine Demo: Demo zeigen
    this.quelle = (["dr3", "dr4", "demo"] as Quelle[]).find((q) => st.kataloge[q]?.sterne) ?? "dr3";
    $$("[data-quelle]").forEach((b) => {
      b.classList.toggle("aktiv", b.dataset.quelle === this.quelle);
      b.addEventListener("click", () => {
        this.quelle = b.dataset.quelle as Quelle;
        $$("[data-quelle]").forEach((x) => x.classList.toggle("aktiv", x === b));
        this.geladenFuer = "";
        this.aktivieren();
      });
    });

    $("#g-schichten").innerHTML = st.schichten.map((s) =>
      `<label class="schalter"><input type="checkbox" data-schicht="${s.name}" checked /><span></span>${esc(s.titel)}</label>`).join("");
    $("#g-bereiche").innerHTML = Object.entries(st.filter_spalten).map(([spalte, titel]) =>
      `<div class="bereich"><span>${esc(titel)}</span><input type="number" step="any" placeholder="min" data-min="${spalte}" /><input type="number" step="any" placeholder="max" data-max="${spalte}" /></div>`).join("");
    $("#g-flags").innerHTML = Object.values(detektoren).map((d) =>
      `<label class="schalter"><input type="checkbox" data-flag="${d.bit}" /><span></span>${esc(d.titel)}</label>`).join("");
    $("#g-vorlagen").innerHTML = VORLAGEN.map((v, i) => `<button data-vorlage="${i}">${esc(v.name)}</button>`).join("");
    $$("[data-vorlage]").forEach((b) => b.addEventListener("click", () => {
      this.setzeFormular(VORLAGEN[Number(b.dataset.vorlage)].filter);
      this.wendeFilterAn();
    }));
    $("#g-anwenden").addEventListener("click", () => this.wendeFilterAn());
    $("#g-zuruecksetzen").addEventListener("click", () => { this.setzeFormular({}); this.wendeFilterAn(); });
    $("#g-export").addEventListener("click", () => this.exportieren());
    $$("[data-zentrum]").forEach((b) => b.addEventListener("click", () => {
      $$("[data-zentrum]").forEach((x) => x.classList.toggle("aktiv", x === b));
      this.zentrum = b.dataset.zentrum as "sonne" | "sgra";
      if (this.zentrum === "sgra" && !$<HTMLInputElement>("#s-modell").checked) {
        $<HTMLInputElement>("#s-modell").checked = true;     // in der Gesamtansicht hilft das Schema zur Orientierung
        this.k.karte.zeigeModell(true);
      }
      this.startansicht();
    }));
    $<HTMLInputElement>("#s-modell").addEventListener("change", (e) => this.k.karte.zeigeModell((e.target as HTMLInputElement).checked));
  }

  // ---------------------------------------------------------------- Aktivieren & Status
  async aktivieren(): Promise<void> {
    await this.aktualisiereStatus();
    this.ladeObjekte();
    const schluessel = `${this.quelle}|${JSON.stringify(this.filter)}`;
    const hatSterne = (this.status?.kataloge[this.quelle].sterne ?? 0) > 0;
    if (hatSterne && (this.geladenFuer !== schluessel || !this.global)) {
      await this.laden(true);
    } else if (hatSterne && this.global) {
      this.zeigeGlobal(true);
    } else {
      // Noch keine Sterne: trotzdem die echten Objektkataloge zeigen (weiter Blick, ~8 kpc)
      this.global = leeresFeld();
      this.rest = false;
      this.ausdehnung = 8000;
      this.k.zeigeAnsicht(this.ansicht(this.global), this.ansichtOptionen(true));
      this.k.plakette(`<span class="punkt" style="background:var(--text-3);box-shadow:none"></span>${t(this.quelle === "demo" ? "galaxis.demoLeer" : "galaxis.katalogLeer")}`, this.quelle === "demo");
    }
  }

  private async aktualisiereStatus(): Promise<void> {
    clearTimeout(this.pollTimer);
    try {
      this.status = await galaxisApi.status();
    } catch (e) {
      // Server kurz weg (z. B. Neustart): einmal melden, aber IMMER weiter nachfragen
      if (!this.serverWeg) this.k.meldung(t("galaxis.serverWeg", { fehler: (e as Error).message }), true);
      this.serverWeg = true;
      this.pollTimer = window.setTimeout(() => this.pollen(), nachfrageAbstand(false, true));
      return;
    }
    if (this.serverWeg) { this.serverWeg = false; this.k.meldung(t("galaxis.serverDa")); }
    this.zeigeKatalog();
    const laeuft = Object.values(this.status.downloads).some((d) => d.status === "laeuft" || d.status === "wartet")
      || this.status.demo_status === "laeuft";
    // Auch ohne laufenden Download ab und zu nachsehen (er kann in einem anderen Fenster gestartet werden)
    this.pollTimer = window.setTimeout(() => this.pollen(), nachfrageAbstand(laeuft, false));
  }

  private async pollen(): Promise<void> {
    const vorher = this.status;
    await this.aktualisiereStatus();
    const st = this.status!;
    // Demo gerade fertig geworden -> automatisch anzeigen
    if (vorher?.demo_status === "laeuft" && st.demo_status === "fertig" && this.quelle === "demo" && this.k.aktiv()) {
      this.k.meldung(t("galaxis.demoErzeugt"));
      await this.laden(true);
    }
    // Ein Download (DR3 oder DR4) hat gerade aufgehört -> melden und Ansicht auffrischen.
    // Neue Detektor-Auswertung (Zwischenstand) -> ebenfalls auffrischen, damit die
    // gerade geladenen Sterne ihre Markierungen bekommen.
    for (const r of ["dr3", "dr4"] as const) {
      const alt = vorher?.downloads[r], neu = st.downloads[r];
      const aufgehoert = alt?.status === "laeuft" && neu.status !== "laeuft";
      const neueAuswertung = vorher?.kataloge[r]?.auswertung?.ausgewertet_am !== st.kataloge[r]?.auswertung?.ausgewertet_am
        && !!st.kataloge[r]?.auswertung;
      if (aufgehoert) this.k.meldung(`${r.toUpperCase()}: ${neu.meldung}`, neu.status === "fehler" || neu.status === "pausiert");
      // Neue Kachel gespeichert -> Karte nachladen (Kamera, Zeit und Auswahl bleiben). Kurz auf die
      // Auswertung warten, damit die neuen Sterne gleich MIT Markierungen erscheinen (nur einmal laden).
      const dazu = (st.kataloge[r]?.sterne ?? 0) - (vorher?.kataloge[r]?.sterne ?? 0);
      if (this.quelle !== r) continue;
      if (dazu > 0) { this.neueSterne += dazu; this.neueSterneSeit ||= Date.now(); }
      const zuLange = this.neueSterneSeit > 0 && Date.now() - this.neueSterneSeit > WARTEN_AUF_AUSWERTUNG_MS;
      if ((aufgehoert || neueAuswertung || zuLange) && this.k.aktiv() && st.kataloge[r].sterne) {
        const gemeldet = this.neueSterne;
        this.neueSterne = 0; this.neueSterneSeit = 0;
        await this.laden(false);
        if (gemeldet > 0 && !aufgehoert) this.k.meldung(t("galaxis.neueSterne", { n: ganz(gemeldet) }));
      }
    }
  }

  private zeigeKatalog(): void {
    const st = this.status;
    if (!st) return;
    const kat = st.kataloge[this.quelle];
    if (!kat) return;                 // z. B. während eines Server-Neustarts mit altem Stand
    const echt = this.quelle !== "demo";
    const d = echt ? st.downloads[this.quelle as "dr3" | "dr4"] : st.downloads.dr3;
    const zeilen = st.schichten.map((s) => {
      const info = kat.schichten[s.name] ?? { kacheln: 0, bytes: 0 };
      const anteil = echt ? info.kacheln / d.kacheln_pro_schicht : info.kacheln ? 1 : 0;
      return `<div class="schicht-zeile"><div class="kopf-z"><b>${esc(s.titel)}</b>
          <span class="mono">${echt ? t("galaxis.kacheln", { n: info.kacheln, gesamt: d.kacheln_pro_schicht }) : ""}</span></div>
        <div class="mono">${t("galaxis.schichtZeile", { n: ganz(info.sterne ?? 0), mb: mb(info.bytes), quelle: s.entfernung === "parallaxe" ? t("panel.parallaxe") : "Bailer-Jones" })}</div>
        <div class="balken-hg"><div style="width:${Math.round(anteil * 100)}%"></div></div></div>`;
    }).join("");
    const a = kat.auswertung;
    const auswertung = !kat.sterne ? "" : a
      ? `<div class="kleingedruckt"><b>${t("galaxis.detektoren")}</b> ${t("galaxis.ausgewertet", { n: ganz(a.sterne) })} · `
        + `${t("galaxis.markierungen", { n: ganz(Object.values(a.treffer).reduce((s, n) => s + n, 0)) })} · `
        + (a.unzuverlaessig !== undefined ? t("galaxis.unzuverlaessig", { n: ganz(a.unzuverlaessig) }) + (a.ohne_vertrauenswert ? t("galaxis.ungeprueft", { n: ganz(a.ohne_vertrauenswert) }) : "") + " · " : "")
        + `${esc(a.ausgewertet_am.replace("T", " ").replace("+00:00", " UTC"))}`
        + (a.vollstaendig === false ? ` · ${t("galaxis.zwischenstand")}` : "")
        + `</div>` + fehlalarmZeilen(a, st.detektoren)
      : `<div class="kleingedruckt"><b>${t("galaxis.detektoren")}</b> ${t("galaxis.nichtAusgewertet")}</div>`;
    $("#g-katalog").innerHTML = zeilen + auswertung + `<div class="kleingedruckt">${this.quelle === "demo"
        ? t("galaxis.insgesamtDemo", { n: ganz(kat.sterne) })
        : t("galaxis.insgesamt", { n: ganz(kat.sterne), quelle: this.quelle.toUpperCase(), tabelle: esc(d.tabelle) })}</div>`
      + (this.quelle === "dr4" ? `<p class="hinweis">${t("galaxis.dr4Hinweis")}</p>` : "");

    let knoepfe = "", text = "";
    if (echt) {
      const laeuft = d.status === "laeuft" || d.status === "wartet";
      const fertig = st.schichten.every((s) => (kat.schichten[s.name]?.kacheln ?? 0) >= d.kacheln_pro_schicht);
      knoepfe = laeuft && d.stopp_angefordert
        ? `<button class="knopf" disabled>${t("galaxis.wirdAngehalten")}</button>`
        : laeuft
        ? `<button id="g-stopp" class="knopf geist">${t("galaxis.anhalten")}</button>`
        : `<button id="g-start" class="knopf haupt" ${fertig ? "disabled" : ""}>${t(kat.sterne ? "galaxis.fortsetzen" : "galaxis.laden", { quelle: this.quelle.toUpperCase() })}</button>`;
      if (kat.sterne) knoepfe += `<button id="g-neu" class="knopf geist" title="${t("galaxis.ansichtTitel")}">${t("galaxis.ansicht")}</button>`
        + `<button id="g-auswerten" class="knopf geist" title="${t("galaxis.auswertenTitel")}">${t("galaxis.auswerten")}</button>`;
      const rest = d.restzeit_s ? ` · ${t("galaxis.restzeit", { dauer: dauerText(d.restzeit_s) })}` : "";
      text = (d.meldung ? esc(d.meldung).replace(/\n/g, "<br>") : t("galaxis.ladeHinweis")) + rest;
      if (d.status === "pausiert") text = `<span style="color:var(--gelb)">${t("galaxis.pausiert")}</span> ${text}`;
      // Anmeldung beim Archiv: eigene Warteschlange statt der gemeinsamen anonymen
      const a = st.archiv;
      const anmeldung = a.fehler ? `<span style="color:var(--rot)">✕ ${esc(a.fehler)}</span>`
        : a.angemeldet ? t("galaxis.angemeldet", { benutzer: esc(a.benutzer) })
        : a.datei_vorhanden ? t("galaxis.zugangDa")
        : t("galaxis.anonym");
      text += `<br><br><b>${t("panel.gaiaArchiv")}:</b> ${anmeldung}`;
    } else {
      knoepfe = st.demo_status === "laeuft"
        ? `<button class="knopf haupt" disabled>${t("galaxis.erzeugeDemo")}</button>`
        : `<button id="g-demo" class="knopf ${kat.sterne ? "geist" : "haupt"}">${t(kat.sterne ? "galaxis.demoNeu" : "galaxis.demoErzeugen")}</button>`;
      // Gleiche Bedienung wie bei DR3/DR4
      if (kat.sterne && st.demo_status !== "laeuft") knoepfe += `<button id="g-neu" class="knopf geist" title="${t("galaxis.ansichtTitel")}">${t("galaxis.ansicht")}</button>`
        + `<button id="g-auswerten" class="knopf geist" title="${t("galaxis.auswertenTitel")}">${t("galaxis.auswerten")}</button>`;
      text = t("galaxis.demoText");
    }
    $("#g-aktionen").innerHTML = knoepfe;
    $("#g-meldung").innerHTML = text;
    const release = this.quelle === "dr4" ? "dr4" : "dr3";
    $("#g-start")?.addEventListener("click", async () => { await galaxisApi.download("start", release); this.aktualisiereStatus(); });
    $("#g-stopp")?.addEventListener("click", async (e) => {
      // Sofort sichtbar reagieren – das eigentliche Abbrechen dauert ein paar Sekunden
      const knopf = e.currentTarget as HTMLButtonElement;
      knopf.disabled = true;
      knopf.textContent = t("galaxis.wirdAngehalten");
      await galaxisApi.download("stopp", release);
      this.aktualisiereStatus();
    });
    $("#g-neu")?.addEventListener("click", () => this.laden(false));
    $("#g-auswerten")?.addEventListener("click", async (e) => {
      const knopf = e.currentTarget as HTMLButtonElement;
      knopf.disabled = true;
      knopf.textContent = t("galaxis.werteAus");
      try {
        await galaxisApi.auswerten(this.quelle);
        this.k.meldung(t("galaxis.ausgewertetMeldung"));
        await this.aktualisiereStatus();
        await this.laden(false);
      } catch (err) {
        this.k.meldung(t("galaxis.auswertungFehler", { fehler: (err as Error).message }), true);
        await this.aktualisiereStatus();
      }
    });
    $("#g-demo")?.addEventListener("click", async () => { await galaxisApi.demo(); this.aktualisiereStatus(); });
  }

  // ---------------------------------------------------------------- Objekte
  private async ladeObjekte(): Promise<void> {
    if (this.objekteGeladen) { this.zeigeObjekte(); return; }
    try {
      const r = await galaxisApi.objekte();
      this.objekte = r.objekte;
      this.objekteGeladen = Object.keys(r.fehler).length === 0;
      if (!this.objekteGeladen) this.k.meldung(t("galaxis.katalogeFehlen", { liste: Object.keys(r.fehler).join(", ") }), true);
      this.zeigeObjekte(r.fehler);
    } catch (e) {
      $("#objekt-ebenen").innerHTML = `<p class="kleingedruckt">${t("galaxis.objekteFehler", { fehler: esc((e as Error).message) })}</p>`;
    }
  }

  private zeigeObjekte(fehler: Record<string, string> = {}): void {
    if (!this.k.aktiv()) return;
    this.k.karte.ladeObjekte(this.objekte, farbeVon);
    this.k.karte.setzeObjektSichtbar(this.objektTypen);
    const typen = this.status?.objekttypen ?? {};
    const anzahl = (typ: string) => this.objekte.filter((o) => o.typ === typ).length;
    $("#objekt-ebenen").innerHTML = Object.entries(typen).map(([typ, titel]) => `
      <div class="ebene ${this.objektTypen.has(typ) ? "" : "aus"}" data-objekttyp="${typ}">
        <span class="farbpunkt" style="color:${OBJEKT_FARBEN[typ] ?? "#fff"}"></span><span>${esc(OBJEKT_TITEL[typ] ?? titel)}</span>
        <span class="anzahl">${ganz(anzahl(typ))}</span>
        <label class="schalter"><input type="checkbox" ${this.objektTypen.has(typ) ? "checked" : ""}/><span></span></label>
        <div class="ebene-info">${esc(titel)}${fehler[typ] ? ` · <span style="color:var(--rot)">${t("galaxis.nichtErreichbar")}</span>` : ""}${typ === "maser" ? ` · ${t("galaxis.farbeArm")}` : ""}</div>
      </div>`).join("");
    $$("[data-objekttyp]").forEach((el) => el.addEventListener("click", (ev) => {
      ev.preventDefault();
      const typ = el.dataset.objekttyp!;
      if (this.objektTypen.has(typ)) this.objektTypen.delete(typ); else this.objektTypen.add(typ);
      el.classList.toggle("aus", !this.objektTypen.has(typ));
      el.querySelector<HTMLInputElement>("input")!.checked = this.objektTypen.has(typ);
      this.k.karte.setzeObjektSichtbar(this.objektTypen);
    }));
  }

  // ---------------------------------------------------------------- Sterne laden
  private ansicht(feld: SternFeld): Ansicht {
    const q = this.quelle;
    return {
      art: "galaxis", feld, planeten: this.planeten, radius: this.ausdehnung, demo: q === "demo",
      release: q === "dr4" ? "dr4" : "dr3", kandidatQuelle: { quelle: "galaxis", katalog: q },
      stern: (id) => galaxisApi.stern(q, id), live: (id) => galaxisApi.live(q, id),
      mitbeweger: {
        standard: this.status?.mitbeweger ?? { radius_pc: 10, max_dv_kms: 3 },
        suche: (id, radius, dv) => galaxisApi.mitbeweger(q, id, radius, dv),
      },
      bahn: (id) => galaxisApi.bahn(q, id),
      gruppen: {
        standard: this.status?.haufen ?? { radius_pc: 40, max_radius_pc: 150 },
        suche: (id, radius) => galaxisApi.haufen(q, id, radius),
      },
    };
  }

  private ansichtOptionen(kamera: boolean): AnsichtOptionen {
    return this.zentrum === "sgra"
      ? { kamera, zentrum: this.sgraPosition, rasterRadius: 15000, mitRichtungen: false }
      : { kamera, zentrum: new THREE.Vector3(), rasterRadius: this.rasterRadius(), mitRichtungen: true };
  }

  private rasterRadius(): number {
    return Math.min(this.ausdehnung, 15000);
  }

  async laden(kamera: boolean): Promise<void> {
    const q = this.quelle;
    this.k.plakette(`<span class="punkt" style="background:var(--signal)"></span>${t("galaxis.ladeSterne")}`, q === "demo");
    try {
      // Planeten je Katalog neu holen (DR4-Sterne haben andere Nummern als DR3)
      this.planeten = q === "demo" ? [] : await galaxisApi.planeten(q).catch(() => []);
      const r = await galaxisApi.sterne(q, this.filter);
      this.global = r.feld; this.grenze = r.grenze; this.gesamt = r.gesamt; this.rest = r.rest;
      this.detailBox = null;
      this.geladenFuer = `${q}|${JSON.stringify(this.filter)}`;
      // Ausdehnung = Entfernung, innerhalb der 98 % der Sterne liegen (Ausreißer ignorieren)
      const sortiert = Float32Array.from(r.feld.dist).filter(Number.isFinite).sort();
      this.ausdehnung = sortiert.length ? Math.max(100, sortiert[Math.floor(sortiert.length * 0.98)]) : 1000;
      if (!this.k.aktiv()) return;
      this.zeigeGlobal(kamera);
    } catch (e) {
      this.k.meldung(t("galaxis.sterneFehler", { fehler: (e as Error).message }), true);
    }
  }

  private zeigeGlobal(kamera: boolean): void {
    if (!this.global) return;
    this.k.zeigeAnsicht(this.ansicht(this.global), this.ansichtOptionen(kamera));
    this.zeigeErgebnis(0);
  }

  private zeigeErgebnis(detail: number): void {
    const n = this.global?.anzahl ?? 0;
    const stichprobe = this.rest;
    $("#g-ergebnis").innerHTML = `${t("galaxis.passen", { n: ganz(this.gesamt) })} `
      + t(stichprobe ? "galaxis.stichprobe" : "galaxis.alleGezeigt", { n: ganz(n) })
      + (detail ? ` ${t("galaxis.nachgeladen", { n: ganz(detail) })}` : stichprobe ? ` ${t("galaxis.mehrBeimZoomen")}` : ".");
    // Kurz halten: die wichtigen Zahlen müssen auch in schmalen Fenstern sichtbar bleiben
    const quelle = this.quelle.toUpperCase();
    // Alle gezeigt -> nur die Zahl; sonst ausdrücklich "Stichprobe", damit niemand einen Fehler vermutet
    const sterne = n + detail >= this.gesamt
      ? t("galaxis.plaketteSterne", { n: ganz(this.gesamt) })
      : t("galaxis.plaketteStichprobe", { n: ganz(n + detail), gesamt: ganz(this.gesamt) });
    this.k.plakette(`<span class="punkt"${this.quelle === "demo" ? ' style="background:var(--signal)"' : ""}></span>${quelle} · ${sterne} · ${t("galaxis.plaketteObjekte", { n: ganz(this.objekte.length) })}`, this.quelle === "demo");
  }

  /** Kamera steht still: beim Hineinzoomen fehlende Sterne in der Umgebung nachladen. */
  async kameraRuhe(): Promise<void> {
    if (!this.global || !this.rest) return;                         // es gibt nichts nachzuladen
    const karte = this.k.karte;
    const abstand = karte.kameraAbstand;
    if (abstand > this.ausdehnung * 0.4) return;                    // zu weit weg: Übersicht reicht
    const mitte = karte.ziel;
    const halb = Math.min(Math.max(abstand * 1.4, 15), this.ausdehnung);
    const alt = this.detailBox;
    if (alt && alt.mitte.distanceTo(mitte) < alt.halb * 0.3 && Math.abs(halb / alt.halb - 1) < 0.4) return;
    const token = ++this.detailToken;
    try {
      const r = await galaxisApi.sterne(this.quelle, {
        ...this.filter, box: { x: mitte.x, y: mitte.y, z: mitte.z, halb }, ab_zufall: this.grenze });
      if (token !== this.detailToken || !this.k.aktiv() || !this.global) return;
      this.detailBox = { mitte, halb };
      const zusammen = verbinde(this.global, r.feld);
      this.k.zeigeAnsicht(this.ansicht(zusammen), { kamera: false });
      this.zeigeErgebnis(zusammen.anzahl - this.global.anzahl);
    } catch (e) {
      this.k.meldung(t("galaxis.nachladenFehler", { fehler: (e as Error).message }), true);
    }
  }

  startansicht(): void {
    const o = this.ansichtOptionen(true);
    this.k.karte.setzeZentrum(o.zentrum!, o.rasterRadius!, o.mitRichtungen!);
  }

  // ---------------------------------------------------------------- Filter
  private leseFormular(): GalaxisFilter {
    const bereiche: Record<string, [number | null, number | null]> = {};
    $$<HTMLInputElement>("[data-min]").forEach((el) => {
      const spalte = el.dataset.min!;
      const max = $<HTMLInputElement>(`[data-max="${spalte}"]`).value;
      const zahlOderNull = (s: string) => (s.trim() === "" || !Number.isFinite(Number(s)) ? null : Number(s));
      const b: [number | null, number | null] = [zahlOderNull(el.value), zahlOderNull(max)];
      if (b[0] !== null || b[1] !== null) bereiche[spalte] = b;
    });
    const alle = $$<HTMLInputElement>("[data-schicht]");
    const an = alle.filter((x) => x.checked).map((x) => x.dataset.schicht!);
    const maske = $$<HTMLInputElement>("[data-flag]").filter((x) => x.checked).reduce((m, x) => m | Number(x.dataset.flag), 0);
    return {
      schichten: an.length === alle.length ? null : an,
      bereiche, flags_maske: maske,
      entfernung_quelle: $<HTMLSelectElement>("#g-entfernung").value,
      nur_mit_rv: $<HTMLInputElement>("#g-rv").checked,
    };
  }

  private setzeFormular(f: GalaxisFilter): void {
    $$<HTMLInputElement>("[data-min], [data-max]").forEach((el) => (el.value = ""));
    for (const [spalte, [lo, hi]] of Object.entries(f.bereiche ?? {})) {
      $<HTMLInputElement>(`[data-min="${spalte}"]`).value = lo === null ? "" : String(lo);
      $<HTMLInputElement>(`[data-max="${spalte}"]`).value = hi === null ? "" : String(hi);
    }
    $$<HTMLInputElement>("[data-schicht]").forEach((x) => (x.checked = !f.schichten || f.schichten.includes(x.dataset.schicht!)));
    $$<HTMLInputElement>("[data-flag]").forEach((x) => (x.checked = !!((f.flags_maske ?? 0) & Number(x.dataset.flag))));
    $<HTMLSelectElement>("#g-entfernung").value = f.entfernung_quelle ?? "alle";
    $<HTMLInputElement>("#g-rv").checked = !!f.nur_mit_rv;
  }

  private async wendeFilterAn(): Promise<void> {
    this.filter = this.leseFormular();
    if (!(this.status?.kataloge[this.quelle].sterne)) { this.k.meldung(t("galaxis.katalogLeerMeldung")); return; }
    await this.laden(false);
    this.k.meldung(t("galaxis.filterAngewendet", { n: ganz(this.gesamt) }));
  }

  // ---------------------------------------------------------------- Suche & Export
  async suche(text: string): Promise<void> {
    const r = await galaxisApi.suche(this.quelle, text);
    if (r.art === "stern" && r.source_id) {
      let i = this.k.indexVon(r.source_id);
      if (i === undefined && this.global) {
        // Stern ist im Katalog, aber nicht in der Stichprobe -> Umgebung nachladen
        const d = await galaxisApi.stern(this.quelle, r.source_id);
        const p = d.werte as Record<string, number>;
        const umgebung = await galaxisApi.sterne(this.quelle, { box: { x: p.x, y: p.y, z: p.z, halb: 5 } });
        this.k.zeigeAnsicht(this.ansicht(verbinde(this.global, umgebung.feld)), { kamera: false });
        i = this.k.indexVon(r.source_id);
      }
      if (i !== undefined) { await this.k.waehleStern(i, true); if (r.name) this.k.meldung(t("galaxis.gefunden", { name: r.name })); }
      return;
    }
    if (r.art === "objekt" && r.objekt) {
      if (!this.objektTypen.has(r.objekt.typ)) {
        this.objektTypen.add(r.objekt.typ);
        this.zeigeObjekte();
      }
      this.k.waehleObjekt(r.objekt, true);
      return;
    }
    if (r.art === "ort" && r.ort) {
      const pos = new THREE.Vector3(r.ort.x, r.ort.y, r.ort.z);
      this.k.karte.zeigeOrt(pos, r.name ?? text);
      this.k.karte.fliegeZuPunkt(pos, Math.max(pos.length() * 0.08, 10));
      this.k.meldung(r.meldung ?? t("galaxis.positionVon", { name: r.name ?? text }));
      return;
    }
    this.k.meldung(r.meldung ?? t("galaxis.nichtsGefunden"), true);
  }

  async exportieren(): Promise<void> {
    try {
      this.k.meldung(t("galaxis.exportLaeuft"));
      const { datei, geliefert, passend } = await galaxisApi.exportiere(this.quelle, this.filter);
      const a = document.createElement("a");
      a.href = URL.createObjectURL(datei);
      a.download = `gaia_galaxis_${this.quelle}.zip`;
      a.click();
      setTimeout(() => URL.revokeObjectURL(a.href), 5000);
      if (passend > geliefert) {
        this.k.meldung(t("galaxis.exportAbgeschnitten", { n: ganz(geliefert), gesamt: ganz(passend) }), true);
      } else this.k.meldung(t("galaxis.exportFertig", { n: ganz(geliefert) }));
    } catch (e) {
      this.k.meldung(t("galaxis.exportFehler", { fehler: (e as Error).message }), true);
    }
  }
}
