"""Column profiling and domain detection heuristics."""

import re
from typing import Any

import pandas as pd

from app.services.dataset.enums import ColumnSemanticType, DatasetDomain
from app.services.dataset.schemas import ColumnProfile, DatasetUnderstandingResult, RelationshipHint

# Domain keyword patterns for automatic classification
DOMAIN_KEYWORDS: dict[DatasetDomain, list[str]] = {
    DatasetDomain.SALES: [
        "sales", "revenue", "order", "customer", "product", "quantity",
        "discount", "invoice", "deal", "pipeline", "quota", "commission",
    ],
    DatasetDomain.FINANCE: [
        "profit", "loss", "expense", "budget", "balance", "asset", "liability",
        "cash", "tax", "interest", "dividend", "equity", "debit", "credit",
    ],
    DatasetDomain.HEALTHCARE: [
        "patient", "diagnosis", "treatment", "hospital", "doctor", "medication",
        "symptom", "icd", "procedure", "clinical", "lab", "prescription",
    ],
    DatasetDomain.HR: [
        "employee", "salary", "department", "hire", "tenure", "performance",
        "attendance", "leave", "position", "manager", "payroll", "benefit",
    ],
    DatasetDomain.RETAIL: [
        "store", "sku", "inventory", "stock", "category", "brand", "basket",
        "checkout", "merchandise", "shelf", "supplier", "warehouse",
    ],
    DatasetDomain.EDUCATION: [
        "student", "course", "grade", "score", "enrollment", "faculty",
        "semester", "gpa", "attendance", "subject", "school", "exam",
    ],
    DatasetDomain.MANUFACTURING: [
        "production", "machine", "defect", "batch", "quality", "throughput",
        "downtime", "assembly", "plant", "shift", "yield", "maintenance",
    ],
}

TARGET_KEYWORDS = [
    "target", "label", "churn", "outcome", "class", "y", "response",
    "converted", "fraud", "default", "success", "failure", "status",
]

DATE_KEYWORDS = [
    "date", "time", "timestamp", "created", "updated", "year", "month",
    "day", "period", "quarter", "week", "datetime", "dob", "birth",
]

ID_KEYWORDS = ["id", "uuid", "key", "code", "number", "ref", "reference"]

FK_SUFFIXES = ["_id", "_key", "_code", "_ref"]


def _normalize_col(name: str) -> str:
    return re.sub(r"[^a-z0-9]", "", name.lower())


def detect_domain(column_names: list[str]) -> tuple[DatasetDomain, float]:
    """Detect business domain from column name keywords."""
    normalized = " ".join(_normalize_col(c) for c in column_names)
    scores: dict[DatasetDomain, float] = {domain: 0.0 for domain in DatasetDomain}

    for domain, keywords in DOMAIN_KEYWORDS.items():
        for keyword in keywords:
            if keyword in normalized:
                scores[domain] += 1.0

    best_domain = max(scores, key=lambda d: scores[d])
    best_score = scores[best_domain]

    if best_score == 0:
        return DatasetDomain.GENERAL, 0.5

    total = sum(scores.values())
    confidence = min(best_score / max(total, 1), 1.0)
    return best_domain, round(confidence, 3)


