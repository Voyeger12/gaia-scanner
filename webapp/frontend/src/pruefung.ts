// Kandidaten-Prüfung in der Oberfläche: Prüfliste (Reiter "Prüfung") + Abschnitt in der Infotafel.
// Die automatische Einschätzung kommt vom Server; die ENTSCHEIDUNG (Status) trifft der Mensch.

import { kandidatenApi, type Kandidat, type KandidatQuelle, type PruefZustand } from "./api";
import { DETEKTOR_FARBEN } from "./farben";
import { esc, ganz, zahl } from "./format";

const $ = <T extends HTMLElement = HTMLElement>(sel: string) => document.querySelector<T>(sel)!;

// Farbe je automatischer Einschätzung (feste Bedeutung wie im ganzen Design)
const URTEIL_FARBE: Record<string, string> = {
  wahrscheinlich_artefakt: "var(--alarm)",
  wahrscheinlich_natuerlich: "var(--ok)",
  ungeklaert: "var(--signal)",
  unvollstaendig: "var(--text-3)",
};
const STUFE_ZEICHEN: Record<string, [string, string]> = {
  ok: ["✓", "var(--ok)"], hinweis: ["!", "var(--signal)"], warnung: ["✕", "var(--alarm)"], unbekannt: ["?", "var(--text-3)"],
};

export interface PruefKontext {
  /** Alle Sterne der aktuellen Ansicht mit Infrarot-Treffer + woher sie stammen */
  irTreffer: () => { ids: string[]; quelle: KandidatQuelle } | null;
  /** Stern in der aktuellen Ansicht auswählen; false, wenn er dort nicht geladen ist */
  waehleId: (id: string) => boolean;
  zeigeOrt: (k: Kandidat) => void;
  meldung: (text: string, fehler?: boolean) => void;
  detektorTitel: (name: string) => string;
  /** Woher die aktuelle Ansicht stammt (Demo oder echt + Release); null = keine Ansicht */
  herkunft: () => { demo: boolean; release: string } | null;
}

export class PruefUI {
  private kandidaten = new Map<string, Kandidat>();
  private statusWerte: Record<string, string> = {};
  private zustand: PruefZustand = { laeuft: false, meldung: "", fertig: 0, gesamt: 0 };
  private timer = 0;
  private panel: { el: HTMLElement; id: string; hatTreffer: boolean; quelle: KandidatQuelle } | null = null;

  constructor(private k: PruefKontext) {}

  async init(): Promise<void> {
    $("#pr-uebernehmen").addEventListener("click", () => this.uebernehmen());
    $("#pr-pruefen").addEventListener("click", () => this.pruefen());
    $<HTMLSelectElement>("#pr-filter").addEventListener("change", () => this.zeigeListe());
    $<HTMLSelectElement>("#pr-herkunft").addEventListener("change", () => this.ansichtGewechselt());
    await this.laden();
  }

  hat(id: string): boolean { return this.kandidaten.has(id); }

  /** Die Karte zeigt jetzt andere Daten (Demo ↔ DR3 ↔ DR4) -> Liste neu filtern. */
  ansichtGewechselt(): void {
    this.zeigeUebersicht();
    this.zeigeListe();
  }

  /**
   * Gehört ein Kandidat zur gewählten Herkunft? Standard: passend zur Ansicht –
   * Demo-Kandidaten erscheinen also NICHT, während man echte DR3/DR4-Daten ansieht.
   */
  private passtHerkunft(k: Kandidat): boolean {
    const wahl = $<HTMLSelectElement>("#pr-herkunft").value;
    if (wahl === "alle") return true;
    if (wahl === "echt") return !k.demo;
    if (wahl === "demo") return k.demo;
    const h = this.k.herkunft();
    if (!h) return true;
    return h.demo ? k.demo : !k.demo && k.release === h.release;
  }

  private sichtbare(): Kandidat[] { return [...this.kandidaten.values()].filter((k) => this.passtHerkunft(k)); }

  async laden(): Promise<void> {
    try {
      const r = await kandidatenApi.liste();
      this.kandidaten = new Map(r.kandidaten.map((k) => [k.source_id, k]));
      this.statusWerte = r.status_werte;
      this.zustand = r.pruefung;
    } catch (e) {
      $("#pr-meldung").textContent = `Prüfliste nicht ladbar: ${(e as Error).message}`;
      return;
    }
    this.zeigeUebersicht();
    this.zeigeListe();
    if (this.panel) this.imPanel(this.panel.el, this.panel.id, this.panel.hatTreffer, this.panel.quelle);
    // Während ein Prüflauf läuft, regelmäßig nachsehen
    clearTimeout(this.timer);
    if (this.zustand.laeuft) this.timer = window.setTimeout(() => this.laden(), 1500);
  }

