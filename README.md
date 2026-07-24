# Agentic AI-Powered Autonomous Business Intelligence Platform

A research-grade, production-ready multi-agent BI platform that autonomously understands datasets, performs EDA, trains ML models, generates dashboards, explains predictions (SHAP), answers questions via RAG, and produces executive reports.

## Research Contributions

Unlike traditional BI tools (Power BI, Tableau, Looker, Zoho Analytics) that require manual dashboard design, this platform offers:

| Capability | Traditional BI | Agentic BI Platform |
|---|---|---|
| Dashboard Creation | Manual drag-and-drop | **Automatic AI generation** |
| Data Understanding | User-defined schemas | **Autonomous schema detection** |
| ML & Forecasting | External tools required | **Built-in predictive agents** |
| Explainability | Limited | **SHAP-based XAI on every prediction** |
| Document Q&A | Not supported | **RAG over business documents** |
| Recommendations | Static KPIs | **AI business strategy engine** |
| Workflow | Manual multi-step | **9-agent autonomous pipeline** |

## Tech Stack

- **Frontend:** React, Vite, TailwindCSS, ShadCN UI, Framer Motion, Recharts, React Query
- **Backend:** Python FastAPI, Clean Architecture
- **Databases:** PostgreSQL, MongoDB, Qdrant (vector)
- **ML/XAI:** Scikit-learn, XGBoost, Prophet, SHAP
- **LLM/RAG:** LangChain, OpenAI GPT, Qdrant
- **Auth:** JWT + Refresh Tokens, RBAC (Admin, Analyst, Manager, Viewer)
- **Deployment:** Docker Compose

## Project Structure

```
AI Bussiness/
├── frontend/                 # React + Vite SPA
│   ├── src/
│   │   ├── components/       # UI components (ShadCN-style)
│   │   ├── contexts/         # Auth context
│   │   ├── lib/              # API client, utilities
│   │   └── pages/            # Route pages
│   └── Dockerfile
├── backend/                  # FastAPI application
│   ├── app/
│   │   ├── agents/           # Multi-agent system (9 agents)
│   │   ├── authentication/   # JWT, RBAC, security
│   │   ├── config/           # Settings, DB connections
│   │   ├── dependencies/     # FastAPI DI
│   │   ├── middleware/       # Security, logging
│   │   ├── ml_models/        # ML pipelines (Phase 4)
│   │   ├── models/           # SQLAlchemy ORM
│   │   ├── rag/              # RAG pipeline (Phase 6)
│   │   ├── report_generation/# Reports (Phase 5)
│   │   ├── routes/           # REST API endpoints
│   │   ├── services/         # Business logic layer
│   │   └── utils/            # Shared utilities
│   ├── alembic/              # Database migrations
│   ├── tests/                # Unit & integration tests
│   └── Dockerfile
├── database/                 # PostgreSQL init scripts
├── docs/                     # Architecture & research docs
└── docker-compose.yml
```

## Quick Start

### Prerequisites

- Docker & Docker Compose
- Node.js 20+ (for local frontend dev)
- Python 3.12+ (for local backend dev)

### 1. Clone and Configure

```bash
cp .env.example .env
# Edit .env with secure SECRET_KEY and JWT_SECRET_KEY values
```

### 2. Start Infrastructure (Docker)

```bash
docker compose up -d postgres mongodb qdrant
```

### 3. Backend Setup

```bash
cd backend
python -m venv venv
# Windows:
venv\Scripts\activate
# Linux/Mac:
source venv/bin/activate

pip install -r requirements.txt
alembic upgrade head
uvicorn app.main:app --reload --port 8000
```

### 4. Frontend Setup

```bash
cd frontend
npm install
npm run dev
```

### 5. Access

- **Frontend:** http://localhost:5173
- **API Docs (Swagger):** http://localhost:8000/docs
- **ReDoc:** http://localhost:8000/redoc

### Full Docker Stack

```bash
docker compose up --build
```

## Phase 1 — Completed Features

- [x] Clean Architecture project scaffold
- [x] Docker Compose (PostgreSQL, MongoDB, Qdrant)
- [x] JWT Authentication with Refresh Tokens
- [x] RBAC (Admin, Analyst, Manager, Viewer)
- [x] User Signup, Login, Logout
- [x] Email Verification flow
- [x] Forgot / Reset Password
- [x] Admin Panel API (user management, stats)
- [x] Database schema with Alembic migrations
- [x] Multi-agent base architecture
- [x] Premium dark UI with glassmorphism
- [x] Unit & integration tests

## Phase 2 — Completed Features

- [x] Dataset upload (CSV, Excel, JSON, TXT, PDF, DOCX)
- [x] Drag & drop multi-file upload UI
- [x] Automatic encoding detection (chardet)
- [x] File validation and security sanitization
- [x] Dataset versioning and upload history
- [x] Dataset Understanding Agent (domain, columns, relationships)
- [x] MongoDB profile storage for rich metadata
- [x] Dataset preview and metadata panel UI
- [x] Notifications on processing complete/error

## API Endpoints (Phase 1)

| Method | Endpoint | Description | Auth |
|--------|----------|-------------|------|
| GET | `/api/v1/health` | Health check | No |
| POST | `/api/v1/auth/signup` | Register user | No |
| POST | `/api/v1/auth/login` | Login | No |
| POST | `/api/v1/auth/refresh` | Refresh tokens | No |
| POST | `/api/v1/auth/verify-email` | Verify email | No |
| POST | `/api/v1/auth/forgot-password` | Request reset | No |
| POST | `/api/v1/auth/reset-password` | Reset password | No |
| POST | `/api/v1/auth/logout` | Logout | Yes |
| GET | `/api/v1/auth/me` | Current user | Yes |
| GET | `/api/v1/admin/users` | List users | Admin |
| PATCH | `/api/v1/admin/users/{id}/role` | Update role | Admin |
| PATCH | `/api/v1/admin/users/{id}/deactivate` | Deactivate | Admin |
| GET | `/api/v1/admin/stats` | System stats | Admin |

### Phase 2 — Datasets

| Method | Endpoint | Description | Auth |
|--------|----------|-------------|------|
| POST | `/api/v1/datasets/upload` | Upload dataset | Analyst+ |
| POST | `/api/v1/datasets/upload/multiple` | Batch upload | Analyst+ |
| GET | `/api/v1/datasets` | List datasets | Yes |
| GET | `/api/v1/datasets/{id}` | Dataset detail | Yes |
| GET | `/api/v1/datasets/{id}/preview` | Tabular preview | Yes |
| GET | `/api/v1/datasets/{id}/versions` | Version history | Yes |
| POST | `/api/v1/datasets/{id}/reanalyze` | Re-run agent | Analyst+ |
| DELETE | `/api/v1/datasets/{id}` | Delete dataset | Analyst+ |
| GET | `/api/v1/agents` | Agent registry | No |

## Testing

```bash
cd backend
pytest -v --cov=app
```

## Development Phases

| Phase | Scope | Status |
|-------|-------|--------|
| **1** | Foundation, Auth, DB, UI Shell | ✅ Complete |
| **2** | Dataset Upload & Understanding Agent | ✅ Complete |
| **3** | Data Cleaning & EDA Agents | Pending |
| **4** | Predictive Analytics & SHAP XAI | Pending |
| **5** | Dashboard, Recommendations, Reports | Pending |
| **6** | RAG, AI Chat Assistant | Pending |
| **7** | Notifications, Admin Panel UI | Pending |

## License

Research & Educational Use
