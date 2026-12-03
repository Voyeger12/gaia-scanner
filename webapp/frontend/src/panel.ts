// Detail-Paneel rechts: zeigt alles über einen Stern oder einen Planeten.

import type { DoppelsternBahn, LiveDaten, Planet, SternDetails, Treffer } from "./api";
import { DETEKTOR_FARBEN, PLANETEN_FARBE, planetenFarbe } from "./farben";
import { esc, ganz, LICHTJAHRE_PRO_PC, zahl } from "./format";

export interface PanelAktionen {
  schliessen: () => void;
  fliegen: () => void;
  planet: (p: Planet) => void;
  zurueck?: () => void;
}

/** SIMBAD-Hauptnamen lesbarer machen: "NAME Proxima Centauri" -> "Proxima Centauri". */
export function schoenerName(name: string): string {
  return name.replace(/^NAME\s+/, "").replace(/^V\*\s+/, "").replace(/^\*\*?\s+/, "").replace(/\s+/g, " ").trim();
}

function kachel(k: string, v: string, einheit = ""): string {
  return `<div class="wert-kachel"><div class="k">${esc(k)}</div><div class="v">${v}${einheit ? ` <small>${esc(einheit)}</small>` : ""}</div></div>`;
}

/** Die wichtigsten Kennzahlen je Detektor (der Rest steht in der CSV). */
function trefferKennzahl(t: Treffer): string {
  const w = t.werte;
  switch (t.detektor) {
    case "infrarot_ueberschuss":
      return `${zahl(w.staerke_sigma, 1)} σ`;
    case "unsichtbare_begleiter":
      return `RUWE ${zahl(w.ruwe, 2)}`;
    case "schnelllaeufer":
      return `${ganz(w.v_lsr_kms ?? w.v_tan_kms)} km/s`;
    case "hr_sonderlinge":
      return w.nachbarn_im_diagramm !== null && w.nachbarn_im_diagramm !== undefined
        ? `${ganz(w.nachbarn_im_diagramm)} Nachbarn ${w.richtung === "zu lichtschwach" ? "↓" : w.richtung === "zu hell" ? "↑" : ""}`
        : `${zahl(w.hr_z, 1)} σ ${w.richtung === "zu lichtschwach" ? "↓" : "↑"}`;
    default:
      return "";
  }
}

function trefferDetails(t: Treffer): string {
  const w = t.werte;
  if (t.detektor === "infrarot_ueberschuss") {
    const teile = [];
    if (w.z_ks_w3 !== null && w.z_ks_w3 !== undefined) teile.push(`Ks−W3 = ${zahl(w.ks_w3)} mag (${zahl(w.z_ks_w3, 1)} σ)`);
    if (w.z_ks_w4 !== null && w.z_ks_w4 !== undefined) teile.push(`Ks−W4 = ${zahl(w.ks_w4)} mag (${zahl(w.z_ks_w4, 1)} σ)`);
    if (w.z_w1_w3 !== null && w.z_w1_w3 !== undefined) teile.push(`W1−W3 = ${zahl(w.w1_w3)} mag (${zahl(w.z_w1_w3, 1)} σ)`);
    if (w.z_w1_w4 !== null && w.z_w1_w4 !== undefined) teile.push(`W1−W4 = ${zahl(w.w1_w4)} mag (${zahl(w.z_w1_w4, 1)} σ)`);
    if (w.ir_basis) teile.push(`verglichen über ${esc(w.ir_basis)}`);
    teile.push(w.auf_hauptreihe ? "liegt auf der Hauptreihe" : "liegt NICHT auf der Hauptreihe");
    return teile.join(" · ");
  }
  if (t.detektor === "schnelllaeufer") {
    return `Kategorie: ${esc(w.kategorie)} · gegen den lokalen Ruhestandard${w.v_lsr_3d ? " (volle 3D-Geschwindigkeit)" : " (nur quer gemessen – Untergrenze)"}`;
  }
  if (t.detektor === "unsichtbare_begleiter" && w.ruwe_schwelle) return `Schwelle für diese Helligkeit: RUWE ${zahl(w.ruwe_schwelle, 2)}`;
  if (t.detektor === "hr_sonderlinge") {
    return w.nachbarn_im_diagramm !== null && w.nachbarn_im_diagramm !== undefined
      ? `${esc(w.richtung)} · im Farben-Helligkeits-Diagramm nur ${ganz(w.nachbarn_im_diagramm)} ähnliche Sterne (Staub herausgerechnet)`
      : `${esc(w.richtung)} für seine Farbe`;
  }
  return "";
}

