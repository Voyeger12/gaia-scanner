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


def fuelle(m: OmegaXS, samen: int = 5) -> OmegaXS:
    """Gedächtnis versioniert mit zufälligen Belegen füllen (eingeschaltet und leer ist ein Fehler)."""
    g = torch.Generator().manual_seed(samen)
    e, k = m.gedaechtnis_x.shape
    m.setze_gedaechtnis(torch.randn(e, k, generator=g), torch.rand(e, k, generator=g) > 0.1,
                        torch.where(torch.rand(e, k, generator=g) > 0.5, torch.randn(e, k, generator=g) - 1, torch.nan), f"pruefung-{samen}")
    return m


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
        fuelle(mit)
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
    ohne, mit = fuelle(baue(cfg)), baue(cfg.mit(spur="an"))
    mit.load_state_dict(ohne.state_dict())
    mit.gedaechtnis_version = ohne.gedaechtnis_version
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
    fuelle(m)
    e = zufall(mit_anfragen=True)
    assert e.nicht_abgefragt is not None
    e.nicht_abgefragt[-1] = False          # ein Stern ohne Anforderbares: auch der Baustein „keine Anfrage“ muss Gradient bekommen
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


def _doppelt(e: Eingabe) -> Eingabe:
    return Eingabe(*(w.double() if isinstance(w, torch.Tensor) and w.is_floating_point() else w for w in
                     (e.x, e.da, e.zu, e.lg_fehler, e.spektrum, e.spektrum_zu, e.bedingung, e.nicht_abgefragt, e.roh_g)))


def _gefragt(angefragt: list[torch.Tensor], form: torch.Size) -> torch.Tensor:
    g = torch.zeros(form, dtype=torch.bool)
    for w in angefragt:
        ok = w >= 0
        g[ok, w[ok]] = True
    return g


