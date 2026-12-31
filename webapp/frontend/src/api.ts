// Verbindung zum Python-Server. NUR diese Datei schickt Anfragen (wie archiv.py im Backend).

import { Sternnummern } from "./nummern";
import { type BinaerKopf, type Spalte, dekodiere, ohneArgusLesbar, pruefeSterne } from "./binaer";
import type { Datenlage } from "./datenlage";
import { sprache } from "./i18n";
import { NurLokal, STATISCH, statischeAntwort, sterneLaden } from "./statisch";

export interface DetektorInfo {
  titel: string;
  bedeutung: string;
  natuerlich: string;
  bit: number;
}

export interface Konfig {
  releases: string[];
  detektoren: Record<string, DetektorInfo>;
  zitierhinweis: string;
}

export interface Planet {
  pl_name: string;
  hostname: string;
  stern_id: string;
  sy_dist: number | null;
  pl_orbsmax: number | null;
  pl_orbper: number | null;
  pl_orbeccen: number | null;
  pl_rade: number | null;
  pl_bmasse: number | null;
  pl_eqt: number | null;
  discoverymethod: string | null;
  disc_year: number | null;
}

export interface Treffer {
  detektor: string;
  titel: string;
  bedeutung: string;
  natuerlich: string;
  werte: Record<string, number | string | boolean | null>;
}

export interface SternDetails {
  /** Ob Markierungen und Radialgeschwindigkeit dieses Sterns geprüft sind (scanner/datenlage.py) */
  datenlage?: Datenlage;
  werte: Record<string, number | string | boolean | null>;
  treffer: Treffer[];
  planeten: Planet[];
  release: string;
  demo: boolean;
  links: Record<string, string>;
}

export interface LiveDaten {
  hinweis?: string;
  gaia?: Record<string, number | string | boolean | null> | null;
  simbad?: {
    hauptname?: string; objekttyp?: string; objekttyp_text?: string;
    spektraltyp?: string; namen?: string[]; unbekannt?: boolean;
  } | null;
  /** Gaias eigene Doppelstern-Bahnen (null = nicht abgefragt, [] = keine) */
  doppelstern?: DoppelsternBahn[] | null;
  fehler?: Record<string, string>;
}

export interface DoppelsternBahn {
  nss_solution_type: string; typ_text: string;
  period: number | null; period_error: number | null; eccentricity: number | null; eccentricity_error: number | null;
  inclination: number | null; mass_ratio: number | null; semi_amplitude_primary: number | null; significance: number | null;
  m1: number | null; m1_lower: number | null; m1_upper: number | null;
  m2: number | null; m2_lower: number | null; m2_upper: number | null; fluxratio: number | null; combination_method: string | null;
}

/** Adresse mit Sprache: der Server antwortet dann in derselben Sprache (Detektor-Texte, Prüfungen, Meldungen). */
export function mitSprache(url: string): string {
  return `${url}${url.includes("?") ? "&" : "?"}lang=${sprache}`;
}

async function hole<T>(url: string, optionen?: RequestInit): Promise<T> {
  if (STATISCH) return statischeAntwort<T>(url);           // Online-Demo: feste Dateien statt Server
  const antwort = await fetch(mitSprache(url), optionen);
  if (!antwort.ok) {
    let text = `${antwort.status} ${antwort.statusText}`;
    try { text = (await antwort.json()).detail ?? text; } catch { /* keine JSON-Antwort */ }
    throw new Error(typeof text === "string" ? text : JSON.stringify(text));
  }
  return antwort.json() as Promise<T>;
}

export const api = {
  konfig: () => hole<Konfig>("/api/konfig"),
};

// ====================================================================== Einheitliches Sternformat
// Die Galaxis-Antwort (binär, siehe binaer.ts) wird in DIESES Format übersetzt.
// Fehlende Werte sind NaN (statt null) – so passen sie in schnelle Float32Arrays.
export interface SternFeld {
  anzahl: number;
  id: Sternnummern;
  x: Float32Array; y: Float32Array; z: Float32Array;
  vx: Float32Array; vy: Float32Array; vz: Float32Array;
  bp_rp: Float32Array; abs_g: Float32Array; dist: Float32Array; ruwe: Float32Array;
  flags: Uint8Array; planeten: Uint8Array; rv_bekannt: Uint8Array;
  argus: Uint8Array;               // Meldungen von Argus, ein Bit je Frage
  ir_farbe: Float32Array;          // W1 − W3
  fidelity: Float32Array;          // Vertrauen in die Messung 0..1
}