  // ---------------------------------------------------------------- Reiter "Prüfung"
  private zeigeUebersicht(): void {
    const alle = this.sichtbare();
    const ausgeblendet = this.kandidaten.size - alle.length;
    const zahlVon = (kat: string) => alle.filter((k) => k.pruefung?.urteil.kategorie === kat).length;
    const ungeprueft = alle.filter((k) => !k.pruefung).length;
    const zellen: [string, number, string][] = [
      ["Artefakt", zahlVon("wahrscheinlich_artefakt"), URTEIL_FARBE.wahrscheinlich_artefakt],
      ["Natürlich", zahlVon("wahrscheinlich_natuerlich"), URTEIL_FARBE.wahrscheinlich_natuerlich],
      ["Ungeklärt", zahlVon("ungeklaert"), URTEIL_FARBE.ungeklaert],
      ["Ungeprüft", ungeprueft + zahlVon("unvollstaendig"), URTEIL_FARBE.unvollstaendig],
    ];
    $("#pr-uebersicht").innerHTML = zellen.map(([t, n, f]) =>
      `<div class="pr-zelle" style="border-top-color:${f}"><b>${ganz(n)}</b><span>${t}</span></div>`).join("");
    $("#pr-meldung").innerHTML = this.zustand.laeuft
      ? `<span class="lade-text">${esc(this.zustand.meldung)}</span>`
      : esc(this.zustand.meldung || `${alle.length} Kandidaten in der Liste. Automatische Einschätzung ≠ Entscheidung – den Status setzt du.`)
        + (ausgeblendet ? ` <span class="kleingedruckt">(${ausgeblendet} aus anderer Herkunft ausgeblendet – siehe „Herkunft“)</span>` : "");
    $<HTMLButtonElement>("#pr-pruefen").disabled = this.zustand.laeuft;
  }

  private zeigeListe(): void {
    const filter = $<HTMLSelectElement>("#pr-filter").value;
    const liste = this.sichtbare().filter((k) =>
      filter === "alle" ? true : filter === "ungeprueft" ? !k.pruefung : filter.startsWith("u:") ? k.pruefung?.urteil.kategorie === filter.slice(2) : k.status === filter);
    $("#pr-liste").innerHTML = liste.map((k) => {
      const u = k.pruefung?.urteil;
      const farbe = u ? URTEIL_FARBE[u.kategorie] : "var(--text-3)";
      const tags = k.detektoren.map((d) => `<i style="background:${DETEKTOR_FARBEN[d]}" title="${esc(this.k.detektorTitel(d))}"></i>`).join("");
      return `<div class="zeile pr-zeile" data-kandidat="${k.source_id}" style="border-left-color:${farbe}">
        <span class="id">${esc(k.name ?? k.source_id)}</span>
        <span class="wert" style="color:${farbe}">${esc(u?.titel ?? "ungeprüft")}</span>
        <span class="neben"><span class="pr-tags">${tags}</span>${k.demo ? "DEMO · " : ""}${zahl(k.werte.distanz_pc, 1)} pc · ${esc(k.status_text)}${k.notiz ? " · ✎" : ""}</span>
      </div>`;
    }).join("") || `<p class="kleingedruckt">Noch keine Kandidaten. Treffer über die Infotafel oder „IR-Treffer übernehmen“ hinzufügen.</p>`;
    document.querySelectorAll<HTMLElement>("[data-kandidat]").forEach((z) => z.addEventListener("click", () => {
      const k = this.kandidaten.get(z.dataset.kandidat!)!;
      if (!this.k.waehleId(k.source_id)) this.k.zeigeOrt(k);
    }));
  }

  private async uebernehmen(): Promise<void> {
    const t = this.k.irTreffer();
    if (!t || !t.ids.length) { this.k.meldung("In der aktuellen Ansicht gibt es keine Infrarot-Treffer."); return; }
    const r = await kandidatenApi.hinzufuegen(t.ids.slice(0, 500), t.quelle);
    this.k.meldung(`${r.neu} neu in der Prüfliste${r.vorhanden ? `, ${r.vorhanden} waren schon drin` : ""}.`);
    await this.laden();
  }

