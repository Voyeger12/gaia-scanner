// Detail-Paneel rechts: zeigt alles über einen Stern oder einen Planeten.

import type { DoppelsternBahn, LiveDaten, Planet, SternDetails, Treffer } from "./api";
import { datenlageHtml } from "./datenlage";
import { DETEKTOR_FARBEN, PLANETEN_FARBE, planetenFarbe } from "./farben";
import { prozentZahl, esc, ganz, LICHTJAHRE_PRO_PC, zahl } from "./format";
import { t, type Schluessel } from "./i18n";

/** Feste Werte vom Server (Detektor-Ergebnisse) in der gewählten Sprache; Unbekanntes bleibt wie es ist. */
const WERT_TEXTE: Record<string, Schluessel> = {
  "zu lichtschwach": "wert.zuLichtschwach", "zu hell": "wert.zuHell", "Weißer-Zwerg-Bereich": "wert.wzBereich",
  "unter jeder Hauptreihe": "wert.unterHauptreihe",
  "extrem schnell": "wert.extremSchnell", "Halo-Stern": "wert.haloStern",
};
/** Kurznamen der Spektroskopie-Durchmusterungen (config.toml [[spektren.kataloge]]) */
const RV_QUELLEN: Record<string, string> = { apogee_dr17: "APOGEE DR17", galah_dr3: "GALAH DR3" };
export const wertText = (v: unknown): string => (WERT_TEXTE[String(v)] ? t(WERT_TEXTE[String(v)]) : String(v ?? ""));

export interface PanelAktionen {
  schliessen: () => void;
  fliegen: () => void;
  planet: (p: Planet) => void;
  zurueck?: () => void;
}

/** SIMBAD-Hauptnamen lesbarer machen: "NAME Proxima Centauri" -> "Proxima Centauri". */
export function schoenerName(name: string): string {
  return name.replace(/^NAME\s+/, "").replace(/^V\*\s+/, "").replace(/^\*\*?\s+/, "").replace(/\s+/g, " ").trim();
}

function kachel(k: string, v: string, einheit = ""): string {
  return `<div class="wert-kachel"><div class="k">${esc(k)}</div><div class="v">${v}${einheit ? ` <small>${esc(einheit)}</small>` : ""}</div></div>`;
}

/** Die wichtigsten Kennzahlen je Detektor (der Rest steht in der CSV). */
function trefferKennzahl(tr: Treffer): string {
  const w = tr.werte;
  switch (tr.detektor) {
    case "infrarot_ueberschuss": case "infrarot_offen":
      return `${zahl(w.staerke_sigma, 1)} σ`;
    case "unsichtbare_begleiter":
      return w.gaia_bahn && typeof w.ruwe !== "number" ? t("treffer.gaiaBahnKurz") : `RUWE ${zahl(w.ruwe, 2)}`;
    case "schnelllaeufer":
      return `${ganz(w.v_lsr_kms ?? w.v_tan_kms)} km/s`;
    case "hr_sonderlinge":
      return w.nachbarn_im_diagramm !== null && w.nachbarn_im_diagramm !== undefined
        ? `${t("treffer.nachbarn", { n: ganz(w.nachbarn_im_diagramm) })} ${w.richtung === "zu lichtschwach" ? "↓" : w.richtung === "zu hell" ? "↑" : ""}`
        : `${zahl(w.hr_z, 1)} σ ${w.richtung === "zu lichtschwach" ? "↓" : "↑"}`;
    default:
      return "";
  }
}

/** Art des Begleiters aus Gaias Massen (Server: detektoren.begleiter_art) */
const BEGLEITER: Record<string, Schluessel> = {
  planet: "begleiter.planet", brauner_zwerg: "begleiter.brauner_zwerg", stern: "begleiter.stern", paar: "begleiter.paar", dunkel: "begleiter.dunkel", kompakt: "begleiter.kompakt",
};

/** Warum ein Stern zu dunkel wirkt (Server: detektoren.hr_sonderlinge) */
const HR_ERKLAERUNG: Record<string, Schluessel> = { zwergenpaar: "treffer.hrPaar", farbe_normal: "treffer.hrFarbeNormal", ohne_ks: "treffer.hrOhneKs" };

/** Gaias Doppelstern-Lösung aus dem geladenen Katalog (DR4): Umlauf oder Beschleunigung, Massen beider Sterne. */
export function doppelsternAusKatalog(w: Record<string, unknown>): string {
  if (typeof w.nss_typ !== "string" || !w.nss_typ) return "";
  const z = (k: string) => (typeof w[k] === "number" ? (w[k] as number) : null);
  const spanne = (lo: number | null, hi: number | null) => (lo !== null && hi !== null ? ` <small>(${zahl(lo, 2)}–${zahl(hi, 2)})</small>` : "");
  const periode = z("nss_periode"), a = z("nss_beschleunigung"), m1 = z("m1"), m2 = z("m2"), lo = z("m2_lo");
  return `<div class="abschnitt"><h3>${t("doppel.titel")}</h3><div class="werte">
      ${periode !== null ? kachel(t("doppel.umlauf"), periode > 730 ? zahl(periode / 365.25, 2) : zahl(periode, periode < 10 ? 3 : 1), periode > 730 ? t("einheit.jahre") : t("einheit.tage")) : ""}
      ${z("nss_exzentrizitaet") !== null ? kachel(t("doppel.exzentrizitaet"), zahl(w.nss_exzentrizitaet, 2), t("doppel.kreis")) : ""}
      ${a !== null ? kachel(t("doppel.beschleunigung"), zahl(a, 2), "mas/a²") : ""}
      ${m1 !== null ? kachel(t("doppel.m1"), zahl(m1, 2) + spanne(z("m1_lo"), z("m1_hi")), "M☉") : ""}
      ${m2 !== null || lo !== null ? kachel(t("doppel.m2"), m2 !== null ? zahl(m2, 2) + spanne(lo, z("m2_hi")) : zahl(lo, 2), m2 === null ? t("doppel.mindestmasse") : "M☉") : ""}
    </div><p class="kleingedruckt">${esc(w.nss_typ)} · ${t("doppel.signifikanz", { n: zahl(w.nss_signifikanz, 0) })}${periode === null ? ` · ${t("doppel.langeBahn")}` : ""}</p></div>`;
}

