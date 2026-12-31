// Online-Demo ohne Server (GitHub Pages): beantwortet die API-Anfragen aus festen Dateien,
// die webapp/statisch.py erzeugt. Eingeschaltet beim Bauen mit "npm run build:demo" (VITE_STATISCH=1).
// Was einen Server braucht (Archiv-Download, Live-Abfragen, Bahnen, Gruppensuche, Prüfliste), meldet
// hier einen verständlichen Hinweis statt eines Fehlers.

import { dekodiere, type BinaerKopf, type Spalte } from "./binaer";
import { sprache, t } from "./i18n";

export const STATISCH = import.meta.env.VITE_STATISCH === "1";
const BASIS = "./daten/";

interface Bestand { kopf: BinaerKopf; spalten: Record<string, Spalte>; index: Map<string, number> }
let bestand: Promise<Bestand> | null = null;
const json = new Map<string, Promise<unknown>>();

/** Fehler für Funktionen, die nur mit dem Python-Server gehen. */
export class NurLokal extends Error {
  constructor() { super(t("statisch.nurLokal")); }
}

function ladeJson<T>(datei: string): Promise<T> {
  if (!json.has(datei)) {
    json.set(datei, fetch(BASIS + datei).then((a) => {
      if (!a.ok) throw new Error(`${datei}: ${a.status}`);
      return a.json();
    }).catch((fehler) => {
      json.delete(datei);            // Fehlschlag nicht merken: der nächste Zugriff versucht es erneut
      throw fehler;
    }));
  }
  return json.get(datei) as Promise<T>;
}

/** gzip auspacken – mit dem Entpacker des Browsers. Manche Server packen .gz-Dateien schon selbst aus; dann bleibt alles, wie es ist. */
export async function entpacke(puffer: ArrayBuffer): Promise<ArrayBuffer> {
  const [a, b] = new Uint8Array(puffer, 0, Math.min(2, puffer.byteLength));
  if (a !== 0x1f || b !== 0x8b) return puffer;
  return new Response(new Blob([puffer]).stream().pipeThrough(new DecompressionStream("gzip"))).arrayBuffer();
}

/** Die Sterndatei (einmal geladen, danach im Speicher). */
export function sterneLaden(): Promise<Bestand> {
  if (!bestand) {
    bestand = fetch(`${BASIS}sterne.bin.gz`).then(async (a) => {
      if (!a.ok) throw new Error(`sterne.bin.gz: ${a.status}`);
      const { kopf, spalten } = dekodiere(await entpacke(await a.arrayBuffer()));
      const ids = spalten.id as BigInt64Array;
      const index = new Map<string, number>();
      for (let i = 0; i < ids.length; i++) index.set(ids[i].toString(), i);
      return { kopf, spalten, index };
    }).catch((fehler) => {
      bestand = null;                // wie oben: ein Netzaussetzer darf die Demo nicht dauerhaft lahmlegen
      throw fehler;
    });
  }
  return bestand;
}

// ------------------------------------------------------------------ Stern-Details im Browser bauen
const ZAHL_SPALTEN = ["ra", "dec", "l", "b", "parallax", "parallax_over_error", "distanz_pc", "distanz_lo", "distanz_hi",
  "v_tan_kms", "radial_velocity", "rv_gaia", "rv_fehlmessung", "phot_g_mean_mag", "abs_g", "bp_rp", "ruwe", "fidelity", "w1mpro", "w2mpro", "w3mpro",
  "w4mpro", "j_m", "h_m", "ks_m", "x", "y", "z", "vx", "vy", "vz"];

type Werte = Record<string, number | string | boolean | null>;

export function werteVon(b: Bestand, i: number): Werte {
  const w: Werte = { source_id: (b.spalten.id as BigInt64Array)[i].toString() };
  const alt = (b.spalten.dr3_id as BigInt64Array | undefined)?.[i];       // Nummer in SIMBAD & Co. (19 Stellen -> Text)
  w.dr3_source_id = alt ? alt.toString() : null;
  for (const s of Object.keys(b.spalten)) {
    if (s === "id" || s === "dr3_id") continue;
    const codes = (b.kopf.codes as Record<string, string[]> | undefined)?.[s];
    const roh = Number(b.spalten[s][i]);
    if (codes) {
      const v = codes[roh] ?? "";
      w[s] = v === "" ? null : v === "True" ? true : v === "False" ? false : v;
    } else {
      w[s] = Number.isFinite(roh) ? roh : null;
    }
  }
  for (const s of ZAHL_SPALTEN) if (!(s in w)) w[s] = null;
  const r = (b.kopf.regeln ?? {}) as { wd_steigung?: number; wd_achsenabschnitt?: number; min_vertrauen?: number };
  const g = w.abs_g as number | null, f = w.bp_rp as number | null;
  w.ist_weisser_zwerg = g !== null && f !== null && r.wd_steigung !== undefined && g > r.wd_steigung * f + (r.wd_achsenabschnitt ?? 0);
  w.unzuverlaessig = w.fidelity !== null && r.min_vertrauen !== undefined && (w.fidelity as number) < r.min_vertrauen;
  return w;
}

