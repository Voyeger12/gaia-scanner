// Argus in der Oberfläche: Reiter "Argus" (fünf Fragen, Rangliste) und Abschnitt in der Infotafel (Urteil, Begründung, ähnliche Sterne).
// Gerechnet wird auf dem Server (webapp/galaxis_argus.py). Wichtig in allen Texten: "nicht beurteilbar" ist nicht "gewöhnlich",
// und eine Meldung heißt "passt nicht zu den übrigen Messwerten", nicht "unerklärlich".

import { argusApi, type ArgusBegruendung, type ArgusFrage, type ArgusListe, type ArgusStatus, type ArgusStern, type SternFeld } from "./api";
import { $, $$ } from "./dom";
import { datenlageHtml } from "./datenlage";
import { ARGUS_FARBE, DETEKTOR_FARBEN } from "./farben";
import { esc, ganz, zahl } from "./format";
import { t, type Schluessel } from "./i18n";

const FRAGE_TEXT: Record<string, { titel: Schluessel; info: Schluessel }> = {
  Staub: { titel: "argus.staub", info: "argus.staubInfo" },
  Infrarot: { titel: "argus.infrarot", info: "argus.infrarotInfo" },
  Licht: { titel: "argus.licht", info: "argus.lichtInfo" },
  Bewegung: { titel: "argus.bewegung", info: "argus.bewegungInfo" },
  Seltenheit: { titel: "argus.seltenheit", info: "argus.seltenheitInfo" },
};
/** Welche klassischen Detektoren zu welcher Frage passen. */
const VERWANDT: Record<string, string[]> = {
  Staub: ["infrarot_ueberschuss", "infrarot_offen"], Infrarot: ["infrarot_ueberschuss", "infrarot_offen"],
  Licht: ["hr_sonderlinge"], Bewegung: ["unsichtbare_begleiter", "schnelllaeufer"], Seltenheit: ["hr_sonderlinge"],
};
const GRUND: Record<string, Schluessel> = {
  demo: "argus.grundDemo", zu_weit: "argus.grundWeit", nicht_im_paket: "argus.grundPaket", ohne_farbe: "argus.grundFarbe",
  wenig_infrarot: "argus.grundInfrarot", begleitwerte: "argus.grundBegleit", ohne_w3_w4: "argus.grundW3", messlage: "argus.grundMesslage",
};
const STOERUNG: Record<string, Schluessel> = { ausgedehnt: "argus.stoerAusgedehnt", nachbar: "argus.stoerNachbar", wise_stoerung: "argus.stoerWise" };

type Art = "mag" | "farbe" | "wert";
/** Anzeige je Messwert: Name, Einheit, Nachkommastellen und wie die Abweichung heißt. */
const MERKMAL: Record<string, { name: string | Schluessel; einheit: string; stellen: number; art: Art }> = {
  abs_g: { name: "argus.mAbsG", einheit: "mag", stellen: 2, art: "mag" }, bp_rp: { name: "BP−RP", einheit: "mag", stellen: 3, art: "farbe" },
  g_j: { name: "J", einheit: "mag", stellen: 2, art: "mag" }, g_h: { name: "H", einheit: "mag", stellen: 2, art: "mag" }, g_ks: { name: "Ks", einheit: "mag", stellen: 2, art: "mag" },
  g_w1: { name: "W1", einheit: "mag", stellen: 2, art: "mag" }, g_w2: { name: "W2", einheit: "mag", stellen: 2, art: "mag" },
  g_w3: { name: "W3", einheit: "mag", stellen: 2, art: "mag" }, g_w4: { name: "W4", einheit: "mag", stellen: 2, art: "mag" },
  lg_ruwe: { name: "RUWE", einheit: "", stellen: 2, art: "wert" }, lg_rauschen: { name: "argus.mRauschen", einheit: "mas", stellen: 2, art: "wert" },
  lg_tempo: { name: "argus.mTempo", einheit: "km/s", stellen: 1, art: "wert" }, farbguete: { name: "argus.mFarbguete", einheit: "", stellen: 3, art: "wert" },
};
/** Für die schmale Rangliste */
const KURZ: Record<string, Schluessel> = { abs_g: "argus.kAbsG", lg_rauschen: "argus.kRauschen", lg_tempo: "argus.kTempo", farbguete: "argus.kFarbguete" };
const merkmalKurz = (m: string | null): string => (m && KURZ[m] ? t(KURZ[m]) : merkmalName(m));
export const merkmalName = (m: string | null): string => {
  const x = m ? MERKMAL[m] : undefined;
  return !x ? "" : x.name.startsWith("argus.") ? t(x.name as Schluessel) : x.name;
};