/** Sicherheit des Treffers (Wahrscheinlichkeit aus Messfehlern, Server: detektoren.py) und Zusatzangaben. */
const P_SPALTE: Record<string, string> = { infrarot_ueberschuss: "p_infrarot", infrarot_offen: "p_infrarot", schnelllaeufer: "p_schnell", hr_sonderlinge: "p_hr" };
const FDR_SPALTE: Record<string, string> = { infrarot_ueberschuss: "fdr_infrarot", infrarot_offen: "fdr_infrarot", unsichtbare_begleiter: "fdr_ruwe" };
const Q_SPALTE: Record<string, string> = { infrarot_ueberschuss: "q_infrarot", infrarot_offen: "q_infrarot", unsichtbare_begleiter: "q_ruwe" };

/** Kann eine Galaxie hinter dem Stern den Überschuss vortäuschen? (Server: scanner/hintergrund.py) */
export function hintergrundText(w: Record<string, unknown>): string {
  const z = (k: string) => (typeof w[k] === "number" ? (w[k] as number) : null);
  const p = z("p_hintergrund"), faelle = z("hintergrund_faelle"), treffer = z("hintergrund_treffer"), rang = z("wise_versatz_rang"), b = z("b");
  const teile: string[] = [];
  if (p !== null && faelle !== null && treffer !== null) {
    teile.push(t("treffer.hintergrund", { mag: zahl(z("ueberschuss_mag"), 2), p: prozentText(p), faelle: faelle < 10 ? zahl(faelle, 1) : ganz(faelle), treffer: ganz(treffer) }));
    if (b !== null && Math.abs(b) < 10) teile.push(t("treffer.hintergrundEbene"));
  }
  if (rang !== null && rang < 0.05) teile.push(t("treffer.versatz", { p: rang < 0.01 ? t("treffer.unter1") : t("treffer.nurProzent", { p: ganz(100 * rang) }) }));
  return teile.join(" · ");
}

const istInfrarot = (tr: Treffer): boolean => tr.detektor === "infrarot_ueberschuss" || tr.detektor === "infrarot_offen";
/** Warum die Herkunft eines Infrarot-Überschusses offen ist (Server: detektoren.infrarot.vorbehalte) */
const VORBEHALT: Record<string, Schluessel> = {
  nachbar: "vorbehalt.nachbar", bild: "vorbehalt.bild", unter_nachweisgrenze: "vorbehalt.nachweisgrenze", fremdes_licht: "vorbehalt.fremdesLicht",
};

function trefferDetails(tr: Treffer): string {
  const basis = trefferDetailsOhneSicherheit(tr);
  const p = tr.werte[P_SPALTE[tr.detektor] ?? ""];
  const teile = [basis];
  if (typeof p === "number") teile.push(t("treffer.sicherheit", { p: prozentZahl(p) }));
  const ph = tr.werte.ks_w3_ueber_photosphaere;
  if (istInfrarot(tr) && typeof ph === "number")
    teile.push(t(tr.werte.photosphaere_bestaetigt ? "treffer.photosphaereJa" : "treffer.photosphaereNein", { m: zahl(ph, 2) }));
  if (istInfrarot(tr)) teile.push(hintergrundText(tr.werte));
  if (istInfrarot(tr) && typeof tr.werte.p_fremd === "number") teile.push(t("treffer.fremd", { p: prozentZahl(tr.werte.p_fremd) }));
  // Fehlalarm-Wahrscheinlichkeit je Detektor eigene Spalte (Infrarot und RUWE werden getrennt bewertet)
  const fdr = tr.werte[FDR_SPALTE[tr.detektor] ?? ""], q = tr.werte[Q_SPALTE[tr.detektor] ?? ""];
  if (typeof fdr === "number")
    teile.push(t("treffer.fehlalarm", { p: prozentZahl(fdr), q: prozentZahl(typeof q === "number" ? q : fdr) }));
  if (tr.detektor === "unsichtbare_begleiter" && typeof tr.werte.wackel_ae === "number")
    teile.push(t("treffer.wackeln", { mas: zahl(tr.werte.wackel_mas, 2), ae: zahl(tr.werte.wackel_ae, 2) }));
  // Zweiter, unabhängiger Nachweis (helle Sterne): Hipparcos–Gaia-Eigenbewegungsanomalie, Kervella et al. 2022
  const pma = tr.werte.pma_snr;
  if (tr.detektor === "unsichtbare_begleiter" && typeof pma === "number")
    teile.push(t(pma > 3 ? "treffer.pmaJa" : "treffer.pmaNein", { snr: zahl(pma, 1) }));
  // Über ALLE Detektoren zusammen (look-elsewhere): Benjamini-Hochberg; bei Mehrfach-Treffern Fisher
  const qg = tr.werte.q_gesamt, pk = tr.werte.p_kombiniert;
  if (typeof qg === "number") teile.push(t("treffer.qGesamt", { q: prozentText(qg) }));
  if (typeof pk === "number") teile.push(t("treffer.pKombiniert", { p: pk < 1e-4 ? pk.toExponential(1) : zahl(pk, 4) }));
  return teile.filter(Boolean).join(" · ");
}

