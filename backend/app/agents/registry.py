"""Agent registry and orchestration metadata."""

from app.agents.dataset_agent import DatasetUnderstandingAgent

# Phase 3+: Cleaning Agent, EDA Agent
# Phase 4+: Forecast Agent, Explainability Agent
# Phase 5+: Dashboard Agent, Recommendation Agent, Report Agent
# Phase 6+: RAG Agent

AGENT_REGISTRY: dict[str, type] = {
    "dataset_agent": DatasetUnderstandingAgent,
}

AGENT_PHASES: dict[str, str] = {
    "dataset_agent": "Phase 2 - Dataset Understanding",
    "cleaning_agent": "Phase 3 - Data Cleaning",
    "eda_agent": "Phase 3 - Exploratory Data Analysis",
    "forecast_agent": "Phase 4 - Predictive Analytics",
    "explainability_agent": "Phase 4 - SHAP Explainability",
    "dashboard_agent": "Phase 5 - Dashboard Generation",
    "recommendation_agent": "Phase 5 - Business Recommendations",
    "report_agent": "Phase 5 - Executive Reports",
    "rag_agent": "Phase 6 - RAG Document Q&A",
}


def get_agent_instance(name: str):
    """Instantiate a registered agent by name."""
    agent_cls = AGENT_REGISTRY.get(name)
    if agent_cls is None:
        raise ValueError(f"Unknown agent: {name}")
    return agent_cls()


def list_agents() -> list[dict]:
    """Return metadata for all agents (implemented and planned)."""
    agents = []
    for name, phase in AGENT_PHASES.items():
        if name in AGENT_REGISTRY:
            instance = get_agent_instance(name)
            info = instance.get_info()
            info["phase"] = phase
            info["status"] = "active"
        else:
            info = {
                "name": name,
                "phase": phase,
                "status": "planned",
                "description": f"Scheduled for {phase}",
                "responsibilities": [],
                "tools": [],
            }
        agents.append(info)
    return agents
