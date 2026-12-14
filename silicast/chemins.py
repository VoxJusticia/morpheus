"""Emplacements et commandes de l'appli.

Lancée depuis les sources (dépôt cloné) : résultats dans <projet>/sortie, cache dans <projet>/.cache.
Installée par pip : résultats dans Documents/Silicast/sortie, cache dans le dossier de cache
de l'utilisateur (Windows : %LOCALAPPDATA%\\Silicast\\cache).
"""
from __future__ import annotations

import os
import sys
from pathlib import Path

PKG = Path(__file__).resolve().parent
DEPUIS_SOURCES = (PKG.parent / "pyproject.toml").exists()     # dépôt cloné (ou installation éditable)


def _dossier_utilisateur():
    """Dossier de travail quand l'appli est installée : Documents/Silicast (ou ~/Silicast)."""
    docs = Path.home() / "Documents"
    return (docs if docs.is_dir() else Path.home()) / "Silicast"


def _cache_utilisateur():
    if sys.platform == "win32":
        base = Path(os.environ.get("LOCALAPPDATA") or Path.home() / "AppData" / "Local")
        return base / "Silicast" / "cache"
    if sys.platform == "darwin":
        return Path.home() / "Library" / "Caches" / "Silicast"
    return Path(os.environ.get("XDG_CACHE_HOME") or Path.home() / ".cache") / "silicast"


ROOT = PKG.parent if DEPUIS_SOURCES else _dossier_utilisateur()      # racine du projet / de travail


def dossier_resultats():
    """Dossier par défaut des moules générés."""
    return ROOT / "sortie"


def dossier_cache():
    """Cache de lecture des STEP (maillage déjà converti)."""
    return ROOT / ".cache" if DEPUIS_SOURCES else _cache_utilisateur()


def commande_calcul():
    """Commande qui lance le calcul en ligne de commande (sortie texte lisible par l'interface)."""
    exe = Path(sys.executable)
    if exe.name.lower() == "pythonw.exe" and (exe.parent / "python.exe").exists():
        exe = exe.parent / "python.exe"      # pythonw n'a pas de sortie : le journal serait vide
    return [str(exe), "-u", "-m", "silicast"]


def commande_appli():
    """Commande qui ouvre l'interface (utilisée par les autres applis pour nous envoyer un fichier)."""
    exe = Path(sys.executable)
    if sys.platform == "win32" and (exe.parent / "pythonw.exe").exists():
        exe = exe.parent / "pythonw.exe"     # pas de fenêtre de console
    return [str(exe), "-m", "silicast"]


def dossier_travail():
    """Dossier courant du calcul lancé par l'interface (créé au besoin)."""
    ROOT.mkdir(parents=True, exist_ok=True)
    return str(ROOT)
