"""Tests for dataset upload and management API."""

import io
from unittest.mock import AsyncMock, patch

import pytest
from httpx import AsyncClient

SAMPLE_CSV = b"""customer_id,product,revenue,order_date,churn
1,Widget A,1500.00,2024-01-15,0
2,Widget B,2300.50,2024-02-20,1
3,Widget A,980.00,2024-03-10,0
4,Widget C,4200.00,2024-04-05,0
5,Widget B,1100.00,2024-05-12,1
"""


@pytest.fixture
def mock_profile_store():
    """In-memory mock for MongoDB profile store."""
    storage: dict = {}

    async def save_profile(dataset_id, owner_id, understanding, extra=None):
        storage[str(dataset_id)] = understanding.model_dump(mode="json")

    async def get_understanding(dataset_id):
        from app.services.dataset.schemas import DatasetUnderstandingResult

        data = storage.get(str(dataset_id))
        if data:
            return DatasetUnderstandingResult.model_validate(data)
        return None

    async def delete_profile(dataset_id):
        storage.pop(str(dataset_id), None)

    with patch("app.services.dataset.service.DatasetProfileStore") as mock_cls:
        instance = mock_cls.return_value
        instance.save_profile = AsyncMock(side_effect=save_profile)
        instance.get_understanding = AsyncMock(side_effect=get_understanding)
        instance.delete_profile = AsyncMock(side_effect=delete_profile)
        yield instance


@pytest.mark.asyncio
async def test_upload_csv_dataset(client: AsyncClient, analyst_headers: dict, mock_profile_store):
    """Upload CSV and verify understanding agent runs."""
    files = {"file": ("sales_data.csv", io.BytesIO(SAMPLE_CSV), "text/csv")}
    response = await client.post(
        "/api/v1/datasets/upload",
        files=files,
        headers=analyst_headers,
    )
    assert response.status_code == 201
    data = response.json()
    assert data["dataset"]["status"] == "analyzed"
    assert data["dataset"]["row_count"] == 5
    assert data["dataset"]["column_count"] == 5
    assert data["dataset"]["dataset_domain"] == "sales"


@pytest.mark.asyncio
async def test_upload_requires_analyst_role(client: AsyncClient, auth_headers: dict, mock_profile_store):
    """Viewer role cannot upload datasets."""
    files = {"file": ("data.csv", io.BytesIO(SAMPLE_CSV), "text/csv")}
    response = await client.post(
        "/api/v1/datasets/upload",
        files=files,
        headers=auth_headers,
    )
    assert response.status_code == 403


@pytest.mark.asyncio
async def test_list_datasets(client: AsyncClient, analyst_headers: dict, mock_profile_store):
    """List datasets returns uploaded items."""
    files = {"file": ("sales.csv", io.BytesIO(SAMPLE_CSV), "text/csv")}
    await client.post("/api/v1/datasets/upload", files=files, headers=analyst_headers)

    response = await client.get("/api/v1/datasets", headers=analyst_headers)
    assert response.status_code == 200
    data = response.json()
    assert data["total"] >= 1
    assert len(data["items"]) >= 1


@pytest.mark.asyncio
async def test_dataset_preview(client: AsyncClient, analyst_headers: dict, mock_profile_store):
    """Preview returns tabular rows."""
    files = {"file": ("sales.csv", io.BytesIO(SAMPLE_CSV), "text/csv")}
    upload_resp = await client.post(
        "/api/v1/datasets/upload", files=files, headers=analyst_headers
    )
    dataset_id = upload_resp.json()["dataset"]["id"]

    response = await client.get(
        f"/api/v1/datasets/{dataset_id}/preview",
        headers=analyst_headers,
    )
    assert response.status_code == 200
    preview = response.json()
    assert preview["total_rows"] == 5
    assert "customer_id" in preview["columns"]
    assert len(preview["rows"]) == 5


@pytest.mark.asyncio
async def test_dataset_detail_with_understanding(
    client: AsyncClient, analyst_headers: dict, mock_profile_store
):
    """Detail endpoint includes understanding metadata."""
    files = {"file": ("sales.csv", io.BytesIO(SAMPLE_CSV), "text/csv")}
    upload_resp = await client.post(
        "/api/v1/datasets/upload", files=files, headers=analyst_headers
    )
    dataset_id = upload_resp.json()["dataset"]["id"]

    response = await client.get(
        f"/api/v1/datasets/{dataset_id}",
        headers=analyst_headers,
    )
    assert response.status_code == 200
    detail = response.json()
    assert detail["understanding"] is not None
    assert detail["understanding"]["dataset_domain"] == "sales"
    assert len(detail["understanding"]["columns"]) == 5


@pytest.mark.asyncio
async def test_invalid_file_type_rejected(client: AsyncClient, analyst_headers: dict):
    """Unsupported file types are rejected."""
    files = {"file": ("malware.exe", io.BytesIO(b"bad"), "application/octet-stream")}
    response = await client.post(
        "/api/v1/datasets/upload",
        files=files,
        headers=analyst_headers,
    )
    assert response.status_code == 400


@pytest.mark.asyncio
async def test_delete_dataset(client: AsyncClient, analyst_headers: dict, mock_profile_store):
    """Delete removes dataset."""
    files = {"file": ("temp.csv", io.BytesIO(SAMPLE_CSV), "text/csv")}
    upload_resp = await client.post(
        "/api/v1/datasets/upload", files=files, headers=analyst_headers
    )
    dataset_id = upload_resp.json()["dataset"]["id"]

    delete_resp = await client.delete(
        f"/api/v1/datasets/{dataset_id}",
        headers=analyst_headers,
    )
    assert delete_resp.status_code == 204

    get_resp = await client.get(
        f"/api/v1/datasets/{dataset_id}",
        headers=analyst_headers,
    )
    assert get_resp.status_code == 404


@pytest.mark.asyncio
async def test_list_agents(client: AsyncClient):
    """Agents endpoint returns registry."""
    response = await client.get("/api/v1/agents")
    assert response.status_code == 200
    agents = response.json()
    assert any(a["name"] == "dataset_agent" for a in agents)
    dataset_agent = next(a for a in agents if a["name"] == "dataset_agent")
    assert dataset_agent["status"] == "active"