/** Zwei Sternfelder zusammenfügen; doppelte IDs werden nur einmal übernommen. */
export function verbinde(a: SternFeld, b: SternFeld): SternFeld {
  const schon = new Set(a.id.werte);
  const neu: number[] = [];
  for (let i = 0; i < b.anzahl; i++) if (!schon.has(b.id.werte[i])) neu.push(i);
  const n = a.anzahl + neu.length;
  const f = (x: Float32Array, y: Float32Array) => { const r = new Float32Array(n); r.set(x); neu.forEach((j, k) => (r[a.anzahl + k] = y[j])); return r; };
  const u = (x: Uint8Array, y: Uint8Array) => { const r = new Uint8Array(n); r.set(x); neu.forEach((j, k) => (r[a.anzahl + k] = y[j])); return r; };
  return {
    anzahl: n, id: a.id.ergaenzt(b.id, neu),
    x: f(a.x, b.x), y: f(a.y, b.y), z: f(a.z, b.z), vx: f(a.vx, b.vx), vy: f(a.vy, b.vy), vz: f(a.vz, b.vz),
    bp_rp: f(a.bp_rp, b.bp_rp), abs_g: f(a.abs_g, b.abs_g), dist: f(a.dist, b.dist), ruwe: f(a.ruwe, b.ruwe),
    ir_farbe: f(a.ir_farbe, b.ir_farbe), fidelity: f(a.fidelity, b.fidelity),
    flags: u(a.flags, b.flags), planeten: u(a.planeten, b.planeten), rv_bekannt: u(a.rv_bekannt, b.rv_bekannt), argus: u(a.argus, b.argus),
  };
}

// ====================================================================== Galaxis-Modus
/** Was die Karte zeigen kann. DR3 gibt es nur noch im Hintergrund (Infrarot-Zuordnung, Vergleichskataloge). */
export type Quelle = "dr4" | "demo";

export interface GalaxisFilter {
  schichten?: string[] | null;
  bereiche?: Record<string, [number | null, number | null]>;
  flags_maske?: number;
  entfernung_quelle?: string;
  nur_mit_rv?: boolean;
  box?: { x: number; y: number; z: number; halb: number } | null;
  ab_zufall?: number | null;
}

export interface Auswertung {
  ausgewertet_am: string;
  sterne: number;
  vollstaendig?: boolean;          // false = Zwischenstand während des Downloads
  unzuverlaessig?: number;         // Sterne mit unglaubwürdiger Messung (ausgeklammert)
  ohne_vertrauenswert?: number;    // Sterne, deren Qualitätswert noch fehlt
  treffer: Record<string, number>;
  /** je Detektor: wie viele Treffer schon durch Zufall/Messfehler zu erwarten sind */
  fehlalarme?: Record<string, { erwartet: number | null; bewertet?: number; methode: string; hintergrund_erwartet?: number; hintergrund_ebene?: number; hintergrund_fehler?: number; fremd_erwartet?: number; arten?: Record<string, number> }>;
  /** Detektoren, die mit einem Fehler abgebrochen sind (Name -> Fehlermeldung) */
  fehlgeschlagen?: Record<string, string>;
}

export interface KatalogStatistik {
  sterne: number;
  schichten: Record<string, { kacheln: number; bytes: number; sterne?: number }>;
  auswertung: Auswertung | null;
  beschaedigt?: string[];          // unlesbare Dateien, die der Server auslässt
  /** Worauf das Ergebnis beruht und was fehlte (scanner/datenlage.py) */
  datenlage?: Datenlage;
}

export interface DownloadStatus {
  status: string; meldung: string; schicht: string; fertig: Record<string, number>;
  kacheln_pro_schicht: number; restzeit_s: number | null; tabelle: string; stopp_angefordert: boolean;
}

