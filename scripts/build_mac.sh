#!/usr/bin/env bash
set -euo pipefail

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
source "$ROOT_DIR/.venv-mac/bin/activate"

ICON_ICNS="$ROOT_DIR/assets/icon.icns"
ICON_ICO="$ROOT_DIR/assets/icon.ico"

if [[ -f "$ICON_ICNS" ]]; then
  ICON_PATH="$ICON_ICNS"
elif [[ -f "$ICON_ICO" ]]; then
  ICON_PATH="$ICON_ICO"
  echo "Aviso: en macOS se recomienda assets/icon.icns para el icono de la app."
else
  echo "Falta el icono. Coloca assets/icon.icns (recomendado) o assets/icon.ico"
  exit 1
fi

pyinstaller \
  --noconfirm \
  --clean \
  --windowed \
  --name "UnificadorPDF" \
  --icon "$ICON_PATH" \
  --distpath "$ROOT_DIR/dist" \
  --workpath "$ROOT_DIR/build" \
  --specpath "$ROOT_DIR" \
  --add-data "$ROOT_DIR/config/app_config.json:config" \
  "$ROOT_DIR/src/main.py"

echo "Build macOS completada. Revisa dist/UnificadorPDF.app"
