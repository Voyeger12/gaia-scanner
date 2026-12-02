// Vite = Werkzeug, das den TypeScript-Code für den Browser zusammenpackt.
import { defineConfig } from "vite";

export default defineConfig({
  // Ergebnis landet direkt dort, wo der Python-Server es ausliefert
  build: { outDir: "../static", emptyOutDir: true, chunkSizeWarningLimit: 1500 },
  // Beim Entwickeln (npm run dev): Anfragen an /api zum Python-Server weiterleiten
  server: { port: 5173, proxy: { "/api": "http://127.0.0.1:8000" } },
});
