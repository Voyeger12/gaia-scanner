// Anmeldefenster für das Gaia-Archiv (eigene Warteschlange statt der gemeinsamen).
// Das Passwort wird nur an den eigenen lokalen Server geschickt (POST), der es beim
// ESA-Archiv prüft und nur bei Erfolg lokal speichert.

import { anmeldeApi, type AnmeldeStatus } from "./api";
import { esc } from "./format";

const $ = <T extends HTMLElement = HTMLElement>(sel: string) => document.querySelector<T>(sel)!;

export function richteAnmeldungEin(beiAenderung: () => void, meldung: (t: string, fehler?: boolean) => void): void {
  const fenster = $("#anmeldung");
  const passwort = $<HTMLInputElement>("#a-passwort");
  const auge = $("#a-auge");

  function zeige(s: AnmeldeStatus): void {
    const knopf = $("#anmelde-knopf");
    knopf.classList.toggle("angemeldet", s.angemeldet);
    $("#anmelde-text").textContent = s.angemeldet ? (s.benutzer ?? "Angemeldet") : "Anmelden";
    $("#anmelde-zustand").innerHTML = s.angemeldet
      ? `<span style="color:var(--gruen)">✓ Angemeldet als <b>${esc(s.benutzer)}</b></span> – Abfragen nutzen deine eigene Warteschlange.`
      : s.fehler ? `<span style="color:var(--rot)">${esc(s.fehler)}</span>`
      : s.datei_vorhanden ? "Zugangsdaten gespeichert – Anmeldung erfolgt bei der nächsten Abfrage."
      : "Zurzeit <b>anonym</b> (gemeinsame Warteschlange).";
    $("#anmelde-felder").classList.toggle("versteckt", s.angemeldet);
    $("#a-ab").classList.toggle("versteckt", !s.angemeldet && !s.datei_vorhanden);
  }

  async function aktualisiere(): Promise<void> {
    try { zeige(await anmeldeApi.status()); } catch { /* Server noch nicht bereit */ }
  }

  $("#anmelde-knopf").addEventListener("click", () => {
    fenster.classList.remove("versteckt");
    $("#a-meldung").textContent = "";
    aktualisiere();
    setTimeout(() => $<HTMLInputElement>("#a-benutzer").focus(), 50);
  });
  fenster.addEventListener("click", (e) => {
    if (e.target === fenster || (e.target as HTMLElement).closest("[data-schliessen]")) fenster.classList.add("versteckt");
  });

  // Auge: Passwort sichtbar machen, damit man prüfen kann, ob das Einfügen geklappt hat
  auge.addEventListener("click", () => {
    const sichtbar = passwort.type === "password";
    passwort.type = sichtbar ? "text" : "password";
    auge.classList.toggle("an", sichtbar);
  });

  $<HTMLFormElement>("#anmelde-formular").addEventListener("submit", async (e) => {
    e.preventDefault();
    const los = $<HTMLButtonElement>("#a-los");
    los.disabled = true;
    los.textContent = "Prüfe beim ESA-Archiv …";
    $("#a-meldung").textContent = "";
    try {
      const s = await anmeldeApi.anmelden($<HTMLInputElement>("#a-benutzer").value, passwort.value);
      passwort.value = "";                      // nicht länger als nötig im Formular behalten
      passwort.type = "password"; auge.classList.remove("an");
      zeige(s);
      meldung(s.meldung ?? "Angemeldet.");
      beiAenderung();
    } catch (fehler) {
      $("#a-meldung").innerHTML = `<span style="color:var(--rot)">${esc((fehler as Error).message)}</span>`;
    } finally {
      los.disabled = false;
      los.textContent = "Anmelden & speichern";
    }
  });

  $("#a-ab").addEventListener("click", async () => {
    zeige(await anmeldeApi.abmelden());
    meldung("Abgemeldet – Zugangsdaten gelöscht.");
    beiAenderung();
  });

  aktualisiere();
}
