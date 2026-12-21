"""Prüfungen für Omega-XS (.venv-ki: python -m omega.xs_pruefung). Ohne echte Daten: Zufallseingaben in der Form der Belege.

Die Prüfungen sind Funktionen, damit tests/test_omega_xs.py sie aufrufen kann, wo PyTorch installiert ist.
"""

from __future__ import annotations

import json
import sys

import torch

from argus.netz import log_dichte
from omega.schnittstellen import Konfiguration, neutral
from omega.xs import Eingabe, OmegaXS, OperatorF, mische_schritte

KANAELE = ["abs_g", "bp_rp", "g_j", "g_h", "g_ks", "g_w1", "g_w2", "g_w3", "g_w4", "lg_ruwe", "lg_rauschen", "lg_tempo", "farbguete",
           "g_mag", "lg_schaerfe_g", "lg_schaerfe_parallaxe", "nachbar", "wise_versatz", "ausgedehnt", "wise_gruppe", "doppelbild", "schiefes_bild"]
BEWERTET = 13


def baue(cfg: Konfiguration, samen: int = 0) -> OmegaXS:
    torch.manual_seed(samen)
    return OmegaXS(cfg, KANAELE, BEWERTET, [0.0] * len(KANAELE), [1.0] * len(KANAELE)).eval()


def zufall(b: int = 64, samen: int = 1, mit_anfragen: bool = False) -> Eingabe:
    g = torch.Generator().manual_seed(samen)
    k = len(KANAELE)
    x = torch.randn(b, k, generator=g)
    da = torch.rand(b, k, generator=g) > 0.1
    zu = torch.zeros(b, k, dtype=torch.bool)
    zu[torch.arange(b), torch.randint(0, BEWERTET, (b,), generator=g)] = True
    lg = torch.where(torch.rand(b, k, generator=g) > 0.5, torch.randn(b, k, generator=g) - 1, torch.nan)
    nicht = (torch.rand(b, k, generator=g) > 0.7) if mit_anfragen else None
    return Eingabe(x, da, zu, lg, spektrum=torch.randn(b, 8, generator=g), spektrum_zu=torch.rand(b, generator=g) > 0.5,
                   bedingung=torch.randint(0, 2, (b,), generator=g), nicht_abgefragt=nicht)


def _gleich(a: torch.Tensor, b: torch.Tensor) -> bool:
    return a.shape == b.shape and bool(torch.equal(a, b))


@torch.no_grad()
def einfachste_form(m: OmegaXS, e: Eingabe) -> tuple[torch.Tensor, torch.Tensor, torch.Tensor]:
    """Der Kern ohne jeden optionalen Weg, unabhängig vom Code in OmegaXS.forward geschrieben."""
    z = m.plaetze[:m.cfg.layout.plaetze(False)].expand(e.x.shape[0], -1, -1)
    kontext = {"belege": m.encoder(e.x, e.da, e.zu, e.lg_fehler)}
    for _ in range(m.cfg.schritte):
        z = m.f(z, kontext, {})
        gewicht, mitte, breite = m.vorhersage(z, None)
    return gewicht, mitte, m._fehler(breite, e)


@torch.no_grad()
def pruefe_neutral() -> dict:
    m = baue(neutral())
    e = zufall()
    a = m(e)
    ref = einfachste_form(m, e)
    return {"neutral_bitgleich": all(_gleich(x, y) for x, y in zip((a.gewicht, a.mitte, a.breite), ref))}


