"""Tor nach außen (scanner/archiv/tor.py): gestörte und bösartige Server. Alle Gegenstellen laufen auf diesem Rechner oder sind nachgebaut."""

import gzip
import logging
import re
import ssl
import subprocess
import sys
import threading
import time
import tracemalloc
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

import pytest
import requests
from requests.adapters import BaseAdapter

from scanner.archiv import staubkarte, tor

PROJEKT = Path(__file__).resolve().parents[1]
ERLAUBT = "https://zenodo.org/x"


# ---------------------------------------------------------------- Ziele und Umleitungen
class Nachbau(BaseAdapter):
    """Antwortet statt des Internets. antworten: Adresse -> (Status, Kopfzeilen)."""

    def __init__(self, antworten):
        super().__init__()
        self.antworten, self.gefragt = antworten, []

    def send(self, request, **_):
        from io import BytesIO

        from urllib3 import HTTPResponse
        self.gefragt.append((request.method, request.url))
        status, kopf = self.antworten.get(request.url, (200, {}))
        antwort = requests.Response()
        antwort.status_code, antwort.url, antwort.request = status, request.url, request
        antwort.headers.update(kopf)
        antwort.raw = HTTPResponse(BytesIO(b"Inhalt"), headers=kopf, status=status, preload_content=False)
        return antwort

    def close(self):
        pass


@pytest.fixture
def nachbau(monkeypatch):
    def baue(antworten):
        n = Nachbau(antworten)
        alt = tor._Sitzung.__init__

        def neu(self):
            alt(self)
            self.mount("https://", n)
            self.mount("http://", n)
        monkeypatch.setattr(tor._Sitzung, "__init__", neu)
        return n
    return baue


def test_erlaubter_server_und_umleitung_dorthin(nachbau):
    n = nachbau({ERLAUBT: (302, {"Location": "https://zenodo.org/y"})})
    assert tor.hole(ERLAUBT, hoechstens_mb=1).text == "Inhalt"
    assert n.gefragt == [("GET", ERLAUBT), ("GET", "https://zenodo.org/y")]


@pytest.mark.parametrize("ziel", ["http://zenodo.org/y", "https://boese.example/y", "https://zenodo.org.boese.example/y", "https://zenodo.org@boese.example/y",
                                  "http://127.0.0.1:8000/api/kandidaten", "https://[::1]/y"])
def test_umleitung_auf_unerlaubtes_ziel_wird_nicht_befolgt(nachbau, caplog, ziel):
    """E2/B1: Vorher folgte die App einer Umleitung von HTTPS auf HTTP und auf jeden Server."""
    n = nachbau({ERLAUBT + "?q=geheim": (302, {"Location": ziel})})
    with caplog.at_level(logging.WARNING), pytest.raises(tor.TorFehler):
        tor.hole(ERLAUBT, params={"q": "geheim"}, hoechstens_mb=1)
    assert len(n.gefragt) == 1 and "abgelehnt" in caplog.text and "geheim" not in caplog.text


@pytest.mark.parametrize("url", ["http://zenodo.org/x", "https://example.org/", "file:///C:/Windows/win.ini", "ftp://zenodo.org/x", "https:///x"])
def test_unerlaubte_adresse_wird_gar_nicht_erst_angefragt(nachbau, url):
    n = nachbau({})
    with pytest.raises(requests.RequestException):
        tor.hole(url, hoechstens_mb=1)
    assert n.gefragt == []


def test_umleitung_im_kreis_endet(nachbau):
    n = nachbau({ERLAUBT: (302, {"Location": ERLAUBT})})
    with pytest.raises(requests.TooManyRedirects):
        tor.hole(ERLAUBT, hoechstens_mb=1)
    assert len(n.gefragt) == tor.UMLEITUNGEN + 1


