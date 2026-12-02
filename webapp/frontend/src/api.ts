// Verbindung zum Python-Server. NUR diese Datei schickt Anfragen (wie archiv.py im Backend).

import { dekodiere } from "./binaer";

export interface DetektorInfo {
  titel: string;
  bedeutung: string;
  natuerlich: string;
  bit: number;
}

export interface ScanParameter {
  release: string;
  demo: boolean;
  radius_pc: number;
  min_parallaxe_snr: number;
  ir_sigma: number;
  ruwe_schwelle: number;
  halo_kms: number;
  hr_sigma: number;
  neu_laden: boolean;
}

export interface Konfig {
  releases: string[];
  max_radius_pc: number;
  standard: ScanParameter;
  detektoren: Record<string, DetektorInfo>;
  zitierhinweis: string;
}

export interface ScanStatus {
  id: string;
  status: "wartet" | "archiv" | "planeten" | "analyse" | "fertig" | "fehler";
  schritte: { status: string; text: string; zeit: string }[];
  fehler: string | null;
  parameter: ScanParameter;
  meta: { adql?: string | null; gaia_tabelle?: string; abgefragt_am?: string; aus_cache?: boolean; demo?: boolean };
  anzahl_sterne?: number;
  treffer?: Record<string, number>;
  mehrfach?: number;
  anzahl_planeten?: number;
}

// Spaltenweise Sterndaten (eine Liste pro Größe -> kompakt und schnell)
export interface SternDaten {
  anzahl: number;
  id: string[]; // als Text: Gaia-IDs haben 19 Stellen, JavaScript-Zahlen nur ~16 exakte
  x: number[]; y: number[]; z: number[];          // Position in pc (galaktisch)
  vx: (number | null)[]; vy: (number | null)[]; vz: (number | null)[]; // km/s
  rv_bekannt: number[];
  bp_rp: (number | null)[];
  abs_g: (number | null)[];
  g: (number | null)[];
  dist: number[];
  ruwe: (number | null)[];
  wz: number[];
  flags: number[];
  planeten: number[];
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
  fehler?: Record<string, string>;
}

export interface KandidatenListe {
  titel: string; bedeutung: string; natuerlich: string; gesamt: number;
  zeilen: Record<string, number | string | boolean | null>[];
}

export interface SuchErgebnis {
  gefunden: boolean; source_id?: string; planet?: string | null; name?: string; meldung?: string;
}

async function hole<T>(url: string, optionen?: RequestInit): Promise<T> {
  const antwort = await fetch(url, optionen);
  if (!antwort.ok) {
    let text = `${antwort.status} ${antwort.statusText}`;
    try { text = (await antwort.json()).detail ?? text; } catch { /* keine JSON-Antwort */ }
    throw new Error(typeof text === "string" ? text : JSON.stringify(text));
  }
  return antwort.json() as Promise<T>;
}

export const api = {
  konfig: () => hole<Konfig>("/api/konfig"),
  starte: (p: ScanParameter) => hole<ScanStatus>("/api/scans", {
    method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify(p),
  }),
  status: (id: string) => hole<ScanStatus>(`/api/scans/${id}`),
  sterne: (id: string) => hole<SternDaten>(`/api/scans/${id}/sterne`),
  planeten: (id: string) => hole<Planet[]>(`/api/scans/${id}/planeten`),
  kandidaten: (id: string) => hole<Record<string, KandidatenListe>>(`/api/scans/${id}/kandidaten`),
  stern: (id: string, sid: string) => hole<SternDetails>(`/api/scans/${id}/stern/${sid}`),
  live: (id: string, sid: string) => hole<LiveDaten>(`/api/scans/${id}/stern/${sid}/live`),
  suche: (id: string, q: string) => hole<SuchErgebnis>(`/api/scans/${id}/suche?q=${encodeURIComponent(q)}`),
  exportUrl: (id: string) => `/api/scans/${id}/export`,
};

// ====================================================================== Einheitliches Sternformat
// Scan-Modus (JSON) und Galaxis-Modus (binär) werden in DIESES Format übersetzt.
// Fehlende Werte sind NaN (statt null) – so passen sie in schnelle Float32Arrays.
export interface SternFeld {
  anzahl: number;
  id: string[];
  x: Float32Array; y: Float32Array; z: Float32Array;
  vx: Float32Array; vy: Float32Array; vz: Float32Array;
  bp_rp: Float32Array; abs_g: Float32Array; dist: Float32Array; ruwe: Float32Array;
  flags: Uint8Array; planeten: Uint8Array; rv_bekannt: Uint8Array;
}

const f32 = (a: (number | null)[]) => Float32Array.from(a, (v) => (v === null ? NaN : v));

export function ausScan(d: SternDaten): SternFeld {
  return {
    anzahl: d.anzahl, id: d.id,
    x: f32(d.x), y: f32(d.y), z: f32(d.z), vx: f32(d.vx), vy: f32(d.vy), vz: f32(d.vz),
    bp_rp: f32(d.bp_rp), abs_g: f32(d.abs_g), dist: f32(d.dist), ruwe: f32(d.ruwe),
    flags: Uint8Array.from(d.flags), planeten: Uint8Array.from(d.planeten), rv_bekannt: Uint8Array.from(d.rv_bekannt),
  };
}

