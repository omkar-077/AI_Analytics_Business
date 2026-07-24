"""Dataset upload and management business logic."""

import json
import logging
import shutil
from pathlib import Path
from uuid import UUID, uuid4

import aiofiles
from fastapi import HTTPException, UploadFile, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.agents.dataset_agent import DatasetUnderstandingAgent
from app.config import get_settings
from app.models.database_models import Dataset, Notification, User
from app.services.dataset.enums import DatasetDomain, DatasetStatus, FileType
from app.services.dataset.file_handler import dataframe_preview, load_file
from app.services.dataset.profile_store import DatasetProfileStore
from app.services.dataset.repository import DatasetRepository
from app.services.dataset.schemas import (
    DatasetDetailResponse,
    DatasetListResponse,
    DatasetPreviewResponse,
    DatasetResponse,
    DatasetUnderstandingResult,
    DatasetUploadResponse,
    DatasetVersionHistoryItem,
    DatasetVersionHistoryResponse,
    MultiUploadResponse,
)
from app.utils.file_validation import sanitize_filename, validate_file_size, validate_upload_file

settings = get_settings()
logger = logging.getLogger(__name__)


class DatasetService:
    """Handles dataset upload, versioning, preview, and agent orchestration."""

    def __init__(self, session: AsyncSession) -> None:
        self.session = session
        self.repo = DatasetRepository(session)
        self.profile_store = DatasetProfileStore()
        self.understanding_agent = DatasetUnderstandingAgent()

    def _upload_dir_for_user(self, user_id: UUID) -> Path:
        """Ensure user-specific upload directory exists."""
        path = Path(settings.upload_dir) / str(user_id)
        path.mkdir(parents=True, exist_ok=True)
        return path

    def _to_response(self, dataset: Dataset) -> DatasetResponse:
        """Convert ORM model to API response."""
        return DatasetResponse(
            id=dataset.id,
            name=dataset.name,
            original_filename=dataset.original_filename,
            file_type=FileType(dataset.file_type),
            file_size_bytes=dataset.file_size_bytes,
            version=dataset.version,
            status=DatasetStatus(dataset.status),
            encoding=dataset.encoding,
            row_count=dataset.row_count,
            column_count=dataset.column_count,
            dataset_domain=DatasetDomain(dataset.dataset_domain) if dataset.dataset_domain else None,
            parent_id=dataset.parent_id,
            processing_error=dataset.processing_error,
            created_at=dataset.created_at,
            updated_at=dataset.updated_at,
        )

    async def _create_notification(
        self,
        user_id: UUID,
        title: str,
        message: str,
        notification_type: str,
    ) -> None:
        """Create user notification for dataset events."""
        notification = Notification(
            user_id=user_id,
            title=title,
            message=message,
            notification_type=notification_type,
        )
        self.session.add(notification)

    async def upload_dataset(
        self,
        user: User,
        file: UploadFile,
        name: str | None = None,
        parent_dataset_id: UUID | None = None,
    ) -> DatasetUploadResponse:
        """Upload a single dataset file and trigger understanding agent."""
        file_type, _ = validate_upload_file(file)
        content = await file.read()
        await validate_file_size(content)

        safe_filename = sanitize_filename(file.filename or "upload")
        logical_name = name or Path(safe_filename).stem

        # Versioning logic
        version = 1
        parent_id: UUID | None = None

        if parent_dataset_id:
            parent_dataset = await self.repo.get_by_id_for_owner(parent_dataset_id, user.id)
            if not parent_dataset:
                raise HTTPException(
                    status_code=status.HTTP_404_NOT_FOUND,
                    detail="Parent dataset not found",
                )
            logical_name = parent_dataset.name
            parent_id = parent_dataset.parent_id or parent_dataset.id
            latest = await self.repo.get_latest_version_by_name(user.id, logical_name)
            version = (latest.version + 1) if latest else 2
        else:
            existing = await self.repo.get_latest_version_by_name(user.id, logical_name)
            if existing:
                parent_id = existing.parent_id or existing.id
                version = existing.version + 1

        # Save file to disk
        user_dir = self._upload_dir_for_user(user.id)
        stored_name = f"{uuid4()}_{safe_filename}"
        file_path = user_dir / stored_name

        async with aiofiles.open(file_path, "wb") as out_file:
            await out_file.write(content)

        dataset = await self.repo.create(
            owner_id=user.id,
            name=logical_name,
            original_filename=safe_filename,
            file_path=str(file_path),
            file_type=file_type,
            file_size_bytes=len(content),
            version=version,
            parent_id=parent_id,
            status=DatasetStatus.PROCESSING,
        )

        await self.session.commit()

        # Run understanding agent
        try:
            await self._run_understanding(dataset, user.id)
            await self._create_notification(
                user_id=user.id,
                title="Dataset analyzed",
                message=f"'{logical_name}' (v{version}) has been analyzed successfully.",
                notification_type="dataset_processed",
            )
            await self.session.commit()
        except Exception as exc:
            logger.exception("Dataset understanding failed: %s", exc)
            dataset.status = DatasetStatus.FAILED.value
            dataset.processing_error = str(exc)
            await self.repo.update(dataset)
            await self._create_notification(
                user_id=user.id,
                title="Dataset processing failed",
                message=f"'{logical_name}' failed: {exc}",
                notification_type="dataset_error",
            )
            await self.session.commit()

        await self.session.refresh(dataset)
        return DatasetUploadResponse(
            dataset=self._to_response(dataset),
            message=f"Dataset '{logical_name}' v{version} uploaded and processed",
        )

    async def upload_multiple(
        self,
        user: User,
        files: list[UploadFile],
    ) -> MultiUploadResponse:
        """Upload multiple dataset files."""
        uploaded: list[DatasetResponse] = []
        failed: list[dict[str, str]] = []

        for file in files:
            try:
                result = await self.upload_dataset(user, file)
                uploaded.append(result.dataset)
            except HTTPException as exc:
                failed.append({
                    "filename": file.filename or "unknown",
                    "error": exc.detail if isinstance(exc.detail, str) else str(exc.detail),
                })
            except Exception as exc:
                failed.append({
                    "filename": file.filename or "unknown",
                    "error": str(exc),
                })

        return MultiUploadResponse(
            uploaded=uploaded,
            failed=failed,
            total_uploaded=len(uploaded),
            total_failed=len(failed),
        )

    async def _run_understanding(self, dataset: Dataset, owner_id: UUID) -> None:
        """Execute dataset understanding agent and persist results."""
        from app.agents.base_agent import AgentInput

        agent_input = AgentInput(
            dataset_id=dataset.id,
            user_id=owner_id,
            parameters={"file_path": dataset.file_path, "file_type": dataset.file_type},
        )

        output = await self.understanding_agent.execute(agent_input)

        if output.status.value == "failed":
            raise RuntimeError("; ".join(output.errors) or "Understanding agent failed")

        understanding = DatasetUnderstandingResult.model_validate(output.results["understanding"])

        dataset.status = DatasetStatus.ANALYZED.value
        dataset.dataset_domain = understanding.dataset_domain.value
        dataset.encoding = output.results.get("encoding")
        dataset.row_count = output.results.get("row_count")
        dataset.column_count = output.results.get("column_count")
        dataset.metadata_json = json.dumps(understanding.model_dump(mode="json"))
        dataset.processing_error = None

        await self.repo.update(dataset)
        await self.profile_store.save_profile(dataset.id, owner_id, understanding)

    async def list_datasets(
        self,
        user: User,
        page: int = 1,
        page_size: int = 20,
    ) -> DatasetListResponse:
        """List user's datasets."""
        items, total = await self.repo.list_by_owner(user.id, page, page_size)
        return DatasetListResponse(
            items=[self._to_response(ds) for ds in items],
            total=total,
            page=page,
            page_size=page_size,
        )

    async def get_dataset(self, user: User, dataset_id: UUID) -> DatasetDetailResponse:
        """Get dataset with understanding metadata."""
        dataset = await self.repo.get_by_id_for_owner(dataset_id, user.id)
        if not dataset:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Dataset not found")

        understanding = await self.profile_store.get_understanding(dataset_id)
        if understanding is None and dataset.metadata_json:
            understanding = DatasetUnderstandingResult.model_validate(
                json.loads(dataset.metadata_json)
            )

        base = self._to_response(dataset)
        return DatasetDetailResponse(**base.model_dump(), understanding=understanding)

    async def get_preview(
        self,
        user: User,
        dataset_id: UUID,
        limit: int = 50,
    ) -> DatasetPreviewResponse:
        """Return tabular preview of dataset."""
        dataset = await self.repo.get_by_id_for_owner(dataset_id, user.id)
        if not dataset:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Dataset not found")

        file_type = FileType(dataset.file_type)
        load_result = load_file(Path(dataset.file_path), file_type)

        if not load_result.is_tabular or load_result.dataframe is None:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Preview not available for non-tabular documents. Use RAG in Phase 6.",
            )

        df = load_result.dataframe
        columns, rows = dataframe_preview(df, limit=limit)

        return DatasetPreviewResponse(
            columns=columns,
            rows=rows,
            total_rows=len(df),
            preview_limit=limit,
        )

    async def get_version_history(
        self,
        user: User,
        dataset_id: UUID,
    ) -> DatasetVersionHistoryResponse:
        """Return version history for dataset lineage."""
        versions = await self.repo.get_version_history(dataset_id, user.id)
        if not versions:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Dataset not found")

        root_id = versions[0].parent_id or versions[0].id
        if versions[0].parent_id is None:
            root_id = versions[0].id
        else:
            root_id = versions[0].id
            while versions[0].parent_id:
                parent = await self.repo.get_by_id(versions[0].parent_id)
                if parent and parent.parent_id is None:
                    root_id = parent.id
                    break
                if parent:
                    versions.insert(0, parent)

        # Re-fetch clean history
        history = await self.repo.get_version_history(dataset_id, user.id)
        root = history[0]
        while root.parent_id:
            p = await self.repo.get_by_id(root.parent_id)
            if p:
                root = p
            else:
                break

        return DatasetVersionHistoryResponse(
            root_id=root.id,
            versions=[
                DatasetVersionHistoryItem(
                    id=ds.id,
                    version=ds.version,
                    original_filename=ds.original_filename,
                    status=DatasetStatus(ds.status),
                    created_at=ds.created_at,
                )
                for ds in history
            ],
        )

    async def delete_dataset(self, user: User, dataset_id: UUID) -> None:
        """Delete dataset file and records."""
        dataset = await self.repo.get_by_id_for_owner(dataset_id, user.id)
        if not dataset:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Dataset not found")

        file_path = Path(dataset.file_path)
        if file_path.exists():
            file_path.unlink()

        await self.profile_store.delete_profile(dataset_id)
        await self.repo.delete(dataset)
        await self.session.commit()

    async def reanalyze(self, user: User, dataset_id: UUID) -> DatasetDetailResponse:
        """Re-run understanding agent on existing dataset."""
        dataset = await self.repo.get_by_id_for_owner(dataset_id, user.id)
        if not dataset:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Dataset not found")

        dataset.status = DatasetStatus.PROCESSING.value
        await self.repo.update(dataset)
        await self.session.commit()

        try:
            await self._run_understanding(dataset, user.id)
            await self.session.commit()
        except Exception as exc:
            dataset.status = DatasetStatus.FAILED.value
            dataset.processing_error = str(exc)
            await self.repo.update(dataset)
            await self.session.commit()
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=f"Re-analysis failed: {exc}",
            ) from exc

        return await self.get_dataset(user, dataset_id)