def test_serverfehler_bleibt_als_fehlercode_erkennbar(nachbau):
    """Die App unterscheidet Überlastung (429, 503) von echten Fehlern am Text der Meldung."""
    from scanner.archiv import ist_ueberlastet, ist_voruebergehend
    nachbau({ERLAUBT: (429, {}), ERLAUBT + "2": (503, {})})
    with pytest.raises(requests.HTTPError) as f:
        tor.hole(ERLAUBT, hoechstens_mb=1)
    assert ist_ueberlastet(str(f.value)) and f.value.response.status_code == 429
    with pytest.raises(requests.HTTPError) as f:
        tor.hole(ERLAUBT + "2", hoechstens_mb=1)
    assert ist_voruebergehend(str(f.value))


# ---------------------------------------------------------------- Größe und Zeit, mit einem echten Server auf diesem Rechner
@pytest.fixture
def server(monkeypatch):
    """server(funktion) startet einen Server, der jede Anfrage an funktion(handler) gibt, und liefert seine Adresse."""
    offen, schluss = [], threading.Event()

    def starte(tue):
        class Handler(BaseHTTPRequestHandler):
            protocol_version = "HTTP/1.1"

            def do_GET(self):
                self.schluss = schluss
                try:
                    tue(self)
                except OSError:
                    pass                                  # das Tor hat aufgelegt
                self.close_connection = True
            do_HEAD = do_POST = do_GET

            def log_message(self, *_):
                pass
        s = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
        s.daemon_threads = True
        threading.Thread(target=s.serve_forever, daemon=True).start()
        offen.append(s)
        return f"http://127.0.0.1:{s.server_address[1]}/"
    monkeypatch.setattr(tor, "SCHEMA", "http")
    monkeypatch.setitem(tor.ERLAUBT, "127.0.0.1", "Test")
    monkeypatch.setenv("NO_PROXY", "127.0.0.1")
    yield starte
    schluss.set()
    for s in offen:
        s.shutdown()
        s.server_close()


def kopf(h, **zeilen):
    h.send_response(200)
    for k, v in zeilen.items():
        h.send_header(k.replace("_", "-"), str(v))
    h.end_headers()


def sende(h, daten, **zeilen):
    kopf(h, Content_Length=len(daten), **zeilen)
    h.wfile.write(daten)


def test_normale_und_gepackte_antwort_kommt_unveraendert_an(server):
    inhalt = "Stern;Größe\n".encode() * 50_000
    assert tor.hole(server(lambda h: sende(h, inhalt, Content_Type="text/csv; charset=utf-8")), hoechstens_mb=1).text == inhalt.decode()
    gepackt = server(lambda h: sende(h, gzip.compress(inhalt), Content_Encoding="gzip"))
    assert tor.hole(gepackt, hoechstens_mb=1).content == inhalt == b"".join(tor.stuecke(gepackt, hoechstens_mb=1))


def test_zu_grosse_antwort_wird_vor_dem_laden_abgelehnt(server):
    """B2: Vorher landeten 300 MB statt einer kleinen Textdatei im Arbeitsspeicher."""
    def riesig(h):
        kopf(h, Content_Length=300 * tor.MB)
        h.schluss.wait(20)
    start = time.monotonic()
    with pytest.raises(tor.TorFehler, match="größer als erwartet"):
        tor.hole(server(riesig), hoechstens_mb=5)
    assert time.monotonic() - start < 5


def test_endlose_antwort_ohne_laengenangabe_wird_abgebrochen(server):
    gesendet = []

    def endlos(h):
        kopf(h, Connection="close")
        while True:
            h.wfile.write(b"x" * 100_000)
            gesendet.append(1)
    with pytest.raises(tor.TorFehler, match="größer als erwartet"):
        tor.hole(server(endlos), hoechstens_mb=2)
    assert len(gesendet) < 200