/** TESS-Planetenkandidat am Ort des Sterns (Positionsabgleich auf dem Server). */
interface TessTreffer {
  toi: string; tic: number | null; demo?: boolean; status: string; status_text: string;
  periode_tage: number | null; radius_erde: number | null; temperatur_k: number | null; abstand_bogensek: number;
}

/** Abschnitt "TESS": null = Katalog lädt noch / nicht erreichbar, [] = kein Kandidat. */
function tessAbschnitt(tess: TessTreffer[] | null | undefined): string {
  if (tess === undefined) return "";
  if (tess === null) return `<div class="abschnitt"><h3>TESS-Kandidaten</h3><p class="kleingedruckt">TESS-Katalog wird geladen oder ist gerade nicht erreichbar – beim nächsten Öffnen erneut.</p></div>`;
  if (!tess.length) return "";
  return `<div class="abschnitt"><h3>TESS-Kandidaten</h3>${tess.map((t) => `
    <div class="treffer-karte" style="color:${t.status === "FP" || t.status === "FA" ? "var(--text-3)" : PLANETEN_FARBE}">
      <div class="t">TOI-${esc(t.toi)}<span class="mono">${esc(t.status || "?")}</span></div>
      <p>${t.demo ? "<b>Künstlich (Demo)</b> · " : ""}${esc(t.status_text)}${t.periode_tage !== null ? ` · Umlauf ${zahl(t.periode_tage, 2)} Tage` : ""}${t.radius_erde !== null ? ` · ${zahl(t.radius_erde, 1)} Erdradien` : ""}${t.temperatur_k !== null ? ` · ~${ganz(t.temperatur_k)} K` : ""}</p>
      <p class="mono" style="font-size:11.5px">Positionsabgleich: ${zahl(t.abstand_bogensek, 2)}″ (Gaia-Position mit Eigenbewegung auf 2000 zurückgerechnet)${t.tic ? ` · <a href="https://exofop.ipac.caltech.edu/tess/target.php?id=${t.tic}" target="_blank" rel="noopener">ExoFOP TIC ${t.tic}</a>` : ""}</p>
    </div>`).join("")}</div>`;
}

