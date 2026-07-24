"""Dataset domain enums."""

import enum


class FileType(str, enum.Enum):
    """Supported upload file types."""

    CSV = "csv"
    EXCEL = "excel"
    JSON = "json"
    TXT = "txt"
    PDF = "pdf"
    DOCX = "docx"

    @classmethod
    def from_extension(cls, extension: str) -> "FileType | None":
        """Map file extension to FileType."""
        mapping = {
            ".csv": cls.CSV,
            ".xlsx": cls.EXCEL,
            ".xls": cls.EXCEL,
            ".json": cls.JSON,
            ".txt": cls.TXT,
            ".pdf": cls.PDF,
            ".docx": cls.DOCX,
        }
        return mapping.get(extension.lower())

    @classmethod
    def allowed_extensions(cls) -> set[str]:
        """Return set of allowed file extensions."""
        return {".csv", ".xlsx", ".xls", ".json", ".txt", ".pdf", ".docx"}

    @classmethod
    def allowed_mime_types(cls) -> set[str]:
        """Return set of allowed MIME types for validation."""
        return {
            "text/csv",
            "application/csv",
            "application/vnd.ms-excel",
            "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
            "application/json",
            "text/plain",
            "application/pdf",
            "application/vnd.openxmlformats-officedocument.wordprocessingml.document",
            "application/octet-stream",
        }


class DatasetStatus(str, enum.Enum):
    """Dataset processing lifecycle status."""

    UPLOADED = "uploaded"
    PROCESSING = "processing"
    ANALYZED = "analyzed"
    FAILED = "failed"


class DatasetDomain(str, enum.Enum):
    """Automatically detected business domain of a dataset."""

    SALES = "sales"
    FINANCE = "finance"
    HEALTHCARE = "healthcare"
    HR = "hr"
    RETAIL = "retail"
    EDUCATION = "education"
    MANUFACTURING = "manufacturing"
    GENERAL = "general"


class ColumnSemanticType(str, enum.Enum):
    """Semantic classification of dataset columns."""

    CATEGORICAL = "categorical"
    NUMERICAL = "numerical"
    TARGET = "target"
    DATE = "date"
    TEXT = "text"
    PRIMARY_KEY = "primary_key"
    FOREIGN_KEY = "foreign_key"
    BOOLEAN = "boolean"
    IDENTIFIER = "identifier"