export function links(w: Werte): Record<string, string> {
  const l: Record<string, string> = {};
  if (w.dr3_source_id) l.SIMBAD = `https://simbad.cds.unistra.fr/simbad/sim-id?Ident=Gaia+DR3+${w.dr3_source_id}`;
  if (typeof w.ra === "number" && typeof w.dec === "number") {
    const ziel = `${w.ra.toFixed(6)}%20${w.dec.toFixed(6)}`;
    l.ESASky = `https://sky.esa.int/esasky/?target=${ziel}&hips=DSS2+color&fov=0.1&cooframe=J2000&sci=true`;
    l.Aladin = `https://aladin.cds.unistra.fr/AladinLite/?target=${ziel}&fov=0.1`;
  }
  return l;
}

interface Konfig { detektoren: Record<string, { titel: string; bedeutung: string; natuerlich: string; bit: number }> }

async function sternDetails(id: string): Promise<unknown> {
  const [b, konfig, planeten] = await Promise.all([
    sterneLaden(), ladeJson<Konfig>(`konfig_${sprache}.json`), ladeJson<{ stern_id: string }[]>("planeten.json")]);
  const i = b.index.get(id);
  if (i === undefined) throw new Error(t("statisch.nichtInAuswahl"));
  const werte = werteVon(b, i);
  const flags = Number(werte.flags ?? 0);
  const treffer = Object.entries(konfig.detektoren).filter(([, d]) => flags & d.bit)
    .map(([name, d]) => ({ detektor: name, titel: d.titel, bedeutung: d.bedeutung, natuerlich: d.natuerlich, werte }));
  // ohne "tess"-Eintrag blendet die Infotafel den TESS-Abschnitt aus (der Abgleich braucht den Server)
  return { werte, treffer, planeten: planeten.filter((p) => p.stern_id === id),
    release: "dr4", demo: false, links: links(werte) };
}

interface Objekt { typ: string; name: string; extra: Record<string, unknown> }

/** Schreibweisen angleichen: "Melotte 25", "melotte_25" und "Melotte25" meinen denselben Haufen. */
export const gleicherName = (a: unknown, b: string): boolean => {
  const n = (s: unknown) => String(s ?? "").toLowerCase().replace(/[\s_]+/g, "");
  return n(a) !== "" && n(a) === n(b);
};

async function suche(text: string): Promise<unknown> {
  const q = text.trim();
  if (!q) return { gefunden: false, meldung: t("statisch.sucheLeer") };
  if (/^\d{1,19}$/.test(q)) {
    const b = await sterneLaden();
    return b.index.has(q) ? { gefunden: true, art: "stern", source_id: q } : { gefunden: false, meldung: t("statisch.nichtInAuswahl") };
  }
  const { objekte } = await ladeJson<{ objekte: Objekt[] }>("objekte.json");
  const objekt = objekte.find((o) => gleicherName(o.name, q) || gleicherName(o.extra?.Name, q));
  if (objekt) return { gefunden: true, art: "objekt", objekt };
  const system = objekte.find((o) => o.typ === "planetensystem" && ((o.extra?.planeten as string[]) ?? []).some((p) => gleicherName(p, q)));
  if (system) return { gefunden: true, art: "objekt", objekt: system, planet: q };
  return { gefunden: false, meldung: t("statisch.sucheOffline", { q }) };
}

/** Antwort auf eine API-Adresse aus den festen Dateien. */
export async function statischeAntwort<T>(url: string): Promise<T> {
  const pfad = url.split("?")[0];
  const parameter = new URLSearchParams(url.split("?")[1] ?? "");
  if (pfad === "/api/konfig") return ladeJson<T>(`konfig_${sprache}.json`);
  if (pfad === "/api/galaxis/status") return ladeJson<T>(`status_${sprache}.json`);
  if (pfad === "/api/galaxis/objekte") return ladeJson<T>("objekte.json");
  if (pfad === "/api/galaxis/planeten") return ladeJson<T>("planeten.json");
  if (pfad === "/api/galaxis/validierung") return ladeJson<T>("validierung.json").catch(() => ({}) as T);
  if (pfad === "/api/galaxis/suche") return suche(parameter.get("q") ?? "") as Promise<T>;
  if (/^\/api\/galaxis\/stern\/\d+\/live$/.test(pfad)) return { hinweis: t("statisch.keineLiveDaten") } as T;
  const stern = pfad.match(/^\/api\/galaxis\/stern\/(\d+)$/);
  if (stern) return sternDetails(stern[1]) as Promise<T>;
  throw new NurLokal();
}