def test_gepackte_bombe_fuellt_den_speicher_nicht(server):
    """M6: 300 KB werden zu 300 MB. Der Speicherbedarf bleibt bei der Grenze plus Puffer."""
    bombe = gzip.compress(bytes(300 * tor.MB), 9)
    url = server(lambda h: sende(h, bombe, Content_Encoding="gzip"))
    tracemalloc.start()
    try:
        with pytest.raises(tor.TorFehler, match="größer als erwartet"):
            tor.hole(url, hoechstens_mb=3)
        spitze = tracemalloc.get_traced_memory()[1]
    finally:
        tracemalloc.stop()
    assert len(bombe) < tor.MB and spitze < 12 * tor.MB


@pytest.mark.parametrize("stelle", ["Kopfzeilen", "Inhalt"])
def test_troepfelnder_server_haelt_die_app_nicht_auf(server, stelle):
    """E4/B3: Vorher galt das Zeitlimit nur je Datenpaket. Ein Byte alle 0,1 s verlängerte es beliebig."""
    def troepfeln(h):
        if stelle == "Inhalt":
            kopf(h, Content_Length=10_000)
        else:
            h.wfile.write(b"HTTP/1.1 200 OK\r\nX-Lang: ")
        while not h.schluss.wait(0.1):
            h.wfile.write(b"x")
            h.wfile.flush()
    start = time.monotonic()
    with pytest.raises(tor.ZuLangsam):
        tor.hole(server(troepfeln), hoechstens_mb=1, pause_s=1, gesamt_s=1.5)
    assert 1 < time.monotonic() - start < 6


def test_stiller_server_und_abgerissene_antwort(server):
    def still(h):
        kopf(h, Content_Length=100)
        h.schluss.wait(20)
    with pytest.raises(requests.Timeout):
        tor.hole(server(still), hoechstens_mb=1, pause_s=0.5, gesamt_s=20)

    def halb(h):
        kopf(h, Content_Length=100)
        h.wfile.write(b"x" * 50)
    with pytest.raises(requests.ConnectionError):
        tor.hole(server(halb), hoechstens_mb=1)
    with pytest.raises(requests.exceptions.ContentDecodingError):
        tor.hole(server(lambda h: sende(h, b"kein gzip", Content_Encoding="gzip")), hoechstens_mb=1)


# ---------------------------------------------------------------- Staubkarte
def fits_kopf(**werte):
    zeilen = [f"{k:<8}= {v}".ljust(80) for k, v in werte.items()] + ["END".ljust(80)]
    return "".join(zeilen).ljust(2880).encode()


def mit_teilen(datei):
    def tue(h):
        m = re.match(r"bytes=(\d+)-(\d+)", h.headers.get("Range", ""))
        if h.command == "HEAD":
            kopf(h, Content_Length=len(datei))
        else:
            sende(h, datei[int(m[1]):int(m[2]) + 1] if m else datei)
    return tue


def test_staubkarte_liest_teile_und_lehnt_unmoegliche_laengen_ab(server):
    """B4: Eine negative Achsenlänge führte in eine Endlosschleife."""
    daten = bytes(range(8)) * 360
    gut = fits_kopf(EXTNAME="'A'", BITPIX=-32, NAXIS=1, NAXIS1=720) + daten + fits_kopf(EXTNAME="'B'", BITPIX=8, NAXIS=0)
    url = server(mit_teilen(gut))
    teile = staubkarte._fits_teile(url)
    assert list(teile) == ["A", "B"] and teile["A"]["achsen"] == [720] and staubkarte._fits_bereich(url, 2880, 2887) == daten[:8]
    with pytest.raises(ValueError, match="unmögliche"):
        staubkarte._fits_teile(server(mit_teilen(fits_kopf(BITPIX=-32, NAXIS=1, NAXIS1=-1440) + daten)))


def test_staubkarte_nimmt_keine_falsche_anzahl_bytes(server):
    """Ein Server, der die Bereichsangabe ignoriert, schickte sonst 3,3 GB."""
    with pytest.raises(tor.TorFehler, match="größer als erwartet"):
        staubkarte._fits_bereich(server(lambda h: sende(h, bytes(5000))), 0, 99)
    with pytest.raises(ValueError, match="50 statt 100"):
        staubkarte._fits_bereich(server(lambda h: sende(h, bytes(50))), 0, 99)


