@echo off
setlocal

set KEY=HKCU\Software\Classes\SystemFileAssociations\.pdf\shell\UnificadorPDF

reg query "%KEY%" >nul 2>&1
if errorlevel 1 (
  echo No hay ninguna entrada de menu contextual registrada.
  exit /b 0
)

reg delete "%KEY%" /f >nul

echo Entrada de menu contextual eliminada.
