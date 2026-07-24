-- Agentic BI Platform - PostgreSQL Initialization
-- This script runs on first container startup via docker-entrypoint-initdb.d

CREATE EXTENSION IF NOT EXISTS "uuid-ossp";
CREATE EXTENSION IF NOT EXISTS "pgcrypto";

-- Roles enum is managed by SQLAlchemy/Alembic in application layer
-- Indexes and constraints are created via Alembic migrations

COMMENT ON DATABASE agentic_bi IS 'Agentic AI-Powered Autonomous Business Intelligence Platform';
