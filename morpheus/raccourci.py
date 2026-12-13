"""Raccourci « application de bureau » (Windows) : icône + raccourcis Bureau et menu Démarrer.

    python -m morpheus.raccourci

Crée `morpheus/icone_v2.ico` (depuis icone_main.png, plusieurs tailles), puis un raccourci
« Morpheus » sur le Bureau et dans le menu Démarrer. Le raccourci lance l'interface avec le
Python de l'environnement (.venv), sans fenêtre de console.

Lanceur `.venv/Scripts/Morpheus.exe` : copie de pythonw.exe dont la description interne est « Morpheus »
et l'icône celle de l'appli, pour que le Gestionnaire des tâches affiche « Morpheus » et non « Python (2) »
(le pythonw.exe d'un venv n'est qu'un relais qui lance le vrai Python). Créé seulement sur ce PC, jamais
publié ; à refaire (relancer ce script) après une mise à jour de Python.
"""
from __future__ import annotations

import os
import struct
import subprocess
import sys
from pathlib import Path

from PySide6 import QtCore, QtGui, QtWidgets

PKG = Path(__file__).resolve().parent
ROOT = PKG.parent
NOM = "Morpheus"


def write_ico(path, sizes=(16, 24, 32, 48, 64, 128, 256)):
    """Fichier .ico multi-tailles (images PNG intégrées, format accepté depuis Windows Vista)."""
    from .app import ICON_PNG
    src = QtGui.QImage(str(ICON_PNG))
    pngs = []
    for n in sizes:          # taille exacte en pixels (icon.pixmap tiendrait compte du zoom de l'écran)
        buf = QtCore.QBuffer()
        buf.open(QtCore.QIODevice.WriteOnly)
        src.scaled(n, n, QtCore.Qt.KeepAspectRatio, QtCore.Qt.SmoothTransformation).save(buf, "PNG")
        pngs.append((n, bytes(buf.data())))
    head = struct.pack("<HHH", 0, 1, len(pngs))
    off = 6 + 16 * len(pngs)
    dirs, data = b"", b""
    for n, png in pngs:
        dirs += struct.pack("<BBBBHHII", n % 256, n % 256, 0, 0, 1, 32, len(png), off + len(data))
        data += png
    Path(path).write_bytes(head + dirs + data)


# ------------------------------------------------------------------ lanceur « Morpheus.exe »
def _bloc(cle, valeur=b"", type_=1, enfants=(), long_valeur=0):
    """Bloc VS_VERSIONINFO (en-tête, clé UTF-16, valeur, enfants alignés sur 4 octets)."""
    def pad(b):
        return b + b"\0" * ((4 - len(b) % 4) % 4)
    corps = pad(struct.pack("<HHH", 0, 0, 0) + (cle + "\0").encode("utf-16-le"))[6:]
    corps += valeur
    for e in enfants:
        corps = pad(struct.pack("<HHH", 0, 0, 0) + corps)[6:] + e
    return struct.pack("<HHH", 6 + len(corps), long_valeur, type_) + corps


def _version_info(version):
    nums = [int(x) for x in (version.split(".") + ["0", "0", "0"])[:4]]
    fixe = struct.pack("<13I", 0xFEEF04BD, 0x00010000, nums[0] << 16 | nums[1], nums[2] << 16 | nums[3],
                       nums[0] << 16 | nums[1], nums[2] << 16 | nums[3], 0x3F, 0, 0x40004, 1, 0, 0, 0)
    textes = dict(FileDescription=NOM, ProductName=NOM, InternalName=NOM, OriginalFilename=f"{NOM}.exe",
                  FileVersion=version, ProductVersion=version, CompanyName="Morpheus (open source)")
    chaines = [_bloc(k, (v + "\0").encode("utf-16-le"), 1, (), len(v) + 1) for k, v in textes.items()]
    table = _bloc("040904B0", b"", 1, chaines)
    sfi = _bloc("StringFileInfo", b"", 1, [table])
    var = _bloc("Translation", struct.pack("<HH", 0x0409, 1200), 0, (), 4)
    vfi = _bloc("VarFileInfo", b"", 1, [var])
    return _bloc("VS_VERSION_INFO", fixe, 0, [sfi, vfi], len(fixe))


def _ico_ressources(ico):
    """(groupe RT_GROUP_ICON, [images RT_ICON]) à partir d'un fichier .ico."""
    d = Path(ico).read_bytes()
    _, _, n = struct.unpack_from("<HHH", d, 0)
    groupe, images = struct.pack("<HHH", 0, 1, n), []
    for k in range(n):
        w, h, c, r, planes, bpp, taille, off = struct.unpack_from("<BBBBHHII", d, 6 + 16 * k)
        images.append(d[off:off + taille])
        groupe += struct.pack("<BBBBHHIH", w, h, c, r, planes, bpp, taille, k + 1)
    return groupe, images


