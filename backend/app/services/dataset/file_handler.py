"""Load and parse uploaded dataset files into pandas DataFrames."""

import io
import json
from pathlib import Path

import chardet
import pandas as pd
from docx import Document
import fitz  # PyMuPDF

from app.services.dataset.enums import FileType


class FileLoadResult:
    """Result of loading a file into analyzable form."""

    def __init__(
        self,
        dataframe: pd.DataFrame | None = None,
        encoding: str | None = None,
        text_content: str | None = None,
        is_tabular: bool = True,
    ) -> None:
        self.dataframe = dataframe
        self.encoding = encoding
        self.text_content = text_content
        self.is_tabular = is_tabular


def detect_encoding(raw_bytes: bytes) -> str:
    """Detect text file encoding using chardet."""
    result = chardet.detect(raw_bytes)
    encoding = result.get("encoding") or "utf-8"
    # Normalize common aliases
    if encoding.lower() in ("ascii", "iso-8859-1", "windows-1252"):
        return encoding
    return encoding if result.get("confidence", 0) > 0.5 else "utf-8"


def load_csv(content: bytes) -> FileLoadResult:
    """Load CSV with automatic encoding detection."""
    encoding = detect_encoding(content)
    text = content.decode(encoding, errors="replace")
    df = pd.read_csv(io.StringIO(text))
    return FileLoadResult(dataframe=df, encoding=encoding, is_tabular=True)


def load_excel(content: bytes) -> FileLoadResult:
    """Load Excel file (first sheet)."""
    df = pd.read_excel(io.BytesIO(content), engine="openpyxl")
    return FileLoadResult(dataframe=df, encoding="utf-8", is_tabular=True)


def load_json(content: bytes) -> FileLoadResult:
    """Load JSON as tabular data when possible."""
    encoding = detect_encoding(content)
    text = content.decode(encoding, errors="replace")
    data = json.loads(text)

    if isinstance(data, list):
        df = pd.json_normalize(data)
    elif isinstance(data, dict):
        # Try common nested structures
        if "data" in data and isinstance(data["data"], list):
            df = pd.json_normalize(data["data"])
        elif "records" in data and isinstance(data["records"], list):
            df = pd.json_normalize(data["records"])
        else:
            df = pd.json_normalize(data)
    else:
        raise ValueError("JSON must be an object or array for tabular analysis")

    return FileLoadResult(dataframe=df, encoding=encoding, is_tabular=True)


def load_txt(content: bytes) -> FileLoadResult:
    """Load TXT — attempt CSV/delimited parse, else store as text."""
    encoding = detect_encoding(content)
    text = content.decode(encoding, errors="replace")

    # Try common delimiters
    for delimiter in [",", "\t", "|", ";"]:
        try:
            df = pd.read_csv(io.StringIO(text), delimiter=delimiter)
            if df.shape[1] > 1:
                return FileLoadResult(dataframe=df, encoding=encoding, is_tabular=True)
        except Exception:
            continue

    return FileLoadResult(
        text_content=text,
        encoding=encoding,
        is_tabular=False,
    )


def load_pdf(content: bytes) -> FileLoadResult:
    """Extract text from PDF for document analysis."""
    doc = fitz.open(stream=content, filetype="pdf")
    pages_text: list[str] = []
    for page in doc:
        pages_text.append(page.get_text())
    doc.close()
    full_text = "\n".join(pages_text)
    return FileLoadResult(text_content=full_text, encoding="utf-8", is_tabular=False)


def load_docx(content: bytes) -> FileLoadResult:
    """Extract text from DOCX document."""
    doc = Document(io.BytesIO(content))
    paragraphs = [p.text for p in doc.paragraphs if p.text.strip()]
    full_text = "\n".join(paragraphs)
    return FileLoadResult(text_content=full_text, encoding="utf-8", is_tabular=False)


def load_file(file_path: Path, file_type: FileType) -> FileLoadResult:
    """Load file from disk based on type."""
    content = file_path.read_bytes()

    loaders = {
        FileType.CSV: load_csv,
        FileType.EXCEL: load_excel,
        FileType.JSON: load_json,
        FileType.TXT: load_txt,
        FileType.PDF: load_pdf,
        FileType.DOCX: load_docx,
    }

    loader = loaders.get(file_type)
    if loader is None:
        raise ValueError(f"No loader for file type: {file_type}")

    return loader(content)


def dataframe_preview(df: pd.DataFrame, limit: int = 50) -> tuple[list[str], list[dict]]:
    """Generate preview rows with JSON-serializable values."""
    preview_df = df.head(limit).copy()

    # Convert non-serializable types to strings
    for col in preview_df.columns:
        if preview_df[col].dtype == "object":
            preview_df[col] = preview_df[col].apply(
                lambda x: str(x) if pd.notna(x) else None
            )

    columns = [str(c) for c in preview_df.columns.tolist()]
    rows = preview_df.where(preview_df.notna(), None).to_dict(orient="records")
    return columns, rows