/** Kleine Wahrscheinlichkeiten lesbar: unter 0,1 % mit Exponent. */
function prozentText(x: number): string {
  return x < 0.001 ? `${(100 * x).toExponential(1)} %` : `${zahl(100 * x, 1)} %`;
}

function trefferDetailsOhneSicherheit(tr: Treffer): string {
  const w = tr.werte;
  if (istInfrarot(tr)) {
    const teile: string[] = [];
    if (typeof w.ir_vorbehalt === "string" && w.ir_vorbehalt in VORBEHALT) teile.push(t(VORBEHALT[w.ir_vorbehalt]));
    if (w.z_ks_w3 !== null && w.z_ks_w3 !== undefined) teile.push(`Ks−W3 = ${zahl(w.ks_w3)} mag (${zahl(w.z_ks_w3, 1)} σ)`);
    if (w.z_ks_w4 !== null && w.z_ks_w4 !== undefined) teile.push(`Ks−W4 = ${zahl(w.ks_w4)} mag (${zahl(w.z_ks_w4, 1)} σ)`);
    if (w.z_w1_w3 !== null && w.z_w1_w3 !== undefined) teile.push(`W1−W3 = ${zahl(w.w1_w3)} mag (${zahl(w.z_w1_w3, 1)} σ)`);
    if (w.z_w1_w4 !== null && w.z_w1_w4 !== undefined) teile.push(`W1−W4 = ${zahl(w.w1_w4)} mag (${zahl(w.z_w1_w4, 1)} σ)`);
    if (w.ir_basis) teile.push(t("treffer.irBasis", { basis: esc(w.ir_basis) }));
    teile.push(t(w.auf_hauptreihe ? "treffer.aufHauptreihe" : "treffer.nichtHauptreihe"));
    return teile.join(" · ");
  }
  if (tr.detektor === "schnelllaeufer") {
    return t(w.v_lsr_3d ? "treffer.schnell3d" : "treffer.schnellQuer", { kategorie: esc(wertText(w.kategorie)) });
  }
  if (tr.detektor === "unsichtbare_begleiter" && w.ruwe_schwelle) {
    const teile = [w.gaia_bahn ? t("treffer.gaiaBahn") : t("treffer.ruweSchwelle", { s: zahl(w.ruwe_schwelle, 2) })];
    if (typeof w.hoehe_ueber_hauptreihe === "number") teile.push(t("treffer.ruweHoehe", { h: zahl(w.hoehe_ueber_hauptreihe, 2) }));
    if (typeof w.begleiter_art === "string" && w.begleiter_art in BEGLEITER) teile.push(t(BEGLEITER[w.begleiter_art]) + (typeof w.begleiter_falsch === "number" ? t("begleiter.falsch", { p: prozentZahl(w.begleiter_falsch) }) : ""));
    return teile.join(" · ");
  }
  if (tr.detektor === "hr_sonderlinge") {
    const teile: string[] = [];
    // Verdunkelungs-Test: tiefer als jede Hauptreihe, die Metallgehalt (nach der Bewegung) und Alter erlauben
    if ((w.hr_grund === "verdunkelt" || w.hr_grund === "beides") && typeof w.unter_hauptreihe_mag === "number")
      teile.push(t("treffer.hrVerdunkelt", { m: zahl(w.unter_hauptreihe_mag, 2), s: zahl(w.verdunkelt_sigma, 1), mh: zahl(w.min_metall, 1) }));
    if (typeof w.hr_erklaerung === "string" && w.hr_erklaerung in HR_ERKLAERUNG) teile.push(t(HR_ERKLAERUNG[w.hr_erklaerung], { m: zahl(w.ks_abweichung_mag, 2) }));
    if (w.hr_grund === "rand") teile.push(t("treffer.hrRand"));
    if (w.hr_grund !== "verdunkelt")
      teile.push(w.nachbarn_im_diagramm !== null && w.nachbarn_im_diagramm !== undefined
        ? t("treffer.hrDichte", { richtung: esc(wertText(w.richtung)), n: ganz(w.nachbarn_im_diagramm) })
        : t("treffer.hrSigma", { richtung: esc(wertText(w.richtung)) }));
    return teile.join(" · ");
  }
  return "";
}

/** TESS-Planetenkandidat am Ort des Sterns (Positionsabgleich auf dem Server). */
interface TessTreffer {
  toi: string; tic: number | null; demo?: boolean; status: string; status_text: string;
  periode_tage: number | null; radius_erde: number | null; temperatur_k: number | null; abstand_bogensek: number;
}