export function zeigeStern(el: HTMLElement, d: SternDetails, titel: string, a: PanelAktionen): (live: LiveDaten | "laedt" | Error) => void {
  const w = d.werte;
  const tess = (w as Record<string, unknown>).tess as TessTreffer[] | null | undefined;
  const dist = w.distanz_pc as number;
  const chips = [
    ...d.treffer.map((t) => `<span style="color:${DETEKTOR_FARBEN[t.detektor]}">${esc(t.titel)}</span>`),
    d.planeten.length ? `<span style="color:${PLANETEN_FARBE}">${d.planeten.length} Planet${d.planeten.length > 1 ? "en" : ""}</span>` : "",
    w.ist_weisser_zwerg ? `<span style="color:#cfd8ff">Weißer Zwerg</span>` : "",
    w.unzuverlaessig ? `<span style="color:#b0a79e">Messung unzuverlässig</span>` : "",
    tess?.some((t) => t.status !== "FP" && t.status !== "FA") ? `<span style="color:${PLANETEN_FARBE}">TESS-Kandidat</span>` : "",
  ].join("");

  const vRad = w.radial_velocity as number | null;
  el.innerHTML = `
    <div class="kopfbereich">
      <button class="mini" data-aktion="schliessen" title="Schließen (Esc)">✕</button>
      <div class="objekt-art" id="p-art">${d.demo ? "Demo-Stern (künstlich)" : w.ist_weisser_zwerg ? "Weißer Zwerg" : "Stern"}</div>
      <div class="objekt-name" id="p-name">${esc(titel)}</div>
      <div class="objekt-id">Gaia ${esc(d.release.toUpperCase())} ${esc(w.source_id)}
        <button class="mini" data-aktion="kopieren" title="ID kopieren">⧉</button>
        <button class="mini" data-aktion="fliegen" title="Hinfliegen">◎</button></div>
      <div class="abzeichen">${chips}</div>
    </div>
    <div class="detail-inhalt">
      ${d.treffer.length ? `<div class="abschnitt"><h3>Auffälligkeiten</h3>${d.treffer.map((t) => `
        <div class="treffer-karte" style="color:${DETEKTOR_FARBEN[t.detektor]}">
          <div class="t">${esc(t.titel)}<span class="mono">${trefferKennzahl(t)}</span></div>
          <p>${esc(t.bedeutung)}</p>
          ${trefferDetails(t) ? `<p class="mono" style="font-size:11.5px">${trefferDetails(t)}</p>` : ""}
          <p><b>Wahrscheinlichste natürliche Erklärung:</b> ${esc(t.natuerlich)}</p>
        </div>`).join("")}</div>` : ""}

      <div class="abschnitt" id="p-pruefung"></div>

      <div class="abschnitt" id="p-mitbeweger"></div>

      <div class="abschnitt" id="p-bahn"></div>

      ${d.planeten.length ? `<div class="abschnitt"><h3>Bekannte Planeten</h3>${d.planeten.map((p, i) => `
        <div class="planet-zeile" data-planet="${i}" style="color:${planetenFarbe(p.pl_eqt)}">
          <span class="kugel"></span><span style="color:var(--text)">${esc(p.pl_name)}</span>
          <span class="neben">${p.pl_orbsmax !== null ? `${zahl(p.pl_orbsmax, 3)} AE` : ""}</span>
        </div>`).join("")}</div>` : ""}

      ${w.unzuverlaessig ? `<div class="hinweis"><b>Dieser Messung ist nicht zu trauen</b> (Vertrauenswert ${zahl(w.fidelity, 2)} von 1, Rybizki et al. 2022).
        Die Parallaxe ist vermutlich falsch – der Stern ist wahrscheinlich viel weiter weg, als er hier erscheint. Er zählt bei keinem Detektor mit.</div>` : ""}

      ${tessAbschnitt(tess)}

      <div class="abschnitt"><h3>Position & Bewegung</h3><div class="werte">
        ${w.distanz_quelle === "bailer_jones"
          ? kachel("Entfernung (geschätzt*)", ganz(dist), `pc · ${ganz(w.distanz_lo)}–${ganz(w.distanz_hi)}`)
          : kachel("Entfernung", zahl(dist, 2), `pc · ${zahl(dist * LICHTJAHRE_PRO_PC, 1)} Lj`)}
        ${kachel("Parallaxe", zahl(w.parallax, 3), `mas · S/N ${ganz(w.parallax_over_error)}`)}
        ${kachel("Galakt. l / b", `${zahl(w.l, 2)}° / ${zahl(w.b, 2)}°`)}
        ${kachel("RA / Dec", `${zahl(w.ra, 4)}° / ${zahl(w.dec, 4)}°`)}
        ${kachel("v quer (tangential)", zahl(w.v_tan_kms, 1), "km/s")}
        ${kachel("v radial", vRad === null ? "unbekannt" : zahl(vRad, 1), vRad === null ? "" : "km/s")}
        ${kachel("RUWE", zahl(w.ruwe, 2), (w.ruwe as number) > 1.4 ? "auffällig" : "normal")}
        ${kachel("Vertrauen in die Messung", w.fidelity === null || w.fidelity === undefined ? "–" : zahl(w.fidelity, 2), w.fidelity === null || w.fidelity === undefined ? "noch nicht geladen" : w.unzuverlaessig ? "unzuverlässig" : "solide")}
        ${kachel("HR-Abweichung", w.hr_z === null ? "–" : zahl(w.hr_z, 1), w.hr_z === null ? "" : "σ")}
      </div></div>

      <div class="abschnitt"><h3>Helligkeit & Farbe</h3><div class="werte">
        ${kachel("G (scheinbar)", zahl(w.phot_g_mean_mag, 2), "mag")}
        ${kachel("M_G (absolut)", zahl(w.abs_g, 2), "mag")}
        ${kachel("BP − RP", zahl(w.bp_rp, 3), "mag")}
        ${kachel("WISE W1 / W2", `${zahl(w.w1mpro, 2)} / ${zahl(w.w2mpro, 2)}`)}
        ${kachel("WISE W3 / W4", `${zahl(w.w3mpro, 2)} / ${zahl(w.w4mpro, 2)}`)}
        ${kachel("WISE-Qualität", esc(w.ph_qual ?? "–"), esc(w.cc_flags ?? ""))}
        ${kachel("2MASS J / H", `${zahl(w.j_m, 2)} / ${zahl(w.h_m, 2)}`, "mag")}
        ${kachel("2MASS Ks", zahl(w.ks_m, 2), w.ks_m !== null && w.ks_m !== undefined && w.w3mpro !== null ? `Ks−W3 = ${zahl((w.ks_m as number) - (w.w3mpro as number), 2)}` : "mag")}
      </div></div>

      ${w.distanz_quelle === "bailer_jones" ? `<div class="hinweis">* Parallaxe zu ungenau für eine direkte Entfernung.
        Statistische Schätzung nach Bailer-Jones et al. (2021), Spanne = 68-%-Bereich.</div>` : ""}

      <div class="abschnitt" id="p-live"><h3>Live aus den Archiven</h3><div class="lade-text">frage SIMBAD und das Gaia-Archiv …</div></div>

      <div class="abschnitt"><h3>Weiter prüfen</h3><div class="verweise">
        ${Object.entries(d.links).map(([n, u]) => `<a href="${esc(u)}" target="_blank" rel="noopener">${esc(n)}</a>`).join("")}
      </div></div>
    </div>`;

  el.querySelector('[data-aktion="schliessen"]')!.addEventListener("click", a.schliessen);
  el.querySelector('[data-aktion="fliegen"]')!.addEventListener("click", a.fliegen);
  el.querySelector('[data-aktion="kopieren"]')!.addEventListener("click", () => navigator.clipboard?.writeText(String(w.source_id)));
  el.querySelectorAll<HTMLElement>("[data-planet]").forEach((z) =>
    z.addEventListener("click", () => a.planet(d.planeten[Number(z.dataset.planet)])));

  // Rückgabe: Funktion, die später die Live-Daten einsetzt
  return (live) => {
    const ziel = el.querySelector("#p-live");
    if (!ziel) return;
    if (live === "laedt") return;
    if (live instanceof Error) {
      ziel.innerHTML = `<h3>Live aus den Archiven</h3><div class="hinweis">Nicht erreichbar: ${esc(live.message)}</div>`;
      return;
    }
    if (live.hinweis) {
      ziel.innerHTML = `<h3>Live aus den Archiven</h3><div class="hinweis">${esc(live.hinweis)}</div>`;
      return;
    }
    const teile: string[] = ["<h3>Live aus den Archiven</h3>"];
    const s = live.simbad;
    if (s && !s.unbekannt) {
      const name = s.hauptname ? schoenerName(s.hauptname) : null;
      if (name) {
        const kopf = el.querySelector("#p-name");
        if (kopf && !d.planeten.length) kopf.textContent = name;
      }
      const art = el.querySelector("#p-art");
      if (art && s.objekttyp_text) art.textContent = `${s.objekttyp_text}${s.spektraltyp ? ` · ${s.spektraltyp}` : ""}`;
      teile.push(`<div class="werte">
        ${kachel("SIMBAD-Typ", esc(s.objekttyp_text ?? s.objekttyp ?? "–"), esc(s.objekttyp ?? ""))}
        ${kachel("Spektraltyp", esc(s.spektraltyp ?? "–"))}</div>`);
      if (s.namen?.length) {
        teile.push(`<div class="namen" style="margin-top:8px">${s.namen.slice(0, 14).map((n) => `<code>${esc(n)}</code>`).join(" ")}${s.namen.length > 14 ? ` <span>+${s.namen.length - 14}</span>` : ""}</div>`);
      }
    } else if (s?.unbekannt) {
      teile.push(`<div class="hinweis">SIMBAD kennt diesen Stern (noch) nicht unter seiner Gaia-DR3-Nummer.</div>`);
    }
    const g = live.gaia;
    if (g) {
      const teff = (g.teff ?? g.teff_gspphot) as number | null;
      const logg = (g.logg ?? g.logg_gspphot) as number | null;
      const mh = (g.mh ?? g.mh_gspphot) as number | null;
      teile.push(`<div class="werte" style="margin-top:8px">
        ${kachel("Parallaxe ± Fehler", `${zahl(g.parallax, 3)} ± ${zahl(g.parallax_error, 3)}`, "mas")}
        ${kachel("Temperatur (Gaia)", teff === null ? "–" : ganz(teff), teff === null ? "" : "K")}
        ${kachel("log g / [M/H]", `${zahl(logg, 2)} / ${zahl(mh, 2)}`)}
        ${kachel("v radial ± Fehler", `${zahl(g.radial_velocity, 1)} ± ${zahl(g.radial_velocity_error, 1)}`, "km/s")}
      </div>
      <details class="erweitert" style="margin-top:8px"><summary>Alle ${Object.values(g).filter((v) => v !== null).length} Gaia-Spalten</summary>
        <div class="namen">${Object.entries(g).filter(([, v]) => v !== null).map(([k, v]) =>
          `<code>${esc(k)}</code>${esc(typeof v === "number" ? (Number.isInteger(v) ? v : v.toPrecision(6)) : v)}`).join("<br>")}</div></details>`);
    }
    if (live.doppelstern?.length) teile.push(doppelsternHtml(live.doppelstern));
    else if (live.doppelstern && (w.ruwe as number) > 1.4) {
      teile.push(`<p class="kleingedruckt" style="margin-top:8px">Gaia hat für diesen Stern <b>keine</b> Doppelstern-Bahn veröffentlicht –
        der hohe RUWE kann trotzdem von einem Begleiter kommen (Bahn zu lang/kurz oder noch nicht ausgewertet).</p>`);
    }
    for (const [quelle, text] of Object.entries(live.fehler ?? {})) {
      teile.push(`<div class="hinweis">${esc(quelle === "gaia" ? "Gaia-Archiv" : quelle === "doppelstern" ? "Doppelstern-Bahn" : "SIMBAD")}: ${esc(text.split("\n").slice(0, 3).join(" "))}</div>`);
    }
    ziel.innerHTML = teile.join("");
  };
}

