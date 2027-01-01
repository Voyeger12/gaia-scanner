import sys; from PyInstaller.utils.hooks import collect_all, collect_data_files, copy_metadata
d, b, h = [("../konfiguration", "konfiguration"), ("../webapp/static", "webapp/static"), ("../webapp/frontend/src/tabellen", "webapp/frontend/src/tabellen"), ("../scanner/tabellen", "scanner/tabellen"), ("../VERSION", ".")], [], ["webapp.server", "scanner", "argus.anwenden"]
for p in ("galpy", "astroquery", "zero_point", "astropy", "astropy_iers_data", "astropy_healpix", "pyvo", "keyring"):
    try: x = collect_all(p); d += x[0]; b += x[1]; h += x[2]
    except Exception as e: print("PROTO", p, e)
for p in ("astropy", "astroquery", "pyvo", "keyring", "galpy", "scikit-learn"): d += copy_metadata(p)
if sys.platform == "win32":
    from pathlib import Path; q = Path(sys.prefix) / "Library" / "bin"
    b += [(str(f), "Library/bin") for f in q.glob("*.dll") if f.name.startswith(("mkl_rt", "mkl_core", "mkl_def", "mkl_avx2", "mkl_sequential", "mkl_intel_thread", "mkl_mc3", "libiomp5md"))]
a = Analysis(["start_app.py"], pathex=[".."], datas=d, binaries=b, hiddenimports=h, excludes=["pytest", "mypy", "ruff", "tkinter", "IPython", "torch"])
exe = EXE(PYZ(a.pure), a.scripts, [], exclude_binaries=True, name="GaiaScanner", console=False, upx=False)
coll = COLLECT(exe, a.binaries, a.datas, name="GaiaScanner", upx=False)
if sys.platform == "darwin": app = BUNDLE(coll, name="Gaia Scanner.app", bundle_identifier="org.gaiascanner.prototyp")