@torch.no_grad()
def pruefe_geschlossene_tore() -> dict:
    """Ein Weg mit Gewicht null rechnet bitgleich wie ausgeschaltet."""
    aus = {}
    e = zufall()
    for weg, schalter in (("residuen", "residuen"), ("gedaechtnis", "gedaechtnis"), ("spektrum", "spektrum")):
        ohne = baue(neutral())
        mit = baue(neutral().mit(**{schalter: "an"}))
        mit.load_state_dict(ohne.state_dict())
        original = mit._gewichte

        def zu_null(z, r, wege, original=original, weg=weg):
            g, abschluss = original(z, r, wege)
            g[weg] = torch.zeros_like(g[weg])
            return g, abschluss
        mit._gewichte = zu_null  # type: ignore[method-assign]
        a, b = ohne(e), mit(e)
        aus[weg] = all(_gleich(x, y) for x, y in zip((a.gewicht, a.mitte, a.breite), (b.gewicht, b.mitte, b.breite)))
    return {"geschlossenes_tor_bitgleich": aus}


@torch.no_grad()
def pruefe_spur() -> dict:
    cfg = neutral().mit(residuen="an", gedaechtnis="an", koordination="gelernt", hypothesen="an")
    ohne, mit = baue(cfg), baue(cfg.mit(spur="an"))
    mit.load_state_dict(ohne.state_dict())
    e = zufall()
    a, b = ohne(e), mit(e)
    return {"spur_bitgleich": all(_gleich(x, y) for x, y in zip((a.gewicht, a.mitte, a.breite), (b.gewicht, b.mitte, b.breite))),
            "spur_eintraege": len(b.spur)}


@torch.no_grad()
def pruefe_anfragen() -> dict:
    m = baue(neutral().mit(anfragen="an", spur="an"))
    e = zufall(mit_anfragen=True)
    e.nicht_abgefragt = e.nicht_abgefragt | e.zu           # absichtlich: verdeckte Prüfmerkmale stehen als „anforderbar“ da
    a = m(e)
    nie_verdeckt = all(bool(((w >= 0) & e.zu.gather(1, w.clamp(min=0)[:, None])[:, 0]).sum() == 0) for w in a.angefragt)
    nur_verdeckt = Eingabe(e.x, e.da, e.zu, e.lg_fehler, nicht_abgefragt=e.zu.clone())
    b = m(nur_verdeckt)
    keine = all(bool((w == -1).all()) for w in b.angefragt)
    imaginiert_getrennt = any("imaginiert" in s for s in a.spur)
    return {"anfragen_nie_verdeckt": nie_verdeckt, "nur_verdeckte_ergibt_keine_anfrage": keine, "imaginiert_nur_in_der_spur": imaginiert_getrennt}


def pruefe_mischung() -> dict:
    g = torch.Generator().manual_seed(3)
    b, k, gl = 50, 13, 6
    schritte = [(torch.randn(b, k, gl, generator=g).log_softmax(-1), torch.randn(b, k, gl, generator=g), torch.randn(b, k, gl, generator=g) * 0.3)
                for _ in range(3)]
    p = torch.rand(b, 3, generator=g)
    rest, anteile = torch.ones(b), []
    for t in range(3):
        q = p[:, t] if t < 2 else torch.ones(b)
        anteile.append(rest * q)
        rest = rest * (1 - q)
    w, mi, br = mische_schritte(schritte, anteile)
    normiert = bool(torch.allclose(torch.logsumexp(w, -1), torch.zeros(b, k), atol=1e-5))
    x = torch.randn(b, k, generator=g)
    dichte = log_dichte(x, w, mi, br).exp()
    erwartet = sum(a[:, None] * log_dichte(x, *s).exp() for a, s in zip(anteile, schritte))
    gemischt_richtig = bool(torch.allclose(dichte, erwartet, rtol=1e-4, atol=1e-6))
    eins = [torch.zeros(b), torch.ones(b), torch.zeros(b)]
    w1, m1, b1 = mische_schritte(schritte, eins)
    einzeln = bool(torch.allclose(log_dichte(x, w1, m1, b1), log_dichte(x, *schritte[1]), atol=1e-5))
    try:
        mische_schritte(schritte, [torch.full((b,), 0.2)] * 3)
        fehlerhaft_erkannt = False
    except ValueError:
        fehlerhaft_erkannt = True
    m = baue(neutral().mit(koordination="gelernt"))
    a = m(zufall())
    modell_normiert = bool(torch.allclose(torch.logsumexp(a.gewicht, -1), torch.zeros_like(a.gewicht[..., 0]), atol=1e-5))
    return {"mischung_normiert": normiert, "mischung_gleich_summe_der_dichten": gemischt_richtig, "ganzer_anteil_gleich_einzelschritt": einzeln,
            "falsche_anteile_abgewiesen": fehlerhaft_erkannt, "modell_gelernt_normiert": modell_normiert}


