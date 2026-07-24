"""MongoDB async client for document storage."""

from motor.motor_asyncio import AsyncIOMotorClient, AsyncIOMotorDatabase

from app.config import get_settings

settings = get_settings()

_mongo_client: AsyncIOMotorClient | None = None


def get_mongo_client() -> AsyncIOMotorClient:
    """Return singleton MongoDB client."""
    global _mongo_client
    if _mongo_client is None:
        _mongo_client = AsyncIOMotorClient(settings.mongodb_uri)
    return _mongo_client


def get_mongo_db() -> AsyncIOMotorDatabase:
    """Return MongoDB database instance."""
    return get_mongo_client()[settings.mongodb_db]


async def close_mongo_connection() -> None:
    """Close MongoDB connection on application shutdown."""
    global _mongo_client
    if _mongo_client is not None:
        _mongo_client.close()
        _mongo_client = None
