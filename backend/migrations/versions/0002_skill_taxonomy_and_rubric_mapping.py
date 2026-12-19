"""Add canonical skill taxonomy and reviewable rubric-skill mappings.

Revision ID: 0002_skill_taxonomy
Revises: 0001_historical
"""
from alembic import op
import sqlalchemy as sa

revision = "0002_skill_taxonomy"
down_revision = "0001_historical"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "skill_categories",
        sa.Column("category_id", sa.String(80), primary_key=True),
        sa.Column("name_en", sa.String(160), nullable=False),
        sa.Column("name_vi", sa.String(160), nullable=False),
        sa.Column("description_en", sa.Text(), nullable=False),
        sa.Column("description_vi", sa.Text(), nullable=False),
        sa.Column("display_order", sa.SmallInteger(), nullable=False, server_default="0"),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()),
    )
    op.create_table(
        "skill_proficiency_levels",
        sa.Column("level", sa.SmallInteger(), primary_key=True),
        sa.Column("code", sa.String(40), nullable=False, unique=True),
        sa.Column("name_en", sa.String(100), nullable=False),
        sa.Column("name_vi", sa.String(100), nullable=False),
        sa.Column("description_en", sa.Text(), nullable=False),
        sa.Column("description_vi", sa.Text(), nullable=False),
    )
    op.create_table(
        "skills",
        sa.Column("skill_id", sa.String(100), primary_key=True),
        sa.Column("category_id", sa.String(80), sa.ForeignKey("skill_categories.category_id", ondelete="RESTRICT"), nullable=False),
        sa.Column("name_en", sa.String(180), nullable=False),
        sa.Column("name_vi", sa.String(180), nullable=False),
        sa.Column("description_en", sa.Text(), nullable=False),
        sa.Column("description_vi", sa.Text(), nullable=False),
        sa.Column("skill_type", sa.String(30), nullable=False, server_default="domain"),
        sa.Column("parent_skill_id", sa.String(100), sa.ForeignKey("skills.skill_id", ondelete="SET NULL")),
        sa.Column("is_active", sa.Boolean(), nullable=False, server_default=sa.true()),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()),
        sa.CheckConstraint("skill_type IN ('domain', 'transferable')", name="ck_skill_type"),
    )
    op.create_index("ix_skills_category_active", "skills", ["category_id", "is_active"])
    op.create_table(
        "skill_aliases",
        sa.Column("alias_id", sa.BigInteger(), sa.Identity(), primary_key=True),
        sa.Column("skill_id", sa.String(100), sa.ForeignKey("skills.skill_id", ondelete="CASCADE"), nullable=False),
        sa.Column("alias", sa.String(180), nullable=False),
        sa.Column("language", sa.String(8), nullable=False, server_default="en"),
        sa.UniqueConstraint("skill_id", "alias", "language", name="uq_skill_alias_language"),
    )
    op.create_index("ix_skill_alias_lookup", "skill_aliases", ["language", "alias"])
    op.create_table(
        "rubric_skill_mappings",
        sa.Column("mapping_id", sa.BigInteger(), sa.Identity(), primary_key=True),
        sa.Column("rubric_id", sa.BigInteger(), sa.ForeignKey("rubric_criteria.rubric_id", ondelete="CASCADE"), nullable=False),
        sa.Column("skill_id", sa.String(100), sa.ForeignKey("skills.skill_id", ondelete="RESTRICT"), nullable=False),
        sa.Column("relationship_type", sa.String(20), nullable=False),
        sa.Column("verification_status", sa.String(30), nullable=False, server_default="pending_review"),
        sa.Column("mapping_method", sa.String(40), nullable=False, server_default="curated_proposal"),
        sa.Column("rationale", sa.Text(), nullable=False),
        sa.Column("recommended_target_level", sa.SmallInteger()),
        sa.Column("reviewer_note", sa.Text()),
        sa.Column("reviewed_at", sa.DateTime(timezone=True)),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()),
        sa.UniqueConstraint("rubric_id", "skill_id", name="uq_rubric_skill_mapping"),
        sa.CheckConstraint("relationship_type IN ('primary', 'supporting')", name="ck_rubric_skill_relationship_type"),
        sa.CheckConstraint("verification_status IN ('pending_review', 'approved', 'rejected')", name="ck_rubric_skill_verification_status"),
        sa.CheckConstraint("mapping_method IN ('curated_proposal', 'ai_suggested', 'human_validated')", name="ck_rubric_skill_mapping_method"),
        sa.CheckConstraint("recommended_target_level IS NULL OR recommended_target_level BETWEEN 1 AND 5", name="ck_rubric_skill_target_level"),
    )
    op.create_index("ix_rubric_skill_status", "rubric_skill_mappings", ["verification_status", "rubric_id"])


def downgrade() -> None:
    op.drop_index("ix_rubric_skill_status", table_name="rubric_skill_mappings")
    op.drop_table("rubric_skill_mappings")
    op.drop_index("ix_skill_alias_lookup", table_name="skill_aliases")
    op.drop_table("skill_aliases")
    op.drop_index("ix_skills_category_active", table_name="skills")
    op.drop_table("skills")
    op.drop_table("skill_proficiency_levels")
    op.drop_table("skill_categories")
