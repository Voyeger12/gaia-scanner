// Datenlage eines Ergebnisses anzeigen: vollständig, unvollständig (was fehlt, was bedeutet das) oder nicht auswertbar.
// Festgestellt wird sie nur auf dem Server (scanner/datenlage.py); hier steht bewusst keine eigene Bewertung.

import { esc } from "./format";

export interface Datenlage {
  zustand: "vollstaendig" | "unvollstaendig" | "nicht_auswertbar";
  titel: string;
  gruende: { art: string; text: string; auswirkung: string; auswirkung_bekannt: boolean }[];
  festgestellt_am: string;
}

export const eingeschraenkt = (d: Datenlage | undefined): d is Datenlage => !!d && d.zustand !== "vollstaendig";

/** Kasten über dem Ergebnis; leer, wenn alles da ist (oder die Antwort aus einer älteren Version stammt). */
export function datenlageHtml(d: Datenlage | undefined): string {
  if (!eingeschraenkt(d)) return "";
  return `<div class="hinweis datenlage" data-zustand="${esc(d.zustand)}" role="note"><b>${esc(d.titel)}</b>
    <ul>${d.gruende.map((g) => `<li>${esc(g.text)} <span>${esc(g.auswirkung)}</span></li>`).join("")}</ul></div>`;
}

/** Zusatz für Dateinamen: Die Tabelle soll auch ohne das Programm verraten, dass etwas fehlte. */
export const dateiZusatz = (d: Datenlage | undefined): string => (eingeschraenkt(d) ? `_${d.zustand.toUpperCase()}` : "");
