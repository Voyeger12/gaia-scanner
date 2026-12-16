// Kleiner ⓘ-Knopf für Erklärungen auf Wunsch. Der Klick wird zentral in main.ts behandelt:
// Er klappt die Erklärung der Zeile auf (.ebene) oder das Element mit der id aus data-info-ziel.

import { esc } from "./format";
import { t } from "./i18n";

export function infoKnopf(ziel?: string): string {
  const text = esc(t("allgemein.erklaerung"));
  return `<button type="button" class="info-knopf" aria-expanded="false" aria-label="${text}" title="${text}"${ziel ? ` data-info-ziel="${ziel}"` : ""}>i</button>`;
}
