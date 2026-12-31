import { expect, it, vi } from "vitest";
import { bericht, einmalig } from "./fehlerbericht";

it("Bericht: Name, Text und Fehlerspur, aber keine Adress-Parameter (sie können Suchbegriffe enthalten)", () => {
  const e = new TypeError("x ist undefined");
  e.stack = "TypeError: x\n    at f (http://127.0.0.1:8000/?suche=Sirius&zeit=3:12:7)";
  const b = bericht(e, "http://127.0.0.1:8000/assets/index.js?v=1:3:4");
  expect(b.text).toBe("TypeError: x ist undefined");
  expect(b.stelle).toBe("http://127.0.0.1:8000/assets/index.js:3:4");
  expect(b.spur).not.toContain("Sirius");
  expect(b.spur).toContain(":12:7");
});

it("auch Abgelehntes, das kein Error ist, und überlange Texte passen in die Grenzen des Servers", () => {
  expect(bericht("nur Text").text).toBe("nur Text");
  expect(bericht(undefined).text).toBe("undefined");
  const lang = bericht(new Error("a".repeat(9999)), "b".repeat(9999));
  expect([lang.text.length, lang.stelle.length]).toEqual([1000, 300]);
});

it("derselbe Fehler wird einmal gemeldet, und nie mehr als die erlaubte Zahl verschiedener", () => {
  const melde = vi.fn();
  const m = einmalig(melde, 3);
  for (let i = 0; i < 100; i++) m({ text: "gleich", stelle: "a", spur: "" });
  expect(melde).toHaveBeenCalledTimes(1);
  for (let i = 0; i < 100; i++) m({ text: `anders ${i}`, stelle: "a", spur: "" });
  expect(melde).toHaveBeenCalledTimes(3);
});