/** Abschnitt "TESS": null = Katalog lädt noch / nicht erreichbar, [] = kein Kandidat. */
function tessAbschnitt(tess: TessTreffer[] | null | undefined): string {
  if (tess === undefined) return "";
  if (tess === null) return `<div class="abschnitt"><h3>${t("tess.titel")}</h3><p class="kleingedruckt">${t("tess.laedt")}</p></div>`;
  if (!tess.length) return "";
  return `<div class="abschnitt"><h3>${t("tess.titel")}</h3>${tess.map((k) => `
    <div class="treffer-karte" style="color:${k.status === "FP" || k.status === "FA" ? "var(--text-3)" : PLANETEN_FARBE}">
      <div class="t">TOI-${esc(k.toi)}<span class="mono">${esc(k.status || "?")}</span></div>
      <p>${k.demo ? `<b>${t("tess.demo")}</b> · ` : ""}${esc(k.status_text)}${k.periode_tage !== null ? ` · ${t("tess.umlauf", { n: zahl(k.periode_tage, 2) })}` : ""}${k.radius_erde !== null ? ` · ${t("tess.erdradien", { n: zahl(k.radius_erde, 1) })}` : ""}${k.temperatur_k !== null ? ` · ~${ganz(k.temperatur_k)} K` : ""}</p>
      <p class="mono" style="font-size:11.5px">${t("tess.abgleich", { n: zahl(k.abstand_bogensek, 2) })}${k.tic ? ` · <a href="https://exofop.ipac.caltech.edu/tess/target.php?id=${k.tic}" target="_blank" rel="noopener">ExoFOP TIC ${k.tic}</a>` : ""}</p>
    </div>`).join("")}</div>`;
}

