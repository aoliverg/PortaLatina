# -*- mode: python ; coding: utf-8 -*-
import os
import sys
from PyInstaller.utils.hooks import collect_all, collect_submodules

block_cipher = None

# ==============================================================================
# 1. RECOL·LECCIÓ EXHAUSTIVA DE PAQUETS (spaCy, Thinc, PyQt6, YAML, extensions)
# ==============================================================================
datas = [
    ("extensions_portalatina.py", "."),
    ("config.yaml", "."),
    ("i18n.properties", "."),
]
binaries = []
hiddenimports = [
    "extensions_portalatina",
    "yaml",
    "sqlite3",
    "zlib",
    "unicodedata",
    "urllib.request",
    "urllib.error",
    "urllib.parse",
    "zipfile",
    "tempfile",
    "importlib",
]

# Paquets dinàmics de spaCy / Cython / Pydantic que PyInstaller sovint omet en freeze
paquets_dinamics = [
    "spacy",
    "thinc",
    "srsly",
    "catalogue",
    "cymem",
    "preshed",
    "murmurhash",
    "blis",
    "wasabi",
    "confection",
    "weasel",
    "cloudpathlib",
    "pydantic",
]

for pkg in paquets_dinamics:
    try:
        d, b, h = collect_all(pkg)
        datas += d
        binaries += b
        hiddenimports += h
    except Exception:
        pass

# Assegurem tots els submòduls interns de PyQt6
hiddenimports += collect_submodules("PyQt6")

# Eliminem duplicats de hiddenimports mantenint l'ordre
hiddenimports = list(dict.fromkeys(hiddenimports))

# ==============================================================================
# 2. ANÀLISI I EMPAQUETATGE
# ==============================================================================
a = Analysis(
    ["PortaLatina.py"],
    pathex=[os.path.abspath(".")],
    binaries=binaries,
    datas=datas,
    hiddenimports=hiddenimports,
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=[
        "tkinter",
        "matplotlib",
        "scipy",
        "pandas",
        "notebook",
        "IPython",
    ],
    win_no_prefer_redirects=False,
    win_private_assemblies=False,
    cipher=block_cipher,
    noarchive=False,
)

pyz = PYZ(a.pure, a.zipped_data, cipher=block_cipher)

# Mode onedir (recomanat per arrencada ràpida, edició de config.yaml i BDs externes)
exe = EXE(
    pyz,
    a.scripts,
    [],
    exclude_binaries=True,
    name="PortaLatina",
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=False,
    console=False,  # Sense finestra de consola negra en Windows/macOS
    disable_windowed_traceback=False,
    argv_emulation=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
    icon="icona.ico" if os.path.exists("icona.ico") else None,
)

coll = COLLECT(
    exe,
    a.binaries,
    a.zipfiles,
    a.datas,
    strip=False,
    upx=False,
    upx_exclude=[],
    name="PortaLatina",
)

# ==============================================================================
# 3. PAQUET NATIU .APP PER A MACOS (només s'executa en Darwin)
# ==============================================================================
if sys.platform == "darwin":
    app = BUNDLE(
        coll,
        name="PortaLatina.app",
        icon="icona.icns" if os.path.exists("icona.icns") else None,
        bundle_identifier="org.portalatina.app",
        info_plist={
            "NSHighResolutionCapable": True,
            "CFBundleShortVersionString": "1.0.0",
            "CFBundleName": "Porta Latīna",
            "LSMinimumSystemVersion": "11.0",
        },
    )

