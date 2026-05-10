from __future__ import annotations

import json
import sys
from pathlib import Path
from typing import Any, Dict


DEFAULT_CONFIG: Dict[str, Any] = {
    "app_title": "Unificador PDF",
    "window_width": 1200,
    "window_height": 760,
    "preview_zoom": 1.25,
    "default_output_filename": "unificado.pdf",
    "supported_extensions": [".pdf"],
    "allow_duplicates": False,
    "button_labels": {
        "add_files": "Anadir PDFs",
        "remove_selected": "Quitar seleccionado",
        "move_up": "Subir",
        "move_down": "Bajar",
        "clear_all": "Limpiar lista",
        "merge": "Generar PDF unico",
    },
}


def _project_root() -> Path:
    return Path(__file__).resolve().parents[2]


def _base_path() -> Path:
    if getattr(sys, "frozen", False):
        return Path(getattr(sys, "_MEIPASS"))
    return _project_root()


def config_path() -> Path:
    return _base_path() / "config" / "app_config.json"


def load_config() -> Dict[str, Any]:
    path = config_path()
    if not path.exists():
        return DEFAULT_CONFIG.copy()

    with path.open("r", encoding="utf-8") as f:
        loaded = json.load(f)

    merged = DEFAULT_CONFIG.copy()
    merged.update({k: v for k, v in loaded.items() if k != "button_labels"})

    labels = DEFAULT_CONFIG["button_labels"].copy()
    labels.update(loaded.get("button_labels", {}))
    merged["button_labels"] = labels

    return merged
