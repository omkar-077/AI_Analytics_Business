"""Tests for Dataset Understanding Agent."""

import tempfile
from pathlib import Path
from uuid import uuid4

import pandas as pd
import pytest

from app.agents.base_agent import AgentInput, AgentStatus
from app.agents.dataset_agent import DatasetUnderstandingAgent
from app.services.dataset.enums import DatasetDomain


@pytest.fixture
def sample_sales_csv(tmp_path: Path) -> Path:
    """Create a temporary sales CSV file."""
    df = pd.DataFrame({
        "order_id": [1, 2, 3, 4, 5],
        "customer_id": [101, 102, 103, 104, 105],
        "product_name": ["A", "B", "A", "C", "B"],
        "revenue": [100.0, 200.0, 150.0, 300.0, 250.0],
        "order_date": ["2024-01-01", "2024-01-02", "2024-01-03", "2024-01-04", "2024-01-05"],
        "churn": [0, 1, 0, 0, 1],
    })
    path = tmp_path / "sales.csv"
    df.to_csv(path, index=False)
    return path


@pytest.fixture
def sample_hr_csv(tmp_path: Path) -> Path:
    """Create a temporary HR CSV file."""
    df = pd.DataFrame({
        "employee_id": [1, 2, 3],
        "department": ["Engineering", "Sales", "HR"],
        "salary": [90000, 75000, 65000],
        "hire_date": ["2020-01-15", "2019-06-01", "2021-03-20"],
        "performance_score": [4.5, 3.8, 4.2],
    })
    path = tmp_path / "hr.csv"
    df.to_csv(path, index=False)
    return path


@pytest.mark.asyncio
async def test_agent_detects_sales_domain(sample_sales_csv: Path):
    """Agent should classify sales dataset correctly."""
    agent = DatasetUnderstandingAgent()
    agent_input = AgentInput(
        dataset_id=uuid4(),
        parameters={"file_path": str(sample_sales_csv), "file_type": "csv"},
    )

    output = await agent.execute(agent_input)
    assert output.status == AgentStatus.COMPLETED
    assert output.results["row_count"] == 5
    assert output.results["column_count"] == 6

    understanding = output.results["understanding"]
    assert understanding["dataset_domain"] in ("sales", "retail", "general")
    assert len(understanding["columns"]) == 6


@pytest.mark.asyncio
async def test_agent_detects_hr_domain(sample_hr_csv: Path):
    """Agent should classify HR dataset."""
    agent = DatasetUnderstandingAgent()
    agent_input = AgentInput(
        dataset_id=uuid4(),
        parameters={"file_path": str(sample_hr_csv), "file_type": "csv"},
    )

    output = await agent.execute(agent_input)
    assert output.status == AgentStatus.COMPLETED
    understanding = output.results["understanding"]
    assert understanding["dataset_domain"] == DatasetDomain.HR.value


@pytest.mark.asyncio
async def test_agent_fails_missing_file():
    """Agent returns failed status for missing files."""
    agent = DatasetUnderstandingAgent()
    agent_input = AgentInput(
        dataset_id=uuid4(),
        parameters={"file_path": "/nonexistent/file.csv", "file_type": "csv"},
    )

    output = await agent.execute(agent_input)
    assert output.status == AgentStatus.FAILED
    assert len(output.errors) > 0


@pytest.mark.asyncio
async def test_agent_info_metadata():
    """Agent exposes correct metadata."""
    agent = DatasetUnderstandingAgent()
    info = agent.get_info()
    assert info["name"] == "dataset_agent"
    assert len(info["responsibilities"]) > 0
    assert len(info["tools"]) > 0
