// Browsertests: npm run test:browser
// Zwei Server: die Online-Demo als feste Seite (docs/) und die echte App mit Wegwerf-Datenordner (tests/probe_app.py, ohne Internet).
// BROWSER_KANAL=chrome benutzt das installierte Chrome; ohne die Angabe Playwrights eigenes Chromium (npx playwright install chromium).
import { defineConfig } from "@playwright/test";

const env = (globalThis as unknown as { process: { env: Record<string, string | undefined> } }).process.env;
const python = env.PYTHON ?? "python";
const server = (befehl: string, port: number) => ({ command: `"${python}" ${befehl}`, cwd: "../..", url: `http://127.0.0.1:${port}/`, timeout: 90_000, reuseExistingServer: false });

export default defineConfig({
  testDir: "e2e",
  timeout: 120_000,
  expect: { timeout: 60_000 },
  workers: 1,                       // Software-Grafik ist langsam: nebeneinander würden sich die Tests gegenseitig ausbremsen
  retries: 0,                       // ein wackeliger Test ist ein Fehler und soll auffallen
  forbidOnly: !!env.CI,
  reporter: env.CI ? [["list"], ["html", { open: "never" }]] : "list",
  use: {
    channel: env.BROWSER_KANAL,
    locale: "de-DE",                // sonst zeigt die Seite im Testbrowser Englisch
    viewport: { width: 1280, height: 800 },
    screenshot: "only-on-failure",
    trace: "retain-on-failure",
    launchOptions: { args: ["--use-angle=swiftshader", "--enable-unsafe-swiftshader", "--ignore-gpu-blocklist"] },   // WebGL ohne Grafikkarte
  },
  webServer: [server("-m http.server 8141 --bind 127.0.0.1 --directory docs", 8141), server("-m tests.probe_app --port 8142", 8142)],
});