# ---------------------------------------------------------------- Gaia-Archiv über astroquery
@pytest.fixture
def gaia_tap(server, monkeypatch):
    """Die echte Verbindungsklasse von astroquery, aber zu einem Server auf diesem Rechner."""
    import http.client

    from astroquery.utils.tap.conn.tapconn import TapConn

    def baue(tue):
        port = int(server(tue).rstrip("/").rsplit(":", 1)[1])
        monkeypatch.setattr(http.client, "HTTPSConnection", lambda host, port, timeout, context: http.client.HTTPConnection(host, port, timeout=timeout))
        return TapConn(ishttps=True, host="127.0.0.1", server_context="tap-server", tap_context="tap", connhandler=tor.GaiaVerbindung("127.0.0.1", 80, port))
    return baue


def votable(zeilen=200):
    from io import BytesIO

    from astropy.table import Table
    puffer = BytesIO()
    Table({"source_id": list(range(2**62, 2**62 + zeilen)), "parallax": [0.1] * zeilen}).write(puffer, format="votable")
    return puffer.getvalue()


@pytest.mark.parametrize("gepackt", [True, False])
@pytest.mark.parametrize("stueckweise", [True, False])
def test_gaia_ergebnis_kommt_unveraendert_an(gaia_tap, gepackt, stueckweise):
    from astroquery.utils.tap.xmlparser import utils
    daten = gzip.compress(votable()) if gepackt else votable()

    def antworte(h):
        if not stueckweise:
            sende(h, daten)
            return
        kopf(h, Transfer_Encoding="chunked")
        for i in range(0, len(daten), 700):
            t = daten[i:i + 700]
            h.wfile.write(f"{len(t):x}\r\n".encode() + t + b"\r\n")
        h.wfile.write(b"0\r\n\r\n")
    tabelle = utils.read_http_response(gaia_tap(antworte).execute_tapget("async/1/results/result"), "votable_gzip")
    assert len(tabelle) == 200 and int(tabelle["source_id"][199]) == 2**62 + 199


def test_gaia_antwort_hat_grenzen_fuer_groesse_und_entpacken(gaia_tap, monkeypatch):
    monkeypatch.setattr(tor, "GAIA_MB", 2)
    monkeypatch.setattr(tor, "GAIA_ENTPACKT_MB", 3)

    def endlos(h):
        kopf(h, Connection="close")
        while True:
            h.wfile.write(b"x" * 100_000)
    with pytest.raises(tor.TorFehler, match="größer als erwartet"):
        gaia_tap(endlos).execute_tapget("sync").read()
    for bombe in (gzip.compress(bytes(300 * tor.MB), 9), gzip.compress(b"klein") + gzip.compress(bytes(300 * tor.MB), 9)):
        tracemalloc.start()
        try:
            with pytest.raises(tor.TorFehler, match="entpackt größer"):
                gaia_tap(lambda h, b=bombe: sende(h, b)).execute_tapget("sync").read()
            assert tracemalloc.get_traced_memory()[1] < 12 * tor.MB
        finally:
            tracemalloc.stop()


@pytest.mark.parametrize("stelle", ["Kopfzeilen", "Inhalt", "Zeile"])
def test_gaia_archiv_darf_nicht_troepfeln(gaia_tap, monkeypatch, stelle):
    """Gilt auch für die Anmeldung und einzelne Sterne, die keinen Wächter wie der Kachel-Download haben."""
    monkeypatch.setattr(tor, "GAIA_KOPF_S", 1.0)
    monkeypatch.setattr(tor, "GAIA_GESAMT_S", 1.0)

    def troepfeln(h):
        if stelle == "Kopfzeilen":
            h.wfile.write(b"HTTP/1.1 200 OK\r\nX-Lang: ")
        else:
            kopf(h, Content_Length=10_000)
        while not h.schluss.wait(0.1):
            h.wfile.write(b"x\n" if stelle == "Zeile" else b"x")
            h.wfile.flush()
    start = time.monotonic()
    with pytest.raises(tor.ZuLangsam):
        antwort = gaia_tap(troepfeln).execute_secure("login", "username=x&password=geheim")
        for _ in antwort if stelle == "Zeile" else [antwort.read()]:
            pass
    assert 0.8 < time.monotonic() - start < 5