/** "auffälliger als 99,97 % …": so viele Stellen, dass nie eine glatte 100 dasteht. */
export function auffaelligerAls(anteil: number): string {
  anteil = Math.max(anteil, 1e-7);                        // aus endlich vielen Vergleichssternen folgt nie genau 0
  const p = 100 * (1 - anteil);
  const stellen = Math.min(4, Math.max(0, Math.ceil(-Math.log10(anteil)) - 1));
  const grenze = 100 - 10 ** -stellen;
  return zahl(Math.min(Math.floor(p * 10 ** stellen) / 10 ** stellen, grenze), stellen);
}

/** Länge des Balkens 0..1: logarithmisch, die Meldegrenze (1 von 1 000) liegt genau in der Mitte. */
export const balken = (anteil: number): number => Math.min(1, Math.max(0.01, -Math.log10(Math.max(anteil, 1e-6)) / 6));

/** Was wurde gemessen, was hätte Argus erwartet? */
export function begruendungText(b: ArgusBegruendung): string {
  const x = MERKMAL[b.merkmal];
  if (!x) return "";
  const z = (v: number) => zahl(Math.abs(v) < 0.5 * 10 ** -x.stellen ? 0 : v, x.stellen);          // sonst stünde dort „−0,000“
  return t("argus.begruendung", { name: merkmalName(b.merkmal), gemessen: z(b.gemessen) + (x.einheit ? ` ${x.einheit}` : ""), erwartet: z(b.erwartet), von: z(b.von), bis: z(b.bis),
    abweichung: abweichungText(b.merkmal, b.gemessen - b.erwartet) });
}

/** "6,42 mag heller", "0,30 niedriger" … Argus meldet Abweichungen in beide Richtungen, darum steht die Richtung immer dabei. */
export function abweichungText(merkmal: string | null, d: number | null, stellen?: number): string {
  const x = merkmal ? MERKMAL[merkmal] : undefined;
  if (!x || d === null) return "";
  const richtung: Schluessel = x.art === "mag" ? (d < 0 ? "argus.heller" : "argus.schwaecher") : x.art === "farbe" ? (d > 0 ? "argus.roeter" : "argus.blauer") : d > 0 ? "argus.hoeher" : "argus.niedriger";
  return t(richtung, { d: zahl(Math.abs(d), stellen ?? x.stellen) + (x.einheit ? ` ${x.einheit}` : "") });
}

/** Sagt einer der klassischen Detektoren dasselbe? */
export function vergleichText(fragen: ArgusFrage[], detektoren: string[], titel: (n: string) => string): string {
  const gemeldet = fragen.filter((f) => f.gemeldet);
  if (gemeldet.length) {
    const auch = [...new Set(gemeldet.flatMap((f) => VERWANDT[f.id] ?? []))].filter((n) => detektoren.includes(n));
    return auch.length ? t("argus.auch", { namen: auch.map(titel).join(", ") }) : t(detektoren.length ? "argus.andererGrund" : "argus.nurArgus");
  }
  return detektoren.length ? t("argus.nurDetektor", { namen: detektoren.map(titel).join(", ") }) : "";
}

export interface ArgusKontext {
  /** Stern über seine Gaia-Nummer öffnen (lädt ihn nach, wenn er nicht in der Ansicht ist) */
  oeffne: (id: string) => Promise<void>;
  hebeHervor: (ids: string[]) => number;
  ebene: { an: () => boolean; schalte: (an: boolean) => void };
  demo: () => boolean;
  detektorTitel: (n: string) => string;
  meldung: (text: string, fehler?: boolean) => void;
}

export class ArgusUI {
  private status: ArgusStatus | null = null;
  private frage = "Staub";
  private liste: ArgusListe | null = null;
  private token = 0;

  constructor(private k: ArgusKontext) {}

  get vorhanden(): boolean { return this.status?.vorhanden === true; }

