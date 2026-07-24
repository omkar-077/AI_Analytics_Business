"""Dataset Understanding Agent — autonomous schema and domain detection."""

import logging
from pathlib import Path

from app.agents.base_agent import AgentInput, AgentOutput, AgentStatus, BaseAgent
from app.services.dataset.enums import FileType
from app.services.dataset.file_handler import load_file
from app.utils.data_profiler import profile_dataframe, profile_text_document

logger = logging.getLogger(__name__)


class DatasetUnderstandingAgent(BaseAgent):
    """
    Autonomous agent that analyzes uploaded datasets to detect:
    - Business domain (sales, finance, healthcare, etc.)
    - Column semantic types (categorical, numerical, target, date, text, keys)
    - Primary/foreign key relationships
    - Suggested ML target columns
    - Rich metadata for downstream agents
    """

    name = "dataset_agent"
    description = "Automatically understands dataset structure, domain, and relationships"
    responsibilities = [
        "Detect dataset business domain from column patterns",
        "Classify columns into semantic types",
        "Identify primary keys and foreign key relationships",
        "Suggest target columns for predictive modeling",
        "Generate comprehensive dataset metadata",
        "Support tabular (CSV, Excel, JSON) and document (PDF, DOCX, TXT) files",
    ]
    tools = [
        "pandas",
        "chardet",
        "heuristic_domain_classifier",
        "column_semantic_analyzer",
        "relationship_detector",
    ]

    async def execute(self, agent_input: AgentInput) -> AgentOutput:
        """
        Execute dataset understanding pipeline.

        Input parameters:
            - file_path: str — absolute path to uploaded file
            - file_type: str — FileType enum value

        Output results:
            - understanding: DatasetUnderstandingResult dict
            - encoding: str | None
            - row_count: int | None
            - column_count: int | None
            - is_tabular: bool
        """
        output = AgentOutput(agent_name=self.name, status=AgentStatus.RUNNING)

        try:
            file_path = agent_input.parameters.get("file_path")
            file_type_str = agent_input.parameters.get("file_type")

            if not file_path or not file_type_str:
                return output.mark_failed("Missing file_path or file_type in parameters")

            file_type = FileType(file_type_str)
            path = Path(file_path)

            if not path.exists():
                return output.mark_failed(f"File not found: {file_path}")

            load_result = load_file(path, file_type)

            if load_result.is_tabular and load_result.dataframe is not None:
                df = load_result.dataframe
                understanding = profile_dataframe(df)

                return output.mark_completed({
                    "understanding": understanding.model_dump(mode="json"),
                    "encoding": load_result.encoding,
                    "row_count": len(df),
                    "column_count": len(df.columns),
                    "is_tabular": True,
                })

            # Non-tabular document
            text = load_result.text_content or ""
            filename = path.name
            understanding = profile_text_document(text, filename)

            return output.mark_completed({
                "understanding": understanding.model_dump(mode="json"),
                "encoding": load_result.encoding,
                "row_count": None,
                "column_count": 1,
                "is_tabular": False,
                "text_length": len(text),
            })

        except Exception as exc:
            logger.exception("DatasetUnderstandingAgent failed: %s", exc)
            return output.mark_failed(str(exc))
