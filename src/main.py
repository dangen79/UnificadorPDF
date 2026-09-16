from __future__ import annotations

import sys

from PySide6.QtWidgets import QApplication

from pdf_merger_app.config import load_config
from pdf_merger_app.ui import MainWindow


def main() -> int:
    app = QApplication(sys.argv)
    cfg = load_config()
    initial_paths = sys.argv[1:]
    window = MainWindow(cfg, initial_paths=initial_paths)
    window.show()
    return app.exec()


if __name__ == "__main__":
    raise SystemExit(main())
