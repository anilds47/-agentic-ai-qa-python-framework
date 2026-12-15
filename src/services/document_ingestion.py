import base64
import logging
from pathlib import Path

from openpyxl import load_workbook
from pypdf import PdfReader
from docx import Document


LOGGER = logging.getLogger(__name__)

SUPPORTED_DOCUMENT_EXTENSIONS = {".pdf", ".docx", ".xlsx"}
SUPPORTED_IMAGE_EXTENSIONS = {
    ".png",
    ".jpg",
    ".jpeg",
    ".bmp",
    ".gif",
    ".tif",
    ".tiff",
    ".webp",
}
SUPPORTED_EXTENSIONS = SUPPORTED_DOCUMENT_EXTENSIONS | SUPPORTED_IMAGE_EXTENSIONS


class IngestedDocument:
    def __init__(self, path: Path, text: str, image_base64: str | None = None):
        self.path = path
        self.text = text
        self.image_base64 = image_base64


class DocumentIngestionError(ValueError):
    pass


def read_pdf(path: Path) -> str:
    try:
        reader = PdfReader(str(path))
        return "\n".join(
            page_text
            for page in reader.pages
            if (page_text := (page.extract_text() or "").strip())
        )
    except Exception as exc:
        raise DocumentIngestionError(f"Unable to read PDF '{path.name}'") from exc


def read_docx(path: Path) -> str:
    try:
        document = Document(str(path))
        paragraphs = [paragraph.text.strip() for paragraph in document.paragraphs]
        table_cells = [
            " | ".join(cell.text.strip() for cell in row.cells)
            for table in document.tables
            for row in table.rows
        ]
        return "\n".join(line for line in paragraphs + table_cells if line)
    except Exception as exc:
        raise DocumentIngestionError(f"Unable to read DOCX '{path.name}'") from exc


def read_xlsx(path: Path) -> str:
    try:
        workbook = load_workbook(path, read_only=True, data_only=True)
        sections: list[str] = []
        for worksheet in workbook.worksheets:
            sections.append(f"[Worksheet: {worksheet.title}]")
            for row in worksheet.iter_rows(values_only=True):
                values = ["" if value is None else str(value) for value in row]
                if any(values):
                    sections.append(" | ".join(values))
        workbook.close()
        return "\n".join(sections)
    except Exception as exc:
        raise DocumentIngestionError(f"Unable to read XLSX '{path.name}'") from exc


def ingest_file(path: str | Path) -> IngestedDocument:
    source = Path(path)
    if not source.is_file():
        raise DocumentIngestionError(f"Input file does not exist: {source}")

    extension = source.suffix.lower()
    if extension not in SUPPORTED_EXTENSIONS:
        raise DocumentIngestionError(
            f"Unsupported input type '{extension or '<none>'}'. "
            f"Supported types: {', '.join(sorted(SUPPORTED_EXTENSIONS))}"
        )

    if extension == ".pdf":
        text = read_pdf(source)
    elif extension == ".docx":
        text = read_docx(source)
    elif extension == ".xlsx":
        text = read_xlsx(source)
    else:
        try:
            image_base64 = base64.b64encode(source.read_bytes()).decode("ascii")
        except OSError as exc:
            raise DocumentIngestionError(
                f"Unable to read screenshot '{source.name}'"
            ) from exc
        text = (
            f"[Screenshot: {source.name}] Analyze visible requirements, labels, "
            "validation text and workflow behavior. Do not infer unseen business rules."
        )
        LOGGER.info("Ingested screenshot %s", source)
        return IngestedDocument(source, text, image_base64)

    if not text.strip():
        raise DocumentIngestionError(f"No readable requirement text found in '{source.name}'")
    LOGGER.info("Ingested text document %s", source)
    return IngestedDocument(source, text)


def ingest_inputs(paths: list[str | Path]) -> tuple[str, list[str]]:
    sections: list[str] = []
    images: list[str] = []

    for path in paths:
        document = ingest_file(path)
        sections.append(f"[Source: {document.path.name}]\n{document.text}")
        if document.image_base64:
            images.append(document.image_base64)

    return "\n\n".join(sections), images