export function zeigeStern(el: HTMLElement, d: SternDetails, titel: string, a: PanelAktionen): (live: LiveDaten | "laedt" | Error) => void {
  const w = d.werte;
  const tess = (w as Record<string, unknown>).tess as TessTreffer[] | null | undefined;
  const dist = w.distanz_pc as number;
  const chips = [
    ...d.treffer.map((tr) => `<span style="color:${DETEKTOR_FARBEN[tr.detektor]}">${esc(tr.titel)}</span>`),
    d.planeten.length ? `<span style="color:${PLANETEN_FARBE}">${t(d.planeten.length > 1 ? "tooltip.planeten" : "tooltip.planet", { n: d.planeten.length })}</span>` : "",
    w.ist_weisser_zwerg ? `<span style="color:#cfd8ff">${t("panel.weisserZwerg")}</span>` : "",
    w.unzuverlaessig ? `<span style="color:#b0a79e">${t("panel.unzuverlaessig")}</span>` : "",
    tess?.some((k) => k.status !== "FP" && k.status !== "FA") ? `<span style="color:${PLANETEN_FARBE}">${t("panel.tessKandidat")}</span>` : "",
  ].join("");

  const vRad = w.radial_velocity as number | null;
  /** Herkunft der Radialgeschwindigkeit, wenn sie NICHT von Gaia stammt (Spektroskopie, siehe spektren.py) */
  const rvHerkunft = (q: string | null) => (q && q !== "gaia" ? ` · ${RV_QUELLEN[q] ?? q}` : "");   // kachel() maskiert
  el.innerHTML = `
    <div class="kopfbereich">
      <button class="mini" data-aktion="schliessen" title="${t("panel.schliessen")}">✕</button>
      <div class="objekt-art" id="p-art">${d.demo ? t("panel.demoStern") : w.ist_weisser_zwerg ? t("panel.weisserZwerg") : t("panel.stern")}</div>
      <div class="objekt-name" id="p-name">${esc(titel)}</div>
      <div class="objekt-id">Gaia ${esc(d.release.toUpperCase())} ${esc(w.source_id)}
        <button class="mini" data-aktion="kopieren" title="${t("panel.idKopieren")}">⧉</button>
        <button class="mini" data-aktion="fliegen" title="${t("panel.hinfliegen")}">◎</button></div>
      <div class="abzeichen">${chips}</div>
    </div>
    <div class="detail-inhalt">
      ${datenlageHtml(d.datenlage)}
      ${d.treffer.length ? `<div class="abschnitt"><h3>${t("panel.auffaelligkeiten")}</h3>${d.treffer.map((tr) => `
        <div class="treffer-karte" style="color:${DETEKTOR_FARBEN[tr.detektor]}">
          <div class="t">${esc(tr.titel)}<span class="mono">${trefferKennzahl(tr)}</span></div>
          <p>${esc(tr.bedeutung)}</p>
          ${trefferDetails(tr) ? `<p class="mono" style="font-size:11.5px">${trefferDetails(tr)}</p>` : ""}
          <p><b>${t("panel.natuerlich")}</b> ${esc(tr.natuerlich)}</p>
        </div>`).join("")}</div>` : ""}

      <div class="abschnitt ohne-statisch" id="p-argus"></div>

      <div class="abschnitt" id="p-pruefung"></div>

      <div class="abschnitt" id="p-mitbeweger"></div>

      <div class="abschnitt" id="p-gruppen"></div>

      ${doppelsternAusKatalog(w)}
      ${d.demo ? "" : `<div class="abschnitt ohne-statisch" id="p-lichtkurve"></div>`}
      <div class="abschnitt" id="p-bahn"></div>

      ${d.planeten.length ? `<div class="abschnitt"><h3>${t("panel.planeten")}</h3>${d.planeten.map((p, i) => `
        <div class="planet-zeile" data-planet="${i}" style="color:${planetenFarbe(p.pl_eqt)}">
          <span class="kugel"></span><span style="color:var(--text)">${esc(p.pl_name)}</span>
          <span class="neben">${p.pl_orbsmax !== null ? `${zahl(p.pl_orbsmax, 3)} ${t("einheit.ae")}` : ""}</span>
        </div>`).join("")}</div>` : ""}

      ${w.unzuverlaessig ? `<div class="hinweis">${t("panel.nichtTrauen", { v: zahl(w.fidelity, 2) })}</div>` : ""}

      ${tessAbschnitt(tess)}

      <div class="abschnitt"><h3>${t("panel.position")}</h3><div class="werte">
        ${w.distanz_quelle === "bailer_jones"
          ? kachel(t("panel.entfernungGeschaetzt"), ganz(dist), `pc · ${ganz(w.distanz_lo)}–${ganz(w.distanz_hi)}`)
          : kachel(t("panel.entfernung"), zahl(dist, 2), `pc · ${zahl(dist * LICHTJAHRE_PRO_PC, 1)} ${t("einheit.lj")}`)}
        ${kachel(t("panel.parallaxe"), zahl(w.parallax, 3), `mas · S/N ${ganz(w.parallax_over_error)}`)}
        ${kachel(t("panel.lb"), `${zahl(w.l, 2)}° / ${zahl(w.b, 2)}°`)}
        ${kachel("RA / Dec", `${zahl(w.ra, 4)}° / ${zahl(w.dec, 4)}°`)}
        ${kachel(t("panel.vQuer"), zahl(w.v_tan_kms, 1), "km/s")}
        ${w.rv_quelle === "gaia_verworfen"
          ? kachel(t("panel.vRadial"), t("panel.rvVerworfen"), t("panel.rvVerworfenWert", { v: zahl(w.rv_gaia, 0), p: prozentZahl(Number(w.rv_fehlmessung)) }))
          : kachel(t("panel.vRadial"), vRad === null ? t("panel.unbekannt") : zahl(vRad, 1), vRad === null ? "" : `km/s${rvHerkunft(w.rv_quelle as string | null)}`)}
        ${kachel("RUWE", zahl(w.ruwe, 2), typeof w.ruwe !== "number" ? (w.nss_typ ? t("panel.ruweDoppelstern") : "") : w.ruwe > 1.4 ? t("panel.auffaellig") : t("panel.normal"))}
        ${typeof w.fidelity !== "number" ? "" : kachel(t("panel.vertrauen"), zahl(w.fidelity, 2), w.unzuverlaessig ? t("panel.unzuverlaessigKurz") : t("panel.solide"))}
        ${kachel(t("panel.hrAbweichung"), w.hr_z === null ? "–" : zahl(w.hr_z, 1), w.hr_z === null ? "" : "σ")}
      </div></div>

      <div class="abschnitt"><h3>${t("panel.helligkeit")}</h3><div class="werte">
        ${kachel(t("panel.gScheinbar"), zahl(w.phot_g_mean_mag, 2), "mag")}
        ${kachel(t("panel.mgAbsolut"), zahl(w.abs_g, 2), "mag")}
        ${kachel("BP − RP", zahl(w.bp_rp, 3), "mag")}
        ${kachel("WISE W1 / W2", `${zahl(w.w1mpro, 2)} / ${zahl(w.w2mpro, 2)}`)}
        ${kachel("WISE W3 / W4", `${zahl(w.w3mpro, 2)} / ${zahl(w.w4mpro, 2)}`)}
        ${kachel(t("panel.wiseQualitaet"), esc(w.ph_qual ?? "–"), esc(w.cc_flags ?? ""))}
        ${kachel("2MASS J / H", `${zahl(w.j_m, 2)} / ${zahl(w.h_m, 2)}`, "mag")}
        ${kachel("2MASS Ks", zahl(w.ks_m, 2), w.ks_m !== null && w.ks_m !== undefined && w.w3mpro !== null ? `Ks−W3 = ${zahl((w.ks_m as number) - (w.w3mpro as number), 2)}` : "mag")}
      </div></div>

      ${w.distanz_quelle === "bailer_jones" ? `<div class="hinweis">${t("panel.bjHinweis")}</div>` : ""}

      <div class="abschnitt" id="p-live"><h3>${t("panel.live")}</h3><div class="lade-text">${t("panel.liveLaedt")}</div></div>

      <div class="abschnitt"><h3>${t("panel.weiterPruefen")}</h3><div class="verweise">
        ${Object.entries(d.links).map(([n, u]) => `<a href="${esc(u)}" target="_blank" rel="noopener">${esc(n)}</a>`).join("")}
      </div></div>
    </div>`;

  el.querySelector('[data-aktion="schliessen"]')!.addEventListener("click", a.schliessen);
  el.querySelector('[data-aktion="fliegen"]')!.addEventListener("click", a.fliegen);
  el.querySelector('[data-aktion="kopieren"]')!.addEventListener("click", () => navigator.clipboard?.writeText(String(w.source_id)));
  el.querySelectorAll<HTMLElement>("[data-planet]").forEach((z) =>
    z.addEventListener("click", () => a.planet(d.planeten[Number(z.dataset.planet)])));

  // Rückgabe: Funktion, die später die Live-Daten einsetzt
  return (live) => {
    const ziel = el.querySelector("#p-live");
    if (!ziel) return;
    if (live === "laedt") return;
    if (live instanceof Error) {
      ziel.innerHTML = `<h3>${t("panel.live")}</h3><div class="hinweis">${t("panel.nichtErreichbar", { fehler: esc(live.message) })}</div>`;
      return;
    }
    if (live.hinweis) {
      ziel.innerHTML = `<h3>${t("panel.live")}</h3><div class="hinweis">${esc(live.hinweis)}</div>`;
      return;
    }
    const teile: string[] = [`<h3>${t("panel.live")}</h3>`];
    const s = live.simbad;
    if (s && !s.unbekannt) {
      const name = s.hauptname ? schoenerName(s.hauptname) : null;
      if (name) {
        const kopf = el.querySelector("#p-name");
        if (kopf && !d.planeten.length) kopf.textContent = name;
      }
      const art = el.querySelector("#p-art");
      if (art && s.objekttyp_text) art.textContent = `${s.objekttyp_text}${s.spektraltyp ? ` · ${s.spektraltyp}` : ""}`;
      teile.push(`<div class="werte">
        ${kachel(t("panel.simbadTyp"), esc(s.objekttyp_text ?? s.objekttyp ?? "–"), esc(s.objekttyp ?? ""))}
        ${kachel(t("panel.spektraltyp"), esc(s.spektraltyp ?? "–"))}</div>`);
      if (s.namen?.length) {
        teile.push(`<div class="namen" style="margin-top:8px">${s.namen.slice(0, 14).map((n) => `<code>${esc(n)}</code>`).join(" ")}${s.namen.length > 14 ? ` <span>+${s.namen.length - 14}</span>` : ""}</div>`);
      }
    } else if (s?.unbekannt) {
      teile.push(`<div class="hinweis">${t("panel.simbadUnbekannt")}</div>`);
    }
    const g = live.gaia;
    if (g) {
      const teff = (g.teff ?? g.teff_gspphot) as number | null;
      const logg = (g.logg ?? g.logg_gspphot) as number | null;
      const mh = (g.mh ?? g.mh_gspphot) as number | null;
      teile.push(`<div class="werte" style="margin-top:8px">
        ${kachel(t("panel.parallaxeFehler"), `${zahl(g.parallax, 3)} ± ${zahl(g.parallax_error, 3)}`, "mas")}
        ${kachel(t("panel.temperatur"), teff === null ? "–" : ganz(teff), teff === null ? "" : "K")}
        ${kachel("log g / [M/H]", `${zahl(logg, 2)} / ${zahl(mh, 2)}`)}
        ${kachel(t("panel.vRadialFehler"), `${zahl(g.radial_velocity, 1)} ± ${zahl(g.radial_velocity_error, 1)}`, "km/s")}
      </div>
      <details class="erweitert" style="margin-top:8px"><summary>${t("panel.alleSpalten", { n: Object.values(g).filter((v) => v !== null).length })}</summary>
        <div class="namen">${Object.entries(g).filter(([, v]) => v !== null).map(([k, v]) =>
          `<code>${esc(k)}</code>${esc(typeof v === "number" ? (Number.isInteger(v) ? v : v.toPrecision(6)) : v)}`).join("<br>")}</div></details>`);
    }
    if (live.doppelstern?.length) teile.push(doppelsternHtml(live.doppelstern));
    else if (live.doppelstern && (w.ruwe as number) > 1.4) {
      teile.push(`<p class="kleingedruckt" style="margin-top:8px">${t("panel.keineBahn")}</p>`);
    }
    for (const [quelle, text] of Object.entries(live.fehler ?? {})) {
      teile.push(`<div class="hinweis">${esc(quelle === "gaia" ? t("panel.gaiaArchiv") : quelle === "doppelstern" ? t("panel.doppelsternBahn") : "SIMBAD")}: ${esc(text.split("\n").slice(0, 3).join(" "))}</div>`);
    }
    ziel.innerHTML = teile.join("");
  };
}

