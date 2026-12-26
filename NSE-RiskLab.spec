# -*- mode: python ; coding: utf-8 -*-


a = Analysis(
    ['backend/python/server.py'],
    pathex=['backend/python'],
    binaries=[('build/risk_engine.exe', '.')],
    datas=[('web/frontend', 'web/frontend'), ('data/demo_prices.csv', 'data')],
    hiddenimports=[],
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=['mcp.cli'],
    noarchive=False,
    optimize=0,
)
pyz = PYZ(a.pure)

exe = EXE(
    pyz,
    a.scripts,
    a.binaries,
    a.datas,
    [],
    name='NSE-RiskLab',
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=True,
    upx_exclude=[],
    runtime_tmpdir=None,
    console=True,
    disable_windowed_traceback=False,
    argv_emulation=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
)