def creer_lanceur(ico):
    """Copie le vrai pythonw.exe en .venv/Scripts/Morpheus.exe avec nom et icône de l'appli. None si échec."""
    import ctypes
    import shutil
    from ctypes import wintypes
    from . import __version__
    base = Path(getattr(sys, "_base_executable", sys.executable)).parent
    src = base / "pythonw.exe"
    scripts = Path(sys.prefix) / "Scripts"
    if not src.exists() or not scripts.exists():
        return None
    dest = scripts / f"{NOM}.exe"
    shutil.copy2(src, dest)
    for dll in list(base.glob("python3*.dll")) + list(base.glob("vcruntime140*.dll")):
        shutil.copy2(dll, scripts / dll.name)      # le vrai interpréteur charge ses DLL depuis son dossier
    k32 = ctypes.WinDLL("kernel32", use_last_error=True)
    # icônes déjà présentes (celles de Python), pour retirer celles que les nôtres ne remplacent pas
    k32.LoadLibraryExW.restype = ctypes.c_void_p
    k32.LoadLibraryExW.argtypes = [wintypes.LPCWSTR, ctypes.c_void_p, wintypes.DWORD]
    k32.FreeLibrary.argtypes = [ctypes.c_void_p]
    rappel = ctypes.WINFUNCTYPE(wintypes.BOOL, ctypes.c_void_p, ctypes.c_void_p, ctypes.c_void_p, ctypes.c_void_p)
    k32.EnumResourceNamesW.argtypes = [ctypes.c_void_p, ctypes.c_void_p, rappel, ctypes.c_void_p]
    m = k32.LoadLibraryExW(str(dest), None, 0x2 | 0x20)       # en tant que fichier de données
    anciennes = []
    if m:
        k32.EnumResourceNamesW(m, 3, rappel(lambda a, b, n, p: anciennes.append(n) or True), None)
        k32.FreeLibrary(m)
    LANG = 0x0409                                              # langue des ressources de python.org
    k32.BeginUpdateResourceW.restype = wintypes.HANDLE
    k32.BeginUpdateResourceW.argtypes = [wintypes.LPCWSTR, wintypes.BOOL]
    k32.UpdateResourceW.restype = wintypes.BOOL
    k32.UpdateResourceW.argtypes = [wintypes.HANDLE, ctypes.c_void_p, ctypes.c_void_p, wintypes.WORD,
                                    ctypes.c_void_p, wintypes.DWORD]
    k32.EndUpdateResourceW.restype = wintypes.BOOL
    k32.EndUpdateResourceW.argtypes = [wintypes.HANDLE, wintypes.BOOL]
    h = k32.BeginUpdateResourceW(str(dest), False)
    if not h:
        return None
    ok = True

    def maj(typ, num, data):
        nonlocal ok
        buf = ctypes.create_string_buffer(data, len(data)) if data else None
        ok = ok and bool(k32.UpdateResourceW(h, typ, num, LANG, buf, len(data) if data else 0))

    maj(16, 1, _version_info(__version__))       # remplace la description « Python »
    groupe, images = _ico_ressources(ico)
    for k, img in enumerate(images):
        maj(3, k + 1, img)
    for n in anciennes:
        if isinstance(n, int) and n > len(images):
            maj(3, n, None)
    maj(14, 1, groupe)
    if not k32.EndUpdateResourceW(h, not ok) or not ok:
        return None
    return dest


def _dossier(nom):
    """Dossier spécial Windows (Bureau éventuellement redirigé vers OneDrive, menu Démarrer)."""
    out = subprocess.run(["powershell", "-NoProfile", "-Command", f"[Environment]::GetFolderPath('{nom}')"],
                         capture_output=True, text=True, check=True)
    return Path(out.stdout.strip())


def creer_raccourci(lnk, cible, args, dossier, icone):
    ps = ("$s = (New-Object -ComObject WScript.Shell).CreateShortcut($env:LNK); "
          "$s.TargetPath = $env:CIBLE; $s.Arguments = $env:ARGS; $s.WorkingDirectory = $env:DOSSIER; "
          "$s.IconLocation = $env:ICONE + ',0'; $s.Description = $env:NOM; $s.Save()")
    env = dict(os.environ, LNK=str(lnk), CIBLE=str(cible), ARGS=args, DOSSIER=str(dossier), ICONE=str(icone),
               NOM=NOM)
    subprocess.run(["powershell", "-NoProfile", "-Command", ps], env=env, check=True)


def main():
    if sys.platform != "win32":
        sys.exit("Raccourcis : Windows seulement.")
    app = QtWidgets.QApplication.instance() or QtWidgets.QApplication(sys.argv)   # noqa: F841
    ico = PKG / "icone_v2.ico"   # nom changé avec l'icône : Windows garde en cache l'image par chemin
    for old in ("icone.ico", "icone_main.ico", "icone_moule.ico"):
        (PKG / old).unlink(missing_ok=True)
    write_ico(ico)
    exe = Path(sys.executable)
    pyw = exe.with_name("pythonw.exe") if exe.with_name("pythonw.exe").exists() else exe
    try:
        lanceur = creer_lanceur(ico)
    except OSError as e:
        lanceur = None
        print("Lanceur Morpheus.exe non créé :", e)
    if lanceur:
        pyw = lanceur
        print("Lanceur :", lanceur)
    faits = []
    for nom in ("Desktop", "Programs"):
        (_dossier(nom) / "Moule de manchon.lnk").unlink(missing_ok=True)   # ancien nom de l'appli
        lnk = _dossier(nom) / f"{NOM}.lnk"
        creer_raccourci(lnk, pyw, "-m morpheus", ROOT, ico)
        faits.append(lnk)
    print("Icône :", ico)
    for f in faits:
        print("Raccourci :", f)


if __name__ == "__main__":
    main()