def test_gaia_abgerissene_antwort_ist_ein_fehler(gaia_tap):
    import http.client

    def halb(h):
        kopf(h, Content_Length=100)
        h.wfile.write(b"x" * 50)
    with pytest.raises(http.client.IncompleteRead):
        gaia_tap(halb).execute_tapget("sync").read()


def test_astroquery_bekommt_seine_verbindungen_vom_tor():
    """Im eigenen Prozess und mit gesperrtem Netz, weil schon der Import von astroquery.gaia eine Verbindung aufbaut."""
    code = ("import socket, ssl\n"
            "def zu(*a, **k): raise OSError('kein Netz im Test')\n"
            "socket.create_connection = socket.getaddrinfo = zu\n"
            "from scanner.archiv import anmeldung, tor\n"
            "G = anmeldung._gaia_klasse()\n"
            "v = [t._TapPlus__getconnhandler()._TapConn__connectionHandler for t in (G, G._GaiaClass__gaiadata)]\n"
            "k = [x.get_connection(ishttps=False) for x in v]\n"
            "assert all(isinstance(x, tor.GaiaVerbindung) for x in v) and [x.host for x in k] == ['gea.esac.esa.int'] * 2\n"
            "assert all(x.port == 443 and x._context is tor.tls_regeln() and x.response_class is tor._GaiaAntwort for x in k)\n"
            "class Fremd: pass\n"
            "try: tor.pruefe_astroquery(Fremd())\n"
            "except tor.TorFehler: print('abgesichert')\n")
    lauf = subprocess.run([sys.executable, "-c", code], cwd=PROJEKT, capture_output=True, text=True, encoding="utf-8", errors="replace", check=False, timeout=120)
    assert lauf.returncode == 0 and lauf.stdout.strip().endswith("abgesichert"), lauf.stderr[-1500:]


# ---------------------------------------------------------------- Regeln
def test_verschluesselung_entspricht_der_empfehlung():
    regeln = tor.tls_regeln()
    assert regeln.minimum_version == ssl.TLSVersion.TLSv1_2 and regeln.verify_mode == ssl.CERT_REQUIRED and regeln.check_hostname
    assert all(v["aead"] and v["name"].startswith(("TLS_", "ECDHE-", "DHE-")) for v in regeln.get_ciphers())
    adapter = tor._Sitzung().get_adapter(ERLAUBT)
    assert adapter.poolmanager.connection_pool_kw["ssl_context"] is regeln
    assert adapter.proxy_manager_for("http://127.0.0.1:9").connection_pool_kw["ssl_context"] is regeln


def test_eingestellte_adressen_sind_erlaubt():
    for datei in (PROJEKT / "konfiguration").glob("*.toml"):
        for url in re.findall(r'^[^#]*"(https?://[^"]+)"', datei.read_text(encoding="utf-8"), re.M):
            tor._pruefe_ziel(url)


@pytest.mark.parametrize("datei", ["docs/sicherheitsarchitektur.md", "docs/security-architecture.md"])
def test_dokumentation_nennt_genau_die_erlaubten_server(datei):
    text = (PROJEKT / datei).read_text(encoding="utf-8")
    block = text[text.index("<!-- verbindungen -->"):text.index("<!-- /verbindungen -->")]
    assert set(re.findall(r"^\| `([^`]+)`", block, re.M)) == set(tor.ERLAUBT)
