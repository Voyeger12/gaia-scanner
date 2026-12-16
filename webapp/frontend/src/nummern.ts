/**
 * Gaia-Nummern aller Sterne (19 Stellen). Sie bleiben in den 8 Byte, in denen sie vom Server kommen; Text entsteht erst, wenn eine einzelne
 * Nummer gebraucht wird. Alle 2,6 Mio. vorab umzuwandeln blockierte den Browser rund 1 s und belegte über 200 MB.
 * Als Kommazahl dürfen sie nie behandelt werden: Ab 16 Stellen gingen Ziffern verloren.
 */
export class Sternnummern {
  /** Dieselben Bytes als Paare von 32-Bit-Zahlen: Damit ist die Suche viel schneller als über BigInt. */
  private readonly haelften: Int32Array;

  constructor(readonly werte: BigInt64Array) {
    this.haelften = new Int32Array(werte.buffer, werte.byteOffset, werte.length * 2);
  }

  static aus(texte: readonly string[]): Sternnummern { return new Sternnummern(BigInt64Array.from(texte, BigInt)); }

  get length(): number { return this.werte.length; }

  /** Nummer des i-ten Sterns als Text, alle Stellen exakt. */
  at(i: number): string { return this.werte[i].toString(); }

  indexOf(nummer: string): number { return this.stellen([nummer]).get(nummer) ?? -1; }

  /** Stellen der gesuchten Nummern (EIN Durchlauf). Was keine ganze Zahl ist oder fehlt, kommt im Ergebnis nicht vor. */
  stellen(gesucht: Iterable<string>): Map<string, number> {
    const offen = new Map<number, [number, string][]>();      // untere Hälfte -> [obere Hälfte, Text]
    let anzahl = 0;
    for (const text of new Set(gesucht)) {
      if (!/^\d{1,19}$/.test(text)) continue;
      const [unten, oben] = new Int32Array(BigInt64Array.of(BigInt(text)).buffer);
      offen.set(unten, [...(offen.get(unten) ?? []), [oben, text]]);
      anzahl++;
    }
    const gefunden = new Map<string, number>(), h = this.haelften;
    for (let i = 0; i < h.length && gefunden.size < anzahl; i += 2) {
      for (const [oben, text] of offen.get(h[i]) ?? []) if (oben === h[i + 1] && !gefunden.has(text)) gefunden.set(text, i / 2);
    }
    return gefunden;
  }

  /** Diese Nummern und dahinter die Sterne 'welche' aus b. */
  ergaenzt(b: Sternnummern, welche: number[]): Sternnummern {
    const alle = new BigInt64Array(this.length + welche.length);
    alle.set(this.werte);
    welche.forEach((j, k) => { alle[this.length + k] = b.werte[j]; });
    return new Sternnummern(alle);
  }
}
