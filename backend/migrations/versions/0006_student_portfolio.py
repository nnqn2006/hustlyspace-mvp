"""Add persistent student experiences and achievements.

Revision ID: 0006_student_portfolio
Revises: 0005_taxonomy_audit
"""
from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

revision = "0006_student_portfolio"
down_revision = "0005_taxonomy_audit"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "student_experiences",
        sa.Column("experience_id", sa.Uuid(as_uuid=True), primary_key=True, nullable=False),
        sa.Column("user_id", sa.Uuid(as_uuid=True), sa.ForeignKey("student_profiles.user_id", ondelete="CASCADE"), nullable=False),
        sa.Column("experience_type", sa.String(30), nullable=False),
        sa.Column("title", sa.String(180), nullable=False),
        sa.Column("organization", sa.String(180)),
        sa.Column("role", sa.String(120)),
        sa.Column("description", sa.Text()),
        sa.Column("start_date", sa.Date()),
        sa.Column("end_date", sa.Date()),
        sa.Column("is_current", sa.Boolean(), nullable=False, server_default=sa.false()),
        sa.Column("outcome", sa.String(300)),
        sa.Column("evidence_url", sa.Text()),
        sa.Column("skills_used", sa.JSON().with_variant(postgresql.JSONB(), "postgresql"), nullable=False),
        sa.Column("visibility", sa.String(20), nullable=False, server_default="private"),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()),
        sa.CheckConstraint("experience_type IN ('project', 'competition', 'internship', 'work', 'research', 'volunteering', 'leadership', 'other')", name="ck_student_experience_type"),
        sa.CheckConstraint("visibility IN ('private', 'public')", name="ck_student_experience_visibility"),
        sa.CheckConstraint("end_date IS NULL OR start_date IS NULL OR end_date >= start_date", name="ck_student_experience_dates"),
    )
    op.create_index("ix_student_experiences_user_start", "student_experiences", ["user_id", "start_date"])

    op.create_table(
        "student_achievements",
        sa.Column("achievement_id", sa.Uuid(as_uuid=True), primary_key=True, nullable=False),
        sa.Column("user_id", sa.Uuid(as_uuid=True), sa.ForeignKey("student_profiles.user_id", ondelete="CASCADE"), nullable=False),
        sa.Column("achievement_type", sa.String(30), nullable=False),
        sa.Column("title", sa.String(180), nullable=False),
        sa.Column("issuer", sa.String(180)),
        sa.Column("description", sa.Text()),
        sa.Column("achieved_on", sa.Date()),
        sa.Column("credential_url", sa.Text()),
        sa.Column("visibility", sa.String(20), nullable=False, server_default="private"),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()),
        sa.CheckConstraint("achievement_type IN ('award', 'certificate', 'publication', 'scholarship', 'recognition', 'other')", name="ck_student_achievement_type"),
        sa.CheckConstraint("visibility IN ('private', 'public')", name="ck_student_achievement_visibility"),
    )
    op.create_index("ix_student_achievements_user_date", "student_achievements", ["user_id", "achieved_on"])


def downgrade() -> None:
    op.drop_index("ix_student_achievements_user_date", table_name="student_achievements")
    op.drop_table("student_achievements")
    op.drop_index("ix_student_experiences_user_start", table_name="student_experiences")
    op.drop_table("student_experiences")
