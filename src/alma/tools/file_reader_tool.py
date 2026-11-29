
from pathlib import Path
from tempfile import NamedTemporaryFile
from zipfile import ZipFile, BadZipFile
from shutil import copyfileobj
import logging
import os
import stat

from langchain_core.tools import tool
from langchain_core.tools import ToolException
from pypdf import PdfReader
from pypdf.errors import PdfReadError
from docx import Document
from openpyxl import load_workbook


# --------------------------------------------------
# CONFIGURATION
# --------------------------------------------------

MAX_FILE_SIZE = 10 * 1024 * 1024          # 10 MB
MAX_TEXT_LENGTH = 20_000                  # Characters
MAX_ARCHIVE_SIZE = 50 * 1024 * 1024       # 50 MB uncompressed
MAX_ARCHIVE_FILES = 5_000
MAX_COMPRESSION_RATIO = 200

MAX_PDF_PAGES = 500
MAX_XLSX_SHEETS = 20
MAX_XLSX_ROWS = 10_000
MAX_XLSX_COLUMNS = 100
MAX_XLSX_CELLS = 200_000

SUPPORTED_EXTENSIONS = {
    ".txt",
    ".md",
    ".pdf",
    ".docx",
    ".xlsx",
}


# --------------------------------------------------
# LOGGING
# --------------------------------------------------

logger = logging.getLogger(__name__)

if not logger.handlers:
    handler = logging.StreamHandler()
    handler.setFormatter(
        logging.Formatter(
            "%(asctime)s | %(levelname)s | %(name)s | %(message)s"
        )
    )
    logger.addHandler(handler)

logger.setLevel(logging.INFO)
logger.propagate = False


# --------------------------------------------------
# PERMISSION REGISTRY
# --------------------------------------------------

# Temporary in-memory registry.
# Production application should move authorization
# into a dedicated permission manager.

APPROVED_FILES: dict[Path, tuple] = {}


def get_file_identity(path: Path) -> tuple:
    """Return metadata used to detect file changes."""

    file_stat = path.stat()

    return (
        file_stat.st_dev,
        file_stat.st_ino,
        file_stat.st_size,
        file_stat.st_mtime_ns,
        file_stat.st_ctime_ns,
    )


def validate_file_path(file_path: str) -> Path:
    """Validate and resolve a local file path."""

    if not file_path or not file_path.strip():
        raise ValueError("File path cannot be empty.")

    raw_path = Path(file_path).expanduser()

    # Reject symbolic links in the supplied path.
    current = raw_path.absolute()

    for part in [current, *current.parents]:
        if part.is_symlink():
            raise ValueError("Symbolic links are not allowed.")

    path = raw_path.resolve(strict=True)

    if not path.is_file():
        raise ValueError("The selected path is not a regular file.")

    if path.suffix.lower() not in SUPPORTED_EXTENSIONS:
        raise ValueError("Unsupported file format.")

    file_stat = path.stat()

    if not stat.S_ISREG(file_stat.st_mode):
        raise ValueError("Only regular files are supported.")

    if file_stat.st_size > MAX_FILE_SIZE:
        raise ValueError("File exceeds the 10 MB size limit.")

    return path


def approve_file_access(file_path: str) -> Path:
    """Register explicit user approval for one file."""

    path = validate_file_path(file_path)

    APPROVED_FILES[path] = get_file_identity(path)

    logger.info("File access approved: %s", path.name)

    return path


def verify_file_permission(path: Path) -> None:
    """Verify approval and ensure the file has not changed."""

    approved_identity = APPROVED_FILES.get(path)

    if approved_identity is None:
        raise PermissionError(
            "User has not approved access to this file."
        )

    current_identity = get_file_identity(path)

    if current_identity != approved_identity:
        APPROVED_FILES.pop(path, None)

        raise PermissionError(
            "File changed after approval. Please approve it again."
        )


# --------------------------------------------------
# SAFE FILE SNAPSHOT
# --------------------------------------------------

