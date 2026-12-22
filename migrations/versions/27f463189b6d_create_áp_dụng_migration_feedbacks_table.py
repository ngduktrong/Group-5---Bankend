"""create Áp dụng migration:feedbacks table

Revision ID: 27f463189b6d
Revises: 20261221_0002
Create Date: 2026-12-21 14:34:13.265220
"""

from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa

revision: str = '27f463189b6d'
down_revision: Union[str, None] = '20261221_0002'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    for table in ("feedbacks", "topics"):
        with op.batch_alter_table(table) as batch_op:
            batch_op.alter_column(
                "created_at",
                existing_type=sa.DateTime(timezone=True),
                nullable=False,
                existing_server_default=sa.func.now(),
            )


def downgrade() -> None:
    for table in ("topics", "feedbacks"):
        with op.batch_alter_table(table) as batch_op:
            batch_op.alter_column(
                "created_at",
                existing_type=sa.DateTime(timezone=True),
                nullable=True,
                existing_server_default=sa.func.now(),
            )
