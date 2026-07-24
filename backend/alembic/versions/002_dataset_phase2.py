"""Add Phase 2 dataset fields

Revision ID: 002_dataset_phase2
Revises: 001_initial
Create Date: 2026-07-24

"""
from typing import Sequence, Union

import sqlalchemy as sa
from alembic import op
from sqlalchemy.dialects import postgresql

revision: str = "002_dataset_phase2"
down_revision: Union[str, None] = "001_initial"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.add_column(
        "datasets",
        sa.Column("parent_id", postgresql.UUID(as_uuid=True), nullable=True),
    )
    op.add_column(
        "datasets",
        sa.Column("dataset_domain", sa.String(length=50), nullable=True),
    )
    op.add_column(
        "datasets",
        sa.Column("processing_error", sa.Text(), nullable=True),
    )
    op.create_index("ix_datasets_parent_id", "datasets", ["parent_id"], unique=False)
    op.create_index("ix_datasets_dataset_domain", "datasets", ["dataset_domain"], unique=False)


def downgrade() -> None:
    op.drop_index("ix_datasets_dataset_domain", table_name="datasets")
    op.drop_index("ix_datasets_parent_id", table_name="datasets")
    op.drop_column("datasets", "processing_error")
    op.drop_column("datasets", "dataset_domain")
    op.drop_column("datasets", "parent_id")