export interface GalaxisStatus {
  downloads: Record<"dr4", DownloadStatus>;
  demo_status: string;
  archiv: { datei_vorhanden: boolean; angemeldet: boolean; benutzer: string | null; fehler: string | null };
  kataloge: Record<Quelle, KatalogStatistik>;
  schichten: { name: string; titel: string; entfernung: string }[];
  filter_spalten: Record<string, string>;
  objekttypen: Record<string, string>;
  sgra: { x: number; y: number; z: number };
  r0_pc: number;
  sonnenlage: { hoehe_pc: number; pekuliar_kms: [number, number, number] };   // für die kosmische Zeitachse
  max_punkte: { global: number; detail: number };
  mitbeweger: { radius_pc: number; max_dv_kms: number };
  haufen?: { radius_pc: number; max_radius_pc: number };
  detektoren: Record<string, DetektorInfo>;
}

export interface Objekt {
  typ: string; name: string; l: number; b: number; distanz_pc: number;
  x: number; y: number; z: number; extra: Record<string, unknown>;
}

export interface GalaxisSuche {
  gefunden: boolean; art?: "stern" | "objekt" | "ort"; source_id?: string; objekt?: Objekt;
  planet?: string; name?: string; ort?: { x: number; y: number; z: number }; meldung?: string;
}

export interface GalaxisSterne { feld: SternFeld; gesamt: number; grenze: number | null; rest: boolean }


export interface Mitbeweger {
  /** Worauf das Ergebnis beruht und was fehlte (scanner/datenlage.py) */
  datenlage?: Datenlage;
  anzahl: number; geprueft: number; zufall_erwartet: number; radius_pc: number; max_dv_kms: number; hinweis: string | null;
  /** davon vermutlich gravitativ gebunden (weite Doppel-/Mehrfachsterne) */
  gebunden: number; masse_sonnen: number;
  /** Ziehungen der Monte-Carlo-Rechnung (0 = Messfehler noch nicht geladen); Treffer mit ≥ 90 % Wahrscheinlichkeit */
  monte_carlo?: number; wahrscheinlich?: number;
  treffer: { source_id: string; x: number; y: number; z: number; abstand_pc: number; dv_kms: number; sicher: boolean;
    gebunden?: boolean; s_pc?: number; dv_quer_kms?: number; v_flucht_kms?: number;
    /** Wahrscheinlichkeit (0–1) unter Berücksichtigung der Messfehler */
    wahrscheinlichkeit?: number; p_gebunden?: number }[];
}

/** Genaue Bahn (galpy) – erst "rechnet", dann "fertig" mit Punkten [t_myr, x, y, z] in Kartenkoordinaten. */
export interface Dip {
  jahr: number; tiefe: number; sigma: number; tiefe_farben: number | null;
  messungen: number; urteil: "bestaetigt" | "widerlegt" | "offen";
}

/** Einzelmessungen aus Gaia DR4 (Server: scanner/lichtkurve.py) */
export interface Lichtkurve {
  status: "dips" | "schwankt" | "einzelne" | "ruhig" | "zu_wenig" | "kein_partner";
  messungen?: number; verworfen?: number; dips?: Dip[]; bestaetigt?: number; widerlegt?: number; aufhellungen?: number; aufhellungen_bestaetigt?: number;
  streuung?: number; asymmetrie?: number | null; von?: number; bis?: number; naechte?: number;
  /** [Jahr, relativer Fluss − 1, Abweichung nach unten in σ] */
  punkte?: [number, number, number][]; dr4_id?: string;
}

export interface Bahn {
  /** Worauf das Ergebnis beruht und was fehlte (scanner/datenlage.py) */
  datenlage?: Datenlage;
  status: "rechnet" | "fertig" | "fehler"; meldung?: string; c_teil?: boolean; rechenzeit_s?: number;
  punkte?: number[][]; rperi_kpc?: number; rapo_kpc?: number; zmax_kpc?: number; exzentrizitaet?: number;
  umlauf_myr?: number; ohne_radialgeschwindigkeit?: boolean; methode?: string; potential?: string;
  ro_kpc?: number; vo_kms?: number;
  /** Bahnfächer aus den Messfehlern: erst "rechnet", dann Spannweiten [16 %, 50 %, 84 %] und die Bahnen [x, y, z] */
  faecher_status?: "rechnet" | "fertig" | "fehler"; monte_carlo?: number; faecher?: number[][][];
  streuung?: Partial<Record<"rperi_kpc" | "rapo_kpc" | "zmax_kpc" | "exzentrizitaet", [number, number, number]>>;
  population: { wahrscheinlichkeit: Record<string, number>; v_lsr_kms: [number, number, number] } | null;
}

