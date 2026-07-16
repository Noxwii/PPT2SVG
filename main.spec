# -*- mode: python ; coding: utf-8 -*-


a = Analysis(
    ['main.py'],
    pathex=[],
    binaries=[],
    datas=[('gui/ui/*.ui', 'gui/ui'), ('resources/logo.png', 'resources'), ('config/default_settings.json', 'config')],
    hiddenimports=['comtypes', 'win32com', 'gui.resources_rc'],
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    # 仅打包被 main.py 导入的运行时模块 + 下方显式 add-data 的资源；
    # docs/、test/、记忆文档（位于项目外）均不随包分发。
    excludes=['docs', 'test'],
    noarchive=False,
    optimize=0,
)
pyz = PYZ(a.pure)

exe = EXE(
    pyz,
    a.scripts,
    [],
    exclude_binaries=True,
    name='P2S',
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
    icon=['resources\\logo.png'],
)
coll = COLLECT(
    exe,
    a.binaries,
    a.datas,
    strip=False,
    upx=True,
    upx_exclude=[],
    name='P2S',
)
