# -*- mode: python ; coding: utf-8 -*-
from PyInstaller.utils.hooks import collect_all, collect_submodules

datas = [('frontend', 'frontend')]
binaries = []
hiddenimports = ['scipy.signal', 'multipart', 'miniaudio', 'sqlite3']
hiddenimports += collect_submodules('uvicorn')

for pkg in (
    'webview',
    'clr_loader',
    'pythonnet',
    'faster_whisper',
    'ctranslate2',
    'onnxruntime',
    'soundfile',
):
    tmp_ret = collect_all(pkg)
    datas += tmp_ret[0]
    binaries += tmp_ret[1]
    hiddenimports += tmp_ret[2]

excludes = [
    'torch',
    'torchvision',
    'torchaudio',
    'llvmlite',
    'numba',
    'librosa',
    'sklearn',
    'PIL',
    'av',
    'audio_separator',
    'onnx',
    'onnx2torch',
    'psycopg',
    'psycopg_binary',
    'argon2',
    'cryptography',
    'jwt',
    'Cython',
    'matplotlib',
    'tkinter',
    'pytest',
    'IPython',
]

a = Analysis(
    ['main.py'],
    pathex=[],
    binaries=binaries,
    datas=datas,
    hiddenimports=hiddenimports,
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=excludes,
    noarchive=False,
    optimize=0,
)
pyz = PYZ(a.pure)

exe = EXE(
    pyz,
    a.scripts,
    [],
    exclude_binaries=True,
    name='DAARY',
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=False,
    console=False,
    disable_windowed_traceback=False,
    argv_emulation=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
)
coll = COLLECT(
    exe,
    a.binaries,
    a.datas,
    strip=False,
    upx=False,
    upx_exclude=[],
    name='DAARY',
)
