// Die Anzeigen zu den Stern-Werkzeugen: Mitbeweger (in der Infotafel) und Lasso-Auswahl.
// Hier steht nur Oberfläche; gerechnet wird in auswahl.ts bzw. auf dem Server.

import type { Mitbeweger, SternFeld } from "./api";
import { alsCsv, kennzahlen, stellenVon } from "./auswahl";
import { DETEKTOR_FARBEN } from "./farben";
import { esc, ganz, zahl } from "./format";

export interface WerkzeugKontext {
  /** Sterne hervorheben (alle anderen abdunkeln); null = aufheben */
  hebeHervor: (indizes: Set<number> | null) => void;
  verbinde: (mitte: Verbindungspunkt, andere: Verbindungspunkt[]) => void;
  waehleStern: (i: number) => void;
  zeigeOrt: (pos: [number, number, number], name: string) => void;
  meldung: (text: string, fehler?: boolean) => void;
}

export interface Verbindungspunkt { index: number | null; pos: [number, number, number] }

// ------------------------------------------------------------------ Mitbeweger
export interface MitbewegerQuelle {
  standard: { radius_pc: number; max_dv_kms: number };
  suche: (radius: number, dv: number) => Promise<Mitbeweger>;
}

export function mitbewegerAbschnitt(el: HTMLElement, feld: SternFeld, selbst: number, q: MitbewegerQuelle, k: WerkzeugKontext): void {
  el.innerHTML = `<h3>Mitbeweger</h3>
    <p class="kleingedruckt">Sterne in der Nähe, die sich gleich schnell in dieselbe Richtung bewegen – Hinweis auf eine gemeinsame Herkunft.</p>
    <div class="paar">
      <label>Umkreis (pc)<input data-mb="radius" type="number" min="1" max="50" step="1" value="${q.standard.radius_pc}" /></label>
      <label>Tempo-Unterschied bis (km/s)<input data-mb="dv" type="number" min="0.5" max="15" step="0.5" value="${q.standard.max_dv_kms}" /></label>
    </div>
    <button class="knopf breit haupt" data-mb="los">Mitbeweger finden</button>
    <div data-mb="ergebnis"></div>`;
  const feldVon = (n: string) => el.querySelector<HTMLInputElement>(`[data-mb="${n}"]`)!;
  const ziel = el.querySelector<HTMLElement>('[data-mb="ergebnis"]')!;
  el.querySelector('[data-mb="los"]')!.addEventListener("click", async () => {
    ziel.innerHTML = `<div class="lade-text">suche …</div>`;
    try {
      const r = await q.suche(Number(feldVon("radius").value), Number(feldVon("dv").value));
      zeigeMitbeweger(ziel, feld, selbst, r, k);
    } catch (e) {
      ziel.innerHTML = `<div class="hinweis">${esc((e as Error).message)}</div>`;
    }
  });
}

function zeigeMitbeweger(el: HTMLElement, feld: SternFeld, selbst: number, r: Mitbeweger, k: WerkzeugKontext): void {
  const stellen = stellenVon(feld, r.treffer.map((t) => t.source_id));
  const punkt = (t: Mitbeweger["treffer"][number]): Verbindungspunkt => ({ index: stellen.get(t.source_id) ?? null, pos: [t.x, t.y, t.z] });
  const sicher = r.treffer.filter((t) => t.sicher).length;
  const deutlich = r.anzahl > 3 && r.anzahl > 3 * r.zufall_erwartet;
  el.innerHTML = `
    <div class="treffer-karte" style="color:${deutlich ? "var(--ok)" : "var(--text-2)"}">
      <div class="t">${ganz(r.anzahl)} Mitbeweger<span class="mono">Zufall: ~${zahl(r.zufall_erwartet, 1)}</span></div>
      <p>${ganz(sicher)} mit voller 3D-Geschwindigkeit bestätigt, ${ganz(r.treffer.length - sicher)} Kandidaten (Radialgeschwindigkeit fehlt).
      Geprüft: ${ganz(r.geprueft)} Sterne im Umkreis.</p>
      ${r.gebunden ? `<p><b>${ganz(r.gebunden)} davon vermutlich gravitativ gebunden</b> – ein weiter Doppel- oder Mehrfachstern:
        gleiche Entfernung, und der Tempo-Unterschied ist kleiner als die Fluchtgeschwindigkeit (Masse grob aus der Helligkeit:
        ${zahl(r.masse_sonnen, 2)} Sonnenmassen). Die übrigen haben nur eine gemeinsame Herkunft.</p>` : ""}
      <p>${r.anzahl === 0 ? "Niemand bewegt sich mit – vermutlich ein Einzelgänger (oder der Katalog ist hier noch lückenhaft)."
        : deutlich ? "Deutlich mehr als durch Zufall zu erwarten: Das spricht für eine echte Gruppe (z. B. Sternhaufen oder Doppelstern)."
        : "Kaum mehr als durch Zufall zu erwarten – nicht überbewerten."}</p>
      ${r.hinweis ? `<p><b>${esc(r.hinweis)}</b></p>` : ""}
    </div>
    <div class="liste">${r.treffer.slice(0, 60).map((t, n) => `
      <div class="zeile" data-n="${n}"><span class="id">${esc(t.source_id)}</span><span class="wert">${zahl(t.dv_kms, 1)} km/s</span>
      <span class="neben">${zahl(t.abstand_pc, 2)} pc entfernt · ${t.sicher ? "3D bestätigt" : "Kandidat"}${t.gebunden
        ? ` · <b style="color:var(--ok)">gebunden</b> (${zahl(t.dv_quer_kms, 2)} < ${zahl(t.v_flucht_kms, 2)} km/s)` : ""}</span></div>`).join("")}</div>
    ${r.anzahl > 60 ? `<p class="kleingedruckt">Gezeigt: die ${ganz(60)} nächsten in der Liste; alle ${ganz(r.treffer.length)} in der Karte.</p>` : ""}`;
  el.querySelectorAll<HTMLElement>("[data-n]").forEach((z) => z.addEventListener("click", () => {
    const t = r.treffer[Number(z.dataset.n)], i = stellen.get(t.source_id);
    if (i !== undefined) k.waehleStern(i);
    else k.zeigeOrt([t.x, t.y, t.z], t.source_id);
  }));
  if (!r.treffer.length) return;
  k.hebeHervor(new Set([selbst, ...stellen.values()]));
  k.verbinde({ index: selbst, pos: [feld.x[selbst], feld.y[selbst], feld.z[selbst]] }, r.treffer.map(punkt));
}

