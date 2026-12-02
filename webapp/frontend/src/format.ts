// Zahlen und Texte für die Anzeige (deutsches Format, sichere HTML-Ausgabe).

export function zahl(v: unknown, stellen = 2): string {
  if (v === null || v === undefined || typeof v !== "number" || !Number.isFinite(v)) return "–";
  return v.toLocaleString("de-DE", { minimumFractionDigits: stellen, maximumFractionDigits: stellen });
}

export function ganz(v: unknown): string {
  if (typeof v !== "number" || !Number.isFinite(v)) return "–";
  return Math.round(v).toLocaleString("de-DE");
}

/** Text sicher in HTML einsetzen (verhindert, dass fremder Text als HTML ausgeführt wird). */
export function esc(v: unknown): string {
  return String(v ?? "").replace(/[&<>"']/g, (c) =>
    ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" })[c]!);
}

export const LICHTJAHRE_PRO_PC = 3.26156;

export function jahrText(jahre: number): string {
  const vorzeichen = jahre > 0 ? "+" : jahre < 0 ? "−" : "±";
  const b = Math.abs(jahre);
  // Große Zeiträume lesbar: "1,25 Mrd. Jahre" statt "1.250.000.000 Jahre"
  if (b >= 1e9) return `${vorzeichen}${(b / 1e9).toLocaleString("de-DE", { maximumFractionDigits: 2 })} Mrd. Jahre`;
  if (b >= 1e6) return `${vorzeichen}${(b / 1e6).toLocaleString("de-DE", { maximumFractionDigits: b >= 1e8 ? 0 : 1 })} Mio. Jahre`;
  return `${vorzeichen}${Math.round(b).toLocaleString("de-DE")} Jahre`;
}