/** Gaias eigene Doppelstern-Lösung(en): Umlauf, Bahnform, Massen beider Sterne. */
function doppelsternHtml(bahnen: DoppelsternBahn[]): string {
  const spanne = (w: number | null, lo: number | null, hi: number | null) =>
    w === null ? "–" : `${zahl(w, 2)}${lo !== null && hi !== null ? ` <small>(${zahl(lo, 2)}–${zahl(hi, 2)})</small>` : ""}`;
  return `<h3 style="margin-top:12px">Doppelstern-Bahn (Gaia DR3)</h3>` + bahnen.map((b) => {
    const dunkel = b.m2_lower !== null && b.m1 !== null && b.m2_lower > b.m1 && (b.fluxratio ?? 0) < 0.1;
    return `<div class="treffer-karte" style="color:var(--signal)">
      <div class="t">${esc(b.nss_solution_type)}<span class="mono">${b.significance !== null ? `Signifikanz ${zahl(b.significance, 0)}` : ""}</span></div>
      <p>${esc(b.typ_text)}</p>
      <div class="werte" style="margin-top:8px">
        ${kachel("Umlaufzeit", b.period === null ? "–" : zahl(b.period, b.period < 10 ? 3 : 1), b.period === null ? "" : `Tage${b.period_error !== null ? ` ± ${zahl(b.period_error, 2)}` : ""}`)}
        ${kachel("Exzentrizität", zahl(b.eccentricity, 3), "0 = Kreis")}
        ${b.inclination !== null ? kachel("Bahnneigung", zahl(b.inclination, 1), "°") : ""}
        ${b.mass_ratio !== null ? kachel("Massenverhältnis", zahl(b.mass_ratio, 2), "M₂/M₁") : ""}
        ${b.m1 !== null ? kachel("Masse sichtbarer Stern", spanne(b.m1, b.m1_lower, b.m1_upper), "M☉") : ""}
        ${b.m2 !== null || b.m2_lower !== null ? kachel("Masse Begleiter", spanne(b.m2 ?? b.m2_lower, b.m2_lower, b.m2_upper), b.m2 === null ? "M☉ (Mindestmasse)" : "M☉") : ""}
      </div>
      ${dunkel ? `<p><b>Begleiter schwerer als der sichtbare Stern, aber kaum Licht</b> – Kandidat für einen dunklen Begleiter
        (Weißer Zwerg, Neutronenstern, Schwarzes Loch – so wurde Gaia BH1 gefunden). Viele solche Lösungen erweisen sich
        bei Nachbeobachtung als fehlerhaft.</p>` : ""}
    </div>`;
  }).join("");
}

