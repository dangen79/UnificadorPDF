@echo off
setlocal

set ROOT_DIR=%~dp0..
set VENV_DIR=%ROOT_DIR%\.venv-win

py -3 -m venv "%VENV_DIR%"
call "%VENV_DIR%\Scripts\activate.bat"
python -m pip install --upgrade pip
python -m pip install -r "%ROOT_DIR%\requirements.txt"

echo Entorno Windows listo en: %VENV_DIR%
