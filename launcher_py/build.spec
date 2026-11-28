# -*- mode: python ; coding: utf-8 -*-
"""PyInstaller: gera um ACNL-Launcher.exe único, com Qt e assets embutidos."""
from pathlib import Path

root = Path(SPEC).resolve().parent
assets = root / "assets"
asset_files = [
    "icone-conceito.svg",
    "icone-transparente.svg",
    "icone-nova.png",
    "acnl-recomp.ico",
]

a = Analysis(
    [str(root / "src" / "main.py")],
    pathex=[str(root / "src")],
    binaries=[],
    datas=[(str(assets / name), "assets") for name in asset_files],
    hiddenimports=["PySide6.QtSvg", "tomli_w", "pypresence"],
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=["PySide6.QtWebEngineCore", "PySide6.QtWebEngineWidgets",
              "PySide6.QtPdf", "PySide6.QtPdfWidgets", "tkinter"],
    noarchive=False,
)

pyz = PYZ(a.pure)

exe = EXE(
    pyz,
    a.scripts,
    a.binaries,
    a.datas,
    [],
    name="ACNL-Launcher",
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=True,
    console=False,
    disable_windowed_traceback=False,
    argv_emulation=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
    icon=str(assets / "acnl-recomp.ico"),
)
