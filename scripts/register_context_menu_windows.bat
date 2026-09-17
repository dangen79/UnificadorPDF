@echo off
setlocal

set ROOT_DIR=%~dp0..
set EXE_PATH=%~1
if "%EXE_PATH%"=="" set EXE_PATH=%ROOT_DIR%\dist\UnificadorPDF\UnificadorPDF.exe

if not exist "%EXE_PATH%" (
  echo No se encontro el ejecutable en "%EXE_PATH%".
  echo Genera el build primero con scripts\build_windows.bat, o indica la ruta manualmente:
  echo   scripts\register_context_menu_windows.bat "C:\ruta\UnificadorPDF.exe"
  pause
  exit /b 1
)

rem Nota: se registra de forma GENERICA (aplica a cualquier tipo de
rem archivo) en vez de solo bajo .pdf. Windows 11 releva a "Mostrar mas
rem opciones" las entradas registradas especificamente por extension
rem (SystemFileAssociations\.pdf\shell), pero promociona al primer nivel
rem del menu las genericas (asi es como "Abrir con Code" o "WinRAR"
rem aparecen directamente). La propia app ya filtra y solo carga los
rem PDF de la seleccion, ignorando cualquier otro archivo.
set KEY=HKCU\Software\Classes\*\shell\UnificadorPDF

rem Limpia una posible entrada antigua registrada solo para .pdf
reg delete "HKCU\Software\Classes\SystemFileAssociations\.pdf\shell\UnificadorPDF" /f >nul 2>&1

reg add "%KEY%" /ve /d "Unir con Unificador PDF" /f >nul
reg add "%KEY%" /v "Icon" /d "\"%EXE_PATH%\",0" /f >nul
reg add "%KEY%" /v "MultiSelectModel" /d "Player" /f >nul
reg add "%KEY%\command" /ve /d "\"%EXE_PATH%\" \"%%1\"" /f >nul

echo Entrada de menu contextual registrada correctamente.
echo Apunta a: %EXE_PATH%
echo.
echo Selecciona uno o varios archivos en el Explorador (los que no sean
echo PDF se ignoraran), boton derecho -^> "Unir con Unificador PDF".
echo Para quitarla, ejecuta scripts\unregister_context_menu_windows.bat
pause