/** Gaias eigene Doppelstern-Lösung(en): Umlauf, Bahnform, Massen beider Sterne. */
function doppelsternHtml(bahnen: DoppelsternBahn[]): string {
  const spanne = (w: number | null, lo: number | null, hi: number | null) =>
    w === null ? "–" : `${zahl(w, 2)}${lo !== null && hi !== null ? ` <small>(${zahl(lo, 2)}–${zahl(hi, 2)})</small>` : ""}`;
  return `<h3 style="margin-top:12px">${t("doppel.titel")}</h3>${bahnen.map((b) => {
    const dunkel = b.m2_lower !== null && b.m1 !== null && b.m2_lower > b.m1 && (b.fluxratio ?? 0) < 0.1;
    return `<div class="treffer-karte" style="color:var(--signal)">
      <div class="t">${esc(b.nss_solution_type)}<span class="mono">${b.significance !== null ? t("doppel.signifikanz", { n: zahl(b.significance, 0) }) : ""}</span></div>
      <p>${esc(b.typ_text)}</p>
      <div class="werte" style="margin-top:8px">
        ${kachel(t("doppel.umlauf"), b.period === null ? "–" : zahl(b.period, b.period < 10 ? 3 : 1), b.period === null ? "" : `${t("einheit.tage")}${b.period_error !== null ? ` ± ${zahl(b.period_error, 2)}` : ""}`)}
        ${kachel(t("doppel.exzentrizitaet"), zahl(b.eccentricity, 3), t("doppel.kreis"))}
        ${b.inclination !== null ? kachel(t("doppel.neigung"), zahl(b.inclination, 1), "°") : ""}
        ${b.mass_ratio !== null ? kachel(t("doppel.massenverhaeltnis"), zahl(b.mass_ratio, 2), "M₂/M₁") : ""}
        ${b.m1 !== null ? kachel(t("doppel.m1"), spanne(b.m1, b.m1_lower, b.m1_upper), "M☉") : ""}
        ${b.m2 !== null || b.m2_lower !== null ? kachel(t("doppel.m2"), spanne(b.m2 ?? b.m2_lower, b.m2_lower, b.m2_upper), b.m2 === null ? t("doppel.mindestmasse") : "M☉") : ""}
      </div>
      ${dunkel ? `<p>${t("doppel.dunkel")}</p>` : ""}
    </div>`;
  }).join("")}`;
}

