"""Add reviewable competition-domain and skill-tag taxonomy mappings.

Revision ID: 0004_taxonomy_map
Revises: 0003_student_profile
"""
from alembic import op
import sqlalchemy as sa

revision = "0004_taxonomy_map"
down_revision = "0003_student_profile"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "competition_taxonomy_mappings",
        sa.Column("mapping_id", sa.BigInteger().with_variant(sa.Integer, "sqlite"), sa.Identity(), primary_key=True),
        sa.Column("competition_id", sa.String(120), sa.ForeignKey("competitions.competition_id", ondelete="CASCADE"), nullable=False),
        sa.Column("source_type", sa.String(30), nullable=False),
        sa.Column("source_term", sa.String(120), nullable=False),
        sa.Column("target_type", sa.String(30), nullable=False),
        sa.Column("target_key", sa.String(120), nullable=False),
        sa.Column("target_category_id", sa.String(100), sa.ForeignKey("skill_categories.category_id", ondelete="RESTRICT")),
        sa.Column("target_skill_id", sa.String(100), sa.ForeignKey("skills.skill_id", ondelete="RESTRICT")),
        sa.Column("relationship_type", sa.String(20), nullable=False),
        sa.Column("review_status", sa.String(30), nullable=False, server_default="pending_review"),
        sa.Column("mapping_method", sa.String(40), nullable=False, server_default="curated_proposal"),
        sa.Column("rationale", sa.Text(), nullable=False),
        sa.Column("evidence_scope", sa.String(80), nullable=False, server_default="competition_seed_metadata"),
        sa.Column("source_reference", sa.Text(), nullable=False),
        sa.Column("is_official_requirement", sa.Boolean(), nullable=False, server_default=sa.false()),
        sa.Column("reviewer_note", sa.Text()),
        sa.Column("reviewed_at", sa.DateTime(timezone=True)),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()),
        sa.UniqueConstraint("competition_id", "source_type", "source_term", "target_key", name="uq_competition_taxonomy_mapping_target"),
        sa.CheckConstraint("source_type IN ('domain', 'skill_tag')", name="ck_competition_taxonomy_source_type"),
        sa.CheckConstraint("target_type IN ('skill_category', 'skill')", name="ck_competition_taxonomy_target_type"),
        sa.CheckConstraint(
            "(target_type = 'skill_category' AND target_category_id IS NOT NULL AND target_skill_id IS NULL) "
            "OR (target_type = 'skill' AND target_skill_id IS NOT NULL AND target_category_id IS NULL)",
            name="ck_competition_taxonomy_target_shape",
        ),
        sa.CheckConstraint("relationship_type IN ('primary', 'supporting')", name="ck_competition_taxonomy_relationship_type"),
        sa.CheckConstraint("review_status IN ('pending_review', 'approved', 'rejected')", name="ck_competition_taxonomy_review_status"),
        sa.CheckConstraint("mapping_method IN ('curated_proposal', 'ai_suggested', 'human_validated')", name="ck_competition_taxonomy_mapping_method"),
    )
    op.create_index("ix_competition_taxonomy_review", "competition_taxonomy_mappings", ["review_status", "source_type"])
    op.create_index("ix_competition_taxonomy_competition", "competition_taxonomy_mappings", ["competition_id", "source_type"])


def downgrade() -> None:
    op.drop_index("ix_competition_taxonomy_competition", table_name="competition_taxonomy_mappings")
    op.drop_index("ix_competition_taxonomy_review", table_name="competition_taxonomy_mappings")
    op.drop_table("competition_taxonomy_mappings")
