@echo off
setlocal

set ROOT_DIR=%~dp0..
call "%ROOT_DIR%\.venv-win\Scripts\activate.bat"

python "%ROOT_DIR%\src\main.py"