// ------------------------------------------------------------------ Lasso-Auswahl
export interface AuswahlAktionen {
  titelVon: (detektor: number) => { titel: string; id: string };
  zurPruefliste: (ids: string[]) => void;
  aufheben: () => void;
  unzuverlaessigBit: number;
}

export function auswahlTafel(el: HTMLElement, feld: SternFeld, indizes: number[], a: AuswahlAktionen): void {
  const k = kennzahlen(feld, indizes, a.unzuverlaessigBit);
  const kachel = (t: string, w: string, e = "") => `<div class="wert-kachel"><div class="k">${t}</div><div class="v">${w}${e ? ` <small>${e}</small>` : ""}</div></div>`;
  const auffaellig = indizes.filter((i) => feld.flags[i] & 0b1101).map((i) => feld.id[i]);        // IR, schnell, HR
  el.innerHTML = `
    <div class="kopfbereich"><button class="mini" data-aw="zu" title="Auswahl aufheben">✕</button>
      <div class="objekt-art">Lasso-Auswahl</div><div class="objekt-name">${ganz(k.anzahl)} Sterne</div></div>
    <div class="detail-inhalt">
      <p class="hinweis">Das Lasso umfasst <b>alle Entfernungen hinter der Umrandung</b> (einen Kegel). Drehe die Karte,
      um zu sehen, ob die Sterne auch in der Tiefe zusammengehören – im HR-Diagramm sind sie hervorgehoben.</p>
      <div class="abschnitt"><div class="werte">
        ${kachel("Entfernung (Median)", zahl(k.distMedian, 1), "pc")}
        ${kachel("Spanne", `${zahl(k.distMin, 0)}–${zahl(k.distMax, 0)}`, "pc")}
        ${kachel("Tempo (Median)", zahl(k.tempoMedian, 1), "km/s")}
        ${kachel("mit Radialgeschw.", ganz(k.mitRadialgeschwindigkeit))}
        ${kachel("Messung unzuverlässig", ganz(k.unzuverlaessig))}
      </div></div>
      <div class="abschnitt"><h3>Auffälligkeiten in der Auswahl</h3>${k.detektoren.map((n, b) => {
        const info = a.titelVon(b);
        return `<div class="planet-zeile" style="color:${DETEKTOR_FARBEN[info.id]}"><span class="kugel"></span><span style="color:var(--text)">${esc(info.titel)}</span><span class="neben">${ganz(n)}</span></div>`;
      }).join("")}</div>
      <button class="knopf breit haupt" data-aw="csv">Auswahl als CSV speichern</button>
      <button class="knopf breit" data-aw="pruefen" ${auffaellig.length ? "" : "disabled"}>Auffällige in die Prüfliste (${ganz(Math.min(500, auffaellig.length))})</button>
      <button class="knopf breit geist" data-aw="zu2">Auswahl aufheben</button>
    </div>`;
  const knopf = (n: string) => el.querySelector<HTMLElement>(`[data-aw="${n}"]`)!;
  knopf("zu").addEventListener("click", a.aufheben);
  knopf("zu2").addEventListener("click", a.aufheben);
  knopf("pruefen").addEventListener("click", () => a.zurPruefliste(auffaellig.slice(0, 500)));
  knopf("csv").addEventListener("click", () => {
    const url = URL.createObjectURL(new Blob([alsCsv(feld, indizes)], { type: "text/csv;charset=utf-8" }));
    const link = document.createElement("a");
    link.href = url;
    link.download = `gaia_auswahl_${indizes.length}_sterne.csv`;
    link.click();
    setTimeout(() => URL.revokeObjectURL(url), 10_000);
  });
}
