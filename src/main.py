from __future__ import annotations

import sys

from PySide6.QtWidgets import QApplication

from pdf_merger_app.config import load_config
from pdf_merger_app.single_instance import (
    SingleInstanceGuard,
    SingleInstanceServer,
    send_to_running_instance,
)
from pdf_merger_app.ui import MainWindow


def main() -> int:
    app = QApplication(sys.argv)
    initial_paths = sys.argv[1:]

    guard = SingleInstanceGuard() if initial_paths else None
    if guard is not None and not guard.acquire():
        if send_to_running_instance(initial_paths):
            return 0
        # Ningun lider respondio a tiempo (caso raro); seguimos y abrimos
        # nuestra propia ventana en vez de perder los archivos.

    cfg = load_config()
    window = MainWindow(cfg, initial_paths=initial_paths)

    server = None
    if guard is not None:
        server = SingleInstanceServer(app)
        server.filesReceived.connect(window.handle_external_files)

    window.show()
    return app.exec()


if __name__ == "__main__":
    raise SystemExit(main())
