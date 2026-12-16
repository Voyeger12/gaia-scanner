// Zeitleiste unter der Karte: Modus, Regler, Abspielen.
//   "nah"      ±300 000 Jahre, jeder Stern geradlinig (genau; Ruhesystem der Sonne)
//   "kosmisch" ±1 Mrd. Jahre, Bahnen um das galaktische Zentrum (numerisch im Potential von McMillan 2017, siehe bahnfeld.ts)
// Beide Regler sind LINEAR: gleiche Strecke = gleiche Zeit. (Ein logarithmischer Regler sprang beim Abspielen in der ersten Sekunde
// auf die halbe Strecke und kroch dann; das sah nach "viel zu schnell vorspulen" aus, obwohl die Zeit gleichmäßig lief.)

import { bahnUnsicherheit } from "./bahnunsicherheit";
import { $, $$, meldung, reglerFuellung } from "./dom";
import { ganz, jahrText, zahl } from "./format";
import { t } from "./i18n";
import type { KameraAnker, SternKarte } from "./karte";
import type { ZeitModus } from "./karte/sternschicht";

const ZEIT_MODI = {
  nah: {
    max: 3e5, standard: 1e4, einheit: 1, schritt: 500,
    tempi: [[2e3, t("zeit.tempoNah", { n: ganz(2000) })], [1e4, t("zeit.tempoNah", { n: ganz(10000) })], [4e4, t("zeit.tempoNah", { n: ganz(40000) })]] as [number, string][],
    skala: [`−${ganz(300000)}`, `−${ganz(150000)}`, "0", `+${ganz(150000)}`, `+${ganz(300000)}`],
    bezug: t("zeit.bezugNah"),
  },
  kosmisch: {
    max: 1e9, standard: 1e7, einheit: 1e6, schritt: 1,         // Regler zählt in Mio. Jahren
    tempi: [[1e6, t("zeit.tempoMio", { n: 1 })], [1e7, t("zeit.tempoMio", { n: 10 })], [5e7, t("zeit.tempoMio", { n: 50 })]] as [number, string][],
    skala: [t("zeit.skalaMrd", { v: "−1" }), t("zeit.skalaMio", { v: "−500" }), "0", t("zeit.skalaMio", { v: "+500" }), t("zeit.skalaMrd", { v: "+1" })],
    bezug: t("zeit.bezugKosmisch"),
  },
};

export class Zeitleiste {
  private regler = $<HTMLInputElement>("#zeit");
  private spielt = false;
  private letztesBild = performance.now();
  private hinweisNah = "";
  modus: ZeitModus = "nah";

  constructor(private karte: SternKarte) {
    this.regler.addEventListener("input", () => this.setzeZeit(Number(this.regler.value) * ZEIT_MODI[this.modus].einheit));
    $("#zeit-hinweis").addEventListener("click", () => { if (this.modus === "kosmisch") meldung(t("zeit.hinweisKosmisch"), false, 14000); });
    $$("[data-zeitmodus]").forEach((b) => b.addEventListener("click", () => this.setzeModus(b.dataset.zeitmodus as ZeitModus)));
    $("#zeit-play").addEventListener("click", () => this.spiele(!this.spielt));
    $("#zeit-null").addEventListener("click", () => { this.spiele(false); this.setzeZeit(0); });
    $<HTMLSelectElement>("#zeit-kamera").addEventListener("change", (e) => karte.setzeKameraAnker((e.target as HTMLSelectElement).value as KameraAnker));
    this.setzeModus("nah");
    requestAnimationFrame((jetzt) => this.schleife(jetzt));
  }

  setzeZeit(jahre: number): void {
    const { max, einheit } = ZEIT_MODI[this.modus];
    jahre = Math.max(-max, Math.min(max, jahre || 0));
    this.karte.setzeZeit(jahre);
    this.regler.value = String(jahre / einheit);
    reglerFuellung(this.regler);
    $("#zeit-wert").textContent = jahrText(jahre);
    if (this.modus === "kosmisch") $("#zeit-bezug").textContent = this.genauigkeit(jahre);
  }

  /** Typischer Ortsfehler aus den Messfehlern; heute steht dort stattdessen das Bezugssystem. */
  private genauigkeit(jahre: number): string {
    if (Math.abs(jahre) < 1e6) return ZEIT_MODI.kosmisch.bezug;
    const pc = (mitRv: boolean) => { const u = bahnUnsicherheit(jahre, mitRv); return u < 1000 ? `${ganz(Number(u.toPrecision(2)))} pc` : `${zahl(u / 1000, 1)} kpc`; };
    return t("zeit.genauigkeit", { mit: pc(true), ohne: pc(false) });
  }

  setzeModus(modus: ZeitModus): void {
    this.modus = modus;
    const m = ZEIT_MODI[modus], rand = m.max / m.einheit;
    this.karte.setzeZeitModus(modus);
    $$("[data-zeitmodus]").forEach((b) => b.classList.toggle("aktiv", b.dataset.zeitmodus === modus));
    $("#zeitleiste").classList.toggle("kosmisch", modus === "kosmisch");
    Object.assign(this.regler, { min: String(-rand), max: String(rand), step: String(m.schritt) });
    $("#zeit-tempo").innerHTML = m.tempi.map(([w, text]) => `<option value="${w}" ${w === m.standard ? "selected" : ""}>${text}</option>`).join("");
    $("#zeit-skala").innerHTML = m.skala.map((s) => `<span>${s}</span>`).join("");
    $("#zeit-bezug").textContent = m.bezug;
    this.spiele(false);
    this.setzeZeit(0);
    this.zeigeHinweis();
  }

  spiele(an: boolean): void { this.spielt = an; $("#zeit-play").classList.toggle("spielt", an); }
  schalteUm(): void { this.spiele(!this.spielt); }

  /** Anteil der Sterne ohne Radialgeschwindigkeit (Prozent) für den Hinweis im Modus "nah". */
  setzeOhneRv(prozent: number): void { this.hinweisNah = t("zeit.hinweisNah", { p: prozent }); this.zeigeHinweis(); }

  private zeigeHinweis(): void {
    // Kurz in der Leiste, vollständig beim Überfahren bzw. nach Antippen (als Meldung)
    const el = $("#zeit-hinweis"), kosmisch = this.modus === "kosmisch";
    el.textContent = kosmisch ? t("zeit.hinweisKosmischKurz") : this.hinweisNah;
    el.title = kosmisch ? t("zeit.hinweisKosmisch") : this.hinweisNah;
  }

  private schleife(jetzt: number): void {
    // höchstens 0,5 s pro Bild: schützt vor Sprüngen (z. B. nach einem Tab-Wechsel), lässt die
    // Zeit aber auch bei langsamen Grafikkarten (unter 10 Bildern/s) im gewählten Tempo laufen
    const dt = Math.min((jetzt - this.letztesBild) / 1000, 0.5);
    this.letztesBild = jetzt;
    if (this.spielt) {
      const neu = this.karte.zeitJahre + Number($<HTMLSelectElement>("#zeit-tempo").value) * dt;
      if (Math.abs(neu) >= ZEIT_MODI[this.modus].max) this.spiele(false);
      this.setzeZeit(neu);
    }
    requestAnimationFrame((t2) => this.schleife(t2));
  }
}
