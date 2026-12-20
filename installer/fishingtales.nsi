; Fishing Tales installer (NSIS 3).
; Build on Windows with NSIS:
;   makensis /DVERSION=1.0.0 /DEXE=dist\FishingTales.exe /DOUTFILE=dist\FishingTales-Setup-1.0.0.exe installer\fishingtales.nsi
Unicode true
!include "MUI2.nsh"
!include "FileFunc.nsh"

!ifndef VERSION
  !define VERSION "1.0.0"
!endif
!ifndef EXE
  !define EXE "..\dist\FishingTales.exe"
!endif
!ifndef OUTFILE
  !define OUTFILE "FishingTales-Setup-${VERSION}.exe"
!endif

Name "Fishing Tales"
OutFile "${OUTFILE}"
InstallDir "$PROGRAMFILES64\Fishing Tales"
InstallDirRegKey HKLM "Software\FishingTales" "InstallDir"
RequestExecutionLevel admin
SetCompressor /SOLID lzma
BrandingText "Fishing Tales ${VERSION}"
VIProductVersion "${VERSION}.0"
VIAddVersionKey "ProductName" "Fishing Tales"
VIAddVersionKey "FileDescription" "Fishing Tales installer"
VIAddVersionKey "FileVersion" "${VERSION}"
VIAddVersionKey "LegalCopyright" "Yuvraj And Meityunjay"

!define MUI_ICON "..\assets\icon.ico"
!define MUI_UNICON "..\assets\icon.ico"
!define MUI_ABORTWARNING
!define MUI_FINISHPAGE_RUN "$INSTDIR\FishingTales.exe"
!define MUI_FINISHPAGE_RUN_TEXT "Play Fishing Tales"
!insertmacro MUI_PAGE_WELCOME
!insertmacro MUI_PAGE_LICENSE "EULA.txt"
!insertmacro MUI_PAGE_DIRECTORY
!insertmacro MUI_PAGE_INSTFILES
!insertmacro MUI_PAGE_FINISH
!insertmacro MUI_UNPAGE_CONFIRM
!insertmacro MUI_UNPAGE_INSTFILES
!insertmacro MUI_LANGUAGE "English"

Section "Fishing Tales" SecMain
  SectionIn RO
  SetRegView 64
  SetOutPath "$INSTDIR"
  File "/oname=FishingTales.exe" "${EXE}"
  File "EULA.txt"
  WriteUninstaller "$INSTDIR\Uninstall.exe"

  SetShellVarContext all
  CreateDirectory "$SMPROGRAMS\Fishing Tales"
  CreateShortcut "$SMPROGRAMS\Fishing Tales\Fishing Tales.lnk" "$INSTDIR\FishingTales.exe"
  CreateShortcut "$SMPROGRAMS\Fishing Tales\Uninstall Fishing Tales.lnk" "$INSTDIR\Uninstall.exe"
  CreateShortcut "$DESKTOP\Fishing Tales.lnk" "$INSTDIR\FishingTales.exe"

  WriteRegStr HKLM "Software\FishingTales" "InstallDir" "$INSTDIR"
  WriteRegStr HKLM "Software\Microsoft\Windows\CurrentVersion\Uninstall\FishingTales" "DisplayName" "Fishing Tales"
  WriteRegStr HKLM "Software\Microsoft\Windows\CurrentVersion\Uninstall\FishingTales" "DisplayVersion" "${VERSION}"
  WriteRegStr HKLM "Software\Microsoft\Windows\CurrentVersion\Uninstall\FishingTales" "Publisher" "Yuvraj And Meityunjay"
  WriteRegStr HKLM "Software\Microsoft\Windows\CurrentVersion\Uninstall\FishingTales" "DisplayIcon" "$INSTDIR\FishingTales.exe"
  WriteRegStr HKLM "Software\Microsoft\Windows\CurrentVersion\Uninstall\FishingTales" "UninstallString" '"$INSTDIR\Uninstall.exe"'
  WriteRegStr HKLM "Software\Microsoft\Windows\CurrentVersion\Uninstall\FishingTales" "QuietUninstallString" '"$INSTDIR\Uninstall.exe" /S'
  WriteRegDWORD HKLM "Software\Microsoft\Windows\CurrentVersion\Uninstall\FishingTales" "NoModify" 1
  WriteRegDWORD HKLM "Software\Microsoft\Windows\CurrentVersion\Uninstall\FishingTales" "NoRepair" 1
  ${GetSize} "$INSTDIR" "/S=0K" $0 $1 $2
  IntFmt $0 "0x%08X" $0
  WriteRegDWORD HKLM "Software\Microsoft\Windows\CurrentVersion\Uninstall\FishingTales" "EstimatedSize" "$0"
SectionEnd

Section "Uninstall"
  SetRegView 64
  SetShellVarContext all
  Delete "$INSTDIR\FishingTales.exe"
  Delete "$INSTDIR\EULA.txt"
  Delete "$INSTDIR\Uninstall.exe"
  RMDir "$INSTDIR"
  Delete "$SMPROGRAMS\Fishing Tales\Fishing Tales.lnk"
  Delete "$SMPROGRAMS\Fishing Tales\Uninstall Fishing Tales.lnk"
  RMDir "$SMPROGRAMS\Fishing Tales"
  Delete "$DESKTOP\Fishing Tales.lnk"
  DeleteRegKey HKLM "Software\Microsoft\Windows\CurrentVersion\Uninstall\FishingTales"
  DeleteRegKey HKLM "Software\FishingTales"
  ; Saves/screenshots live in %APPDATA%\FishingTales; keep them unless user chooses to delete.
  SetShellVarContext current
  IfSilent +3
  MessageBox MB_YESNO|MB_ICONQUESTION "Also delete Fishing Tales saves and screenshots?$\r$\n(Choose No if you plan to reinstall.)" IDNO +2
  RMDir /r "$APPDATA\FishingTales"
SectionEnd