/** Gruppensuche (HDBSCAN + Konvergenzpunkt) – erst "rechnet", dann "fertig". Nur signifikante Gruppen (CST, Hunt & Reffert 2021). */
export interface Haufensuche {
  /** Worauf das Ergebnis beruht und was fehlte (scanner/datenlage.py) */
  datenlage?: Datenlage;
  status: "rechnet" | "fertig" | "fehler"; meldung?: string; rechenzeit_s?: number;
  geprueft?: number; radius_pc?: number; radius_effektiv_pc?: number; mitte?: number[];
  /** kompakte Gruppen in der Kontrollprobe mit vertauschten Bewegungen */
  zufall_gruppen?: number | null; verworfen?: number; bekannte_im_katalog?: number;
  gruppen?: {
    nr: number; anzahl: number; mitte: number[]; entfernung_pc: number; r50_pc: number; streuung_kms: number;
    /** gemeinsame 3D-Bewegung (U, V, W) – null, wenn der Anteil entlang der Sichtlinie nicht festliegt */
    v_raum: number[] | null; v_quer: number[]; mit_rv: number; erwartet: number; kontrast: number;
    /** Signifikanz nach dem Cluster-Signifikanztest von Hunt & Reffert (2021) in σ (null: nicht berechnet) */
    cst_sigma?: number | null;
    /** Mitglieder mit Wahrscheinlichkeit ≥ 50 % (Sanders 1971) und die Wahrscheinlichkeit je Mitglied */
    sichere_mitglieder?: number; p_mitglied?: number[];
    bekannt: string | null; bekannt_abstand_pc?: number; bekannt_dv_kms?: number | null; mitglieder: string[];
  }[];
}

/** Ergebnisse von scanner/validierung.py (Server: /api/galaxis/validierung). */
export interface Validierung {
  empfindlichkeit?: {
    sterne: number; anzahl_je_stufe: number;
    arten: Record<string, {
      grundrate: number; schwelle_50: number | null; stufen: { staerke: number; quote: number }[];
      karte?: { staerke: number; zeilen: string[]; spalten: string[]; quote: (number | null)[][]; anzahl: (number | null)[][] };
    }>;
  };
  goldstandard?: {
    zusammenfassung: Record<string, { gefunden: number; geprueft: number; fehlalarme: number; gegenproben: number }>;
    bahnloesungen?: { geprueft: number; gefunden: number; quote: number | null; ueber_hauptreihe: number; unabhaengig?: boolean };
    hipparcos_gaia?: { bedeutsam_im_katalog: number; ueber_hauptreihe: number; geprueft: number; auch_ruwe: number; quote: number | null } | null;
  };
  gruppensuche?: { haufen: number; gefunden?: number; nach_entfernung_pc?: Record<string, { anzahl: number; quote: number }> };
}