  async init(): Promise<void> {
    try { this.status = await argusApi.status(); } catch { this.status = null; }
    if (!this.vorhanden) {
      $("#ar-inhalt").innerHTML = `<div class="hinweis">${t("argus.fehlt")}</div>`;
      return;
    }
    $("#ar-karte").addEventListener("change", (e) => this.k.ebene.schalte((e.target as HTMLInputElement).checked));
    for (const id of ["#ar-neu", "#ar-sauber", "#ar-heller"]) $(id).addEventListener("change", () => this.ladeListe());
    $("#ar-hervor").addEventListener("click", () => {
      const n = this.k.hebeHervor(this.liste?.sterne.map((s) => s.source_id) ?? []);
      this.k.meldung(t("argus.hervorgehoben", { n: ganz(n) }));
    });
    this.zeigeFragen();
    this.zeigeGuete();
  }

  /** Beim Öffnen des Reiters: Liste erst dann laden, wenn sie jemand sehen will. */
  geoeffnet(): void {
    if (!this.vorhanden) return;
    $<HTMLInputElement>("#ar-karte").checked = this.k.ebene.an();
    if (!this.liste) this.ladeListe();
  }

  private zeigeFragen(): void {
    $("#ar-fragen").innerHTML = this.status!.fragen!.map((f) => `
      <div class="ebene ar-frage ${f.id === this.frage ? "gewaehlt" : ""}" data-frage="${f.id}" role="button" tabindex="0" aria-pressed="${f.id === this.frage}">
        <span class="farbpunkt" style="color:${ARGUS_FARBE}"></span><span>${t(FRAGE_TEXT[f.id].titel)}</span><span class="anzahl">${ganz(f.gemeldet)}</span>
      </div>`).join("");
    $("#ar-info").innerHTML = t(FRAGE_TEXT[this.frage].info);
    $("#ar-grenze").classList.toggle("versteckt", this.frage !== "Licht");
    $$("[data-frage]").forEach((el) => {
      const waehle = () => {
        this.frage = el.dataset.frage!;
        $<HTMLInputElement>("#ar-heller").checked = this.frage === "Staub";      // zu schwaches W3 ist kein Staub
        this.zeigeFragen(); this.ladeListe();
      };
      el.addEventListener("click", waehle);
      el.addEventListener("keydown", (e) => { if (e.key === "Enter" || e.key === " ") { e.preventDefault(); e.stopPropagation(); waehle(); } });
    });
    // Störungen im WISE-Bild sagen nur etwas über Infrarotwerte
    for (const id of ["#ar-sauber-zeile", "#ar-heller-zeile"]) $(id).classList.toggle("versteckt", !["Staub", "Infrarot"].includes(this.frage));
  }

  private async ladeListe(): Promise<void> {
    const token = ++this.token, el = $("#ar-liste"), infrarot = ["Staub", "Infrarot"].includes(this.frage);
    el.innerHTML = `<div class="lade-text">${t("argus.laedt")}</div>`;
    try {
      const l = await argusApi.rangliste(this.frage, 100, $<HTMLInputElement>("#ar-neu").checked, infrarot && $<HTMLInputElement>("#ar-sauber").checked, infrarot && $<HTMLInputElement>("#ar-heller").checked);
      if (token !== this.token) return;                     // inzwischen wurde eine andere Frage gewählt
      this.liste = l;
      $("#ar-zahl").textContent = t("argus.passend", { n: ganz(l.passend), alle: ganz(l.durchsucht) });
      el.innerHTML = datenlageHtml(l.datenlage) + (l.sterne.map((s) => `
        <div class="zeile" data-id="${s.source_id}" title="${esc(s.source_id)}">
          <span class="id">${ganz(s.platz)} · ${esc(s.source_id)}</span><span class="wert" title="${esc(merkmalName(s.merkmal))}">${esc(merkmalKurz(s.merkmal))}</span>
          <span class="neben">${s.abweichung !== null ? `<b>${esc(abweichungText(s.merkmal, s.abweichung, s.merkmal === "farbguete" || s.merkmal === "bp_rp" ? 2 : 1))}</b> · ` : ""}${s.detektoren.map((d) => `<i class="ar-punkt" style="background:${DETEKTOR_FARBEN[d]}" title="${esc(this.k.detektorTitel(d))}"></i>`).join("")}${zahl(s.distanz_pc, 0)} pc · G ${zahl(s.phot_g_mean_mag, 1)}${
            infrarot && s.stoerungen.length ? ` · <span class="ar-warnung" title="${esc(s.stoerungen.map((x) => t(STOERUNG[x])).join(" · "))}">${t("argus.stoerKurz")}</span>` : ""}</span>
        </div>`).join("") || `<p class="kleingedruckt">${t("argus.leer")}</p>`);
      el.querySelectorAll<HTMLElement>("[data-id]").forEach((z) => z.addEventListener("click", () => {
        if (this.k.demo()) { this.k.meldung(t("argus.demoListe")); return; }
        this.k.oeffne(z.dataset.id!);
      }));
    } catch (e) {
      if (token === this.token) el.innerHTML = `<div class="hinweis">${esc((e as Error).message)}</div>`;
    }
  }

