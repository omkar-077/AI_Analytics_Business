"""Dataset upload and management API routes."""

from uuid import UUID

from fastapi import APIRouter, Depends, File, Form, Query, UploadFile, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.config.database import get_db
from app.dependencies.auth import get_current_user, require_analyst
from app.models.database_models import User
from app.services.dataset.schemas import (
    DatasetDetailResponse,
    DatasetListResponse,
    DatasetPreviewResponse,
    DatasetUploadResponse,
    DatasetVersionHistoryResponse,
    MultiUploadResponse,
)
from app.services.dataset.service import DatasetService

router = APIRouter(prefix="/datasets", tags=["Datasets"])


def get_dataset_service(db: AsyncSession = Depends(get_db)) -> DatasetService:
    """Provide DatasetService with injected database session."""
    return DatasetService(db)


@router.post(
    "/upload",
    response_model=DatasetUploadResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Upload a single dataset",
)
async def upload_dataset(
    file: UploadFile = File(..., description="Dataset file (CSV, Excel, JSON, TXT, PDF, DOCX)"),
    name: str | None = Form(None, description="Logical dataset name (defaults to filename)"),
    parent_dataset_id: UUID | None = Form(None, description="Parent dataset ID for versioning"),
    current_user: User = Depends(require_analyst),
    service: DatasetService = Depends(get_dataset_service),
) -> DatasetUploadResponse:
    """
    Upload a dataset file with automatic encoding detection and understanding.

    Requires Analyst role or higher. Triggers the Dataset Understanding Agent
    to detect domain, column types, and relationships.
    """
    return await service.upload_dataset(
        user=current_user,
        file=file,
        name=name,
        parent_dataset_id=parent_dataset_id,
    )


@router.post(
    "/upload/multiple",
    response_model=MultiUploadResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Upload multiple datasets",
)
async def upload_multiple_datasets(
    files: list[UploadFile] = File(..., description="Multiple dataset files"),
    current_user: User = Depends(require_analyst),
    service: DatasetService = Depends(get_dataset_service),
) -> MultiUploadResponse:
    """Batch upload multiple dataset files."""
    return await service.upload_multiple(current_user, files)


@router.get(
    "",
    response_model=DatasetListResponse,
    summary="List user datasets",
)
async def list_datasets(
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    current_user: User = Depends(get_current_user),
    service: DatasetService = Depends(get_dataset_service),
) -> DatasetListResponse:
    """List all datasets owned by the current user."""
    return await service.list_datasets(current_user, page, page_size)


@router.get(
    "/{dataset_id}",
    response_model=DatasetDetailResponse,
    summary="Get dataset details",
)
async def get_dataset(
    dataset_id: UUID,
    current_user: User = Depends(get_current_user),
    service: DatasetService = Depends(get_dataset_service),
) -> DatasetDetailResponse:
    """Get dataset metadata including understanding agent results."""
    return await service.get_dataset(current_user, dataset_id)


@router.get(
    "/{dataset_id}/preview",
    response_model=DatasetPreviewResponse,
    summary="Preview dataset rows",
)
async def preview_dataset(
    dataset_id: UUID,
    limit: int = Query(50, ge=1, le=500),
    current_user: User = Depends(get_current_user),
    service: DatasetService = Depends(get_dataset_service),
) -> DatasetPreviewResponse:
    """Return tabular preview of dataset contents."""
    return await service.get_preview(current_user, dataset_id, limit)


@router.get(
    "/{dataset_id}/versions",
    response_model=DatasetVersionHistoryResponse,
    summary="Get dataset version history",
)
async def get_version_history(
    dataset_id: UUID,
    current_user: User = Depends(get_current_user),
    service: DatasetService = Depends(get_dataset_service),
) -> DatasetVersionHistoryResponse:
    """Return upload history and versions for a dataset lineage."""
    return await service.get_version_history(current_user, dataset_id)


@router.post(
    "/{dataset_id}/reanalyze",
    response_model=DatasetDetailResponse,
    summary="Re-run dataset understanding agent",
)
async def reanalyze_dataset(
    dataset_id: UUID,
    current_user: User = Depends(require_analyst),
    service: DatasetService = Depends(get_dataset_service),
) -> DatasetDetailResponse:
    """Re-run the Dataset Understanding Agent on an existing dataset."""
    return await service.reanalyze(current_user, dataset_id)


@router.delete(
    "/{dataset_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Delete dataset",
)
async def delete_dataset(
    dataset_id: UUID,
    current_user: User = Depends(require_analyst),
    service: DatasetService = Depends(get_dataset_service),
) -> None:
    """Delete a dataset and its associated files and profiles."""
    await service.delete_dataset(current_user, dataset_id)