export const galaxisApi = {
  validierung: () => hole<Validierung>("/api/galaxis/validierung"),
  bahn: (q: Quelle, id: string) => hole<Bahn>(`/api/galaxis/bahn/${id}?quelle=${q}`),
  lichtkurve: (q: Quelle, id: string) => hole<Lichtkurve>(`/api/galaxis/lichtkurve/${id}?quelle=${q}`),
  haufen: (q: Quelle, id: string, radius: number) => hole<Haufensuche>(`/api/galaxis/haufen/${id}?quelle=${q}&radius=${radius}`),
  mitbeweger: (q: Quelle, id: string, radius: number, dv: number) =>
    hole<Mitbeweger>(`/api/galaxis/mitbeweger/${id}?quelle=${q}&radius=${radius}&dv=${dv}`),
  status: () => hole<GalaxisStatus>("/api/galaxis/status"),
  download: (aktion: "start" | "stopp", release: "dr4") => hole("/api/galaxis/download", {
    method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify({ aktion, release }) }),
  demo: () => hole("/api/galaxis/demo", { method: "POST" }),
  auswerten: (q: Quelle) => hole<{ auswertung: Auswertung | null }>(`/api/galaxis/auswerten?quelle=${q}`, { method: "POST" }),
  objekte: () => hole<{ objekte: Objekt[]; fehler: Record<string, string> }>("/api/galaxis/objekte"),
  planeten: (q: Quelle) => hole<Planet[]>(`/api/galaxis/planeten?quelle=${q}`),
  stern: (q: Quelle, id: string) => hole<SternDetails>(`/api/galaxis/stern/${id}?quelle=${q}`),
  live: (q: Quelle, id: string) => hole<LiveDaten>(`/api/galaxis/stern/${id}/live?quelle=${q}`),
  suche: (q: Quelle, text: string) => hole<GalaxisSuche>(`/api/galaxis/suche?quelle=${q}&q=${encodeURIComponent(text)}`),

  async sterne(q: Quelle, filter: GalaxisFilter): Promise<GalaxisSterne> {
    let kopf: BinaerKopf, s: Record<string, Spalte>;
    if (STATISCH) {
      // Online-Demo: immer die ganze feste Auswahl (Filter brauchen den Server; "rest_vorhanden" ist
      // false, darum fragt die Karte beim Hineinzoomen nichts nach)
      const b = await sterneLaden();
      ({ kopf, spalten: s } = ohneArgusLesbar(b.kopf, b.spalten));
    } else {
      const antwort = await fetch(mitSprache(`/api/galaxis/sterne?quelle=${q}`), {
        method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify(filter) });
      if (!antwort.ok) throw new Error((await antwort.json().catch(() => ({}))).detail ?? antwort.statusText);
      ({ kopf, spalten: s } = dekodiere(await antwort.arrayBuffer()));
    }
    const g = pruefeSterne(kopf, s);
    const feld: SternFeld = {
      anzahl: kopf.anzahl,
      id: new Sternnummern(g.id),
      x: g.x, y: g.y, z: g.z, vx: g.vx, vy: g.vy, vz: g.vz, bp_rp: g.bp_rp, abs_g: g.abs_g, dist: g.distanz_pc, ruwe: g.ruwe,
      ir_farbe: g.ir_farbe, fidelity: g.fidelity, flags: g.flags, planeten: g.planeten, rv_bekannt: g.rv_bekannt, argus: g.argus,
    };
    return { feld, gesamt: kopf.gesamt, grenze: kopf.zufall_grenze, rest: kopf.rest_vorhanden };
  },

  /** ZIP-Export; geliefert < passend heißt: an der Grenze abgeschnitten. */
  async exportiere(q: Quelle, filter: GalaxisFilter): Promise<{ datei: Blob; geliefert: number; passend: number; datenlage: string | null }> {
    if (STATISCH) throw new NurLokal();
    const antwort = await fetch(mitSprache(`/api/galaxis/export?quelle=${q}`), {
      method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify(filter) });
    if (!antwort.ok) throw new Error(antwort.statusText);
    const geliefert = Number(antwort.headers.get("X-Export-Geliefert") ?? NaN);
    const passend = Number(antwort.headers.get("X-Export-Passend") ?? NaN);
    return { datei: await antwort.blob(), geliefert, passend, datenlage: antwort.headers.get("X-Datenlage") };
  },
};

// ====================================================================== Argus (Server: webapp/galaxis_argus.py)
export interface ArgusStatus {
  vorhanden: boolean; version?: string; sterne?: number; beurteilbar?: number; max_pc?: number;
  fragen?: { id: string; bit: number; gemeldet: number; beurteilbar: number }[];
  guete?: { pruefsterne: number; treffer: number; meldequote_vier: number; luecken: number; rauschen: number; baeume: number; aufgaben: Record<string, number>;
    verdunkelung_nachgeprueft: Record<string, number>; staubscheiben: { anzahl: number; roc: number; von: number; bis: number } };
}
export interface ArgusBegruendung { merkmal: string; gemessen: number; erwartet: number; von: number; bis: number; hoeher: boolean; verdeckt: string[] }
export interface ArgusFrage { id: string; beurteilbar: boolean; gemeldet: boolean; anteil: number | null; platz: number | null; begruendung: ArgusBegruendung | null }
export interface ArgusStern { vorhanden: boolean; beurteilt: boolean; gruende: string[]; fragen: ArgusFrage[]; stoerungen: string[] }
export interface ArgusZeile {
  source_id: string; x: number; y: number; z: number; distanz_pc: number; phot_g_mean_mag: number | null; abs_g: number | null; bp_rp: number | null; detektoren: string[];
}
export interface ArgusListe { datenlage?: Datenlage; frage: string; durchsucht: number; passend: number; sterne: (ArgusZeile & { platz: number; anteil: number; gemeldet: boolean; merkmal: string | null; abweichung: number | null; stoerungen: string[] })[] }

