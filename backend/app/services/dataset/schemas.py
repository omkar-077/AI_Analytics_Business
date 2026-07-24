"""Pydantic schemas for dataset operations."""

from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, Field

from app.services.dataset.enums import ColumnSemanticType, DatasetDomain, DatasetStatus, FileType


class ColumnProfile(BaseModel):
    """Profile of a single dataset column."""

    name: str
    dtype: str
    semantic_type: ColumnSemanticType
    null_count: int = 0
    null_percentage: float = 0.0
    unique_count: int = 0
    sample_values: list[str] = Field(default_factory=list)
    min_value: float | None = None
    max_value: float | None = None
    mean_value: float | None = None
    referenced_column: str | None = None
    is_potential_key: bool = False


class RelationshipHint(BaseModel):
    """Detected relationship between columns or tables."""

    source_column: str
    target_column: str
    relationship_type: str
    confidence: float = Field(ge=0.0, le=1.0)


class DatasetUnderstandingResult(BaseModel):
    """Output from the Dataset Understanding Agent."""

    dataset_domain: DatasetDomain
    domain_confidence: float = Field(ge=0.0, le=1.0)
    columns: list[ColumnProfile]
    relationships: list[RelationshipHint] = Field(default_factory=list)
    suggested_target_column: str | None = None
    primary_key_candidates: list[str] = Field(default_factory=list)
    foreign_key_candidates: list[str] = Field(default_factory=list)
    summary: str = ""


class DatasetResponse(BaseModel):
    """Dataset metadata returned to clients."""

    id: UUID
    name: str
    original_filename: str
    file_type: FileType
    file_size_bytes: int
    version: int
    status: DatasetStatus
    encoding: str | None = None
    row_count: int | None = None
    column_count: int | None = None
    dataset_domain: DatasetDomain | None = None
    parent_id: UUID | None = None
    processing_error: str | None = None
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}


class DatasetDetailResponse(DatasetResponse):
    """Dataset with full understanding metadata."""

    understanding: DatasetUnderstandingResult | None = None


class DatasetPreviewResponse(BaseModel):
    """Tabular preview of dataset contents."""

    columns: list[str]
    rows: list[dict[str, str | int | float | bool | None]]
    total_rows: int
    preview_limit: int


class DatasetUploadResponse(BaseModel):
    """Response after successful upload."""

    dataset: DatasetResponse
    message: str = "Dataset uploaded successfully"


class DatasetListResponse(BaseModel):
    """Paginated dataset list."""

    items: list[DatasetResponse]
    total: int
    page: int
    page_size: int


class DatasetVersionHistoryItem(BaseModel):
    """Single entry in dataset version history."""

    id: UUID
    version: int
    original_filename: str
    status: DatasetStatus
    created_at: datetime


class DatasetVersionHistoryResponse(BaseModel):
    """Version history for a dataset lineage."""

    root_id: UUID
    versions: list[DatasetVersionHistoryItem]


class MultiUploadResponse(BaseModel):
    """Response for batch upload."""

    uploaded: list[DatasetResponse]
    failed: list[dict[str, str]]
    total_uploaded: int
    total_failed: int
