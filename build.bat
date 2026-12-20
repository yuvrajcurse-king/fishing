@echo off
REM Build FishingTales.exe on Windows 10/11 (Python 3.10+ installed)
python -m venv .venv
call .venv\Scripts\activate
pip install -r requirements.txt
pyinstaller --noconfirm FishingTales.spec
echo.
echo Done. Your game is in dist\FishingTales.exe
echo To also build a Setup EXE (like an installer), run build_installer.bat on Windows with NSIS installed.
pause