export function zeigePlanet(el: HTMLElement, p: Planet, sternName: string, a: PanelAktionen): void {
  const farbe = planetenFarbe(p.pl_eqt);
  const typ = t(p.pl_rade === null ? "planet.exo" : p.pl_rade < 1.6 ? "planet.gestein" : p.pl_rade < 4 ? "planet.superErde"
    : p.pl_rade < 8 ? "planet.neptun" : "planet.gasriese");
  el.innerHTML = `
    <div class="kopfbereich">
      <button class="mini" data-aktion="schliessen">✕</button>
      <button class="zurueck" data-aktion="zurueck">← ${esc(sternName)}</button>
      <div class="objekt-art" style="color:${farbe}">${esc(typ)}</div>
      <div class="objekt-name">${esc(p.pl_name)}</div>
      <div class="objekt-id">${t("planet.entdeckt", { jahr: esc(p.disc_year ?? "?") })} · ${esc(p.discoverymethod ?? "")}</div>
    </div>
    <div class="detail-inhalt">
      <div class="abschnitt"><h3>${t("planet.bahn")}</h3><div class="werte">
        ${kachel(t("planet.halbachse"), zahl(p.pl_orbsmax, 4), t("einheit.ae"))}
        ${kachel(t("doppel.umlauf"), p.pl_orbper === null ? "–" : p.pl_orbper > 730 ? zahl(p.pl_orbper / 365.25, 2) : zahl(p.pl_orbper, 2), p.pl_orbper !== null && p.pl_orbper > 730 ? t("einheit.jahre") : t("einheit.tage"))}
        ${kachel(t("doppel.exzentrizitaet"), zahl(p.pl_orbeccen, 3), p.pl_orbeccen !== null && p.pl_orbeccen < 0.05 ? t("planet.fastKreis") : "")}
        ${kachel(t("planet.abstandErde"), zahl(p.sy_dist, 2), "pc")}
      </div></div>
      <div class="abschnitt"><h3>${t("planet.koerper")}</h3><div class="werte">
        ${kachel(t("planet.radius"), zahl(p.pl_rade, 2), t("planet.erdradien"))}
        ${kachel(t("planet.masse"), zahl(p.pl_bmasse, 2), t("planet.erdmassen"))}
        ${kachel(t("planet.temperatur"), p.pl_eqt === null ? "–" : ganz(p.pl_eqt), p.pl_eqt === null ? "" : `K · ${ganz((p.pl_eqt ?? 0) - 273.15)} °C`)}
        ${kachel(t("planet.dichte"), p.pl_rade && p.pl_bmasse ? zahl((5.51 * p.pl_bmasse) / p.pl_rade ** 3, 2) : "–", p.pl_rade && p.pl_bmasse ? "g/cm³" : "")}
      </div></div>
      <div class="hinweis">${t("planet.hinweis")}</div>
      <div class="abschnitt"><h3>${t("panel.weiterPruefen")}</h3><div class="verweise">
        <a href="https://exoplanetarchive.ipac.caltech.edu/overview/${encodeURIComponent(p.hostname)}" target="_blank" rel="noopener">NASA Exoplanet Archive</a>
        <a href="https://exoplanet.eu/catalog/?query=${encodeURIComponent(p.pl_name)}" target="_blank" rel="noopener">exoplanet.eu</a>
      </div></div>
    </div>`;
  el.querySelector('[data-aktion="schliessen"]')!.addEventListener("click", a.schliessen);
  el.querySelector('[data-aktion="zurueck"]')!.addEventListener("click", () => a.zurueck?.());
}

// ====================================================================== Objekte
const ARME: Record<string, Schluessel> = {
  Per: "arm.Per", Loc: "arm.Loc", LoS: "arm.LoS", SgN: "arm.SgN", SgF: "arm.SgF", ScN: "arm.ScN", ScF: "arm.ScF",
  Nor: "arm.Nor", Out: "arm.Out", OSC: "arm.OSC", "3kN": "arm.3kN", "3kF": "arm.3kF", CtN: "arm.CtN",
  AqS: "arm.AqS", CrN: "arm.CrN", Con: "arm.Con", GC: "arm.GC", "???": "panel.unbekannt",
};
export const ARM_NAME = (code: unknown) => (ARME[String(code)] ? t(ARME[String(code)]) : String(code ?? "–"));

const HAUFEN_ART: Record<string, Schluessel> = { o: "objekt.offenerHaufen", m: "objekt.bewegungsgruppe", g: "objekt.kugelsternhaufen" };

export const OBJEKT_TITEL: Record<string, string> = {
  sternhaufen: t("objekt.sternhaufen"), kugelsternhaufen: t("objekt.kugelsternhaufen"), maser: t("objekt.maser"),
  pulsar: t("objekt.pulsar"), planetensystem: t("objekt.planetensystem"),
};

const OBJEKT_ERKLAERUNG: Record<string, Schluessel> = {
  sternhaufen: "objekt.sternhaufenText", kugelsternhaufen: "objekt.kugelText", maser: "objekt.maserText",
  pulsar: "objekt.pulsarText", planetensystem: "objekt.planetensystemText",
};