/** Zwei Sternfelder zusammenfügen; doppelte IDs werden nur einmal übernommen. */
export function verbinde(a: SternFeld, b: SternFeld): SternFeld {
  const schon = new Set(a.id);
  const neu: number[] = [];
  for (let i = 0; i < b.anzahl; i++) if (!schon.has(b.id[i])) neu.push(i);
  const n = a.anzahl + neu.length;
  const f = (x: Float32Array, y: Float32Array) => { const r = new Float32Array(n); r.set(x); neu.forEach((j, k) => (r[a.anzahl + k] = y[j])); return r; };
  const u = (x: Uint8Array, y: Uint8Array) => { const r = new Uint8Array(n); r.set(x); neu.forEach((j, k) => (r[a.anzahl + k] = y[j])); return r; };
  return {
    anzahl: n, id: [...a.id, ...neu.map((j) => b.id[j])],
    x: f(a.x, b.x), y: f(a.y, b.y), z: f(a.z, b.z), vx: f(a.vx, b.vx), vy: f(a.vy, b.vy), vz: f(a.vz, b.vz),
    bp_rp: f(a.bp_rp, b.bp_rp), abs_g: f(a.abs_g, b.abs_g), dist: f(a.dist, b.dist), ruwe: f(a.ruwe, b.ruwe),
    flags: u(a.flags, b.flags), planeten: u(a.planeten, b.planeten), rv_bekannt: u(a.rv_bekannt, b.rv_bekannt),
  };
}

// ====================================================================== Galaxis-Modus
export type Quelle = "dr3" | "dr4" | "demo";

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
  treffer: Record<string, number>;
}

export interface KatalogStatistik {
  sterne: number;
  schichten: Record<string, { kacheln: number; bytes: number; sterne?: number }>;
  auswertung: Auswertung | null;
}

export interface DownloadStatus {
  status: string; meldung: string; schicht: string; fertig: Record<string, number>;
  kacheln_pro_schicht: number; restzeit_s: number | null; tabelle: string; stopp_angefordert: boolean;
}

export interface GalaxisStatus {
  downloads: Record<"dr3" | "dr4", DownloadStatus>;
  demo_status: string;
  archiv: { datei_vorhanden: boolean; angemeldet: boolean; benutzer: string | null; fehler: string | null };
  kataloge: Record<Quelle, KatalogStatistik>;
  schichten: { name: string; titel: string; entfernung: string }[];
  filter_spalten: Record<string, string>;
  objekttypen: Record<string, string>;
  sgra: { x: number; y: number; z: number };
  r0_pc: number;
  bahnmodell: { v_kreis_kms: number; sonne_geschw_kms: [number, number, number]; nu_sonne_pro_myr: number; skalenlaenge_pc: number };
  max_punkte: { global: number; detail: number };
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


export const galaxisApi = {
  status: () => hole<GalaxisStatus>("/api/galaxis/status"),
  download: (aktion: "start" | "stopp", release: "dr3" | "dr4") => hole("/api/galaxis/download", {
    method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify({ aktion, release }) }),
  demo: () => hole("/api/galaxis/demo", { method: "POST" }),
  auswerten: (q: Quelle) => hole<{ auswertung: Auswertung | null }>(`/api/galaxis/auswerten?quelle=${q}`, { method: "POST" }),
  objekte: () => hole<{ objekte: Objekt[]; fehler: Record<string, string> }>("/api/galaxis/objekte"),
  planeten: (q: Quelle) => hole<Planet[]>(`/api/galaxis/planeten?quelle=${q}`),
  stern: (q: Quelle, id: string) => hole<SternDetails>(`/api/galaxis/stern/${id}?quelle=${q}`),
  live: (q: Quelle, id: string) => hole<LiveDaten>(`/api/galaxis/stern/${id}/live?quelle=${q}`),
  suche: (q: Quelle, text: string) => hole<GalaxisSuche>(`/api/galaxis/suche?quelle=${q}&q=${encodeURIComponent(text)}`),

  async sterne(q: Quelle, filter: GalaxisFilter): Promise<GalaxisSterne> {
    const antwort = await fetch(`/api/galaxis/sterne?quelle=${q}`, {
      method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify(filter) });
    if (!antwort.ok) throw new Error((await antwort.json().catch(() => ({}))).detail ?? antwort.statusText);
    const { kopf, spalten: s } = dekodiere(await antwort.arrayBuffer());
    const ids = s.id as BigInt64Array;
    const feld: SternFeld = {
      anzahl: kopf.anzahl,
      id: Array.from(ids, (v) => v.toString()),     // BigInt -> Text: alle 19 Stellen exakt
      x: s.x as Float32Array, y: s.y as Float32Array, z: s.z as Float32Array,
      vx: s.vx as Float32Array, vy: s.vy as Float32Array, vz: s.vz as Float32Array,
      bp_rp: s.bp_rp as Float32Array, abs_g: s.abs_g as Float32Array,
      dist: s.distanz_pc as Float32Array, ruwe: s.ruwe as Float32Array,
      flags: s.flags as Uint8Array, planeten: s.planeten as Uint8Array, rv_bekannt: s.rv_bekannt as Uint8Array,
    };
    return { feld, gesamt: kopf.gesamt, grenze: kopf.zufall_grenze, rest: kopf.rest_vorhanden };
  },

  async exportiere(q: Quelle, filter: GalaxisFilter): Promise<Blob> {
    const antwort = await fetch(`/api/galaxis/export?quelle=${q}`, {
      method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify(filter) });
    if (!antwort.ok) throw new Error(antwort.statusText);
    return antwort.blob();
  },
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
export type KandidatQuelle = { quelle: "scan"; scan_id: string } | { quelle: "galaxis"; katalog: Quelle };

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
