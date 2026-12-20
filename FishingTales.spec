# PyInstaller spec: pyinstaller FishingTales.spec
a = Analysis(['main.py'], pathex=['.'], datas=[('assets', 'assets')], hiddenimports=['numpy'], excludes=['tkinter', 'matplotlib', 'scipy'])
pyz = PYZ(a.pure)
exe = EXE(pyz, a.scripts, a.binaries, a.datas, [], name='FishingTales', console=False, icon='assets/icon.ico', upx=False)