export function zeigeObjekt(el: HTMLElement, o: { typ: string; name: string; l: number; b: number; distanz_pc: number; extra: Record<string, unknown> },
  r0: number, a: { schliessen: () => void; fliegen: () => void }): void {
  const e = o.extra;
  const kacheln: string[] = [
    kachel(t("panel.entfernung"), o.distanz_pc >= 1000 ? zahl(o.distanz_pc / 1000, 2) : zahl(o.distanz_pc, 1),
      `${o.distanz_pc >= 1000 ? "kpc" : "pc"} · ${ganz(o.distanz_pc * LICHTJAHRE_PRO_PC)} ${t("einheit.lj")}`),
    kachel(t("panel.lb"), `${zahl(o.l, 2)}° / ${zahl(o.b, 2)}°`),
  ];
  // Abstand zum galaktischen Zentrum (in der Ebene, Näherung wie im Backend)
  const lr = (o.l * Math.PI) / 180, br = (o.b * Math.PI) / 180;
  const x = o.distanz_pc * Math.cos(br) * Math.cos(lr), y = o.distanz_pc * Math.cos(br) * Math.sin(lr);
  kacheln.push(kachel(t("objekt.abstandZentrum"), zahl(Math.hypot(x - r0, y) / 1000, 2), "kpc"));
  kacheln.push(kachel(t("objekt.hoehe"), ganz(o.distanz_pc * Math.sin(br)), "pc"));
  let art = OBJEKT_TITEL[o.typ] ?? o.typ;
  if (o.typ === "sternhaufen") {
    art = HAUFEN_ART[String(e.Type)] ? t(HAUFEN_ART[String(e.Type)]) : art;
    kacheln.push(kachel(t("objekt.mitglieder"), ganz(e.N)));
    if (typeof e.logAge50 === "number") {
      const jahre = 10 ** e.logAge50;
      kacheln.push(kachel(t("objekt.alter"), jahre >= 1e9 ? zahl(jahre / 1e9, 2) : ganz(jahre / 1e6), t(jahre >= 1e9 ? "objekt.mrdJahre" : "objekt.mioJahre")));
    }
    kacheln.push(kachel(t("objekt.radius50"), zahl(e.r50pc, 1), "pc"));
    kacheln.push(kachel(t("objekt.qualitaet"), zahl(e.CST, 1), t(Number(e.CST) >= 5 ? "objekt.zuverlaessig" : "objekt.unsicher")));
  } else if (o.typ === "kugelsternhaufen") {
    if (e.Name) kacheln.push(kachel("Name", esc(e.Name)));
    kacheln.push(kachel(t("objekt.metall"), zahl(e["[Fe/H]"], 2), Number(e["[Fe/H]"]) < -1 ? t("objekt.metallarm") : ""));
  } else if (o.typ === "maser") {
    kacheln.push(kachel(t("objekt.spiralarm"), esc(ARM_NAME(e.Arm))));
    kacheln.push(kachel(t("objekt.parallaxeFehler"), zahl(e.e_plx, 3), "mas"));
  } else if (o.typ === "pulsar") {
    const p0 = Number(e.P0);
    if (p0 > 0) kacheln.push(kachel(t("objekt.rotation"), p0 < 0.1 ? zahl(p0 * 1000, 2) : zahl(p0, 3), p0 < 0.1 ? t("objekt.proSekunde", { n: ganz(1 / p0) }) : t("objekt.sekunden")));
    if (e.Type) kacheln.push(kachel(t("objekt.art"), esc(e.Type)));
  } else if (o.typ === "planetensystem") {
    kacheln.push(kachel(t("objekt.planeten"), ganz(e.anzahl)));
  }
  const planeten = o.typ === "planetensystem" && Array.isArray(e.planeten)
    ? `<div class="abschnitt"><h3>${t("objekt.planeten")}</h3><div class="namen">${(e.planeten as string[]).map((n) => `<code>${esc(n)}</code>`).join(" ")}</div></div>` : "";
  const simbad = `https://simbad.cds.unistra.fr/simbad/sim-id?Ident=${encodeURIComponent(o.name)}`;
  el.innerHTML = `
    <div class="kopfbereich">
      <button class="mini" data-aktion="schliessen" title="${t("panel.schliessen")}">✕</button>
      <div class="objekt-art">${esc(art)}</div>
      <div class="objekt-name">${esc(o.name)}</div>
      <div class="objekt-id"><button class="mini" data-aktion="fliegen" title="${t("panel.hinfliegen")}">◎ ${t("objekt.hinfliegen")}</button></div>
    </div>
    <div class="detail-inhalt">
      <div class="hinweis">${OBJEKT_ERKLAERUNG[o.typ] ? esc(t(OBJEKT_ERKLAERUNG[o.typ])) : ""}</div>
      <div class="abschnitt"><h3>${t("objekt.daten")}</h3><div class="werte">${kacheln.join("")}</div></div>
      ${planeten}
      <div class="abschnitt"><h3>${t("panel.weiterPruefen")}</h3><div class="verweise">
        <a href="${simbad}" target="_blank" rel="noopener">SIMBAD</a>
        <a href="https://sky.esa.int/esasky/?target=${encodeURIComponent(o.name)}&hips=DSS2+color" target="_blank" rel="noopener">ESASky</a>
        ${o.typ === "planetensystem" ? `<a href="https://exoplanetarchive.ipac.caltech.edu/overview/${encodeURIComponent(o.name)}" target="_blank" rel="noopener">NASA Exoplanet Archive</a>` : ""}
      </div></div>
    </div>`;
  el.querySelector('[data-aktion="schliessen"]')!.addEventListener("click", a.schliessen);
  el.querySelector('[data-aktion="fliegen"]')!.addEventListener("click", a.fliegen);
}