def create_file_snapshot(path: Path) -> Path:
    """
    Copy an approved file into a temporary snapshot.

    Extractors process the snapshot rather than repeatedly
    reopening the original file.
    """

    verify_file_permission(path)

    original_identity = get_file_identity(path)

    temp_file = NamedTemporaryFile(
        suffix=path.suffix.lower(),
        delete=False,
    )

    temp_path = Path(temp_file.name)

    try:
        with path.open("rb") as source, temp_file:
            copied_size = 0

            while True:
                chunk = source.read(64 * 1024)

                if not chunk:
                    break

                copied_size += len(chunk)

                if copied_size > MAX_FILE_SIZE:
                    raise ValueError(
                        "File exceeded the maximum allowed size."
                    )

                temp_file.write(chunk)

        # Detect common modifications during copying.
        if get_file_identity(path) != original_identity:
            raise PermissionError(
                "File changed while being read."
            )

        if copied_size != original_identity[2]:
            raise PermissionError(
                "File size changed while being read."
            )

        return temp_path

    except Exception:
        temp_path.unlink(missing_ok=True)
        raise


# --------------------------------------------------
# CONTENT LIMITER
# --------------------------------------------------

class TextCollector:
    """Collect extracted text without exceeding a character limit."""

    def __init__(self, max_length: int = MAX_TEXT_LENGTH):
        self.max_length = max_length
        self.parts = []
        self.length = 0
        self.truncated = False

    def add(self, text: str) -> None:
        if not text:
            return

        remaining = self.max_length - self.length

        if remaining <= 0:
            self.truncated = True
            return

        if len(text) > remaining:
            self.parts.append(text[:remaining])
            self.length += remaining
            self.truncated = True
            return

        self.parts.append(text)
        self.length += len(text)

    def result(self) -> str:
        output = "".join(self.parts)

        if self.truncated:
            output += (
                "\n\n[Content truncated: maximum extraction "
                "length reached.]"
            )

        return output


# --------------------------------------------------
# ARCHIVE VALIDATION
# --------------------------------------------------

def validate_archive(path: Path) -> None:
    """Check ZIP-based documents before parsing."""

    try:
        with ZipFile(path) as archive:
            entries = archive.infolist()

            if len(entries) > MAX_ARCHIVE_FILES:
                raise ValueError(
                    "Document contains too many archive entries."
                )

            total_uncompressed = 0

            for entry in entries:
                if entry.flag_bits & 0x1:
                    raise ValueError(
                        "Encrypted document archives are not supported."
                    )

                total_uncompressed += entry.file_size

                if total_uncompressed > MAX_ARCHIVE_SIZE:
                    raise ValueError(
                        "Document expands beyond the allowed size."
                    )

                if entry.file_size > 0:
                    if entry.compress_size == 0:
                        raise ValueError(
                            "Invalid compressed archive entry."
                        )

                    ratio = entry.file_size / entry.compress_size

                    if ratio > MAX_COMPRESSION_RATIO:
                        raise ValueError(
                            "Suspicious compression ratio detected."
                        )

    except BadZipFile as error:
        raise ValueError(
            "The document is corrupted or not a valid ZIP-based file."
        ) from error


# --------------------------------------------------
# TXT AND MARKDOWN
# --------------------------------------------------

def extract_txt(path: Path, collector: TextCollector) -> None:
    with path.open(
        "r",
        encoding="utf-8-sig",
        errors="replace",
    ) as file:
        while not collector.truncated:
            chunk = file.read(4096)

            if not chunk:
                break

            collector.add(chunk)


# --------------------------------------------------
# PDF
# --------------------------------------------------

def extract_pdf(path: Path, collector: TextCollector) -> None:
    reader = PdfReader(str(path), strict=False)

    if reader.is_encrypted:
        raise ValueError(
            "Password-protected PDFs are not supported."
        )

    if len(reader.pages) > MAX_PDF_PAGES:
        raise ValueError(
            f"PDF exceeds the {MAX_PDF_PAGES}-page limit."
        )

    for page_number, page in enumerate(reader.pages, start=1):
        if collector.truncated:
            break

        collector.add(f"\nPage {page_number}:\n")

        try:
            page_text = page.extract_text() or ""
        except Exception as error:
            logger.warning(
                "Could not extract PDF page %s: %s",
                page_number,
                type(error).__name__,
            )
            page_text = "[Page extraction failed]"

        collector.add(page_text)


# --------------------------------------------------
# DOCX
# --------------------------------------------------

