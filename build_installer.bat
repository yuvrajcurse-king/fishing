@echo off
setlocal
REM Build Fishing Tales Windows EXE + Setup installer (run on Windows 10/11).
REM Prereqs: Python 3.10+ and NSIS 3 (makensis) installed.

set VERSION=1.0.0
set ROOT=%~dp0
cd /d "%ROOT%"

echo [1/3] Building game EXE with PyInstaller...
if not exist .venv\Scripts\python.exe (
  python -m venv .venv
)
call .venv\Scripts\activate
python -m pip install --upgrade pip >nul
python -m pip install -r requirements.txt
pyinstaller --noconfirm FishingTales.spec
if errorlevel 1 (
  echo.
  echo BUILD FAILED: PyInstaller step failed.
  exit /b 1
)

echo.
echo [2/3] Building Setup EXE with NSIS...
where makensis >nul 2>nul
if errorlevel 1 (
  if exist "%ProgramFiles(x86)%\NSIS\makensis.exe" (
    set "MAKENSIS=%ProgramFiles(x86)%\NSIS\makensis.exe"
  ) else if exist "%ProgramFiles%\NSIS\makensis.exe" (
    set "MAKENSIS=%ProgramFiles%\NSIS\makensis.exe"
  ) else (
    echo.
    echo NSIS not found. Install NSIS 3, then re-run this script.
    echo Expected makensis in PATH or: C:\Program Files (x86)\NSIS\makensis.exe
    echo.
    echo Game EXE is ready: dist\FishingTales.exe
    exit /b 1
  )
) else (
  set "MAKENSIS=makensis"
)

"%MAKENSIS%" /DVERSION=%VERSION% /DEXE=dist\FishingTales.exe /DOUTFILE=dist\FishingTales-Setup-%VERSION%.exe installer\fishingtales.nsi
if errorlevel 1 (
  echo.
  echo BUILD FAILED: NSIS step failed.
  exit /b 1
)

echo.
echo [3/3] Done.
echo   Game EXE:  dist\FishingTales.exe
echo   Setup EXE: dist\FishingTales-Setup-%VERSION%.exe
pause
