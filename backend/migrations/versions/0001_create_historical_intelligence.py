"""Create core competition historical intelligence tables.

Revision ID: 0001_historical
Revises:
"""
from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

revision = "0001_historical"
down_revision = None
branch_labels = None
depends_on = None

JSONB = postgresql.JSONB(astext_type=sa.Text())


def upgrade() -> None:
    op.create_table(
        "data_sources",
        sa.Column("source_id", sa.String(120), primary_key=True),
        sa.Column("competition_slug", sa.String(120)),
        sa.Column("publisher", sa.String(255), nullable=False),
        sa.Column("title", sa.Text(), nullable=False),
        sa.Column("source_url", sa.Text(), nullable=False, unique=True),
        sa.Column("published_at", sa.Date()),
        sa.Column("source_type", sa.String(80)),
        sa.Column("authority", sa.String(100)),
        sa.Column("claims", JSONB, nullable=False, server_default=sa.text("'[]'::jsonb")),
        sa.Column("notes", sa.Text()),
        sa.Column("captured_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()),
    )
    op.create_table(
        "competitions",
        sa.Column("competition_id", sa.String(120), primary_key=True),
        sa.Column("slug", sa.String(120), nullable=False, unique=True),
        sa.Column("name", sa.Text(), nullable=False),
        sa.Column("aliases", JSONB, nullable=False, server_default=sa.text("'[]'::jsonb")),
        sa.Column("organizer", sa.String(255)),
        sa.Column("official_url", sa.Text()),
        sa.Column("geography_scope", sa.String(120)),
        sa.Column("domains", JSONB, nullable=False, server_default=sa.text("'[]'::jsonb")),
        sa.Column("difficulty_level", sa.SmallInteger()),
        sa.Column("difficulty_label", sa.String(80)),
        sa.Column("difficulty_is_official", sa.Boolean(), nullable=False, server_default=sa.false()),
        sa.Column("difficulty_rationale", sa.Text()),
        sa.Column("eligibility_summary", sa.Text()),
        sa.Column("team_size_min", sa.SmallInteger()),
        sa.Column("team_size_max", sa.SmallInteger()),
        sa.Column("skill_tags", JSONB, nullable=False, server_default=sa.text("'[]'::jsonb")),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()),
        sa.CheckConstraint("difficulty_level IS NULL OR difficulty_level BETWEEN 1 AND 5", name="ck_competition_difficulty_level"),
        sa.CheckConstraint("team_size_min IS NULL OR team_size_min > 0", name="ck_competition_team_size_min_positive"),
        sa.CheckConstraint("team_size_max IS NULL OR team_size_max > 0", name="ck_competition_team_size_max_positive"),
    )
    op.create_index("ix_competitions_slug", "competitions", ["slug"], unique=False)
    op.create_table(
        "competition_editions",
        sa.Column("edition_id", sa.String(120), primary_key=True),
        sa.Column("competition_id", sa.String(120), sa.ForeignKey("competitions.competition_id", ondelete="CASCADE"), nullable=False),
        sa.Column("season_label", sa.String(160), nullable=False),
        sa.Column("status", sa.String(80), nullable=False),
        sa.Column("geography_scope", sa.String(120), nullable=False),
        sa.Column("start_date", sa.Date()),
        sa.Column("end_date", sa.Date()),
        sa.Column("data_quality_flags", JSONB, nullable=False, server_default=sa.text("'[]'::jsonb")),
        sa.Column("edition_notes", sa.Text()),
        sa.Column("edition_metadata", JSONB, nullable=False, server_default=sa.text("'{}'::jsonb")),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()),
        sa.UniqueConstraint("competition_id", "season_label", name="uq_competition_edition_season"),
    )
    op.create_index("ix_competition_editions_competition_id", "competition_editions", ["competition_id"])
    op.create_table(
        "edition_source_links",
        sa.Column("edition_id", sa.String(120), sa.ForeignKey("competition_editions.edition_id", ondelete="CASCADE"), primary_key=True),
        sa.Column("source_id", sa.String(120), sa.ForeignKey("data_sources.source_id", ondelete="CASCADE"), primary_key=True),
    )
    op.create_table(
        "competition_metrics",
        sa.Column("metric_id", sa.BigInteger(), sa.Identity(), primary_key=True),
        sa.Column("edition_id", sa.String(120), sa.ForeignKey("competition_editions.edition_id", ondelete="CASCADE"), nullable=False),
        sa.Column("metric_key", sa.String(160), nullable=False),
        sa.Column("metric_value", sa.Numeric(18, 4)),
        sa.Column("operator", sa.String(5), nullable=False, server_default="="),
        sa.Column("unit", sa.String(80), nullable=False),
        sa.Column("stage", sa.String(120)),
        sa.Column("population_definition", sa.Text(), nullable=False),
        sa.Column("geography_scope", sa.String(120)),
        sa.Column("quality_label", sa.String(100), nullable=False),
        sa.Column("is_derived", sa.Boolean(), nullable=False, server_default=sa.false()),
        sa.Column("formula", sa.Text()),
        sa.Column("source_ids", JSONB, nullable=False, server_default=sa.text("'[]'::jsonb")),
        sa.Column("notes", sa.Text()),
        sa.CheckConstraint("operator IN ('=', '>', '>=', '<', '<=')", name="ck_metric_operator"),
    )
    op.create_index("ix_metric_edition_key", "competition_metrics", ["edition_id", "metric_key"])
    op.create_table(
        "competition_rounds",
        sa.Column("round_id", sa.BigInteger(), sa.Identity(), primary_key=True),
        sa.Column("edition_id", sa.String(120), sa.ForeignKey("competition_editions.edition_id", ondelete="CASCADE"), nullable=False),
        sa.Column("round_order", sa.SmallInteger(), nullable=False),
        sa.Column("round_name", sa.String(255), nullable=False),
        sa.Column("format", sa.Text()),
        sa.Column("deliverables", JSONB, nullable=False, server_default=sa.text("'[]'::jsonb")),
        sa.Column("source_ids", JSONB, nullable=False, server_default=sa.text("'[]'::jsonb")),
        sa.UniqueConstraint("edition_id", "round_order", name="uq_round_edition_order"),
    )
    op.create_index("ix_round_edition_order", "competition_rounds", ["edition_id", "round_order"])
    op.create_table(
        "rubric_criteria",
        sa.Column("rubric_id", sa.BigInteger(), sa.Identity(), primary_key=True),
        sa.Column("edition_id", sa.String(120), sa.ForeignKey("competition_editions.edition_id", ondelete="CASCADE"), nullable=False),
        sa.Column("stage", sa.String(120)),
        sa.Column("criterion_name", sa.String(255), nullable=False),
        sa.Column("criterion_description", sa.Text()),
        sa.Column("max_points", sa.Numeric(10, 2)),
        sa.Column("weight_pct", sa.Numeric(6, 3)),
        sa.Column("official_numeric", sa.Boolean(), nullable=False, server_default=sa.false()),
        sa.Column("source_ids", JSONB, nullable=False, server_default=sa.text("'[]'::jsonb")),
        sa.Column("notes", sa.Text()),
    )
    op.create_index("ix_rubric_edition_stage", "rubric_criteria", ["edition_id", "stage"])
    op.create_table(
        "competition_outcomes",
        sa.Column("outcome_id", sa.BigInteger(), sa.Identity(), primary_key=True),
        sa.Column("edition_id", sa.String(120), sa.ForeignKey("competition_editions.edition_id", ondelete="CASCADE"), nullable=False),
        sa.Column("rank", sa.SmallInteger()),
        sa.Column("team_name", sa.String(255)),
        sa.Column("institution_name", sa.String(255)),
        sa.Column("award", sa.String(160)),
        sa.Column("advancement_stage", sa.String(120)),
        sa.Column("source_ids", JSONB, nullable=False, server_default=sa.text("'[]'::jsonb")),
    )


def downgrade() -> None:
    op.drop_table("competition_outcomes")
    op.drop_index("ix_rubric_edition_stage", table_name="rubric_criteria")
    op.drop_table("rubric_criteria")
    op.drop_index("ix_round_edition_order", table_name="competition_rounds")
    op.drop_table("competition_rounds")
    op.drop_index("ix_metric_edition_key", table_name="competition_metrics")
    op.drop_table("competition_metrics")
    op.drop_table("edition_source_links")
    op.drop_index("ix_competition_editions_competition_id", table_name="competition_editions")
    op.drop_table("competition_editions")
    op.drop_index("ix_competitions_slug", table_name="competitions")
    op.drop_table("competitions")
    op.drop_table("data_sources")