def pruefe_fundament() -> dict:
    """Regressionen der Fundament-Korrekturen vom 21.12.2026 (jede schlägt mit dem Stand 082477c fehl)."""
    erg: dict = {}
    # 1. Angefordertes bleibt Beleg: auch mit geschlossenem Anfrageweg wirkt ein in Schritt 1 angeforderter Wert später noch
    m = baue(neutral().mit(anfragen="an", spur="an")).double()
    original = m._gewichte

    def ohne_anfrageweg(z, r, wege, original=original):
        g, abschluss = original(z, r, wege)
        if "anfragen" in g:
            g["anfragen"] = torch.zeros_like(g["anfragen"])
        return g, abschluss
    m._gewichte = ohne_anfrageweg  # type: ignore[method-assign]
    e = _doppelt(zufall(mit_anfragen=True))
    with torch.no_grad():
        a = m(e, schritte=4)
        erste = a.angefragt[0]
        ok = erste >= 0
        x2 = e.x.clone()
        x2[ok, erste[ok]] += 3.0
        b = m(Eingabe(x2, e.da, e.zu, e.lg_fehler, e.spektrum, e.spektrum_zu, e.bedingung, e.nicht_abgefragt), schritte=4)
    sichtbar = [s["sichtbar"] for s in a.spur if "sichtbar" in s]
    erg["angefragtes_bleibt_sichtbar"] = all(bool((sichtbar[t][ok, erste[ok]]).all()) for t in range(1, len(sichtbar)))
    erg["angefragtes_wirkt_ohne_anfrageweg"] = bool(((a.schritte[-1][1] - b.schritte[-1][1]).abs().amax((1, 2))[ok] > 1e-6).all())
    # 2. Straight-Through: der Gradient der Anfrage hängt nicht von nie gewählten Werten ab
    m = baue(neutral().mit(anfragen="an", residuen="an")).double()
    e = _doppelt(zufall(mit_anfragen=True))
    with torch.no_grad():
        nie = (e.nicht_abgefragt & e.da & ~e.zu) & ~_gefragt(m(e, schritte=3).angefragt, e.x.shape)

    def gradient(x: torch.Tensor) -> torch.Tensor:
        m.zero_grad(set_to_none=True)
        aus = m(Eingabe(x, e.da, e.zu, e.lg_fehler, e.spektrum, e.spektrum_zu, e.bedingung, e.nicht_abgefragt), schritte=3)
        aus.mitte.sum().backward()
        assert m.anfrage.weight.grad is not None
        return m.anfrage.weight.grad.clone()
    g1, g2 = gradient(e.x), gradient(torch.where(nie, e.x + 5.0, e.x))
    erg["anfragegradient_ohne_nicht_gewaehlte_werte"] = float((g1 - g2).abs().max()) < 1e-10 and float(g1.abs().max()) > 0
    # 3. Gedächtnis: gespeichert als Belege, kodiert mit dem aktuellen Encoder; leer und eingeschaltet ist ein Fehler
    m = fuelle(baue(neutral().mit(gedaechtnis="an")))
    with torch.no_grad():
        vorher = m.gedaechtnis_bausteine().clone()
        m.encoder.wert[0].weight.mul_(1.5)
        nachher = m.gedaechtnis_bausteine()
        erwartet = m.encoder(m.gedaechtnis_x, m.gedaechtnis_da, torch.zeros_like(m.gedaechtnis_da), m.gedaechtnis_lg).mean(1)
    erg["gedaechtnis_mit_aktuellem_encoder"] = bool(torch.equal(nachher, erwartet)) and not bool(torch.equal(vorher, nachher))
    try:
        baue(neutral().mit(gedaechtnis="an"))(zufall())
        erg["leeres_gedaechtnis_abgewiesen"] = False
    except RuntimeError:
        erg["leeres_gedaechtnis_abgewiesen"] = True
    # 4. Physik-Pfad: abs_g = G − µ exakt (kein freier Rest), µ nur bei sichtbarem G
    mitte_n, breite_n = [0.3 * i for i in range(len(KANAELE))], [1.0 + 0.1 * i for i in range(len(KANAELE))]
    torch.manual_seed(0)
    m = OmegaXS(neutral().mit(physik="an"), KANAELE, BEWERTET, mitte_n, breite_n).eval().double()
    e = _doppelt(zufall())
    i_a, i_g = KANAELE.index("abs_g"), KANAELE.index("g_mag")
    e.zu[:, i_a] = True
    e.da[: len(e.da) // 2, i_g] = False                   # halb ohne G
    e.roh_g = e.x[:, i_g] * breite_n[i_g] + mitte_n[i_g]
    with torch.no_grad():
        a = m(e)
    g_da = e.da[:, i_g]
    abs_g = (a.gewicht[:, i_a].exp() * a.mitte[:, i_a]).sum(-1) * breite_n[i_a] + mitte_n[i_a]
    assert a.entfernungsmodul is not None
    # die Vorhersage rechnet ihren Ausgang in float32 (wie Argus 1.0): Vergleich auf float32-Genauigkeit
    erg["abs_g_gleich_g_minus_mu"] = bool(torch.allclose(abs_g[g_da].double(), (e.roh_g[g_da] - a.entfernungsmodul[g_da]).double(), atol=1e-4))
    erg["mu_nur_mit_g"] = bool(torch.isnan(a.entfernungsmodul[~g_da]).all() and torch.isfinite(a.entfernungsmodul[g_da]).all())
    erg["kein_eigener_mu_kopf"] = not hasattr(m, "mu")
    # 5. Nach dem letzten Schritt wird nichts mehr für einen nächsten Schritt gerechnet
    m = fuelle(baue(neutral().mit(anfragen="an", residuen="an", koordination="gelernt", gedaechtnis="an")))
    zaehler = {"anfrage": 0, "residuum": 0, "koordinator": 0}
    for name in zaehler:
        getattr(m, name).register_forward_hook(lambda *_, n=name: zaehler.__setitem__(n, zaehler[n] + 1))
    with torch.no_grad():
        m(zufall(mit_anfragen=True), schritte=4)
    erg["nach_dem_letzten_schritt_nichts"] = zaehler == {"anfrage": 3, "residuum": 3, "koordinator": 4}
    # 6. Abschluss aus dem Zustand nach dem Schritt: schon der erste Anteil hängt vom Stern ab
    m = baue(neutral().mit(koordination="gelernt"))
    with torch.no_grad():
        a = m(zufall(), schritte=2)
    assert a.abschluss is not None
    # Spannweite statt Streuung: im alten Stand war die Spannweite exakt 0, die Streuung wegen Rundung 1e-7
    erg["abschluss_haengt_vom_stern_ab"] = float(a.abschluss.max() - a.abschluss.min()) > 1e-4
    return {"fundament": erg}


def pruefe_aktualisierung() -> dict:
    """Jede Zustandsaktualisierung von F: Eigenschaft, die sie mathematisch zusagt, und Gradient für jedes Modul (alle Wege an)."""
    erg: dict = {}
    g = torch.Generator().manual_seed(8)
    for art in OperatorF.AKTUALISIERUNGEN:
        f = OperatorF(32, 4, 13, "attention", art).eval()
        with torch.no_grad():
            f.mlp[2].weight.normal_(0, 0.5, generator=g)        # große Änderungen, damit die Zusagen wirklich gefordert sind
            z = torch.randn(16, 13, 32, generator=g) * 3
            neu = f(z, {"belege": torch.randn(16, 22, 32, generator=g)}, {})
        if art == "postnorm":
            zusage = bool(torch.allclose(neu.norm(dim=-1), torch.full((16, 13), 32 ** 0.5), rtol=1e-3))
        elif art == "gru":     # konvexe Mischung aus z und einem Kandidaten in [−1, 1]
            zusage = bool((neu.abs() <= torch.maximum(z.abs(), torch.ones_like(z)) + 1e-5).all())
        elif art == "interpolation":
            # je Koordinate zwischen z und einem normierten Vorschlag v (‖v‖ = √D): ‖z'‖ ≤ √(‖z‖² + D)
            zusage = bool((neu.norm(dim=-1) <= (z.norm(dim=-1) ** 2 + 32).sqrt() + 1e-4).all())
        else:
            zusage = True          # additiv sagt keine Begrenzung zu (Referenz)
        cfg = neutral().mit(residuen="an", physik="an", beobachtungsmodell="an", gedaechtnis="an", hypothesen="an", spektrum="an",
                            latent="an", anfragen="an", koordination="gelernt", aktualisierung=art)
        m = fuelle(baue(cfg).train())
        e = zufall(mit_anfragen=True)
        assert e.nicht_abgefragt is not None
        e.nicht_abgefragt[-1] = False
        a = m(e)
        ziel = e.zu & e.da
        verlust = -(log_dichte(e.x[:, :BEWERTET], a.gewicht, a.mitte, a.breite) * ziel[:, :BEWERTET]).sum() / ziel.sum()
        assert a.hypothesen is not None and a.latent is not None and a.abschluss is not None
        verlust = verlust + a.hypothesen.logsumexp(-1).mean() + (a.latent[0] - a.latent[1]).pow(2).mean() + 0.01 * a.abschluss.mean()
        verlust.backward()
        ohne = sorted({n for n, p_ in m.named_parameters() if p_.requires_grad and (p_.grad is None or p_.grad.abs().sum() == 0
                                                                                   or not torch.isfinite(p_.grad).all())})
        # alpha gehört nur zu additiv und postnorm; bei gru und interpolation ist es ungenutzt und darf keinen Gradienten haben
        ohne = [n for n in ohne if not (n == "f.alpha" and art in ("gru", "interpolation"))]
        erg[art] = {"zusage": zusage, "endlich": bool(torch.isfinite(a.mitte).all()), "module_ohne_gradient": ohne}
    return {"aktualisierung": erg}


def pruefe_residuen_stabil() -> dict:
    """Stabilisierungen der Residuen-Rückkopplung halten, was sie zusagen; zu Beginn rechnen gewicht und unterbrochen wie die
    Referenz (vorwärts bitgleich), begrenzt nur dort anders, wo |r| groß ist."""
    erg: dict = {}
    cfg = neutral().mit(residuen="an")
    e = zufall()
    e.x = e.x * 10.0                    # große Abweichungen, damit die Begrenzung wirklich gefordert ist
    torch.manual_seed(0)
    ref = baue(cfg)
    eingaben: dict[str, list[torch.Tensor]] = {}
    for stabil in ("keine", "gewicht", "begrenzt", "unterbrochen"):
        m = baue(cfg.mit(residuen_stabil=stabil))
        m.load_state_dict(ref.state_dict(), strict=False)
        eingaben[stabil] = []
        haken = m.residuum.register_forward_hook(lambda _m, inp, _o, s=stabil: eingaben[s].append(inp[0][..., 0].detach()))
        with torch.no_grad():
            a = m(e)
        haken.remove()
        erg[stabil] = a
    gleich = lambda u, w: all(_gleich(x, y) for x, y in zip((u.gewicht, u.mitte, u.breite), (w.gewicht, w.mitte, w.breite)))  # noqa: E731
    r_ref = torch.cat(eingaben["keine"])
    r_beg = torch.cat(eingaben["begrenzt"])
    # Für begrenzt: Residuen des eigenen Laufs (erster Schritt gleich, danach eigene Vorhersage)
    aus: dict[str, bool | float] = {"gewicht_zu_beginn_wie_referenz": gleich(erg["gewicht"], erg["keine"]),
           "unterbrochen_vorwaerts_wie_referenz": gleich(erg["unterbrochen"], erg["keine"]),
           "begrenzt_unter_3": bool((r_beg.abs() < 3.0 + 1e-6).all()),
           "begrenzt_greift_bei_grossen_residuen": bool((r_ref.abs() > 3).any()) and not gleich(erg["begrenzt"], erg["keine"])}
    # Unterbrochen: kein Gradient von der Rückkopplung in die Vorhersage. Prüfgröße: Verlust nur aus den Residuen-Bausteinen
    for stabil in ("keine", "unterbrochen"):
        m = baue(cfg.mit(residuen_stabil=stabil))
        m.load_state_dict(ref.state_dict(), strict=False)
        tok, _ = m._residuen(e, m.vorhersage(m.f(m.plaetze[:13].expand(len(e.x), -1, -1), {"belege": m.encoder(e.x, e.da, e.zu, e.lg_fehler)}, {}), None))
        tok.pow(2).sum().backward()
        g = m.vorhersage.aus.weight.grad
        aus[f"{stabil}_gradient_in_die_vorhersage"] = 0.0 if g is None else float(g.abs().sum())
    aus["unterbrochen_ohne_gradient_in_die_vorhersage"] = aus.pop("unterbrochen_gradient_in_die_vorhersage") == 0.0
    aus["referenz_mit_gradient_in_die_vorhersage"] = aus.pop("keine_gradient_in_die_vorhersage") > 0
    return {"residuen_stabil": aus}


def pruefe_stapelgroesse() -> dict:
    """Die Stapelgröße ändert keine Kennzahl (Schutzregel 21.12.2026): stapelweise Vorwärtsrechnung und gestapelte
    Gradientenmessung gleich einem einzigen Stapel, in doppelter Genauigkeit."""
    from omega import gpu_schutz as S
    from omega.xs_vertiefung import z_gradienten
    cfg = neutral().mit(residuen="an", physik="an", beobachtungsmodell="an", gedaechtnis="an", hypothesen="an", spektrum="an",
                        latent="an", koordination="gelernt")
    m = fuelle(baue(cfg)).double()
    e = _doppelt(zufall(64))
    with torch.no_grad():
        ganz = m(e, schritte=6)
    teile = S.stapelweise(m, e, 6, 16)
    gleich_vorwaerts = all(float((x - y).abs().max()) < 1e-10 for x, y in
                           [(ganz.gewicht, teile.gewicht), (ganz.mitte, teile.mitte), (ganz.breite, teile.breite),
                            (ganz.abschluss, teile.abschluss), (ganz.hypothesen, teile.hypothesen)])
    ziel, maske = e.x[:, :BEWERTET], (e.zu & e.da)[:, :BEWERTET]
    g_ganz = z_gradienten(m, e, ziel, maske, 6, 64)
    g_teile = z_gradienten(m, e, ziel, maske, 6, 16)
    gleich_gradient = all(abs(a - b) <= 1e-9 * max(abs(a), 1e-30) for a, b in zip(g_ganz, g_teile))
    return {"stapelgroesse": {"vorwaerts_gleich": gleich_vorwaerts, "gradient_gleich": gleich_gradient,
                              "graph_freigegeben": m.diagnose_zustaende is None and all(p_.grad is None for p_ in m.parameters())}}


def alle() -> dict:
    erg: dict = {}
    for f in (pruefe_neutral, pruefe_geschlossene_tore, pruefe_spur, pruefe_anfragen, pruefe_mischung, pruefe_fluss,
              pruefe_nicht_abgefragt_unsichtbar, pruefe_fundament, pruefe_aktualisierung, pruefe_residuen_stabil,
              pruefe_stapelgroesse):
        erg |= f()
    return erg


if __name__ == "__main__":
    ergebnis = alle()
    print(json.dumps(ergebnis, indent=1, ensure_ascii=False))
    schlecht = [k for k, v in ergebnis.items() if v is False or (isinstance(v, dict) and not all(v.values()))]
    sys.exit(1 if schlecht else 0)
