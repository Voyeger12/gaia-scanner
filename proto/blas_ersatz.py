"""Ersetzt Intels mkl_rt.3.dll durch eine reine Weiterleitung an SciPys quelloffenes OpenBLAS (nur die Funktionen, die galpys GSL braucht)."""
import importlib.metadata as im, shutil, struct, subprocess, sys; from pathlib import Path
L = Path(im.distribution("galpy").locate_file("")); Z = Path("blas_ersatz"); Z.mkdir(exist_ok=True)
def namen(p):
    b = p.read_bytes(); pe = struct.unpack_from("<I", b, 60)[0]; n, o = struct.unpack_from("<H", b, pe + 6)[0], struct.unpack_from("<H", b, pe + 20)[0]; r = struct.unpack_from("<I", b, pe + 24 + 112)[0]; se = [struct.unpack_from("<8sIIII", b, pe + 24 + o + 40 * i) for i in range(n)]
    f = lambda a: next(a - s[2] + s[4] for s in se if s[2] <= a < s[2] + max(s[1], s[3])); q = f(r); nn, an = struct.unpack_from("<I", b, q + 24)[0], struct.unpack_from("<I", b, q + 32)[0]
    return [b[(a := f(struct.unpack_from("<I", b, f(an) + 4 * i)[0])):b.index(0, a)].decode() for i in range(nn)]
c = namen(next(L.glob("libcblas-*.dll"))); q = next((L / "scipy.libs").glob("libscipy_openblas-*.dll")); da = set(namen(q)); shutil.copy2(q, Z / "gsopenblas.dll")
(Z / "m.def").write_text("LIBRARY mkl_rt.3\nEXPORTS\n" + "".join(f"  {n}=gsopenblas.scipy_{n}\n" for n in c if "scipy_" + n in da))
r = subprocess.run(["link", "/NOLOGO", "/DLL", "/NOENTRY", "/MACHINE:X64", f"/DEF:{Z / 'm.def'}", f"/OUT:{Z / 'mkl_rt.3.dll'}"], capture_output=True, text=True); print("MESSUNG BLAS-Ersatz:", r.returncode, (Z / "mkl_rt.3.dll").exists(), r.stdout[-200:].strip().replace("\n", " "))
