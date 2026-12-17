"""Aufwandssteckbrief (Forschungsplan 10.9): jeder Lauf schreibt ihn selbst.

Gemessen: Zeit (Uhr und Prozessor), höchster Arbeitsspeicher des Prozesses, höchster Grafikspeicher (wenn PyTorch eine Karte
benutzt). Vom Lauf gemeldet: gesehene Sterne, Epochen, Einstellversuche, Parameter, gezählte Rechenschritte, Inferenzzeit je
1 000 Sterne. Was ein Lauf nicht meldet, steht als null im Steckbrief, nicht als 0.
"""

from __future__ import annotations

import json
import os
import platform
import sys
import time
from pathlib import Path

FELDER = ("gesehene_sterne", "epochen", "einstellversuche", "parameter", "rechenschritte", "inferenz_s_je_1000_karte", "inferenz_s_je_1000_prozessor")


def hoechster_arbeitsspeicher_mb() -> float | None:
    """Höchster Arbeitsspeicher dieses Prozesses seit dem Start (Windows: PeakWorkingSetSize, sonst ru_maxrss)."""
    if sys.platform == "win32":
        import ctypes
        from ctypes import wintypes

        class Zaehler(ctypes.Structure):
            _fields_ = [("cb", wintypes.DWORD), ("PageFaultCount", wintypes.DWORD), ("PeakWorkingSetSize", ctypes.c_size_t),
                        ("WorkingSetSize", ctypes.c_size_t), ("QuotaPeakPagedPoolUsage", ctypes.c_size_t), ("QuotaPagedPoolUsage", ctypes.c_size_t),
                        ("QuotaPeakNonPagedPoolUsage", ctypes.c_size_t), ("QuotaNonPagedPoolUsage", ctypes.c_size_t),
                        ("PagefileUsage", ctypes.c_size_t), ("PeakPagefileUsage", ctypes.c_size_t)]
        z = Zaehler()
        z.cb = ctypes.sizeof(z)
        psapi = ctypes.WinDLL("psapi")
        kernel = ctypes.WinDLL("kernel32")
        kernel.GetCurrentProcess.restype = wintypes.HANDLE
        psapi.GetProcessMemoryInfo.argtypes = [wintypes.HANDLE, ctypes.POINTER(Zaehler), wintypes.DWORD]
        psapi.GetProcessMemoryInfo.restype = wintypes.BOOL
        if not psapi.GetProcessMemoryInfo(kernel.GetCurrentProcess(), ctypes.byref(z), z.cb):
            return None
        return z.PeakWorkingSetSize / 2 ** 20
    import resource
    kb = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
    return kb / 1024 if sys.platform != "darwin" else kb / 2 ** 20


def _grafik_mb() -> float | None:
    torch = sys.modules.get("torch")
    if torch is None or not torch.cuda.is_available() or not torch.cuda.is_initialized():
        return None
    return max(torch.cuda.max_memory_allocated(i) for i in range(torch.cuda.device_count())) / 2 ** 20


class Steckbrief:
    """with Steckbrief("e1_kette", ordner) as s: ...; s.melde(gesehene_sterne=...)  -> ordner/aufwand_e1_kette.json"""

    def __init__(self, name: str, ordner: Path):
        self.name, self.ordner = name, Path(ordner)
        self.werte: dict[str, float | int | None] = dict.fromkeys(FELDER)

    def melde(self, **werte: float | int) -> None:
        falsch = set(werte) - set(FELDER)
        if falsch:
            raise KeyError(f"Unbekannte Felder im Steckbrief: {sorted(falsch)}")
        self.werte.update(werte)

    def __enter__(self) -> Steckbrief:
        self._uhr, self._cpu = time.perf_counter(), time.process_time()
        return self

    def __exit__(self, art, fehler, spur) -> None:
        brief = {"name": self.name, "abgeschlossen": fehler is None, "ende": time.strftime("%Y-%m-%d %H:%M:%S"),
                 "zeit_s": round(time.perf_counter() - self._uhr, 3), "prozessorzeit_s": round(time.process_time() - self._cpu, 3),
                 "hoechster_arbeitsspeicher_mb": hoechster_arbeitsspeicher_mb(), "hoechster_grafikspeicher_mb": _grafik_mb(),
                 "python": platform.python_version(), "kerne": os.cpu_count(), **self.werte}
        self.ordner.mkdir(parents=True, exist_ok=True)
        (self.ordner / f"aufwand_{self.name}.json").write_text(json.dumps(brief, indent=1, ensure_ascii=False), encoding="utf-8")
        self.brief = brief
