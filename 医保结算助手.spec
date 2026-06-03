# -*- mode: python ; coding: utf-8 -*-

import os
from PyInstaller.utils.hooks import collect_data_files, collect_submodules

# 收集 playwright 的所有子模块和数据文件
playwright_hiddenimports = collect_submodules('playwright')
greenlet_hiddenimports = collect_submodules('greenlet')
pyee_hiddenimports = collect_submodules('pyee')

a = Analysis(
    ['python_20260603_7730d7.py'],
    pathex=[],
    binaries=[],
    datas=[
        ('browsers', 'browsers'),
    ],
    hiddenimports=[
        'playwright',
        'playwright.sync_api',
        'playwright.async_api',
        'playwright._impl',
        'greenlet',
        'pyee',
    ] + playwright_hiddenimports + greenlet_hiddenimports + pyee_hiddenimports,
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
    a.binaries,
    a.datas,
    [],
    name='医保结算助手',
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=True,
    upx_exclude=[],
    runtime_tmpdir=None,
    console=True,           # 显示控制台（需要 input 交互）
    disable_windowed_traceback=False,
    argv_emulation=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
)