export const argusApi = {
  status: () => hole<ArgusStatus>("/api/argus"),
  rangliste: (frage: string, anzahl: number, nurNeue: boolean, ohneStoerung: boolean, nurHeller: boolean) =>
    hole<ArgusListe>(`/api/argus/rangliste?frage=${frage}&anzahl=${anzahl}&nur_neue=${nurNeue}&ohne_stoerung=${ohneStoerung}&nur_heller=${nurHeller}`),
  stern: (q: Quelle, id: string) => hole<ArgusStern>(`/api/argus/stern/${id}?quelle=${q}`),
  aehnliche: (id: string) => hole<{ datenlage?: Datenlage; verglichen: number; sterne: (ArgusZeile & { abstand: number; argus: number })[] }>(`/api/argus/aehnliche/${id}`),
};

// ====================================================================== Anmeldung beim Gaia-Archiv
export interface AnmeldeStatus { datei_vorhanden: boolean; angemeldet: boolean; benutzer: string | null; fehler: string | null; meldung?: string }

export const anmeldeApi = {
  status: () => hole<AnmeldeStatus>("/api/anmeldung"),
  // Passwort nur im Inhalt der Anfrage (POST), nie in der Adresse
  anmelden: (benutzer: string, passwort: string) => hole<AnmeldeStatus>("/api/anmeldung", {
    method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify({ benutzer, passwort }) }),
  abmelden: () => hole<AnmeldeStatus>("/api/anmeldung", { method: "DELETE" }),
};

// ====================================================================== Kandidaten-Prüfung
export interface Pruefcheck { id: string; titel: string; art: "artefakt" | "natuerlich" | "info"; stufe: "ok" | "hinweis" | "warnung" | "unbekannt"; text: string }
export interface Kandidat {
  source_id: string; dr3_id: string | null; release: string; demo: boolean; name: string | null;
  detektoren: string[]; werte: Record<string, number | string | boolean | null>;
  status: string; status_text: string; notiz: string; hinzugefuegt: string; geprueft_am: string | null;
  pruefung: { checks: Pruefcheck[]; urteil: { kategorie: string; titel: string; text: string; gruende: string[] }; hinweis: string | null } | null;
}
export interface PruefZustand { laeuft: boolean; meldung: string; fertig: number; gesamt: number }
export type KandidatQuelle = { quelle: "galaxis"; katalog: Quelle };

export const kandidatenApi = {
  liste: () => hole<{ kandidaten: Kandidat[]; pruefung: PruefZustand; status_werte: Record<string, string> }>("/api/kandidaten"),
  hinzufuegen: (ids: string[], q: KandidatQuelle) => hole<{ neu: number; vorhanden: number; fehler: string[] }>("/api/kandidaten", {
    method: "POST", headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ eintraege: ids.map((source_id) => ({ source_id, ...q })) }) }),
  aendern: (id: string, a: { status?: string; notiz?: string }) => hole<Kandidat>(`/api/kandidaten/${id}`, {
    method: "PATCH", headers: { "Content-Type": "application/json" }, body: JSON.stringify(a) }),
  loeschen: (id: string) => hole(`/api/kandidaten/${id}`, { method: "DELETE" }),
  pruefen: (ids?: string[]) => hole<PruefZustand>("/api/kandidaten/pruefen", {
    method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify({ ids: ids ?? null }) }),
  exportUrl: "/api/kandidaten/export",
};
