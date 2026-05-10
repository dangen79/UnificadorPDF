@echo off
setlocal

set ROOT_DIR=%~dp0..
set ICON_PATH=%ROOT_DIR%\assets\icon.ico

if not exist "%ICON_PATH%" (
  echo Falta el icono en %ICON_PATH%
  exit /b 1
)

call "%ROOT_DIR%\.venv-win\Scripts\activate.bat"

pyinstaller ^
  --noconfirm ^
  --clean ^
  --windowed ^
  --name "UnificadorPDF" ^
  --icon "%ICON_PATH%" ^
  --add-data "%ROOT_DIR%\config\app_config.json;config" ^
  "%ROOT_DIR%\src\main.py"

echo Build Windows completada. Revisa dist\UnificadorPDF\UnificadorPDF.exe
