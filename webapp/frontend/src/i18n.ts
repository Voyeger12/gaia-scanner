// Sprachen der Oberfläche (Deutsch/Englisch).
//
// Alle Texte stehen in texte/de.ts und texte/en.ts. Das englische Wörterbuch ist so getypt, dass
// TypeScript jeden fehlenden Schlüssel als Fehler meldet; ein Test prüft zusätzlich die Platzhalter.
// Gewählt wird: ?lang=en in der Adresse > gespeicherte Wahl > Sprache des Browsers > Deutsch.
// Der Server bekommt die Sprache bei jeder Anfrage mit (api.ts) und antwortet in derselben Sprache.

import { de, type Schluessel } from "./texte/de";
import { en } from "./texte/en";

export type Sprache = "de" | "en";
export type { Schluessel };
const SPEICHER = "gaia-scanner:sprache";
const WOERTERBUCH: Record<Sprache, Record<Schluessel, string>> = { de, en };

function ermittle(): Sprache {
  // Tests laufen immer auf Deutsch (unabhängig von der Spracheinstellung des Rechners/der CI)
  if (import.meta.env?.MODE === "test") return "de";
  // gibt nie die Eingabe selbst zurück: Die Sprache steht später in Dateinamen (statisch.ts)
  const gueltig = (s: string | null | undefined): Sprache | null => (s === "de" ? "de" : s === "en" ? "en" : null);
  try {
    const aus_adresse = typeof location !== "undefined" ? new URLSearchParams(location.search).get("lang") : null;
    const gespeichert = typeof localStorage !== "undefined" ? localStorage.getItem(SPEICHER) : null;
    const gewaehlt = gueltig(aus_adresse) ?? gueltig(gespeichert);
    if (gewaehlt) return gewaehlt;
  } catch { /* privates Fenster: kein Speicher */ }
  const browser = typeof navigator !== "undefined" ? navigator.language?.slice(0, 2) : "de";
  return browser === "de" ? "de" : browser ? "en" : "de";
}

/** Aktuelle Sprache (fest für die Lebensdauer der Seite; Umschalten lädt neu). */
export const sprache: Sprache = ermittle();

/** Text zu einem Schlüssel; {name} wird durch werte.name ersetzt. */
export function t(schluessel: Schluessel, werte?: Record<string, string | number>, s: Sprache = sprache): string {
  const text = WOERTERBUCH[s][schluessel] ?? de[schluessel];
  return werte ? text.replace(/\{(\w+)\}/g, (ganz, name: string) => (name in werte ? String(werte[name]) : ganz)) : text;
}

/** Zahlenformat der Sprache (Dezimalkomma vs. Dezimalpunkt). */
export function gebietsschema(s: Sprache = sprache): string {
  return s === "de" ? "de-DE" : "en-US";
}

/** Sprache wechseln: merken und die Seite neu laden (ohne ?lang=, das sonst Vorrang hätte). */
export function setzeSprache(neu: Sprache): void {
  try { localStorage.setItem(SPEICHER, neu); } catch { /* egal */ }
  const url = new URL(location.href);
  url.searchParams.delete("lang");
  location.href = url.toString();
}

/**
 * Statische Texte der Seite übersetzen:
 *   data-i18n="schlüssel"            -> Textinhalt
 *   data-i18n-html="schlüssel"       -> HTML-Inhalt (nur für eigene Texte mit <b>, <code> …)
 *   data-i18n-title / -placeholder / -aria  -> Attribute
 */
export function uebersetzeSeite(wurzel: ParentNode = document): void {
  const je = (attr: string, setze: (el: HTMLElement, text: string) => void) =>
    wurzel.querySelectorAll<HTMLElement>(`[${attr}]`).forEach((el) => setze(el, t(el.getAttribute(attr) as Schluessel)));
  je("data-i18n", (el, text) => { el.textContent = text; });
  je("data-i18n-html", (el, text) => { el.innerHTML = text; });
  je("data-i18n-title", (el, text) => { el.title = text; });
  je("data-i18n-placeholder", (el, text) => { (el as HTMLInputElement).placeholder = text; });
  je("data-i18n-aria", (el, text) => { el.setAttribute("aria-label", text); });
  if (typeof document !== "undefined") document.documentElement.lang = sprache;
}
