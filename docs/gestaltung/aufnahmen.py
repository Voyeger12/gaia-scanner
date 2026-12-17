"""Nimmt die App-Bilder der README in beiden Sprachen auf (python docs/gestaltung/aufnahmen.py ADRESSE [motiv ...]).

Die App muss unter ADRESSE laufen, am besten mit nur_lesen. Der Anmeldeknopf zeigt den Benutzernamen des Archivs und wird ausgeblendet.
"""

import base64
import io
import json
import subprocess
import sys
import tempfile
import time
import traceback
import urllib.request
from pathlib import Path

from PIL import Image
from websockets.sync.client import connect

CHROME = r"C:\Program Files\Google\Chrome\Application\chrome.exe"
ZIEL = Path(__file__).parent.parent / "bilder"


class Chrome:
    def __init__(self, breite=1600, hoehe=1000, port=9333):
        self.profil = tempfile.mkdtemp(prefix="aufnahme_")
        self.p = subprocess.Popen([CHROME, "--headless=new", f"--remote-debugging-port={port}", f"--user-data-dir={self.profil}",
                                   "--no-first-run", "--hide-scrollbars", "--mute-audio", "--enable-gpu", "--ignore-gpu-blocklist",
                                   "--use-angle=d3d11", f"--window-size={breite},{hoehe}", "about:blank"],
                                  stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        for _ in range(60):
            try:
                ziele = json.load(urllib.request.urlopen(f"http://127.0.0.1:{port}/json"))
                break
            except OSError:
                time.sleep(0.25)
        ws = next(z for z in ziele if z["type"] == "page")["webSocketDebuggerUrl"]
        self.verbindung = connect(ws, max_size=None)
        self.ws = self.verbindung.__enter__()                    # geschlossen wird in zu()
        self.nr = 0
        self.ruf("Page.enable")
        self.ruf("Runtime.enable")
        self.ruf("Emulation.setDeviceMetricsOverride", width=breite, height=hoehe, deviceScaleFactor=1, mobile=False)

    def ruf(self, methode, **p):
        self.nr += 1
        self.ws.send(json.dumps({"id": self.nr, "method": methode, "params": p}))
        while True:
            a = json.loads(self.ws.recv(timeout=90))
            if a.get("id") == self.nr:
                if "error" in a:
                    raise RuntimeError(a["error"])
                return a["result"]

    def js(self, code):
        r = self.ruf("Runtime.evaluate", expression=code, awaitPromise=True, returnByValue=True)
        if "exceptionDetails" in r:
            raise RuntimeError(r["exceptionDetails"].get("exception", {}).get("description", r["exceptionDetails"]["text"]))
        return r["result"].get("value")

    def auf(self, url, warte=8.0):
        self.ruf("Page.navigate", url=url)
        time.sleep(warte)

    def bis(self, bedingung, hoechstens=60.0):
        t = time.time()
        while time.time() - t < hoechstens:
            if self.js(f"!!({bedingung})"):
                return True
            time.sleep(0.4)
        print("   Zeit abgelaufen:", bedingung[:90])
        return False

    def bild(self, ziel, art="png", **mehr):
        d = base64.b64decode(self.ruf("Page.captureScreenshot", format=art, **mehr)["data"])
        Path(ziel).write_bytes(d)
        return len(d)

    def zu(self):
        try:
            self.ruf("Browser.close")
        except Exception:                                        # noqa: BLE001 – der Browser schließt die Leitung, bevor er antwortet
            pass
        self.verbindung.__exit__(None, None, None)
        self.p.wait(timeout=10)


class Motive:
    def __init__(self, c: Chrome, adresse: str, sprache: str) -> None:
        self.c, self.basis = c, f"{adresse}/?lang={sprache}&quelle=dr4&drehen=0"

    def auf(self, zusatz: str, warte: float = 3) -> None:
        self.c.auf(self.basis + zusatz, 4)
        self.c.bis("document.querySelector('#suchfeld') && !document.querySelector('#suchfeld').disabled", 90)
        time.sleep(warte)

    def marken(self, an: list[int]) -> None:
        """Nur die genannten Detektor-Ebenen zeigen (Reihenfolge wie in der Liste)."""
        self.c.js(f"[...document.querySelectorAll('#ebenen-liste input')].forEach((e,i)=>{{if(e.checked!=={json.dumps(an)}.includes(i))e.click()}})")

    def regler(self, **w: float) -> None:
        for k, v in w.items():
            self.c.js(f"(()=>{{const e=document.querySelector('#r-{k}');e.value={v};e.dispatchEvent(new Event('input'))}})()")

    def zeige(self, abschnitt: str) -> None:
        self.c.js(f"document.querySelector('{abschnitt}')?.scrollIntoView({{block:'center'}})")
        time.sleep(0.8)

    def stern(self, nr: str, reiter: str = "g-daten") -> None:
        self.auf(f"&suche={nr}&reiter={reiter}")
        self.c.bis("document.querySelector('#p-mitbeweger')", 60)
        time.sleep(4)

    def klick(self, abschnitt: str, fertig: str, hoechstens: float = 120) -> None:
        self.c.js(f"document.querySelector('{abschnitt} button')?.click()")
        time.sleep(1)
        if not self.c.bis(fertig, hoechstens):
            raise RuntimeError(f"{abschnitt} wurde nicht fertig")
        time.sleep(2)

    def m01_uebersicht(self) -> None:
        self.auf("&reiter=ebenen", 6)
        self.marken([0])
        self.regler(groesse=1.6, leuchten=1.2, helligkeit=1)
        time.sleep(2)

    def m02_infrarot(self) -> None:
        self.stern("5401795662560500352")
        self.marken([0])

    def m03_doppelstern(self) -> None:
        self.stern("1355264565043431040")
        self.marken([])
        self.c.js("(()=>{const d=document.querySelector('.detail-inhalt'),h=[...d.querySelectorAll('h3')].find(x=>/DOPPELSTERN|BINARY/i.test(x.innerText));d.scrollTop+=h.getBoundingClientRect().top-d.getBoundingClientRect().top-12})()")
        time.sleep(2)

    def m04_bahn(self) -> None:
        self.stern("4810594479418041856")
        self.marken([])
        self.klick("#p-bahn", "/16\\./.test(document.querySelector('#p-bahn').textContent) || /16th/.test(document.querySelector('#p-bahn').textContent)", 180)
        self.c.js("document.querySelector('[data-zentrum=sgra]').click()")
        time.sleep(9)
        self.zeige("#p-bahn")

    def m05_planetensystem(self) -> None:
        self.stern("3948424496764080640")
        self.marken([])

    def m06_gruppen(self) -> None:
        self.stern("64808204638390912")
        self.marken([])
        self.klick("#p-gruppen", "document.querySelector('#p-gruppen .treffer-karte')")
        self.zeige("#p-gruppen .treffer-karte")
        self.c.js("[...document.querySelectorAll('#p-gruppen button')].find(b=>/markieren|highlight|mark/i.test(b.textContent))?.click()")
        time.sleep(1)
        for _ in range(9):
            self.c.ruf("Input.dispatchMouseEvent", type="mouseWheel", x=770, y=440, deltaX=0, deltaY=240)
            time.sleep(0.15)
        self.regler(helligkeit=4, groesse=2.8, leuchten=1.8)
        time.sleep(4)
        self.zeige("#p-gruppen .treffer-karte")

    def m07_galaxis(self) -> None:
        self.auf("&zentrum=sgra&reiter=ebenen", 7)
        self.marken([])
        time.sleep(1)

    def m08_zeitachse(self) -> None:
        self.auf("&zentrum=sgra&zeitmodus=kosmisch&zeit=120000000&reiter=g-daten", 7)
        self.marken([])
        self.regler(helligkeit=2)
        time.sleep(2)

    def m09_filter(self) -> None:
        self.auf("&reiter=g-filter", 6)
        self.marken([2])

    def m10_farben(self) -> None:
        self.auf("&reiter=ebenen", 6)
        self.marken([])
        self.c.js("(()=>{const e=document.querySelector('#farbmodus');e.value=[...e.options].map(o=>o.value).find(v=>/tempo|geschw|v_/.test(v))??e.options[1].value;e.dispatchEvent(new Event('change'))})()")
        self.regler(groesse=1.5, helligkeit=1, leuchten=1)
        self.zeige("#farbmodus")
        time.sleep(3)

    def m11_pruefung(self) -> None:
        self.auf("&reiter=pruefung", 6)
        self.marken([0])
        self.c.js("document.querySelector('#pr-liste .zeile,#pr-liste button,#pr-liste > *')?.click()")
        time.sleep(9)

    def m12_lichtkurve(self) -> None:
        self.stern("5401795662560500352")
        self.marken([0])
        self.klick("#p-lichtkurve", "document.querySelector('#p-lichtkurve svg')")
        self.zeige("#p-lichtkurve")

    def m14_argus(self) -> None:
        self.stern("5401795662560500352", "argus")
        self.c.bis("document.querySelectorAll('#ar-liste .zeile').length>50 && document.querySelector('#p-argus .treffer-karte')", 60)
        self.marken([])
        self.c.js("document.querySelector('#p-argus details').open=true;const d=document.querySelector('.detail-inhalt');d.scrollTop=document.querySelector('#p-argus').offsetTop-d.offsetTop-8")
        time.sleep(3)


if __name__ == "__main__":
    adresse, nur, fehler = sys.argv[1].rstrip("/"), sys.argv[2:], 0
    chrome = Chrome(port=9391)
    chrome.ruf("Page.addScriptToEvaluateOnNewDocument", source="""addEventListener('DOMContentLoaded',()=>{const s=document.createElement('style');
        s.textContent='#anmelde-knopf,#toasts{display:none!important}';document.head.append(s)})""")
    try:
        for sprache in ("de", "en"):
            m = Motive(chrome, adresse, sprache)
            for name in [n[1:] for n in dir(Motive) if n.startswith("m") and n[1:3].isdigit()]:
                if nur and name not in nur:
                    continue
                start = time.time()
                try:
                    getattr(m, f"m{name}")()
                    assert chrome.js("(()=>{const k=document.querySelector('#anmelde-knopf');return !k||k.offsetParent===null})()"), "Anmeldename wäre sichtbar"
                    roh = base64.b64decode(chrome.ruf("Page.captureScreenshot", format="png")["data"])
                    ziel = ZIEL / f"{name}{'' if sprache == 'de' else '_en'}.webp"
                    Image.open(io.BytesIO(roh)).convert("RGB").save(ziel, quality=82, method=6)
                    print(f"{ziel.name}: {ziel.stat().st_size // 1000} kB, {time.time() - start:.0f} s", flush=True)
                except Exception:                                                    # noqa: BLE001 – ein Motiv darf ausfallen, die übrigen sollen fertig werden
                    fehler += 1
                    print(name, sprache, "FEHLER", traceback.format_exc()[-400:], flush=True)
    finally:
        chrome.zu()
    sys.exit(fehler > 0)