export function zeigePlanet(el: HTMLElement, p: Planet, sternName: string, a: PanelAktionen): void {
  const farbe = planetenFarbe(p.pl_eqt);
  const typ = p.pl_rade === null ? "Exoplanet"
    : p.pl_rade < 1.6 ? "Gesteinsplanet (erdähnliche Größe)"
    : p.pl_rade < 4 ? "Super-Erde / Mini-Neptun"
    : p.pl_rade < 8 ? "Neptun-ähnlich" : "Gasriese";
  el.innerHTML = `
    <div class="kopfbereich">
      <button class="mini" data-aktion="schliessen">✕</button>
      <button class="zurueck" data-aktion="zurueck">← ${esc(sternName)}</button>
      <div class="objekt-art" style="color:${farbe}">${esc(typ)}</div>
      <div class="objekt-name">${esc(p.pl_name)}</div>
      <div class="objekt-id">entdeckt ${esc(p.disc_year ?? "?")} · ${esc(p.discoverymethod ?? "")}</div>
    </div>
    <div class="detail-inhalt">
      <div class="abschnitt"><h3>Bahn</h3><div class="werte">
        ${kachel("Große Halbachse", zahl(p.pl_orbsmax, 4), "AE")}
        ${kachel("Umlaufzeit", p.pl_orbper === null ? "–" : p.pl_orbper > 730 ? zahl(p.pl_orbper / 365.25, 2) : zahl(p.pl_orbper, 2), p.pl_orbper !== null && p.pl_orbper > 730 ? "Jahre" : "Tage")}
        ${kachel("Exzentrizität", zahl(p.pl_orbeccen, 3), p.pl_orbeccen !== null && p.pl_orbeccen < 0.05 ? "fast Kreis" : "")}
        ${kachel("Abstand zur Erde", zahl(p.sy_dist, 2), "pc")}
      </div></div>
      <div class="abschnitt"><h3>Körper</h3><div class="werte">
        ${kachel("Radius", zahl(p.pl_rade, 2), "Erdradien")}
        ${kachel("Masse", zahl(p.pl_bmasse, 2), "Erdmassen")}
        ${kachel("Gleichgewichts-Temperatur", p.pl_eqt === null ? "–" : ganz(p.pl_eqt), p.pl_eqt === null ? "" : `K · ${ganz((p.pl_eqt ?? 0) - 273.15)} °C`)}
        ${kachel("Dichte (grob)", p.pl_rade && p.pl_bmasse ? zahl((5.51 * p.pl_bmasse) / Math.pow(p.pl_rade, 3), 2) : "–", p.pl_rade && p.pl_bmasse ? "g/cm³" : "")}
      </div></div>
      <div class="hinweis">Werte aus dem NASA Exoplanet Archive (Tabelle „pscomppars“: beste kombinierte Werte).
        Die Gleichgewichts-Temperatur gilt ohne Atmosphäre – die echte Oberfläche kann deutlich wärmer sein.
        Die Bahn in der 3D-Ansicht ist schematisch (stark vergrößert, Lage im Raum unbekannt).</div>
      <div class="abschnitt"><h3>Weiter prüfen</h3><div class="verweise">
        <a href="https://exoplanetarchive.ipac.caltech.edu/overview/${encodeURIComponent(p.hostname)}" target="_blank" rel="noopener">NASA Exoplanet Archive</a>
        <a href="https://exoplanet.eu/catalog/?query=${encodeURIComponent(p.pl_name)}" target="_blank" rel="noopener">exoplanet.eu</a>
      </div></div>
    </div>`;
  el.querySelector('[data-aktion="schliessen"]')!.addEventListener("click", a.schliessen);
  el.querySelector('[data-aktion="zurueck"]')!.addEventListener("click", () => a.zurueck?.());
}

