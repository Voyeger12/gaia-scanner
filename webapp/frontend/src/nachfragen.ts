/** Wie lange bis zur nächsten Statusabfrage (Millisekunden)? Hört nie ganz auf. */
export function nachfrageAbstand(downloadLaeuft: boolean, serverWeg: boolean): number {
  if (serverWeg) return 5_000;
  return downloadLaeuft ? 2_000 : 15_000;
}
