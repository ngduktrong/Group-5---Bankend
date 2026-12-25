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
    with op.batch_alter_table("feedbacks") as batch_op:
        batch_op.alter_column("topic", existing_type=sa.String(length=255), nullable=True)
        batch_op.add_column(sa.Column("topic_source", sa.String(length=20), nullable=True))
        batch_op.add_column(
            sa.Column(
                "updated_at",
                sa.DateTime(timezone=True),
                server_default=sa.func.now(),
                nullable=False,
            )
        )
    op.create_index("ix_feedbacks_topic", "feedbacks", ["topic"])


def downgrade() -> None:
    op.drop_index("ix_feedbacks_topic", table_name="feedbacks")
    with op.batch_alter_table("feedbacks") as batch_op:
        batch_op.drop_column("updated_at")
        batch_op.drop_column("topic_source")
    op.execute("UPDATE feedbacks SET topic = 'other' WHERE topic IS NULL")
    with op.batch_alter_table("feedbacks") as batch_op:
        batch_op.alter_column("topic", existing_type=sa.String(length=255), nullable=False)