  private zeigeGuete(): void {
    const g = this.status!.guete!, p = (x: number, n = 0) => `${zahl(100 * x, n)} %`;
    const zeile = (name: string, wert: string) => `<tr><td>${name}</td><td class="mono">${wert}</td></tr>`;
    $("#ar-guete").innerHTML = `<p class="kleingedruckt">${t("argus.gueteText", { n: ganz(g.pruefsterne) })}</p><table class="ar-tabelle">
      ${zeile(t("argus.gStaub"), ["0.5", "1.0", "2.0"].map((m) => p(g.aufgaben[`staub_${m}`])).join(" / "))}
      ${zeile(t("argus.gWise"), ["0.2", "0.5"].map((m) => p(g.aufgaben[`wise_${m}`])).join(" / "))}
      ${zeile(t("argus.gVertauscht"), p(g.aufgaben.vertauscht))}
      ${zeile(t("argus.gDunkel"), ["0.2", "0.5", "1.0"].map((m) => p(g.verdunkelung_nachgeprueft[m])).join(" / "))}
      ${zeile(t("argus.gScheiben", { n: ganz(g.staubscheiben.anzahl) }), `${zahl(g.staubscheiben.roc, 3)}`)}
      ${zeile(t("argus.gMelde"), p(g.meldequote_vier, 2))}</table>
      <p class="kleingedruckt">${t("argus.gueteHinweis")}</p>`;
  }

  // ---------------------------------------------------------------- Infotafel
  /** Urteil anfordern, sobald ein Stern gewählt ist: So wartet die Infotafel nicht erst auf die Sterndaten und dann auf Argus. */
  lade(id: string, quelle: "dr4" | "demo"): Promise<ArgusStern> | null {
    if (!this.vorhanden) return null;
    const urteil = argusApi.stern(quelle, id);
    urteil.catch(() => { /* der Fehler wird in imPanel gezeigt */ });
    return urteil;
  }

  /** Abschnitt "Argus" füllen. aktiv() = false, sobald ein anderer Stern gewählt ist. */
  async imPanel(el: HTMLElement | null, id: string, urteil: Promise<ArgusStern> | null, detektoren: string[], aktiv: () => boolean, feld: SternFeld): Promise<void> {
    if (!el || !urteil) { el?.remove(); return; }
    el.innerHTML = `<h3>${t("argus.titel")}</h3><div class="lade-text">${t("argus.prueft")}</div>`;
    let s: ArgusStern;
    try { s = await urteil; } catch (e) {
      if (aktiv()) el.innerHTML = `<h3>${t("argus.titel")}</h3><div class="hinweis">${esc((e as Error).message)}</div>`;
      return;
    }
    if (!aktiv()) return;
    el.innerHTML = `<h3>${t("argus.titel")}</h3>${urteilHtml(s, detektoren, this.k.detektorTitel)}`;
    if (!["demo", "zu_weit", "nicht_im_paket"].some((g) => s.gruende.includes(g))) this.aehnliche(el, id, aktiv, feld);
  }

