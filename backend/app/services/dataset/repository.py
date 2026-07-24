"""Dataset data access layer."""

from uuid import UUID

from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.database_models import Dataset
from app.services.dataset.enums import DatasetStatus, FileType


class DatasetRepository:
    """Repository for dataset CRUD operations."""

    def __init__(self, session: AsyncSession) -> None:
        self.session = session

    async def create(
        self,
        owner_id: UUID,
        name: str,
        original_filename: str,
        file_path: str,
        file_type: FileType,
        file_size_bytes: int,
        version: int = 1,
        parent_id: UUID | None = None,
        status: DatasetStatus = DatasetStatus.UPLOADED,
    ) -> Dataset:
        """Create a new dataset record."""
        dataset = Dataset(
            owner_id=owner_id,
            name=name,
            original_filename=original_filename,
            file_path=file_path,
            file_type=file_type.value,
            file_size_bytes=file_size_bytes,
            version=version,
            parent_id=parent_id,
            status=status.value,
        )
        self.session.add(dataset)
        await self.session.flush()
        await self.session.refresh(dataset)
        return dataset

    async def get_by_id(self, dataset_id: UUID) -> Dataset | None:
        """Fetch dataset by ID."""
        result = await self.session.execute(
            select(Dataset).where(Dataset.id == dataset_id)
        )
        return result.scalar_one_or_none()

    async def get_by_id_for_owner(
        self,
        dataset_id: UUID,
        owner_id: UUID,
    ) -> Dataset | None:
        """Fetch dataset ensuring ownership."""
        result = await self.session.execute(
            select(Dataset).where(
                Dataset.id == dataset_id,
                Dataset.owner_id == owner_id,
            )
        )
        return result.scalar_one_or_none()

    async def list_by_owner(
        self,
        owner_id: UUID,
        page: int = 1,
        page_size: int = 20,
    ) -> tuple[list[Dataset], int]:
        """List datasets for a user with pagination."""
        count_query = select(func.count()).select_from(Dataset).where(
            Dataset.owner_id == owner_id
        )
        total = (await self.session.execute(count_query)).scalar_one()

        query = (
            select(Dataset)
            .where(Dataset.owner_id == owner_id)
            .order_by(Dataset.created_at.desc())
            .offset((page - 1) * page_size)
            .limit(page_size)
        )
        result = await self.session.execute(query)
        return list(result.scalars().all()), total

    async def get_latest_version_by_name(
        self,
        owner_id: UUID,
        name: str,
    ) -> Dataset | None:
        """Get highest version of a dataset by logical name."""
        result = await self.session.execute(
            select(Dataset)
            .where(Dataset.owner_id == owner_id, Dataset.name == name)
            .order_by(Dataset.version.desc())
            .limit(1)
        )
        return result.scalar_one_or_none()

    async def get_version_history(
        self,
        root_id: UUID,
        owner_id: UUID,
    ) -> list[Dataset]:
        """Get all versions in a dataset lineage."""
        # Find root: walk up parent chain or use self
        dataset = await self.get_by_id_for_owner(root_id, owner_id)
        if not dataset:
            return []

        root = dataset
        while root.parent_id is not None:
            parent = await self.get_by_id(root.parent_id)
            if parent is None:
                break
            root = parent

        # Collect all versions: root + descendants
        all_datasets_result = await self.session.execute(
            select(Dataset).where(Dataset.owner_id == owner_id)
        )
        all_datasets = list(all_datasets_result.scalars().all())

        versions: list[Dataset] = []
        root_id_val = root.id

        def collect_from(parent: Dataset) -> None:
            versions.append(parent)
            for ds in all_datasets:
                if ds.parent_id == parent.id:
                    collect_from(ds)

        collect_from(root)
        versions.sort(key=lambda d: d.version)
        return versions

    async def update(self, dataset: Dataset) -> Dataset:
        """Persist dataset changes."""
        await self.session.flush()
        await self.session.refresh(dataset)
        return dataset

    async def delete(self, dataset: Dataset) -> None:
        """Remove dataset record."""
        await self.session.delete(dataset)
        await self.session.flush()

    async def count_by_owner(self, owner_id: UUID) -> int:
        """Count datasets owned by user."""
        result = await self.session.execute(
            select(func.count()).select_from(Dataset).where(Dataset.owner_id == owner_id)
        )
        return result.scalar_one()
