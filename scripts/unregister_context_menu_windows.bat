@echo off
setlocal

set KEY=HKCU\Software\Classes\*\shell\UnificadorPDF
set OLD_KEY=HKCU\Software\Classes\SystemFileAssociations\.pdf\shell\UnificadorPDF

set FOUND=0

reg query "%KEY%" >nul 2>&1
if not errorlevel 1 (
  reg delete "%KEY%" /f >nul
  set FOUND=1
)

reg query "%OLD_KEY%" >nul 2>&1
if not errorlevel 1 (
  reg delete "%OLD_KEY%" /f >nul
  set FOUND=1
)

if "%FOUND%"=="0" (
  echo No hay ninguna entrada de menu contextual registrada.
) else (
  echo Entrada de menu contextual eliminada.
)
