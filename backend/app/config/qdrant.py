"""Qdrant vector database client for RAG embeddings."""

from qdrant_client import QdrantClient
from qdrant_client.models import Distance, VectorParams

from app.config import get_settings

settings = get_settings()

_qdrant_client: QdrantClient | None = None


def get_qdrant_client() -> QdrantClient:
    """Return singleton Qdrant client."""
    global _qdrant_client
    if _qdrant_client is None:
        _qdrant_client = QdrantClient(
            host=settings.qdrant_host,
            port=settings.qdrant_port,
        )
    return _qdrant_client


def ensure_qdrant_collection(vector_size: int = 1536) -> None:
    """Create Qdrant collection if it does not exist."""
    client = get_qdrant_client()
    collections = [c.name for c in client.get_collections().collections]
    if settings.qdrant_collection not in collections:
        client.create_collection(
            collection_name=settings.qdrant_collection,
            vectors_config=VectorParams(size=vector_size, distance=Distance.COSINE),
        )
