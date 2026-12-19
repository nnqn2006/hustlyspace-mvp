"""Add immutable reviewer audit events for competition taxonomy mappings.

Revision ID: 0005_taxonomy_audit
Revises: 0004_taxonomy_map
"""
from alembic import op
import sqlalchemy as sa

revision = "0005_taxonomy_audit"
down_revision = "0004_taxonomy_map"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "competition_taxonomy_review_events",
        sa.Column("event_id", sa.Uuid(as_uuid=True), primary_key=True, nullable=False),
        sa.Column(
            "mapping_id", sa.BigInteger().with_variant(sa.Integer, "sqlite"),
            sa.ForeignKey("competition_taxonomy_mappings.mapping_id", ondelete="CASCADE"),
            nullable=False,
        ),
        sa.Column("reviewer_id", sa.Uuid(as_uuid=True), nullable=False),
        sa.Column("previous_status", sa.String(30), nullable=False),
        sa.Column("new_status", sa.String(30), nullable=False),
        sa.Column("previous_relationship_type", sa.String(20), nullable=False),
        sa.Column("new_relationship_type", sa.String(20), nullable=False),
        sa.Column("reviewer_note", sa.Text(), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()),
    )
    op.create_index(
        "ix_taxonomy_review_events_mapping_created",
        "competition_taxonomy_review_events", ["mapping_id", "created_at"],
    )


def downgrade() -> None:
    op.drop_index("ix_taxonomy_review_events_mapping_created", table_name="competition_taxonomy_review_events")
    op.drop_table("competition_taxonomy_review_events")
