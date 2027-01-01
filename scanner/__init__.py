"""Gaia-Scanner: durchsucht die Sonnenumgebung in Gaia-Daten nach Auffälligkeiten."""

__version__ = "1.0.0"

from . import netzwache

netzwache.aktiviere()          # gilt für den ganzen Prozess, siehe dort
