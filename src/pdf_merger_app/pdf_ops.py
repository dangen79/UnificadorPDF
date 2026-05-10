from __future__ import annotations

from pathlib import Path
from typing import Iterable, List

import fitz
from pypdf import PdfReader, PdfWriter


class PDFOperationError(RuntimeError):
    pass


def normalize_pdf_paths(raw_paths: Iterable[str], supported_extensions: list[str]) -> List[Path]:
    normalized: list[Path] = []
    allowed = {ext.lower() for ext in supported_extensions}

    for raw in raw_paths:
        candidate = Path(raw).expanduser().resolve()
        if candidate.suffix.lower() in allowed and candidate.exists():
            normalized.append(candidate)

    return normalized


def count_pages(pdf_path: Path) -> int:
    try:
        reader = PdfReader(str(pdf_path))
        return len(reader.pages)
    except Exception as exc:  # pragma: no cover - wrapped for UI handling
        raise PDFOperationError(f"No se pudo leer {pdf_path.name}: {exc}") from exc


def merge_pdfs(ordered_paths: list[Path], output_path: Path) -> None:
    if not ordered_paths:
        raise PDFOperationError("No hay archivos para unificar.")

    writer = PdfWriter()
    try:
        for pdf_path in ordered_paths:
            writer.append(str(pdf_path))

        output_path.parent.mkdir(parents=True, exist_ok=True)
        with output_path.open("wb") as out_file:
            writer.write(out_file)
    except Exception as exc:  # pragma: no cover - wrapped for UI handling
        raise PDFOperationError(f"Error al generar el PDF: {exc}") from exc
    finally:
        writer.close()


def render_first_page(pdf_path: Path, zoom: float = 1.25) -> fitz.Pixmap:
    try:
        document = fitz.open(pdf_path)
        page = document[0]
        matrix = fitz.Matrix(zoom, zoom)
        pix = page.get_pixmap(matrix=matrix, alpha=False)
        document.close()
        return pix
    except Exception as exc:  # pragma: no cover - wrapped for UI handling
        raise PDFOperationError(f"No se pudo renderizar vista previa de {pdf_path.name}: {exc}") from exc