// ====================================================================== Objekte
const ARME: Record<string, string> = {
  Per: "Perseus-Arm", Loc: "Lokaler Arm (Orion-Arm)", LoS: "Ausläufer des Lokalen Arms",
  SgN: "Sagittarius-Carina-Arm (nahe Seite)", SgF: "Sagittarius-Carina-Arm (ferne Seite)",
  ScN: "Scutum-Centaurus-Arm (nahe Seite)", ScF: "Scutum-Centaurus-Arm (ferne Seite)",
  Nor: "Norma-Arm", Out: "Äußerer Arm", OSC: "Äußerer Scutum-Centaurus-Arm",
  "3kN": "3-kpc-Arm (nahe Seite)", "3kF": "3-kpc-Arm (ferne Seite)", CtN: "Centaurus-Arm",
  AqS: "Aquila-Ausläufer", CrN: "Crux-Arm", Con: "Verbindungsarm", GC: "Galaktisches Zentrum", "???": "unbekannt",
};
export const ARM_NAME = (code: unknown) => ARME[String(code)] ?? String(code ?? "–");

const HAUFEN_ART: Record<string, string> = { o: "Offener Sternhaufen", m: "Bewegungsgruppe", g: "Kugelsternhaufen" };

export const OBJEKT_TITEL: Record<string, string> = {
  sternhaufen: "Sternhaufen", kugelsternhaufen: "Kugelsternhaufen", maser: "Maser (Spiralarm-Messpunkt)",
  pulsar: "Pulsar", planetensystem: "Planetensystem",
};