  private aehnliche(el: HTMLElement, id: string, aktiv: () => boolean, feld: SternFeld): void {
    const knopf = document.createElement("button"), ziel = document.createElement("div");
    knopf.className = "knopf breit";
    knopf.textContent = t("argus.aehnliche");
    el.append(knopf, ziel);
    knopf.addEventListener("click", async () => {
      knopf.disabled = true;
      ziel.innerHTML = `<div class="lade-text">${t("argus.vergleicht")}</div>`;
      try {
        const r = await argusApi.aehnliche(id);
        if (!aktiv()) return;
        const auch = r.sterne.filter((s) => s.argus).length;
        ziel.innerHTML = `${datenlageHtml(r.datenlage)}<p class="kleingedruckt">${t("argus.aehnlicheText", { n: ganz(r.sterne.length), alle: ganz(r.verglichen), auch: ganz(auch) })}</p><div class="liste">${r.sterne.map((s) => `
          <div class="zeile" data-id="${s.source_id}"><span class="id">${esc(s.source_id)}</span><span class="wert">${zahl(s.distanz_pc, 0)} pc</span>
          <span class="neben">${s.argus ? `<i class="ar-punkt" style="background:${ARGUS_FARBE}" title="${esc(t("argus.gemeldet"))}"></i>` : ""}${s.detektoren.map((d) => `<i class="ar-punkt" style="background:${DETEKTOR_FARBEN[d]}" title="${esc(this.k.detektorTitel(d))}"></i>`).join("")}M<sub>G</sub> ${zahl(s.abs_g, 1)} · BP−RP ${zahl(s.bp_rp, 2)}</span></div>`).join("")}</div>`;
        ziel.querySelectorAll<HTMLElement>("[data-id]").forEach((z) => z.addEventListener("click", () => this.k.oeffne(z.dataset.id!)));
        if (feld.anzahl) this.k.hebeHervor([id, ...r.sterne.map((s) => s.source_id)]);
      } catch (e) {
        if (aktiv()) ziel.innerHTML = `<div class="hinweis">${esc((e as Error).message)}</div>`;
      } finally { knopf.disabled = false; }
    });
  }
}

/** Das Urteil als HTML: gemeldete Fragen ausführlich, die übrigen eingeklappt. */
export function urteilHtml(s: ArgusStern, detektoren: string[], titel: (n: string) => string): string {
  const gruende = s.gruende.filter((g) => g in GRUND);
  if (!s.beurteilt) return `<div class="hinweis"><b>${t("argus.nichtBeurteilbar")}</b> ${gruende.map((g) => t(GRUND[g])).join(" ")}</div>`;
  const gemeldet = s.fragen.filter((f) => f.gemeldet), rest = s.fragen.filter((f) => !f.gemeldet);
  const reihe = (f: ArgusFrage): string => {
    if (!f.beurteilbar) {
      const grund = f.id === "Staub" ? "ohne_w3_w4" : "messlage";
      return `<div class="ar-reihe"><span>${t(FRAGE_TEXT[f.id].titel)}</span><span class="dim">${t("argus.nichtBeurteilbarKurz")}</span><p>${t(GRUND[grund])}</p></div>`;
    }
    return `<div class="ar-reihe"><span>${t(FRAGE_TEXT[f.id].titel)}</span><span class="mono">${t("argus.als", { p: auffaelligerAls(f.anteil ?? 1) })}</span>
      <div class="ar-balken" title="${esc(t("argus.balkenInfo"))}"><i style="width:${100 * balken(f.anteil ?? 1)}%"></i></div>
      ${f.begruendung ? `<p>${begruendungText(f.begruendung)}</p>` : ""}</div>`;
  };
  const infrarot = gemeldet.some((f) => f.id === "Staub" || f.id === "Infrarot");
  const karten = gemeldet.map((f) => `
    <div class="treffer-karte" style="color:${ARGUS_FARBE}"><div class="t">${t(FRAGE_TEXT[f.id].titel)}<span class="mono">${f.platz ? t("argus.platz", { n: ganz(f.platz) }) : ""}</span></div>
      <p>${t("argus.auffaelligAls", { p: auffaelligerAls(f.anteil ?? 0) })}</p>
      ${f.begruendung ? `<p class="mono" style="font-size:11.5px">${begruendungText(f.begruendung)}</p>` : f.id === "Seltenheit" ? `<p>${t("argus.seltenText")}</p>` : ""}
      ${f.id === "Licht" && f.begruendung?.merkmal === "abs_g" ? `<p><b>${t("argus.vorsicht")}</b> ${t("argus.lichtGrenze")}</p>` : ""}</div>`).join("");
  const vergleich = vergleichText(s.fragen, detektoren, titel);
  return `${karten || `<p class="kleingedruckt">${t("argus.keineMeldung")}</p>`}
    ${infrarot && s.stoerungen.length ? `<div class="hinweis"><b>${t("argus.vorsicht")}</b> ${s.stoerungen.map((x) => t(STOERUNG[x])).join(" ")}</div>` : ""}
    ${vergleich ? `<p class="kleingedruckt">${esc(vergleich)}</p>` : ""}
    ${rest.length ? `<details class="erweitert"><summary>${t(gemeldet.length ? "argus.uebrige" : "argus.alleFragen")}</summary>${rest.map(reihe).join("")}</details>` : ""}`;
}
