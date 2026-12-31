// Unerwartete Fehler im Browser: dem Benutzer zeigen und ins Protokoll des Servers schreiben (webapp/browserfehler.py).
// Die Online-Demo hat keinen Server; dort bleibt es bei der Meldung und der Konsole.

import { meldung } from "./dom";
import { t } from "./i18n";
import { STATISCH } from "./statisch";

export interface Fehlerbericht { text: string; stelle: string; spur: string }

/** Aus dem, was der Browser liefert, einen Bericht machen. Die Adresse der Seite kommt nicht hinein (sie kann Suchbegriffe enthalten). */
export function bericht(fehler: unknown, stelle = ""): Fehlerbericht {
  const e = fehler instanceof Error ? fehler : null;
  const ohneParameter = (s: string) => s.replace(/\?[^\s:)]*/g, "");
  return { text: (e ? `${e.name}: ${e.message}` : String(fehler)).slice(0, 1000), stelle: ohneParameter(stelle).slice(0, 300), spur: ohneParameter(e?.stack ?? "").slice(0, 6000) };
}

/** Jeden Fehler nur einmal und höchstens "hoechstens" verschiedene melden: Ein Fehler beim Zeichnen käme sonst 60-mal pro Sekunde. */
export function einmalig(melde: (b: Fehlerbericht) => void, hoechstens = 10): (b: Fehlerbericht) => void {
  const gesehen = new Set<string>();
  return (b) => {
    const schluessel = `${b.text}|${b.stelle}`;
    if (gesehen.has(schluessel) || gesehen.size >= hoechstens) return;
    gesehen.add(schluessel);
    melde(b);
  };
}

const melde = einmalig((b) => {
  meldung(t("meldung.unerwartet", { fehler: b.text.slice(0, 200) }), true, 12000);
  if (STATISCH) return;
  // Scheitert das Melden selbst (Server beendet), bleibt der Fehler in der Konsole des Browsers sichtbar
  fetch("/api/browserfehler", { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify(b), keepalive: true }).catch(() => undefined);
});

export function sammleFehler(): void {
  // "ResizeObserver loop …" ist ein Hinweis des Browsers ohne Folgen (die Größe wird im nächsten Bild angepasst), kein Fehler der Seite
  window.addEventListener("error", (e) => { if (e.message && !e.message.startsWith("ResizeObserver loop")) melde(bericht(e.error ?? e.message, `${e.filename}:${e.lineno}:${e.colno}`)); });
  window.addEventListener("unhandledrejection", (e) => melde(bericht(e.reason, "Promise")));
}

/** Grafikkarte weg (Treiber neu gestartet, Rechner aus dem Ruhezustand): Three.js zeichnet nicht weiter, bis die Seite neu geladen wird. */
export function ueberwacheGrafik(flaeche: HTMLCanvasElement): void {
  flaeche.addEventListener("webglcontextlost", () => melde({ text: t("meldung.grafikWeg"), stelle: "WebGL", spur: "" }));
}
