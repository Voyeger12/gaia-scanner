// Nur für die Tests: das Wenige, was sie von Node.js brauchen (statt des ganzen Pakets @types/node).
declare module "node:fs" {
  export function readFileSync(pfad: URL): Uint8Array;
}
