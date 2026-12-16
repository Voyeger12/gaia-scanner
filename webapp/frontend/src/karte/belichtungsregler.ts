// Dynamische Helligkeit: alle ~0,25 s schätzen, wie viel vom Bild mit Sternlicht bedeckt ist, und Helligkeit, Punkt- und Ringgröße
// weich nachführen – wie die Belichtung einer Kamera. Die Formeln stehen in belichtung.ts.

import { bloomStaerke, korrigiere, mindestGroesse, naehere, ringDarstellung, schaetzeBedeckung, zielHelligkeit } from "../belichtung";

type Eingabe = Parameters<typeof schaetzeBedeckung>[0];
type Regler = Record<"uHell" | "uMinPx" | "uRingPx" | "uRingDeckkraft", { value: number }>;

const ABSTAND_MS = 250;

export class Belichtungsregler {
  private ziel = { hell: 1, minPx: 1.1, ring: { pixel: 15, deckkraft: 0.9 }, bloom: 0.6 };
  private korrektur = 1;                // Regler "Helligkeit" (1 = reine Automatik)
  private leuchten = 0.6;               // Regler "Leuchten"
  private bedeckung = 0;
  private zuletzt = 0;
  private sofort = true;                // nach dem Laden: Zielwert direkt setzen (kein weißes Aufblitzen)

  constructor(private u: Regler, private bloom: { strength: number }) {}

  /** Bald neu schätzen; sofort = ohne weichen Übergang. */
  neuSchaetzen(sofort = false): void { this.zuletzt = 0; this.sofort ||= sofort; }
  /** Grundstärke des Leuchtens; in dichten Ansichten regelt die Automatik sie weiter herunter. */
  setzeLeuchten(f: number): void { this.leuchten = f; this.ziel.bloom = bloomStaerke(this.bedeckung, f); }
  /** Korrektur in Blendenstufen: 0 = Automatik, +1 = doppelt so hell, −1 = halb. */
  setzeHelligkeit(stufen: number): void { this.korrektur = 2 ** stufen; this.neuSchaetzen(true); }

  regle(jetzt: number, dt: number, eingabe: () => Eingabe): void {
    const { u, ziel } = this;
    if (jetzt - this.zuletzt > ABSTAND_MS) {
      const e = eingabe();
      if (e.anzahl) {
        this.zuletzt = jetzt;
        const b = schaetzeBedeckung(e);
        this.bedeckung = b.sterne;
        ziel.hell = korrigiere(zielHelligkeit(b.sterne), this.korrektur);
        ziel.ring = ringDarstellung(b.ringe);
        ziel.minPx = mindestGroesse(b.sterne);
        ziel.bloom = bloomStaerke(b.sterne, this.leuchten);
        if (this.sofort) {
          u.uHell.value = ziel.hell; u.uMinPx.value = ziel.minPx; this.bloom.strength = ziel.bloom;
          u.uRingPx.value = ziel.ring.pixel; u.uRingDeckkraft.value = ziel.ring.deckkraft;
          this.sofort = false;
        }
      }
    }
    u.uHell.value = naehere(u.uHell.value, ziel.hell, dt);
    u.uMinPx.value = naehere(u.uMinPx.value, ziel.minPx, dt);
    u.uRingPx.value = naehere(u.uRingPx.value, ziel.ring.pixel, dt);
    u.uRingDeckkraft.value = naehere(u.uRingDeckkraft.value, ziel.ring.deckkraft, dt);
    this.bloom.strength = naehere(this.bloom.strength, ziel.bloom, dt);
  }
}
