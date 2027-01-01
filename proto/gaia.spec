import sys; from pathlib import Path; from PyInstaller.utils.hooks import collect_all, collect_data_files, copy_metadata
d, b, h = [("../konfiguration", "konfiguration"), ("../webapp/static", "webapp/static"), ("../webapp/frontend/src/tabellen", "webapp/frontend/src/tabellen"), ("../scanner/tabellen", "scanner/tabellen"), ("../VERSION", ".")], [], ["webapp.server", "scanner", "argus.anwenden"]
for p in ("galpy", "astroquery", "zero_point", "astropy", "astropy_iers_data", "astropy_healpix", "pyvo", "keyring"):
    try: x = collect_all(p); d += x[0]; b += x[1]; h += x[2]
    except Exception as e: print("PROTO", p, e)
for p in ("astropy", "astroquery", "pyvo", "keyring", "galpy", "scikit-learn"): d += copy_metadata(p)
import importlib.metadata as im
# galpys C-Teil liegt direkt in site-packages und wird von PyInstaller übersehen
b += [(str(f.locate()), ".") for f in im.distribution("galpy").files if f.parent == f.parent.parent and str(f).endswith((".dll", ".pyd", ".so", ".dylib"))]
if sys.platform != "win32":
    from pathlib import Path; q = Path(im.distribution("galpy").locate_file("galpy.libs"))
    if q.is_dir(): b += [(str(f), "galpy.libs") for f in q.iterdir()]
if sys.platform == "win32":
    E = Path(SPECPATH) / "blas_ersatz"; assert (E / "mkl_rt.3.dll").is_file(), "BLAS-Ersatz fehlt"     # lieber abbrechen als still ohne bauen
    b += [(str(f), "Library/bin") for f in E.glob("*.dll")]
a = Analysis(["start_app.py"], pathex=[".."], datas=d, binaries=b, hiddenimports=h, excludes=["pytest", "mypy", "ruff", "tkinter", "IPython", "torch", "mkl"])
exe = EXE(PYZ(a.pure), a.scripts, [], exclude_binaries=True, name="GaiaScanner", console=False, upx=False)
coll = COLLECT(exe, a.binaries, a.datas, name="GaiaScanner", upx=False)
if sys.platform == "darwin": app = BUNDLE(coll, name="Gaia Scanner.app", bundle_identifier="org.gaiascanner.prototyp")
