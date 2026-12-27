# -*- mode: python ; coding: utf-8 -*-


a = Analysis(
    ['D:/skillBridge/run.py'],
    pathex=[],
    binaries=[],
    datas=[('D:/skillBridge/skillbridge/templates', 'skillbridge/templates'), ('D:/skillBridge/skillbridge/static', 'skillbridge/static'), ('D:/skillBridge/skillbridge/schema.sql', 'skillbridge')],
    hiddenimports=[],
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=[],
    noarchive=False,
    optimize=0,
)
pyz = PYZ(a.pure)

exe = EXE(
    pyz,
    a.scripts,
    [],
    exclude_binaries=True,
    name='SkillBridge',
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=True,
    console=True,
    disable_windowed_traceback=False,
    argv_emulation=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
    icon=['D:/skillBridge/assets/app.ico'],
)
coll = COLLECT(
    exe,
    a.binaries,
    a.datas,
    strip=False,
    upx=True,
    upx_exclude=[],
    name='SkillBridge',
)