def pruefe_fluss() -> dict:
    """Informationsfluss (Eingriff an einem sichtbaren Beleg ändert die Vorhersage) und Gradientenfluss je Modul, wenn alle Wege an
    sind. Ausgenommen sind nicht trainierbare Teile (Gedächtnis-Puffer) und Wege, die in dieser Stellung nicht aktiv sind."""
    cfg = neutral().mit(residuen="an", physik="an", beobachtungsmodell="an", gedaechtnis="an", hypothesen="an", spektrum="an",
                        latent="an", anfragen="an", koordination="gelernt")
    m = baue(cfg).train()
    # Ein leeres Gedächtnis (Nullen) liefert keine Information und darum keinen Gradienten: vorher versioniert füllen
    m.setze_gedaechtnis(torch.randn(m.gedaechtnis.shape, generator=torch.Generator().manual_seed(5)), "pruefung")
    e = zufall(mit_anfragen=True)
    with torch.no_grad():
        a = m(e)
        x2 = e.x.clone()
        assert e.nicht_abgefragt is not None
        sichtbar = e.da & ~e.zu & ~e.nicht_abgefragt
        i = int(sichtbar[0].nonzero()[0])
        x2[0, i] += 1.0
        b = m(Eingabe(x2, e.da, e.zu, e.lg_fehler, e.spektrum, e.spektrum_zu, e.bedingung, e.nicht_abgefragt))
    fluss = bool((a.mitte[0] != b.mitte[0]).any()) and bool(torch.equal(a.mitte[1:], b.mitte[1:]))
    a = m(e)
    ziel = e.zu & e.da
    verlust = -(log_dichte(e.x[:, :BEWERTET], a.gewicht, a.mitte, a.breite) * ziel[:, :BEWERTET]).sum() / ziel.sum()
    verlust = verlust + torch.nn.functional.cross_entropy(a.hypothesen, torch.randint(0, 4, (e.x.shape[0],)))
    assert a.latent is not None and a.abschluss is not None
    verlust = verlust + (a.latent[0] - a.latent[1]).pow(2).mean() + 0.01 * a.abschluss.mean()
    verlust.backward()
    ohne_gradient = sorted({n.split(".")[0] + "." + n.split(".")[1] if n.startswith("f.pfade") else n.split(".")[0]
                            for n, p in m.named_parameters() if p.requires_grad and (p.grad is None or not torch.isfinite(p.grad).all()
                                                                                       or p.grad.abs().sum() == 0)})
    return {"informationsfluss": fluss, "module_ohne_gradient": ohne_gradient, "wege_im_operator": list(OperatorF.WEGE)}


