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

rem Nota: la entrada queda especifica para archivos .pdf (correcto para
rem no ensuciar el menu de otros tipos de archivo). En Windows 11
rem aparecera bajo "Mostrar mas opciones": no hay forma de subirla al
rem primer nivel del menu solo con el registro -- eso exigiria
rem implementar una extension COM nativa (IExplorerCommand), que es lo
rem que usan apps como WinRAR/Adobe/VS Code y esta fuera del alcance de
rem un script de registro.
set KEY=HKCU\Software\Classes\SystemFileAssociations\.pdf\shell\UnificadorPDF

rem Limpia una posible entrada antigua registrada de forma generica
reg delete "HKCU\Software\Classes\*\shell\UnificadorPDF" /f >nul 2>&1

reg add "%KEY%" /ve /d "Unir con Unificador PDF" /f >nul
reg add "%KEY%" /v "Icon" /d "\"%EXE_PATH%\",0" /f >nul
reg add "%KEY%" /v "MultiSelectModel" /d "Player" /f >nul
reg add "%KEY%\command" /ve /d "\"%EXE_PATH%\" \"%%1\"" /f >nul

echo Entrada de menu contextual registrada correctamente.
echo Apunta a: %EXE_PATH%
echo.
echo Selecciona uno o varios PDF en el Explorador, boton derecho -^>
echo (en Windows 11, dentro de "Mostrar mas opciones") -^> "Unir con Unificador PDF".
echo Para quitarla, ejecuta scripts\unregister_context_menu_windows.bat
pause