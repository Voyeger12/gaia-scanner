// Kleine Helfer für die Seite: Elemente finden, Meldungen zeigen, Schieberegler einfärben.

export const $ = <T extends HTMLElement = HTMLElement>(sel: string) => document.querySelector<T>(sel)!;
export const $$ = <T extends HTMLElement = HTMLElement>(sel: string) => [...document.querySelectorAll<T>(sel)];

/** Kurze Meldung am Rand; verschwindet von selbst oder per Klick. */
export function meldung(text: string, fehler = false, dauerMs = fehler ? 7000 : 4000): void {
  const div = document.createElement("div");
  div.className = `toast${fehler ? " fehler" : ""}`;
  div.textContent = text;
  $("#toasts").appendChild(div);
  div.addEventListener("click", () => div.remove());       // wegklickbar
  setTimeout(() => div.remove(), dauerMs);
}

/** Schieberegler: gefüllten Anteil einfärben (CSS-Variable --p). */
export function reglerFuellung(el: HTMLInputElement): void {
  const p = ((Number(el.value) - Number(el.min)) / (Number(el.max) - Number(el.min))) * 100;
  el.style.setProperty("--p", `${p}%`);
}
