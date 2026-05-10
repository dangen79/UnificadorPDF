#!/usr/bin/env bash
set -euo pipefail

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
VENV_DIR="$ROOT_DIR/.venv-mac"
PYTHON_BIN="${PYTHON_BIN:-python3}"

if ! command -v "$PYTHON_BIN" >/dev/null 2>&1; then
	echo "No se encontro $PYTHON_BIN en el sistema."
	exit 1
fi

create_venv() {
	"$PYTHON_BIN" -m venv "$VENV_DIR"
}

if [[ ! -d "$VENV_DIR" ]]; then
	create_venv
fi

source "$VENV_DIR/bin/activate"

# Si pip esta roto dentro del venv, recrea el entorno una vez.
if ! python -m pip --version >/dev/null 2>&1; then
	deactivate || true
	rm -rf "$VENV_DIR"
	create_venv
	source "$VENV_DIR/bin/activate"
fi

python -m ensurepip --upgrade
python -m pip install --upgrade pip setuptools wheel
python -m pip install -r "$ROOT_DIR/requirements.txt"

echo "Entorno macOS listo en: $VENV_DIR"