def classify_column(
    series: pd.Series,
    column_name: str,
    all_columns: list[str],
) -> ColumnProfile:
    """Classify a single column's semantic type and statistics."""
    name_lower = column_name.lower()
    name_norm = _normalize_col(column_name)
    null_count = int(series.isna().sum())
    total = len(series)
    null_pct = round((null_count / total * 100) if total > 0 else 0, 2)
    unique_count = int(series.nunique(dropna=True))

    sample_values = (
        series.dropna()
        .astype(str)
        .head(5)
        .tolist()
    )

    semantic_type = ColumnSemanticType.CATEGORICAL
    is_potential_key = False
    referenced_column: str | None = None
    min_val = max_val = mean_val = None

    # Primary key detection
    if unique_count == total and null_count == 0:
        if any(kw in name_norm for kw in ID_KEYWORDS) or name_lower.endswith("_id"):
            semantic_type = ColumnSemanticType.PRIMARY_KEY
            is_potential_key = True
        elif pd.api.types.is_integer_dtype(series):
            semantic_type = ColumnSemanticType.IDENTIFIER
            is_potential_key = True

    # Foreign key detection
    for other_col in all_columns:
        if other_col == column_name:
            continue
        other_norm = _normalize_col(other_col)
        if (
            name_lower.endswith("_id")
            and (other_norm == name_norm.replace("id", "") or other_col.lower() == name_lower.replace("_id", ""))
        ):
            semantic_type = ColumnSemanticType.FOREIGN_KEY
            referenced_column = other_col
            break
        for suffix in FK_SUFFIXES:
            if name_lower.endswith(suffix):
                base = name_lower[: -len(suffix)]
                if base in other_norm or other_norm.startswith(base):
                    semantic_type = ColumnSemanticType.FOREIGN_KEY
                    referenced_column = other_col
                    break

    # Target column
    if any(kw in name_lower for kw in TARGET_KEYWORDS):
        semantic_type = ColumnSemanticType.TARGET

    # Date detection
    elif any(kw in name_lower for kw in DATE_KEYWORDS):
        semantic_type = ColumnSemanticType.DATE
    elif pd.api.types.is_datetime64_any_dtype(series):
        semantic_type = ColumnSemanticType.DATE
    else:
        # Try parsing as date
        if series.dtype == "object" and total > 0:
            sample = series.dropna().head(20)
            try:
                parsed = pd.to_datetime(sample, errors="coerce")
                if parsed.notna().sum() / len(sample) > 0.8:
                    semantic_type = ColumnSemanticType.DATE
            except Exception:
                pass

    # Numerical
    if semantic_type not in (
        ColumnSemanticType.PRIMARY_KEY,
        ColumnSemanticType.FOREIGN_KEY,
        ColumnSemanticType.TARGET,
        ColumnSemanticType.DATE,
    ):
        if pd.api.types.is_numeric_dtype(series):
            semantic_type = ColumnSemanticType.NUMERICAL
            numeric = series.dropna()
            if len(numeric) > 0:
                min_val = float(numeric.min())
                max_val = float(numeric.max())
                mean_val = round(float(numeric.mean()), 4)
        elif unique_count <= 20 and unique_count < total * 0.5:
            semantic_type = ColumnSemanticType.CATEGORICAL
        elif series.dtype == "object":
            avg_len = series.dropna().astype(str).str.len().mean()
            if avg_len and avg_len > 50:
                semantic_type = ColumnSemanticType.TEXT
            else:
                semantic_type = ColumnSemanticType.CATEGORICAL

    # Boolean
    if unique_count <= 2 and pd.api.types.is_bool_dtype(series):
        semantic_type = ColumnSemanticType.BOOLEAN

    return ColumnProfile(
        name=column_name,
        dtype=str(series.dtype),
        semantic_type=semantic_type,
        null_count=null_count,
        null_percentage=null_pct,
        unique_count=unique_count,
        sample_values=sample_values,
        min_value=min_val,
        max_value=max_val,
        mean_value=mean_val,
        referenced_column=referenced_column,
        is_potential_key=is_potential_key,
    )


def detect_relationships(columns: list[ColumnProfile]) -> list[RelationshipHint]:
    """Infer relationships from foreign key columns."""
    relationships: list[RelationshipHint] = []
    for col in columns:
        if col.semantic_type == ColumnSemanticType.FOREIGN_KEY and col.referenced_column:
            relationships.append(
                RelationshipHint(
                    source_column=col.name,
                    target_column=col.referenced_column,
                    relationship_type="many_to_one",
                    confidence=0.85,
                )
            )
    return relationships


def suggest_target_column(columns: list[ColumnProfile]) -> str | None:
    """Suggest the most likely ML target column."""
    for col in columns:
        if col.semantic_type == ColumnSemanticType.TARGET:
            return col.name

    # Heuristic: binary categorical at end of name patterns
    for col in columns:
        name = col.name.lower()
        if any(kw in name for kw in ["churn", "fraud", "default", "converted", "success"]):
            return col.name

    return None


def profile_dataframe(df: pd.DataFrame) -> DatasetUnderstandingResult:
    """Full dataset understanding pipeline on a DataFrame."""
    column_names = [str(c) for c in df.columns.tolist()]
    domain, confidence = detect_domain(column_names)

    columns = [
        classify_column(df[col], col, column_names)
        for col in column_names
    ]

    relationships = detect_relationships(columns)
    target = suggest_target_column(columns)

    pk_candidates = [c.name for c in columns if c.semantic_type == ColumnSemanticType.PRIMARY_KEY]
    fk_candidates = [c.name for c in columns if c.semantic_type == ColumnSemanticType.FOREIGN_KEY]

    cat_count = sum(1 for c in columns if c.semantic_type == ColumnSemanticType.CATEGORICAL)
    num_count = sum(1 for c in columns if c.semantic_type == ColumnSemanticType.NUMERICAL)

    summary = (
        f"Detected {domain.value} dataset with {len(columns)} columns "
        f"({num_count} numerical, {cat_count} categorical). "
        f"{len(df)} rows analyzed."
    )

    return DatasetUnderstandingResult(
        dataset_domain=domain,
        domain_confidence=confidence,
        columns=columns,
        relationships=relationships,
        suggested_target_column=target,
        primary_key_candidates=pk_candidates,
        foreign_key_candidates=fk_candidates,
        summary=summary,
    )


def profile_text_document(text: str, filename: str) -> DatasetUnderstandingResult:
    """Create metadata profile for non-tabular documents."""
    word_count = len(text.split())
    line_count = len(text.splitlines())

    columns = [
        ColumnProfile(
            name="document_content",
            dtype="text",
            semantic_type=ColumnSemanticType.TEXT,
            unique_count=1,
            sample_values=[text[:200] + "..." if len(text) > 200 else text],
        )
    ]

    return DatasetUnderstandingResult(
        dataset_domain=DatasetDomain.GENERAL,
        domain_confidence=0.5,
        columns=columns,
        relationships=[],
        summary=(
            f"Document '{filename}' contains {word_count} words across {line_count} lines. "
            "Suitable for RAG indexing in Phase 6."
        ),
    )
