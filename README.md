# Unificador PDF (macOS + Windows)

Aplicacion de escritorio en Python para:

- Arrastrar y soltar PDFs desde Finder (macOS) o Explorer (Windows).
- Seleccionar PDFs en Explorer/Finder y enviarlos a la app desde el menu contextual (ver [Integracion con el menu contextual](#integracion-con-el-menu-contextual)).
- Reordenar archivos (arrastrando dentro de la lista o con botones subir/bajar).
- Previsualizar la primera pagina de cada PDF.
- Generar un unico PDF final con el orden definido.

## Estructura

- `src/main.py`: punto de entrada; acepta rutas de PDF como argumentos de linea de comandos.
- `src/pdf_merger_app/ui.py`: interfaz grafica y flujo principal.
- `src/pdf_merger_app/pdf_ops.py`: lectura, previsualizacion y unificacion de PDFs.
- `src/pdf_merger_app/config.py`: carga de configuracion y soporte para ejecutables.
- `config/app_config.json`: textos y parametros editables.
- `scripts/`: setup, ejecucion, build e integracion con el menu contextual para macOS/Windows.
- `assets/icon.ico`: icono de la aplicacion (debes colocarlo aqui).

## Requisitos

- Python 3.11+ recomendado.
- Archivo `assets/icon.ico` presente antes de compilar.

## Desarrollo en macOS

```bash
chmod +x scripts/*.sh
./scripts/setup_mac.sh
./scripts/run_mac.sh
```

## Desarrollo en Windows

```bat
scripts\setup_windows.bat
scripts\run_windows.bat
```

## Build macOS (.app)

Para mejor resultado visual del icono en macOS, usa `assets/icon.icns`.
Si solo tienes PNG (1024x1024 recomendado), genera el `.icns` con:

```bash
./scripts/make_icns.sh
```

El script usa `assets/icon_1024.png` o `assets/icon.png`.

```bash
./scripts/build_mac.sh
```

Salida esperada:

- `dist/UnificadorPDF.app`

## Build Windows (.exe)

```bat
scripts\build_windows.bat
```

Salida esperada:

- `dist\UnificadorPDF\UnificadorPDF.exe`

## Integracion con el menu contextual

Ademas de arrastrar y soltar, puedes seleccionar uno o varios PDF en el explorador de archivos y enviarlos directamente a Unificador PDF desde el menu contextual. La app se abre con esos archivos ya cargados en la lista, lista para reordenar y unir.

### Windows

1. Genera el ejecutable: `scripts\build_windows.bat` (produce `dist\UnificadorPDF\UnificadorPDF.exe`).
2. Registra la entrada de menu (no requiere permisos de administrador, se instala solo para tu usuario):
   ```bat
   scripts\register_context_menu_windows.bat
   ```
   Si el `.exe` esta en otra ruta, pasala como argumento: `scripts\register_context_menu_windows.bat "C:\ruta\UnificadorPDF.exe"`.
3. Selecciona uno o varios PDF en el Explorador, boton derecho -> (en Windows 11, dentro de **Mostrar mas opciones**) -> **Unir con Unificador PDF**.
4. Para quitar la entrada: `scripts\unregister_context_menu_windows.bat`.

Detalles internos:

- La clave se registra en `HKCU\Software\Classes\SystemFileAssociations\.pdf\shell\UnificadorPDF`, especifica para `.pdf` (no aparece al hacer clic derecho en otros tipos de archivo).
- **Sobre "Mostrar mas opciones" en Windows 11**: no hay forma de subir la entrada al primer nivel del menu contextual usando solo el registro. Se investigo a fondo (incluyendo registrarla de forma generica bajo `*\shell`, que tampoco funciono) y la conclusion, respaldada por un hilo de Microsoft Q&A de un desarrollador que si implemento esto, es que el primer nivel solo lo alcanzan las apps que implementan una extension COM nativa (`IExplorerCommand`, tipicamente una DLL en C++) -- que es justo lo que hacen WinRAR, Adobe Acrobat o VS Code. Un script de registro no puede replicar eso. Las alternativas reales son: (a) vivir con el clic extra en "Mostrar mas opciones" (lo que hace este proyecto), (b) activar el menu contextual clasico completo de Windows 10 a nivel de todo el sistema (una clave de registro conocida, pero afecta a todos los programas, no solo a este), o (c) construir una extension COM nativa (fuera del alcance de este proyecto Python/PyInstaller).
- Tambien se fija `MultiSelectModel=Player` (permite seleccionar hasta 100 PDF a la vez). Ojo: para un verbo de tipo "command" como este, Explorer sigue lanzando el ejecutable **una vez por cada archivo seleccionado** (es una limitacion conocida de Windows, `MultiSelectModel` no cambia eso). Para que el usuario vea una unica ventana con todos los PDF, la propia app implementa coordinacion entre esos procesos (`src/pdf_merger_app/single_instance.py`): el primero en arrancar se convierte en "lider" (via un lock de memoria compartida) y muestra la ventana; los demas detectan que ya hay un lider, le reenvian su PDF por un socket local y se cierran sin abrir ventana.

### macOS

1. Genera la app: `./scripts/build_mac.sh` (produce `dist/UnificadorPDF.app`) e instalala en `/Applications` (o `~/Applications`).
2. Instala la Quick Action de Finder:
   ```bash
   chmod +x scripts/install_quick_action_mac.sh
   ./scripts/install_quick_action_mac.sh
   ```
3. Selecciona uno o varios PDF en Finder, boton derecho -> **Quick Actions** (o **Servicios** en versiones antiguas de macOS) -> **Unir con Unificador PDF**.
4. Para desinstalarla: `./scripts/uninstall_quick_action_mac.sh`.

La Quick Action (`scripts/mac/UnificadorPDF.workflow`) ejecuta la app pasando las rutas seleccionadas como argumentos (`open -na ".../UnificadorPDF.app" --args "$@"`). Al ser un workflow de Automator generado a mano, si Finder no la lista tras instalarla, abre el `.workflow` una vez con Automator para que macOS lo valide y vuelve a intentarlo.

## Configuracion

Edita `config/app_config.json` para cambiar titulo, dimensiones, zoom de previsualizacion y etiquetas de botones.

## Notas

- En macOS, la primera ejecucion de una app no firmada puede requerir autorizacion desde Seguridad y privacidad.
- El proceso de build de Windows debe ejecutarse en Windows (o en CI Windows), no en macOS.
