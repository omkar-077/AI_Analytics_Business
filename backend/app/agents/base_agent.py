"""Base agent interface for multi-agent architecture."""

from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from datetime import UTC, datetime
from enum import Enum
from typing import Any
from uuid import UUID, uuid4


class AgentStatus(str, Enum):
    """Agent execution status."""

    PENDING = "pending"
    RUNNING = "running"
    COMPLETED = "completed"
    FAILED = "failed"


@dataclass
class AgentInput:
    """Standard input contract for all agents."""

    dataset_id: UUID | None = None
    user_id: UUID | None = None
    parameters: dict[str, Any] = field(default_factory=dict)
    context: dict[str, Any] = field(default_factory=dict)


@dataclass
class AgentOutput:
    """Standard output contract for all agents."""

    agent_name: str
    status: AgentStatus
    results: dict[str, Any] = field(default_factory=dict)
    metadata: dict[str, Any] = field(default_factory=dict)
    errors: list[str] = field(default_factory=list)
    execution_id: UUID = field(default_factory=uuid4)
    started_at: datetime = field(default_factory=lambda: datetime.now(UTC))
    completed_at: datetime | None = None

    def mark_completed(self, results: dict[str, Any]) -> "AgentOutput":
        """Mark agent execution as completed with results."""
        self.status = AgentStatus.COMPLETED
        self.results = results
        self.completed_at = datetime.now(UTC)
        return self

    def mark_failed(self, error: str) -> "AgentOutput":
        """Mark agent execution as failed."""
        self.status = AgentStatus.FAILED
        self.errors.append(error)
        self.completed_at = datetime.now(UTC)
        return self


class BaseAgent(ABC):
    """
    Abstract base class for all BI platform agents.

    Each agent must define:
    - name: Unique agent identifier
    - description: Human-readable description
    - responsibilities: List of agent duties
    - tools: List of tools/capabilities used
    - execute(): Main execution method
    """

    name: str = "base_agent"
    description: str = "Base agent interface"
    responsibilities: list[str] = []
    tools: list[str] = []

    @abstractmethod
    async def execute(self, agent_input: AgentInput) -> AgentOutput:
        """Execute the agent's primary task."""
        pass

    def get_info(self) -> dict[str, Any]:
        """Return agent metadata for documentation and orchestration."""
        return {
            "name": self.name,
            "description": self.description,
            "responsibilities": self.responsibilities,
            "tools": self.tools,
        }
