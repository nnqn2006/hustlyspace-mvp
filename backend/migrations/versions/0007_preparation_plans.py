"""Persist AI-generated student preparation plans and checklist progress.

Revision ID: 0007_preparation_plans
Revises: 0006_student_portfolio
"""
from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

revision = "0007_preparation_plans"
down_revision = "0006_student_portfolio"
branch_labels = None
depends_on = None


def upgrade() -> None:
    json_type = sa.JSON().with_variant(postgresql.JSONB(), "postgresql")
    op.add_column("student_profiles", sa.Column("goals", json_type, nullable=False, server_default=sa.text("'[]'")))
    op.add_column("student_profiles", sa.Column("experience_summary", sa.Text(), nullable=True))
    op.create_table(
        "student_preparation_plans",
        sa.Column("plan_id", sa.Uuid(as_uuid=True), primary_key=True, nullable=False),
        sa.Column("user_id", sa.Uuid(as_uuid=True), sa.ForeignKey("student_profiles.user_id", ondelete="CASCADE"), nullable=False),
        sa.Column("competition_slug", sa.String(120), nullable=False),
        sa.Column("competition_title", sa.String(240), nullable=False),
        sa.Column("model_used", sa.String(100), nullable=False),
        sa.Column("plan_data", json_type, nullable=False),
        sa.Column("completed_task_ids", json_type, nullable=False, server_default=sa.text("'[]'")),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()),
    )
    op.create_index(
        "ix_preparation_plans_user_comp_created",
        "student_preparation_plans",
        ["user_id", "competition_slug", "created_at"],
    )


def downgrade() -> None:
    op.drop_index("ix_preparation_plans_user_comp_created", table_name="student_preparation_plans")
    op.drop_table("student_preparation_plans")
    op.drop_column("student_profiles", "experience_summary")
    op.drop_column("student_profiles", "goals")
