// Online-Demo (ohne Server): Hinweise auf der Seite.

import { $, meldung } from "./dom";
import { esc, ganz } from "./format";
import { sprache, t } from "./i18n";
import { sterneLaden } from "./statisch";

/** Alles ausblenden, was den Python-Server braucht (Klasse "nur-lokal"); kurzer, schließbarer Hinweis in der Karte
 *  und eine dauerhafte Infokarte im Reiter „Daten“. */
const DEMO_HINWEIS_ZU = "gaia-scanner:demo-hinweis-zu";
export function richteStatischEin(): void {
  document.body.classList.add("statisch");
  const quelle = "https://github.com/Voyeger12/gaia-scanner#readme";
  sterneLaden().then(({ kopf }) => {
    const stand = kopf.stand as { erstellt_am: string };
    const werte = { n: ganz(kopf.anzahl), datum: new Date(stand.erstellt_am).toLocaleDateString(sprache === "en" ? "en-GB" : "de-DE") };
    const karte = document.createElement("div");
    karte.className = "demo-karte";
    karte.innerHTML = `<b>${esc(t("statisch.titel"))}</b> · ${esc(t("statisch.karte", werte))}
      <a href="${quelle}" target="_blank" rel="noopener">${esc(t("statisch.lokal"))} ↗</a>`;
    $('[data-inhalt="g-daten"]').prepend(karte);
    let zu = false;
    try { zu = localStorage.getItem(DEMO_HINWEIS_ZU) === "1"; } catch { /* privater Modus: Hinweis einfach zeigen */ }
    if (zu) return;
    const hinweis = document.createElement("div");
    hinweis.className = "statisch-hinweis";
    hinweis.setAttribute("role", "status");
    hinweis.innerHTML = `<span><b>${esc(t("statisch.titel"))}</b> · ${esc(t("statisch.hinweis", werte))}</span>
      <button type="button" aria-label="${esc(t("statisch.schliessen"))}" title="${esc(t("statisch.schliessen"))}">×</button>`;
    const weg = (): void => { hinweis.classList.add("weg"); setTimeout(() => hinweis.remove(), 450); };
    hinweis.querySelector("button")!.addEventListener("click", () => {
      try { localStorage.setItem(DEMO_HINWEIS_ZU, "1"); } catch { /* dann erscheint er beim nächsten Besuch wieder */ }
      weg();
    });
    $("#buehne").appendChild(hinweis);
    setTimeout(weg, 9000);
  }).catch((e) => meldung((e as Error).message, true));
}
