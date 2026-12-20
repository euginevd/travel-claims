"""Each override kept as its own record, so the audit log can seal what it says. The ones
already made are copied across as number 0: their seals say only that they exist

Revision ID: 0022
Revises: 0021
Create Date: 2026-12-20 20:00:00
"""

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op

revision: str = "0022"
down_revision: str | None = "0021"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    made = op.create_table(
        "claim_overrides",
        sa.Column("claim_id", sa.String(20), primary_key=True),
        sa.Column("nth", sa.Integer, primary_key=True, autoincrement=False),
        sa.Column("decision", sa.String(10), nullable=False),
        sa.Column("payout", sa.Numeric(12, 2, asdecimal=False), nullable=False),
        sa.Column("override", sa.JSON, nullable=False),
        sa.Column("created_at", sa.String(32), nullable=False),
    )
    decisions = sa.table(
        "decisions",
        sa.column("claim_id", sa.String),
        sa.column("decision", sa.String),
        sa.column("payout", sa.Numeric(12, 2, asdecimal=False)),
        sa.column("override", sa.JSON),
    )
    rows = op.get_bind().execute(sa.select(decisions)).mappings()
    old = [
        {**row, "nth": 0, "created_at": str(row["override"].get("at", ""))}
        for row in rows
        if row["override"]
    ]
    if old:
        op.bulk_insert(made, old)


def downgrade() -> None:
    op.drop_table("claim_overrides")
