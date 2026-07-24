# Phase 2 — Dataset Upload & Understanding Agent

## Overview

Phase 2 implements autonomous dataset ingestion with the **Dataset Understanding Agent**, a core differentiator vs traditional BI tools that require manual schema definition.

## Folder Structure (Phase 2 Additions)

```
backend/app/
├── agents/
│   └── dataset_agent.py          # Dataset Understanding Agent
├── routes/
│   ├── datasets.py               # Dataset REST API
│   └── agents.py                 # Agent registry API
├── services/dataset/
│   ├── enums.py                  # FileType, DatasetDomain, ColumnSemanticType
│   ├── schemas.py                # Pydantic request/response models
│   ├── repository.py             # PostgreSQL data access
│   ├── profile_store.py          # MongoDB metadata storage
│   ├── file_handler.py           # CSV/Excel/JSON/PDF/DOCX loaders
│   └── service.py                # Upload orchestration
└── utils/
    ├── file_validation.py        # Security & validation
    └── data_profiler.py          # Domain & column classification

frontend/src/
├── types/dataset.ts
├── lib/datasets.ts
├── components/datasets/
│   ├── DatasetUpload.tsx         # Drag & drop upload
│   ├── DatasetList.tsx           # Dataset list with actions
│   ├── DatasetPreview.tsx        # Tabular preview
│   └── DatasetMetadataPanel.tsx  # Understanding results UI
├── components/layout/AppLayout.tsx
└── pages/DatasetsPage.tsx
```

## Dataset Understanding Agent

| Property | Value |
|----------|-------|
| **Name** | `dataset_agent` |
| **Input** | `file_path`, `file_type`, `dataset_id`, `user_id` |
| **Output** | Domain, column profiles, relationships, target suggestion |
| **Tools** | pandas, chardet, heuristic classifiers |
| **Flow** | Load file → Profile columns → Detect domain → Infer keys/relationships → Store metadata |

### Responsibilities

1. Detect business domain (sales, finance, healthcare, HR, retail, education, manufacturing)
2. Classify columns: categorical, numerical, target, date, text, primary/foreign keys
3. Detect inter-column relationships
4. Suggest ML target columns
5. Generate human-readable summary

## API Endpoints

| Method | Endpoint | Auth | Description |
|--------|----------|------|-------------|
| POST | `/api/v1/datasets/upload` | Analyst+ | Upload single dataset |
| POST | `/api/v1/datasets/upload/multiple` | Analyst+ | Batch upload |
| GET | `/api/v1/datasets` | Any | List datasets |
| GET | `/api/v1/datasets/{id}` | Any | Detail + understanding |
| GET | `/api/v1/datasets/{id}/preview` | Any | Tabular preview |
| GET | `/api/v1/datasets/{id}/versions` | Any | Version history |
| POST | `/api/v1/datasets/{id}/reanalyze` | Analyst+ | Re-run agent |
| DELETE | `/api/v1/datasets/{id}` | Analyst+ | Delete dataset |
| GET | `/api/v1/agents` | No | List agent registry |

## Database Changes (Migration 002)

- `datasets.parent_id` — versioning lineage
- `datasets.dataset_domain` — detected domain
- `datasets.processing_error` — failure details

MongoDB collection `dataset_profiles` stores full understanding JSON.

## How to Run

```bash
# Start infrastructure
docker compose up -d postgres mongodb qdrant

# Apply migration
cd backend && alembic upgrade head

# Start backend
uvicorn app.main:app --reload --port 8000

# Start frontend
cd frontend && npm run dev
```

1. Sign up with role `analyst` or higher
2. Navigate to **Datasets** hub
3. Upload a CSV file (e.g., sales data with columns: customer_id, revenue, order_date, churn)
4. View auto-detected domain, column types, and preview

## Testing

```bash
cd backend
pytest tests/test_datasets.py tests/test_dataset_agent.py -v
```

## Research Contribution

Unlike Power BI/Tableau where users manually define data types and relationships, this agent **autonomously** profiles datasets using semantic heuristics — a foundation for the full agentic pipeline in subsequent phases.

## Git Commit Message

```
feat(phase-2): dataset upload with autonomous understanding agent

- Add Dataset Understanding Agent for domain/column/relationship detection
- Implement file upload API with CSV, Excel, JSON, TXT, PDF, DOCX support
- Add encoding detection, validation, versioning, and MongoDB profile storage
- Build Datasets Hub UI with drag-drop upload, preview, and metadata panel
- Add Alembic migration 002 and comprehensive API/agent tests
```

## Next Phase

**Phase 3 — Data Cleaning & EDA Agents**
- Cleaning Agent: duplicates, missing values, outliers, normalization
- EDA Agent: statistics, correlations, KPIs, auto chart generation
