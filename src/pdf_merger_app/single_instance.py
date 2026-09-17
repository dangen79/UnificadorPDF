from __future__ import annotations

import json
import time

from PySide6.QtCore import QObject, QSharedMemory, Signal
from PySide6.QtNetwork import QLocalServer, QLocalSocket

_SHARED_MEMORY_KEY = "UnificadorPDF-SingleInstance-Lock"
_SERVER_NAME = "UnificadorPDF-SingleInstance"
_CONNECT_TIMEOUT_MS = 150
_CONNECT_RETRIES = 40
_RETRY_DELAY_MS = 100
_ACK_TIMEOUT_MS = 2000
_MESSAGE_DELIMITER = b"\n"
_ACK = b"OK"


class SingleInstanceGuard:
    """Elects one process as the leader via a cross-process shared memory lock.

    The OS releases the shared memory segment when the owning process exits,
    crash included, so a new leader can always be elected on the next launch.
    """

    def __init__(self) -> None:
        self._shared_memory = QSharedMemory(_SHARED_MEMORY_KEY)

    def acquire(self) -> bool:
        if self._shared_memory.attach():
            self._shared_memory.detach()
        return self._shared_memory.create(1)


def send_to_running_instance(paths: list[str]) -> bool:
    payload = json.dumps(paths).encode("utf-8") + _MESSAGE_DELIMITER

    for attempt in range(_CONNECT_RETRIES):
        socket = QLocalSocket()
        socket.connectToServer(_SERVER_NAME)
        if socket.waitForConnected(_CONNECT_TIMEOUT_MS):
            socket.write(payload)
            socket.waitForBytesWritten(_ACK_TIMEOUT_MS)
            # Espera la confirmacion del servidor para asegurarnos de que
            # leyo el mensaje antes de cerrar la conexion (evita perder
            # datos si cerramos el socket demasiado pronto).
            socket.waitForReadyRead(_ACK_TIMEOUT_MS)
            socket.waitForDisconnected(_ACK_TIMEOUT_MS)
            return True

        if attempt < _CONNECT_RETRIES - 1:
            # El lider puede tardar en levantar su QLocalServer si varios
            # procesos arrancan a la vez (p.ej. varios PDF seleccionados en
            # Explorer). Reintentamos en vez de rendirnos al primer fallo.
            time.sleep(_RETRY_DELAY_MS / 1000)

    return False


class SingleInstanceServer(QObject):
    filesReceived = Signal(list)

    def __init__(self, parent: QObject | None = None) -> None:
        super().__init__(parent)
        QLocalServer.removeServer(_SERVER_NAME)
        self._server = QLocalServer(self)
        self._server.newConnection.connect(self._handle_new_connection)
        self._server.listen(_SERVER_NAME)

    def _handle_new_connection(self) -> None:
        socket = self._server.nextPendingConnection()
        if socket is None:
            return

        buffer = bytearray()

        def on_ready_read() -> None:
            buffer.extend(bytes(socket.readAll()))
            if _MESSAGE_DELIMITER not in buffer:
                return

            line, _, _ = buffer.partition(_MESSAGE_DELIMITER)
            try:
                paths = json.loads(line.decode("utf-8"))
            except (json.JSONDecodeError, UnicodeDecodeError):
                paths = None

            if isinstance(paths, list):
                self.filesReceived.emit(paths)

            socket.write(_ACK)
            socket.waitForBytesWritten(1000)
            socket.disconnectFromServer()

        socket.readyRead.connect(on_ready_read)
        socket.disconnected.connect(socket.deleteLater)
