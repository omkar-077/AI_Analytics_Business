"""MongoDB storage for detailed dataset profiles."""

from datetime import UTC, datetime
from typing import Any
from uuid import UUID

from app.config.mongodb import get_mongo_db
from app.services.dataset.schemas import DatasetUnderstandingResult


class DatasetProfileStore:
    """Store and retrieve rich dataset understanding metadata in MongoDB."""

    COLLECTION = "dataset_profiles"

    def __init__(self) -> None:
        self._db = get_mongo_db()

    @property
    def collection(self):
        return self._db[self.COLLECTION]

    async def save_profile(
        self,
        dataset_id: UUID,
        owner_id: UUID,
        understanding: DatasetUnderstandingResult,
        extra: dict[str, Any] | None = None,
    ) -> None:
        """Upsert dataset understanding profile."""
        document = {
            "dataset_id": str(dataset_id),
            "owner_id": str(owner_id),
            "understanding": understanding.model_dump(mode="json"),
            "updated_at": datetime.now(UTC),
        }
        if extra:
            document.update(extra)

        await self.collection.update_one(
            {"dataset_id": str(dataset_id)},
            {"$set": document, "$setOnInsert": {"created_at": datetime.now(UTC)}},
            upsert=True,
        )

    async def get_profile(self, dataset_id: UUID) -> dict[str, Any] | None:
        """Retrieve profile by dataset ID."""
        doc = await self.collection.find_one({"dataset_id": str(dataset_id)})
        return doc

    async def get_understanding(self, dataset_id: UUID) -> DatasetUnderstandingResult | None:
        """Retrieve parsed understanding result."""
        doc = await self.get_profile(dataset_id)
        if not doc or "understanding" not in doc:
            return None
        return DatasetUnderstandingResult.model_validate(doc["understanding"])

    async def delete_profile(self, dataset_id: UUID) -> None:
        """Remove profile when dataset is deleted."""
        await self.collection.delete_one({"dataset_id": str(dataset_id)})
