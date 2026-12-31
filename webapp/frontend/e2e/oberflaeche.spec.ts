// Die Oberfläche im echten Browser: Startet sie, lädt sie Sterne, reagieren die wichtigsten Bedienelemente – und bleibt die Konsole leer?
// Anlass (31.12.2026): Eine neu gebaute Online-Demo lud keine Sterne, obwohl alle anderen Tests grün waren.
import { type Page, expect, test } from "@playwright/test";

const DEMO = "http://127.0.0.1:8141/demo/", APP = "http://127.0.0.1:8142/";

/** Sammelt alles, was ein Benutzer nicht sehen dürfte: Skriptfehler, Fehler in der Konsole, Antworten ab 500, fehlende eigene Dateien. */
function ueberwache(seite: Page): string[] {
  const fehler: string[] = [];
  seite.on("pageerror", (e) => fehler.push(`Skriptfehler: ${e.message}`));
  seite.on("console", (m) => { if (m.type() === "error" && !m.location().url.startsWith("https://fonts.")) fehler.push(`Konsole: ${m.text()} ${m.location().url}`); });
  seite.on("response", (a) => { if (a.url().startsWith("http://127.0.0.1") && a.status() >= 400) fehler.push(`${a.status()} ${a.url()}`); });
  return fehler;
}

test.beforeEach(async ({ context }) => {
  // Schriften kommen aus dem Internet; die Tests sollen davon nicht abhängen
  await context.route(/^https:/, (r) => r.fulfill({ status: 200, contentType: "text/css", body: "" }));
});

test("Online-Demo: lädt die Sterne, Ebenen, Suche, Zeitachse und Englisch", async ({ page }) => {
  const fehler = ueberwache(page);
  await page.goto(`${DEMO}?zentrum=sonne`);
  await expect(page.locator(".demo-karte")).toContainText("149.962");
  await expect(page.locator(".toast.fehler")).toHaveCount(0);

  await page.locator('[data-reiter="ebenen"]').click();
  await expect(page.locator("#ebenen-liste .ebene").first()).toBeVisible();

  await page.locator("#suchfeld").fill("melotte25");                     // die Hyaden, im Katalog "Melotte 25"
  await page.locator("#suchfeld").press("Enter");
  await expect(page.locator("#rechts")).toContainText("Melotte 25");

  const vorher = await page.locator("#zeit-wert").textContent();
  await page.locator("#zeit-play").click();
  await expect(page.locator("#zeit-wert")).not.toHaveText(vorher ?? "");

  await page.goto(`${DEMO}?zentrum=sonne&lang=en`);
  await expect(page.locator(".demo-karte")).toContainText("149,962");
  expect(fehler).toEqual([]);
});

test("App: künstliche Galaxis erzeugen, Sterne und Infotafel, Export", async ({ page }) => {
  const fehler = ueberwache(page);
  await page.goto(`${APP}?quelle=demo`);
  await page.locator("#g-demo").click();
  await expect(page.locator("#g-katalog .auswertung-kurz")).toBeVisible({ timeout: 100_000 });

  const antwort = await page.request.post(`${APP}api/galaxis/sterne?quelle=demo`, { data: { bereiche: { distanz_pc: [0, 20] } } });
  expect(antwort.status()).toBe(200);
  expect(antwort.headers()["server-timing"]).toContain("app;dur=");
  const ids = await (await page.request.post(`${APP}api/galaxis/export?quelle=demo`, { data: { bereiche: { distanz_pc: [0, 5] } } })).body();
  expect(ids.subarray(0, 2).toString()).toBe("PK");                    // eine echte ZIP-Datei
  expect(fehler).toEqual([]);
});

test("App: ein unerwarteter Fehler wird gezeigt und an das Protokoll gemeldet – genau einmal", async ({ page }) => {
  const gemeldet: string[] = [];
  page.on("request", (r) => { if (r.url().endsWith("/api/browserfehler")) gemeldet.push(r.postData() ?? ""); });
  await page.goto(`${APP}?quelle=demo`);
  await expect(page.locator("#g-katalog")).not.toBeEmpty();
  const antwort = page.waitForResponse((a) => a.url().endsWith("/api/browserfehler"));
  await page.evaluate(() => { for (let i = 0; i < 5; i++) setTimeout(() => { throw new TypeError("Probefehler"); }, 0); });
  expect((await antwort).status()).toBe(204);
  // Daneben darf die Meldung über die Objektkataloge stehen: Die Probe-App hat kein Internet
  await expect(page.locator(".toast.fehler", { hasText: "Probefehler" })).toHaveCount(1);
  await page.waitForTimeout(500);
  expect(gemeldet).toHaveLength(1);
  expect(gemeldet[0]).toContain("TypeError: Probefehler");
});
