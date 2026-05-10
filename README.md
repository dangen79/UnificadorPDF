# Unificador PDF (macOS + Windows)

Aplicacion de escritorio en Python para:

- Arrastrar y soltar PDFs desde Finder (macOS) o Explorer (Windows).
- Reordenar archivos (arrastrando dentro de la lista o con botones subir/bajar).
- Previsualizar la primera pagina de cada PDF.
- Generar un unico PDF final con el orden definido.

## Estructura

- `src/main.py`: punto de entrada.
- `src/pdf_merger_app/ui.py`: interfaz grafica y flujo principal.
- `src/pdf_merger_app/pdf_ops.py`: lectura, previsualizacion y unificacion de PDFs.
- `src/pdf_merger_app/config.py`: carga de configuracion y soporte para ejecutables.
- `config/app_config.json`: textos y parametros editables.
- `scripts/`: setup, ejecucion y build para macOS/Windows.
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

## Configuracion

Edita `config/app_config.json` para cambiar titulo, dimensiones, zoom de previsualizacion y etiquetas de botones.

## Notas

- En macOS, la primera ejecucion de una app no firmada puede requerir autorizacion desde Seguridad y privacidad.
- El proceso de build de Windows debe ejecutarse en Windows (o en CI Windows), no en macOS.
