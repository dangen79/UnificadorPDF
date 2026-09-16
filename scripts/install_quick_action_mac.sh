#!/bin/bash
set -euo pipefail

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
SRC_WORKFLOW="$ROOT_DIR/scripts/mac/UnificadorPDF.workflow"
DEST_DIR="$HOME/Library/Services"
DEST_WORKFLOW="$DEST_DIR/UnificadorPDF.workflow"

if [ ! -d "$SRC_WORKFLOW" ]; then
  echo "No se encontro el workflow en $SRC_WORKFLOW"
  exit 1
fi

mkdir -p "$DEST_DIR"
rm -rf "$DEST_WORKFLOW"
cp -R "$SRC_WORKFLOW" "$DEST_WORKFLOW"

# Refresca la cache de Servicios de Finder para que aparezca sin reiniciar sesion.
/System/Library/CoreServices/pbs -flush >/dev/null 2>&1 || true
killall Finder >/dev/null 2>&1 || true

echo "Quick Action instalada en $DEST_WORKFLOW"
echo "Selecciona uno o varios PDF en Finder, boton derecho -> Quick Actions (o Servicios) -> 'Unir con Unificador PDF'."
echo "Si no aparece de inmediato, revisa Preferencias del Sistema > Teclado > Atajos > Servicios."
