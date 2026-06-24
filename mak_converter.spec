# -*- mode: python ; coding: utf-8 -*-
"""PyInstaller spec — produces a single-file GUI exe (no console window)."""

import sys
from pathlib import Path
from PyInstaller.utils.hooks import collect_data_files

_venv = Path(sys.exec_prefix)
_site = _venv / "Lib" / "site-packages"

# libheif ships as a hashed-name DLL alongside the _pillow_heif extension
_libheif_dlls = [(str(p), ".") for p in _site.glob("libheif-*.dll")]

# ffmpeg binary bundled by static-ffmpeg
_ffmpeg = _site / "static_ffmpeg" / "bin" / "win32" / "ffmpeg.exe"

a = Analysis(
    ["launcher.py"],
    pathex=[str(Path("src").resolve())],
    binaries=_libheif_dlls + [(str(_ffmpeg), ".")],
    datas=collect_data_files("tkinterdnd2"),
    hiddenimports=[
        "mak_converter",
        "mak_converter.gui",
        "mak_converter.worker",
        "mak_converter.converter",
        "mak_converter.video_converter",
        "pillow_heif",
        "_pillow_heif",
        "tkinterdnd2",
    ],
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=[],
    noarchive=False,
)

pyz = PYZ(a.pure)

exe = EXE(
    pyz,
    a.scripts,
    a.binaries,
    a.datas,
    [],
    name="mak_converter",
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=True,
    upx_exclude=[],
    runtime_tmpdir=None,
    console=False,       # no terminal window — GUI only
    disable_windowed_traceback=False,
    argv_emulation=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
    icon=None,
)
