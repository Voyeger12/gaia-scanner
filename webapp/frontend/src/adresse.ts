// Teilbare Links: die Ansicht in der Adresszeile. Schreiben und Lesen stehen hier nebeneinander und sind Gegenstücke (adresse.test.ts).
//   quelle=dr4|demo   zentrum=sonne|sgra   demo=1 (= quelle=demo)   suche=TEXT   reiter=NAME
//   zeitmodus=nah|kosmisch   zeit=JAHRE   panel=0 (Infotafel schließen)   drehen=0 (Drehung aus)
// Unbekannte Werte werden ignoriert: Ein Link kommt von außen und darf nichts Unerwartetes einstellen.

import type { ZeitModus } from "./karte/sternschicht";

export type Quelle = "dr4" | "demo";
export type Zentrum = "sonne" | "sgra";
export const REITER = ["g-daten", "g-filter", "ebenen", "argus", "pruefung"] as const;

export interface Adresse {
  quelle?: Quelle; zentrum?: Zentrum; suche?: string; reiter?: string;
  zeitmodus?: ZeitModus; zeit?: number; ohnePanel?: boolean; drehen?: boolean;
}

const eines = <T extends string>(wert: string | null, erlaubt: readonly T[]): T | undefined => erlaubt.find((e) => e === wert);

/** null = die Adresse beschreibt keine Ansicht (normaler Start). */
export function liesAdresse(text: string): Adresse | null {
  const p = new URLSearchParams(text);
  // "modus" stammt aus älteren Links: Es gibt nur noch die Galaxis, der Link soll sie aber weiterhin direkt öffnen
  if (!["modus", "quelle", "zentrum", "suche", "reiter", "zeit", "zeitmodus", "demo"].some((n) => p.has(n))) return null;
  const quelle = p.get("demo") === "1" ? "demo" : p.get("quelle");
  const zeit = Number(p.get("zeit"));
  return {
    quelle: quelle === null ? undefined : quelle === "demo" ? "demo" : "dr4",      // auch alte Links mit quelle=dr3
    zentrum: eines(p.get("zentrum"), ["sonne", "sgra"]), zeitmodus: eines(p.get("zeitmodus"), ["nah", "kosmisch"]),
    reiter: eines(p.get("reiter"), REITER), suche: p.get("suche")?.slice(0, 200) || undefined,
    zeit: Number.isFinite(zeit) && zeit !== 0 ? zeit : undefined,
    ohnePanel: p.get("panel") === "0", drehen: p.get("drehen") === "0" ? false : undefined,
  };
}

export function schreibeAdresse(s: { quelle: string; zentrum: string; sprache: string; suche: string | null; zeitmodus: ZeitModus; zeit: number;
  reiter: string | null; drehen: boolean }): string {
  const p = new URLSearchParams({ lang: s.sprache, quelle: s.quelle, zentrum: s.zentrum });
  if (s.suche) p.set("suche", s.suche);
  if (s.zeitmodus !== "nah") p.set("zeitmodus", s.zeitmodus);
  if (s.zeit) p.set("zeit", String(Math.round(s.zeit)));
  if (s.reiter && s.reiter !== REITER[0]) p.set("reiter", s.reiter);
  if (!s.drehen) p.set("drehen", "0");
  return p.toString();
}
