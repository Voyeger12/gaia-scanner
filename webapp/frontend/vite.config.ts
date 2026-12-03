// Vite = Werkzeug, das den TypeScript-Code für den Browser zusammenpackt.
import { defineConfig } from "vite";

export default defineConfig(({ mode }) => mode === "demo"
  // Online-Demo (npm run build:demo): statische Seite für GitHub Pages, liest docs/demo/daten/ statt des Servers.
  // base "./" = relative Pfade, damit die Seite unter /gaia-scanner/demo/ funktioniert.
  ? {
    base: "./",
    define: { "import.meta.env.VITE_STATISCH": JSON.stringify("1") },
    build: { outDir: "../../docs/demo", emptyOutDir: false, chunkSizeWarningLimit: 1500 },
  }
  : {
    // Ergebnis landet direkt dort, wo der Python-Server es ausliefert
    build: { outDir: "../static", emptyOutDir: true, chunkSizeWarningLimit: 1500 },
    // Beim Entwickeln (npm run dev): Anfragen an /api zum Python-Server weiterleiten
    server: { port: 5173, proxy: { "/api": "http://127.0.0.1:8000" } },
  });
