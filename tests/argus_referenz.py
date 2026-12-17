"""Erzeugt tests/argus_referenz.npz: ein winziges zufälliges Netz, Eingaben und die Antwort von PyTorch (.venv-ki: python -m tests.argus_referenz).

Die App rechnet Argus ohne PyTorch (argus/anwenden.py). Der Vergleich mit dieser Datei läuft überall, auch wo PyTorch fehlt.
"""

from pathlib import Path

ZIEL = Path(__file__).with_name("argus_referenz.npz")
MERKMALE, BEWERTET, BREITE, SCHICHTEN, BUENDELN = 22, 13, 16, 2, 3


def main() -> None:
    import numpy as np
    import torch

    from argus.netz import ArgusNetz, auffaelligkeit, quantil
    torch.manual_seed(5)
    torch.set_default_dtype(torch.float64)
    netz = ArgusNetz(MERKMALE, BEWERTET, BREITE, SCHICHTEN, BUENDELN).eval()
    with torch.no_grad():                                    # frisch angelegt sind viele Gewichte fast 0; so wirkt jede Rechenstufe mit
        for p in netz.parameters():
            p.add_(0.3 * torch.randn_like(p))
    x = 1.5 * torch.randn(12, MERKMALE)
    da, zu = torch.rand(12, MERKMALE) > 0.2, torch.zeros(12, MERKMALE, dtype=torch.bool)
    zu[torch.arange(12), torch.arange(12)] = True
    zu[3, 7:9] = True
    fehler = torch.where(torch.rand(12, MERKMALE) > 0.5, 0.2, 0.0)
    x = torch.where(da, x, 0.0).float().double()             # wie in der App: Eingaben in 32 Bit
    alt, torch.Tensor.float = torch.Tensor.float, lambda t: t.double()
    try:
        with torch.no_grad():
            gewicht, mitte, breite = netz(x, da, zu, fehler)
            stark, halb = auffaelligkeit(x[:, :BEWERTET], gewicht, mitte, breite), quantil(0.5, gewicht, mitte, breite)
    finally:
        torch.Tensor.float = alt
    np.savez_compressed(ZIEL, x=x, da=da, zu=zu, fehler=fehler, gewicht=gewicht, mitte=mitte, breite=breite, stark=stark, halb=halb,
                        **{f"netz/{k}": v.numpy() for k, v in netz.state_dict().items()})
    print(ZIEL.name, ZIEL.stat().st_size, "Byte")


if __name__ == "__main__":
    main()