@torch.no_grad()
def pruefe_nicht_abgefragt_unsichtbar() -> dict:
    """Regression (Fehler bis 21.12.2026): Werte noch nicht abgefragter Kanäle dürfen nichts verändern, bevor sie abgefragt
    sind: weder über die Belege noch über den Physik-Pfad (G). Nie abgefragte Kanäle verändern gar nichts."""
    i_g = KANAELE.index("g_mag")
    cfg = neutral().mit(anfragen="an", physik="an", residuen="an", spur="an")
    # doppelte Genauigkeit: in float32 ändert sich die Kodierung eines Kanals um eine Rundungsstelle (6e-8), wenn sich ANDERE
    # Einträge desselben Stapeltensors ändern (Matrixprodukt auf der CPU). Das ist kein Informationsfluss; in float64 bleibt es
    # unter 1e-10, ein echtes Leck (Störung +5) läge viele Größenordnungen darüber.
    m = baue(cfg).double()
    e = zufall(mit_anfragen=True)
    e = Eingabe(*(t.double() if isinstance(t, torch.Tensor) and t.is_floating_point() else t for t in (e.x, e.da, e.zu, e.lg_fehler, e.spektrum,
                                                                                                        e.spektrum_zu, e.bedingung, e.nicht_abgefragt, e.roh_g)))
    assert e.nicht_abgefragt is not None and e.spektrum is not None
    e.nicht_abgefragt[:, i_g] = True                      # G steht überall als „noch nicht abgefragt“ da
    e.da[:, i_g] = True
    e.roh_g = e.x[:, i_g].clone()
    roh_g = e.roh_g

    def gestoert(maske: torch.Tensor) -> Eingabe:
        x = torch.where(maske, e.x + 5.0, e.x)
        return Eingabe(x, e.da, e.zu, e.lg_fehler, e.spektrum, e.spektrum_zu, e.bedingung, e.nicht_abgefragt,
                       torch.where(maske[:, i_g], roh_g + 5.0, roh_g))
    nicht = e.nicht_abgefragt & e.da & ~e.zu
    a, b = m(e, schritte=1), m(gestoert(nicht), schritte=1)
    def nah(u: torch.Tensor, w: torch.Tensor) -> bool:
        return u.shape == w.shape and float((u - w).abs().max()) < 1e-10
    erster_schritt = all(nah(u, w) for u, w in zip(a.schritte[0], b.schritte[0]))
    a, b0 = m(e, schritte=3), None
    gefragt = torch.zeros_like(nicht)
    for w in a.angefragt:
        ok = w >= 0
        gefragt[ok, w[ok]] = True
    b0 = m(gestoert(nicht & ~gefragt), schritte=3)
    nie_gefragt = all(nah(u, w) for s, r in zip(a.schritte, b0.schritte) for u, w in zip(s, r))
    # Ein Kanal, der als „nicht abgefragt“ markiert, aber gar nicht gemessen ist, darf nie angefordert werden
    e2 = zufall(mit_anfragen=True)
    assert e2.spektrum is not None
    e2 = Eingabe(e2.x.double(), e2.da, e2.zu, e2.lg_fehler.double(), e2.spektrum.double(), e2.spektrum_zu, e2.bedingung, torch.ones_like(e2.da))
    a2 = m(e2, schritte=3)
    nie_ungemessen = all(bool((~e2.da.gather(1, w.clamp(min=0)[:, None])[:, 0] & (w >= 0)).sum() == 0) for w in a2.angefragt)
    bilder = [s for s in a2.spur if "imaginiert" in s]
    bild_nur_bewertet = bool(bilder) and all("kanal" in s and bool(torch.isnan(s["imaginiert"][(s["kanal"] < 0) | (s["kanal"] >= BEWERTET)]).all())
                                             for s in bilder)
    return {"nicht_abgefragt_unsichtbar_im_ersten_schritt": erster_schritt, "nie_abgefragt_aendert_nichts": nie_gefragt,
            "nie_ungemessenes_angefordert": nie_ungemessen, "imaginiert_nur_fuer_bewertete": bild_nur_bewertet}


def alle() -> dict:
    erg: dict = {}
    for f in (pruefe_neutral, pruefe_geschlossene_tore, pruefe_spur, pruefe_anfragen, pruefe_mischung, pruefe_fluss,
              pruefe_nicht_abgefragt_unsichtbar):
        erg |= f()
    return erg


if __name__ == "__main__":
    ergebnis = alle()
    print(json.dumps(ergebnis, indent=1, ensure_ascii=False))
    schlecht = [k for k, v in ergebnis.items() if v is False or (isinstance(v, dict) and not all(v.values()))]
    sys.exit(1 if schlecht else 0)