def extract_docx(path: Path, collector: TextCollector) -> None:
    validate_archive(path)

    document = Document(str(path))

    for paragraph in document.paragraphs:
        if collector.truncated:
            break

        text = paragraph.text.strip()

        if text:
            collector.add(text + "\n")

    for table_number, table in enumerate(document.tables, start=1):
        if collector.truncated:
            break

        collector.add(f"\nTable {table_number}:\n")

        for row in table.rows:
            if collector.truncated:
                break

            cells = [cell.text.strip() for cell in row.cells]

            collector.add(" | ".join(cells) + "\n")


# --------------------------------------------------
# XLSX
# --------------------------------------------------

def extract_xlsx(path: Path, collector: TextCollector) -> None:
    validate_archive(path)

    workbook = load_workbook(
        filename=path,
        read_only=True,
        data_only=True,
    )

    try:
        if len(workbook.worksheets) > MAX_XLSX_SHEETS:
            raise ValueError(
                f"Excel file exceeds the {MAX_XLSX_SHEETS}-sheet limit."
            )

        total_cells = 0

        for sheet in workbook.worksheets:
            if collector.truncated:
                break

            collector.add(f"\nSheet: {sheet.title}\n")

            for row_number, row in enumerate(
                sheet.iter_rows(values_only=True),
                start=1,
            ):
                if collector.truncated:
                    break

                if row_number > MAX_XLSX_ROWS:
                    collector.add(
                        "\n[Sheet row limit reached.]\n"
                    )
                    break

                if len(row) > MAX_XLSX_COLUMNS:
                    raise ValueError(
                        "Excel sheet exceeds the column limit."
                    )

                total_cells += len(row)

                if total_cells > MAX_XLSX_CELLS:
                    collector.add(
                        "\n[Workbook cell limit reached.]\n"
                    )
                    return

                values = [
                    str(value) if value is not None else ""
                    for value in row
                ]

                if any(values):
                    collector.add(" | ".join(values) + "\n")

    finally:
        workbook.close()


# --------------------------------------------------
# EXTRACTION ROUTER
# --------------------------------------------------

def extract_file(path: Path) -> str:
    """Select the correct extractor for a supported file."""

    collector = TextCollector()
    extension = path.suffix.lower()

    if extension in {".txt", ".md"}:
        extract_txt(path, collector)

    elif extension == ".pdf":
        extract_pdf(path, collector)

    elif extension == ".docx":
        extract_docx(path, collector)

    elif extension == ".xlsx":
        extract_xlsx(path, collector)

    else:
        raise ValueError("Unsupported file format.")

    return collector.result()


# --------------------------------------------------
# LANGCHAIN TOOL
# --------------------------------------------------

@tool
def file_reader(file_path: str) -> str:
    """
    Read an explicitly approved TXT, MD, PDF, DOCX or XLSX file.

    Only files approved by the application's permission layer
    can be read.
    """

    snapshot_path = None

    try:
        path = validate_file_path(file_path)

        verify_file_permission(path)

        snapshot_path = create_file_snapshot(path)

        content = extract_file(snapshot_path)

        if not content.strip():
            return "No readable content found in this file."

        logger.info(
            "File read successfully: %s | Extracted characters: %s",
            path.name,
            len(content),
        )

        return content

    except (ValueError, PermissionError, FileNotFoundError) as error:
        logger.warning(
            "File reading rejected: %s",
            type(error).__name__,
        )
        raise ToolException(str(error)) from error

    except Exception as error:
        logger.exception(
            "Unexpected file reader failure."
        )
        raise ToolException(
            "Unable to read this file. It may be corrupted, "
            "unsupported or invalid."
        ) from error

    finally:
        if snapshot_path is not None:
            snapshot_path.unlink(missing_ok=True)


# --------------------------------------------------
# LOCAL MANUAL TESTING
# --------------------------------------------------

if __name__ == "__main__":
    selected_file = input("Enter file path: ").strip().strip('"')

    try:
        path = approve_file_access(selected_file)

        print(f"\nALma wants to read: {path}")
        permission = input("Allow access? (yes/no): ").strip().lower()

        if permission != "yes":
            APPROVED_FILES.pop(path, None)
            print("Access denied by user.")

        else:
            result = file_reader.invoke(
                {"file_path": str(path)}
            )

            print("\nExtracted content:\n")
            print(result)

    except Exception as error:
        print(f"\nError: {error}")
