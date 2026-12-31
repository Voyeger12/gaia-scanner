"""Prüfsummen der Daten und Lockfile (scanner/herkunft.py)."""

import os
import re

from scanner import herkunft


def _konfig(tmp_path):
    ordner = tmp_path / "daten" / "katalog"
    (ordner / "nah").mkdir(parents=True)
    for nr, inhalt in enumerate((b"eins", b"zwei")):
        (ordner / "nah" / f"kachel_{nr:05d}.parquet").write_bytes(inhalt)
    (ordner.parent / "staubkarte.npz").write_bytes(b"staub")
    return {"galaxis": {"katalog_ordner": str(ordner), "schichten": [{"name": "nah"}]}}, ordner / "nah" / "kachel_00000.parquet"


def test_datenstand_haengt_nur_am_inhalt(tmp_path):
    konfig, kachel = _konfig(tmp_path)
    s = herkunft.daten_stand(konfig)
    assert s["dateien"] == 3 and s["beschaedigt"] == []
    os.utime(kachel, (1, 1))                                              # nur die Zeit geändert -> gleicher Stand
    assert herkunft.daten_stand(konfig)["stand"] == s["stand"]
    kachel.write_bytes(b"neu geladen")                                    # regulär ersetzt -> neuer Stand, kein Schaden
    neu = herkunft.daten_stand(konfig, alles_neu=True)
    assert neu["stand"] != s["stand"] and neu["beschaedigt"] == []


def test_stille_beschaedigung_faellt_auf(tmp_path):
    """Inhalt anders, aber Größe und Änderungszeit gleich: So sieht ein Festplattenfehler aus."""
    konfig, kachel = _konfig(tmp_path)
    herkunft.daten_stand(konfig)
    zeit = kachel.stat().st_mtime_ns
    kachel.write_bytes(b"eXns")
    os.utime(kachel, ns=(zeit, zeit))
    for _ in range(2):                                                    # auch beim zweiten Mal noch gemeldet
        assert herkunft.daten_stand(konfig, alles_neu=True)["beschaedigt"] == ["katalog/nah/kachel_00000.parquet"]


def test_herkunft_nennt_pakete_und_datenstand(tmp_path):
    konfig, _ = _konfig(tmp_path)
    h = herkunft.herkunft(konfig)
    (tmp_path / "anderer").mkdir()
    assert herkunft.herkunft(konfig, katalog_ordner=tmp_path / "anderer")["daten_stand"] != h["daten_stand"]
    assert "numpy" in h["pakete"] and re.fullmatch(r"[0-9a-f]{16}", h["daten_stand"]["sha256_kurz"])


def test_neue_nutzer_bekommen_die_geprueften_paketversionen():
    """Ohne -c holte der erste Start die jeweils neuesten Versionen, die niemand mit diesem Programm geprüft hat."""
    for name in ("start.bat", "start.sh"):
        text = (herkunft.PROJEKT / name).read_text(encoding="utf-8")
        assert "(3, 12)" in text and "-r requirements.txt -c requirements.lock" in text, name


def test_lockdatei_vollstaendig_und_ohne_pfade():
    """Jede direkte Abhängigkeit steht mit genauer Version drin, und kein Dateipfad (pip freeze schreibt welche hinein)."""
    text = (herkunft.PROJEKT / "requirements.lock").read_text(encoding="utf-8")
    zeilen = [z for z in text.splitlines() if z and not z.startswith("#")]
    assert all(re.fullmatch(r"[a-z0-9-]+==[A-Za-z0-9.+!]+", z) for z in zeilen)
    namen = {z.split("==")[0] for z in zeilen}
    direkt = {re.split(r"[\[<>=;\s]", z)[0].lower() for z in
              (herkunft.PROJEKT / "requirements.txt").read_text(encoding="utf-8").splitlines() if z and not z.startswith("#")}
    assert direkt - {"tomli"} <= namen                                    # tomli nur für Python < 3.11
