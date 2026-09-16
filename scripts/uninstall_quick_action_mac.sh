#!/bin/bash
set -euo pipefail

DEST_WORKFLOW="$HOME/Library/Services/UnificadorPDF.workflow"

if [ ! -d "$DEST_WORKFLOW" ]; then
  echo "No hay ninguna Quick Action instalada."
  exit 0
fi

rm -rf "$DEST_WORKFLOW"

/System/Library/CoreServices/pbs -flush >/dev/null 2>&1 || true
killall Finder >/dev/null 2>&1 || true

echo "Quick Action eliminada."