const OBJEKT_ERKLAERUNG: Record<string, string> = {
  sternhaufen: "Sterne, die gemeinsam aus derselben Gaswolke entstanden sind und sich zusammen bewegen. Gaia hat tausende neue gefunden.",
  kugelsternhaufen: "Uralte, kugelförmige Haufen aus 100 000 bis Millionen Sternen, meist im Halo der Milchstraße – fast so alt wie das Universum.",
  maser: "Natürliche „Mikrowellen-Laser“ in Sternentstehungsgebieten. Ihre Parallaxe wird mit Radioteleskopen extrem genau gemessen – so wurden die Spiralarme vermessen.",
  pulsar: "Schnell rotierender Neutronenstern (Rest einer Supernova), der wie ein Leuchtturm Radiopulse aussendet. Entfernung meist aus der Dispersion geschätzt.",
  planetensystem: "Stern mit bestätigten Exoplaneten (NASA Exoplanet Archive).",
};

export function zeigeObjekt(el: HTMLElement, o: { typ: string; name: string; l: number; b: number; distanz_pc: number; extra: Record<string, unknown> },
  r0: number, a: { schliessen: () => void; fliegen: () => void }): void {
  const e = o.extra;
  const kacheln: string[] = [
    kachel("Entfernung", o.distanz_pc >= 1000 ? zahl(o.distanz_pc / 1000, 2) : zahl(o.distanz_pc, 1),
      o.distanz_pc >= 1000 ? `kpc · ${ganz(o.distanz_pc * LICHTJAHRE_PRO_PC)} Lj` : `pc · ${ganz(o.distanz_pc * LICHTJAHRE_PRO_PC)} Lj`),
    kachel("Galakt. l / b", `${zahl(o.l, 2)}° / ${zahl(o.b, 2)}°`),
  ];
  // Abstand zum galaktischen Zentrum (in der Ebene, Näherung wie im Backend)
  const lr = (o.l * Math.PI) / 180, br = (o.b * Math.PI) / 180;
  const x = o.distanz_pc * Math.cos(br) * Math.cos(lr), y = o.distanz_pc * Math.cos(br) * Math.sin(lr);
  kacheln.push(kachel("Abstand zum Zentrum", zahl(Math.hypot(x - r0, y) / 1000, 2), "kpc"));
  kacheln.push(kachel("Höhe über der Ebene", ganz(o.distanz_pc * Math.sin(br)), "pc"));
  let art = OBJEKT_TITEL[o.typ] ?? o.typ;
  if (o.typ === "sternhaufen") {
    art = HAUFEN_ART[String(e.Type)] ?? art;
    kacheln.push(kachel("Mitglieder (Gaia)", ganz(e.N)));
    if (typeof e.logAge50 === "number") {
      const jahre = Math.pow(10, e.logAge50);
      kacheln.push(kachel("Alter", jahre >= 1e9 ? zahl(jahre / 1e9, 2) : ganz(jahre / 1e6), jahre >= 1e9 ? "Mrd. Jahre" : "Mio. Jahre"));
    }
    kacheln.push(kachel("Radius (Hälfte der Sterne)", zahl(e.r50pc, 1), "pc"));
    kacheln.push(kachel("Qualität (CST)", zahl(e.CST, 1), Number(e.CST) >= 5 ? "zuverlässig" : "unsicher"));
  } else if (o.typ === "kugelsternhaufen") {
    if (e.Name) kacheln.push(kachel("Name", esc(e.Name)));
    kacheln.push(kachel("Metallgehalt [Fe/H]", zahl(e["[Fe/H]"], 2), Number(e["[Fe/H]"]) < -1 ? "sehr metallarm (alt)" : ""));
  } else if (o.typ === "maser") {
    kacheln.push(kachel("Spiralarm", esc(ARM_NAME(e.Arm))));
    kacheln.push(kachel("Parallaxe-Fehler", zahl(e.e_plx, 3), "mas"));
  } else if (o.typ === "pulsar") {
    const p0 = Number(e.P0);
    if (p0 > 0) kacheln.push(kachel("Rotationsperiode", p0 < 0.1 ? zahl(p0 * 1000, 2) : zahl(p0, 3), p0 < 0.1 ? `ms · ${ganz(1 / p0)}× pro Sekunde` : "Sekunden"));
    if (e.Type) kacheln.push(kachel("Art", esc(e.Type)));
  } else if (o.typ === "planetensystem") {
    kacheln.push(kachel("Planeten", ganz(e.anzahl)));
  }
  const planeten = o.typ === "planetensystem" && Array.isArray(e.planeten)
    ? `<div class="abschnitt"><h3>Planeten</h3><div class="namen">${(e.planeten as string[]).map((n) => `<code>${esc(n)}</code>`).join(" ")}</div></div>` : "";
  const simbad = `https://simbad.cds.unistra.fr/simbad/sim-id?Ident=${encodeURIComponent(o.name)}`;
  el.innerHTML = `
    <div class="kopfbereich">
      <button class="mini" data-aktion="schliessen" title="Schließen (Esc)">✕</button>
      <div class="objekt-art">${esc(art)}</div>
      <div class="objekt-name">${esc(o.name)}</div>
      <div class="objekt-id"><button class="mini" data-aktion="fliegen" title="Hinfliegen">◎ hinfliegen</button></div>
    </div>
    <div class="detail-inhalt">
      <div class="hinweis">${esc(OBJEKT_ERKLAERUNG[o.typ] ?? "")}</div>
      <div class="abschnitt"><h3>Daten</h3><div class="werte">${kacheln.join("")}</div></div>
      ${planeten}
      <div class="abschnitt"><h3>Weiter prüfen</h3><div class="verweise">
        <a href="${simbad}" target="_blank" rel="noopener">SIMBAD</a>
        <a href="https://sky.esa.int/esasky/?target=${encodeURIComponent(o.name)}&hips=DSS2+color" target="_blank" rel="noopener">ESASky</a>
        ${o.typ === "planetensystem" ? `<a href="https://exoplanetarchive.ipac.caltech.edu/overview/${encodeURIComponent(o.name)}" target="_blank" rel="noopener">NASA Exoplanet Archive</a>` : ""}
      </div></div>
    </div>`;
  el.querySelector('[data-aktion="schliessen"]')!.addEventListener("click", a.schliessen);
  el.querySelector('[data-aktion="fliegen"]')!.addEventListener("click", a.fliegen);
}