  private async pruefen(ids?: string[]): Promise<void> {
    try {
      this.zustand = await kandidatenApi.pruefen(ids);
      if (!this.zustand.laeuft) this.k.meldung(this.zustand.meldung || "Nichts zu prüfen.");
    } catch (e) {
      this.k.meldung(`Prüfung nicht gestartet: ${(e as Error).message}`, true);
    }
    await this.laden();
  }

  // ---------------------------------------------------------------- Abschnitt in der Infotafel
  imPanel(el: HTMLElement | null, id: string, hatTreffer: boolean, quelle: KandidatQuelle): void {
    if (!el) return;
    this.panel = { el, id, hatTreffer, quelle };
    const k = this.kandidaten.get(id);
    if (!k) {
      el.innerHTML = hatTreffer
        ? `<h3>Prüfung</h3><button class="knopf breit" data-pr="hinzu">Zur Prüfliste hinzufügen</button>`
        : "";
      el.querySelector('[data-pr="hinzu"]')?.addEventListener("click", async () => {
        await kandidatenApi.hinzufuegen([id], quelle);
        await this.laden();
        this.pruefen([id]);                   // gleich automatisch prüfen
      });
      return;
    }
    const p = k.pruefung;
    const u = p?.urteil;
    const checks = (p?.checks ?? []).map((c) => {
      const [zeichen, farbe] = STUFE_ZEICHEN[c.stufe];
      return `<div class="pr-check"><span style="color:${farbe}">${zeichen}</span><div><b>${esc(c.titel)}</b><small>${esc(c.text)}</small></div></div>`;
    }).join("");
    el.innerHTML = `<h3>Prüfung</h3>
      ${u ? `<div class="pr-urteil" style="border-left-color:${URTEIL_FARBE[u.kategorie]}">
               <b style="color:${URTEIL_FARBE[u.kategorie]}">${esc(u.titel)}</b><p>${esc(u.text)}</p>
               ${u.gruende.length ? `<p class="kleingedruckt">Ausschlaggebend: ${u.gruende.map(esc).join(", ")}</p>` : ""}
             </div>`
          : `<div class="pr-urteil"><b>Noch nicht geprüft</b></div>`}
      ${p?.hinweis ? `<div class="hinweis">${esc(p.hinweis)}</div>` : ""}
      ${checks ? `<div class="pr-checks">${checks}</div>` : ""}
      <label class="feld-label">Deine Entscheidung</label>
      <div class="pr-status">${Object.entries(this.statusWerte).map(([s, t]) =>
        `<button data-status="${s}" class="${k.status === s ? "aktiv" : ""}">${esc(t)}</button>`).join("")}</div>
      <label class="feld-label">Notiz</label>
      <textarea class="pr-notiz" rows="3" placeholder="z. B. In ESASky W3/W4 angesehen: Nachbar 8″ entfernt …">${esc(k.notiz)}</textarea>
      <div class="knopf-reihe">
        <button class="knopf" data-pr="pruefen" ${this.zustand.laeuft ? "disabled" : ""}>${p ? "Neu prüfen" : "Jetzt prüfen"}</button>
        <button class="knopf" data-pr="weg">Aus Liste entfernen</button>
      </div>
      ${k.geprueft_am ? `<p class="kleingedruckt">Geprüft: ${esc(new Date(k.geprueft_am).toLocaleString("de-DE"))}</p>` : ""}`;

    el.querySelectorAll<HTMLElement>("[data-status]").forEach((b) => b.addEventListener("click", async () => {
      this.kandidaten.set(id, await kandidatenApi.aendern(id, { status: b.dataset.status! }));
      this.zeigeListe(); this.zeigeUebersicht(); this.imPanel(el, id, hatTreffer, quelle);
    }));
    const notiz = el.querySelector<HTMLTextAreaElement>(".pr-notiz")!;
    let speicherTimer = 0;
    notiz.addEventListener("input", () => {
      clearTimeout(speicherTimer);                // erst speichern, wenn man kurz aufhört zu tippen
      speicherTimer = window.setTimeout(async () => {
        this.kandidaten.set(id, await kandidatenApi.aendern(id, { notiz: notiz.value }));
        this.zeigeListe();
      }, 600);
    });
    el.querySelector('[data-pr="pruefen"]')?.addEventListener("click", () => this.pruefen([id]));
    el.querySelector('[data-pr="weg"]')?.addEventListener("click", async () => {
      await kandidatenApi.loeschen(id);
      await this.laden();
    });
  }

  panelGeschlossen(): void { this.panel = null; }
}
