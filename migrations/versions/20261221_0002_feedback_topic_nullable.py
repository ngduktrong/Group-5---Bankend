"""feedbacks: topic nullable, add topic_source and updated_at

Revision ID: 20261221_0002
Revises: 20261221_0001
Create Date: 2026-12-21
"""

from alembic import op
import sqlalchemy as sa


revision = "20261221_0002"
down_revision = "20261221_0001"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.alter_column("feedbacks", "topic", existing_type=sa.String(length=255), nullable=True)
    op.add_column("feedbacks", sa.Column("topic_source", sa.String(length=20), nullable=True))
    op.add_column(
        "feedbacks",
        sa.Column(
            "updated_at",
            sa.DateTime(timezone=True),
            server_default=sa.func.now(),
            nullable=False,
        ),
    )
    op.create_index("ix_feedbacks_topic", "feedbacks", ["topic"])


def downgrade() -> None:
    op.drop_index("ix_feedbacks_topic", table_name="feedbacks")
    op.drop_column("feedbacks", "updated_at")
    op.drop_column("feedbacks", "topic_source")
    op.execute("UPDATE feedbacks SET topic = 'other' WHERE topic IS NULL")
    op.alter_column("feedbacks", "topic", existing_type=sa.String(length=255), nullable=False)