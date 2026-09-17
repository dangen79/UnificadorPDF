from __future__ import annotations

from pathlib import Path

from PySide6.QtCore import Qt
from PySide6.QtGui import QImage, QPixmap
from PySide6.QtWidgets import (
    QAbstractItemView,
    QFileDialog,
    QHBoxLayout,
    QLabel,
    QListWidget,
    QListWidgetItem,
    QMainWindow,
    QMessageBox,
    QPushButton,
    QSplitter,
    QVBoxLayout,
    QWidget,
)

from .pdf_ops import (
    PDFOperationError,
    count_pages,
    merge_pdfs,
    normalize_pdf_paths,
    render_first_page,
)


class PDFListWidget(QListWidget):
    def __init__(self, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self.setSelectionMode(QAbstractItemView.SingleSelection)
        self.setDragDropMode(QAbstractItemView.DragDrop)
        self.setDefaultDropAction(Qt.MoveAction)
        self.setAcceptDrops(True)
        self.setDropIndicatorShown(True)

    def dragEnterEvent(self, event) -> None:  # type: ignore[override]
        if event.mimeData().hasUrls():
            event.acceptProposedAction()
            return
        super().dragEnterEvent(event)

    def dragMoveEvent(self, event) -> None:  # type: ignore[override]
        if event.mimeData().hasUrls():
            event.acceptProposedAction()
            return
        super().dragMoveEvent(event)

    def dropEvent(self, event) -> None:  # type: ignore[override]
        if event.mimeData().hasUrls():
            self.parent().handle_external_drop(event.mimeData().urls())  # type: ignore[attr-defined]
            event.acceptProposedAction()
            return
        super().dropEvent(event)


class MainWindow(QMainWindow):
    def __init__(self, config: dict, initial_paths: list[str] | None = None) -> None:
        super().__init__()
        self.cfg = config
        self.setWindowTitle(self.cfg["app_title"])
        self.resize(self.cfg["window_width"], self.cfg["window_height"])

        self.paths_in_list: list[Path] = []

        root = QWidget()
        root_layout = QVBoxLayout(root)

        splitter = QSplitter(Qt.Horizontal)
        left = self._build_left_panel()
        right = self._build_right_panel()
        splitter.addWidget(left)
        splitter.addWidget(right)
        splitter.setSizes([480, 720])

        root_layout.addWidget(splitter)
        self.setCentralWidget(root)

        if initial_paths:
            self._add_paths(initial_paths)

    def _build_left_panel(self) -> QWidget:
        container = QWidget()
        layout = QVBoxLayout(container)

        self.list_widget = PDFListWidget(self)
        self.list_widget.currentItemChanged.connect(self._refresh_preview)
        self.list_widget.model().rowsMoved.connect(self._sync_paths_from_ui)

        button_row_1 = QHBoxLayout()
        add_btn = QPushButton(self.cfg["button_labels"]["add_files"])
        remove_btn = QPushButton(self.cfg["button_labels"]["remove_selected"])
        button_row_1.addWidget(add_btn)
        button_row_1.addWidget(remove_btn)

        button_row_2 = QHBoxLayout()
        up_btn = QPushButton(self.cfg["button_labels"]["move_up"])
        down_btn = QPushButton(self.cfg["button_labels"]["move_down"])
        clear_btn = QPushButton(self.cfg["button_labels"]["clear_all"])
        button_row_2.addWidget(up_btn)
        button_row_2.addWidget(down_btn)
        button_row_2.addWidget(clear_btn)

        merge_btn = QPushButton(self.cfg["button_labels"]["merge"])
        merge_btn.setMinimumHeight(44)

        add_btn.clicked.connect(self._pick_files)
        remove_btn.clicked.connect(self._remove_selected)
        up_btn.clicked.connect(self._move_selected_up)
        down_btn.clicked.connect(self._move_selected_down)
        clear_btn.clicked.connect(self._clear_all)
        merge_btn.clicked.connect(self._merge_now)

        layout.addWidget(self.list_widget)
        layout.addLayout(button_row_1)
        layout.addLayout(button_row_2)
        layout.addWidget(merge_btn)

        return container

    def _build_right_panel(self) -> QWidget:
        container = QWidget()
        layout = QVBoxLayout(container)

        self.preview_title = QLabel("Selecciona un PDF para previsualizar")
        self.preview_title.setWordWrap(True)

        self.preview_info = QLabel("Sin archivo seleccionado")
        self.preview_info.setWordWrap(True)

        self.preview_image = QLabel()
        self.preview_image.setAlignment(Qt.AlignCenter)
        self.preview_image.setMinimumSize(360, 420)
        self.preview_image.setStyleSheet(
            "QLabel { background-color: #f4f4f4; border: 1px solid #cccccc; }"
        )

        layout.addWidget(self.preview_title)
        layout.addWidget(self.preview_info)
        layout.addWidget(self.preview_image, stretch=1)

        return container

    def handle_external_drop(self, urls) -> None:
        paths = [url.toLocalFile() for url in urls]
        self._add_paths(paths)

    def handle_external_files(self, paths: list[str]) -> None:
        self._add_paths(paths)
        self.showNormal()
        self.raise_()
        self.activateWindow()

    def _pick_files(self) -> None:
        files, _ = QFileDialog.getOpenFileNames(
            self,
            "Selecciona PDFs",
            "",
            "PDF Files (*.pdf)",
        )
        if files:
            self._add_paths(files)

    def _add_paths(self, raw_paths: list[str]) -> None:
        normalized = normalize_pdf_paths(raw_paths, self.cfg["supported_extensions"])
        if not normalized:
            return

        dedupe = not self.cfg.get("allow_duplicates", False)
        known = {p.resolve() for p in self.paths_in_list}

        added_count = 0
        for path in normalized:
            if dedupe and path.resolve() in known:
                continue

            page_count = count_pages(path)
            item = QListWidgetItem(f"{path.name} ({page_count} pags)")
            item.setData(Qt.UserRole, str(path))
            self.list_widget.addItem(item)
            self.paths_in_list.append(path)
            known.add(path.resolve())
            added_count += 1

        if added_count and self.list_widget.currentRow() == -1:
            self.list_widget.setCurrentRow(0)

    def _remove_selected(self) -> None:
        row = self.list_widget.currentRow()
        if row < 0:
            return
        self.list_widget.takeItem(row)
        del self.paths_in_list[row]
        self._refresh_preview(None)

    def _move_selected_up(self) -> None:
        row = self.list_widget.currentRow()
        if row <= 0:
            return

        item = self.list_widget.takeItem(row)
        self.list_widget.insertItem(row - 1, item)
        self.paths_in_list[row - 1], self.paths_in_list[row] = (
            self.paths_in_list[row],
            self.paths_in_list[row - 1],
        )
        self.list_widget.setCurrentRow(row - 1)

    def _move_selected_down(self) -> None:
        row = self.list_widget.currentRow()
        if row < 0 or row >= self.list_widget.count() - 1:
            return

        item = self.list_widget.takeItem(row)
        self.list_widget.insertItem(row + 1, item)
        self.paths_in_list[row + 1], self.paths_in_list[row] = (
            self.paths_in_list[row],
            self.paths_in_list[row + 1],
        )
        self.list_widget.setCurrentRow(row + 1)

    def _clear_all(self) -> None:
        self.list_widget.clear()
        self.paths_in_list.clear()
        self._refresh_preview(None)

    def _sync_paths_from_ui(self) -> None:
        refreshed: list[Path] = []
        for index in range(self.list_widget.count()):
            item = self.list_widget.item(index)
            refreshed.append(Path(item.data(Qt.UserRole)))
        self.paths_in_list = refreshed

    def _refresh_preview(self, current: QListWidgetItem | None) -> None:
        if current is None:
            current = self.list_widget.currentItem()

        if current is None:
            self.preview_title.setText("Selecciona un PDF para previsualizar")
            self.preview_info.setText("Sin archivo seleccionado")
            self.preview_image.clear()
            return

        path = Path(current.data(Qt.UserRole))
        self.preview_title.setText(path.name)

        try:
            page_count = count_pages(path)
            self.preview_info.setText(f"{path}\nPaginas: {page_count}")

            pix = render_first_page(path, zoom=float(self.cfg["preview_zoom"]))
            image = QImage(
                pix.samples,
                pix.width,
                pix.height,
                pix.stride,
                QImage.Format_RGB888,
            )
            qpix = QPixmap.fromImage(image)
            self.preview_image.setPixmap(
                qpix.scaled(
                    self.preview_image.size(),
                    Qt.KeepAspectRatio,
                    Qt.SmoothTransformation,
                )
            )
        except PDFOperationError as exc:
            self.preview_info.setText(str(exc))
            self.preview_image.clear()

    def resizeEvent(self, event) -> None:  # type: ignore[override]
        super().resizeEvent(event)
        self._refresh_preview(self.list_widget.currentItem())

    def _merge_now(self) -> None:
        if not self.paths_in_list:
            QMessageBox.warning(self, "Atencion", "Agrega al menos un PDF.")
            return

        output, _ = QFileDialog.getSaveFileName(
            self,
            "Guardar PDF unificado",
            self.cfg["default_output_filename"],
            "PDF Files (*.pdf)",
        )
        if not output:
            return

        output_path = Path(output)
        if output_path.suffix.lower() != ".pdf":
            output_path = output_path.with_suffix(".pdf")

        try:
            merge_pdfs(self.paths_in_list, output_path)
            QMessageBox.information(
                self,
                "Proceso completado",
                f"PDF generado correctamente:\n{output_path}",
            )
        except PDFOperationError as exc:
            QMessageBox.critical(self, "Error", str(exc))
