from __future__ import annotations

from datetime import date, datetime
from decimal import Decimal

from sqlalchemy import (
    BigInteger,
    CheckConstraint,
    Column,
    Date,
    DateTime,
    ForeignKey,
    Identity,
    Index,
    Integer,
    Numeric,
    SmallInteger,
    String,
    Table,
    Text,
    UniqueConstraint,
    func,
)
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.types import JSON
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models.base import Base

# PostgreSQL uses JSONB; SQLite is supported for lightweight unit tests.
JSON_TYPE = JSON().with_variant(JSONB(), "postgresql")

edition_source_links = Table(
    "edition_source_links",
    Base.metadata,
    Column("edition_id", String(120), ForeignKey("competition_editions.edition_id", ondelete="CASCADE"), primary_key=True),
    Column("source_id", String(120), ForeignKey("data_sources.source_id", ondelete="CASCADE"), primary_key=True),
)


class DataSource(Base):
    __tablename__ = "data_sources"

    source_id: Mapped[str] = mapped_column(String(120), primary_key=True)
    competition_slug: Mapped[str | None] = mapped_column(String(120))
    publisher: Mapped[str] = mapped_column(String(255), nullable=False)
    title: Mapped[str] = mapped_column(Text, nullable=False)
    source_url: Mapped[str] = mapped_column(Text, nullable=False, unique=True)
    published_at: Mapped[date | None] = mapped_column(Date)
    source_type: Mapped[str | None] = mapped_column(String(80))
    authority: Mapped[str | None] = mapped_column(String(100))
    claims: Mapped[list] = mapped_column(JSON_TYPE, nullable=False, default=list)
    notes: Mapped[str | None] = mapped_column(Text)
    captured_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False, server_default=func.now())

    editions: Mapped[list[CompetitionEdition]] = relationship(
        secondary=edition_source_links, back_populates="sources"
    )


class Competition(Base):
    __tablename__ = "competitions"
    __table_args__ = (
        CheckConstraint("difficulty_level IS NULL OR difficulty_level BETWEEN 1 AND 5", name="ck_competition_difficulty_level"),
        CheckConstraint("team_size_min IS NULL OR team_size_min > 0", name="ck_competition_team_size_min_positive"),
        CheckConstraint("team_size_max IS NULL OR team_size_max > 0", name="ck_competition_team_size_max_positive"),
    )

    competition_id: Mapped[str] = mapped_column(String(120), primary_key=True)
    slug: Mapped[str] = mapped_column(String(120), nullable=False, unique=True, index=True)
    name: Mapped[str] = mapped_column(Text, nullable=False)
    aliases: Mapped[list] = mapped_column(JSON_TYPE, nullable=False, default=list)
    organizer: Mapped[str | None] = mapped_column(String(255))
    official_url: Mapped[str | None] = mapped_column(Text)
    geography_scope: Mapped[str | None] = mapped_column(String(120))
    domains: Mapped[list] = mapped_column(JSON_TYPE, nullable=False, default=list)
    difficulty_level: Mapped[int | None] = mapped_column(SmallInteger)
    difficulty_label: Mapped[str | None] = mapped_column(String(80))
    difficulty_is_official: Mapped[bool] = mapped_column(default=False, nullable=False)
    difficulty_rationale: Mapped[str | None] = mapped_column(Text)
    eligibility_summary: Mapped[str | None] = mapped_column(Text)
    team_size_min: Mapped[int | None] = mapped_column(SmallInteger)
    team_size_max: Mapped[int | None] = mapped_column(SmallInteger)
    skill_tags: Mapped[list] = mapped_column(JSON_TYPE, nullable=False, default=list)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False, server_default=func.now())
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False, server_default=func.now(), onupdate=func.now())

    editions: Mapped[list[CompetitionEdition]] = relationship(
        back_populates="competition", cascade="all, delete-orphan", passive_deletes=True
    )


class CompetitionEdition(Base):
    __tablename__ = "competition_editions"
    __table_args__ = (UniqueConstraint("competition_id", "season_label", name="uq_competition_edition_season"),)

    edition_id: Mapped[str] = mapped_column(String(120), primary_key=True)
    competition_id: Mapped[str] = mapped_column(ForeignKey("competitions.competition_id", ondelete="CASCADE"), nullable=False, index=True)
    season_label: Mapped[str] = mapped_column(String(160), nullable=False)
    status: Mapped[str] = mapped_column(String(80), nullable=False)
    geography_scope: Mapped[str] = mapped_column(String(120), nullable=False)
    start_date: Mapped[date | None] = mapped_column(Date)
    end_date: Mapped[date | None] = mapped_column(Date)
    data_quality_flags: Mapped[list] = mapped_column(JSON_TYPE, nullable=False, default=list)
    edition_notes: Mapped[str | None] = mapped_column(Text)
    # Keeps season-specific items such as tracks, team-size rules and age limits.
    edition_metadata: Mapped[dict] = mapped_column(JSON_TYPE, nullable=False, default=dict)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False, server_default=func.now())

    competition: Mapped[Competition] = relationship(back_populates="editions")
    metrics: Mapped[list[CompetitionMetric]] = relationship(back_populates="edition", cascade="all, delete-orphan", passive_deletes=True)
    rounds: Mapped[list[CompetitionRound]] = relationship(back_populates="edition", cascade="all, delete-orphan", passive_deletes=True, order_by="CompetitionRound.round_order")
    rubric_criteria: Mapped[list[RubricCriterion]] = relationship(back_populates="edition", cascade="all, delete-orphan", passive_deletes=True)
    outcomes: Mapped[list[CompetitionOutcome]] = relationship(back_populates="edition", cascade="all, delete-orphan", passive_deletes=True)
    sources: Mapped[list[DataSource]] = relationship(secondary=edition_source_links, back_populates="editions")


class CompetitionMetric(Base):
    __tablename__ = "competition_metrics"
    __table_args__ = (
        CheckConstraint("operator IN ('=', '>', '>=', '<', '<=')", name="ck_metric_operator"),
        Index("ix_metric_edition_key", "edition_id", "metric_key"),
    )

    metric_id: Mapped[int] = mapped_column(BigInteger().with_variant(Integer, "sqlite"), Identity(), primary_key=True)
    edition_id: Mapped[str] = mapped_column(ForeignKey("competition_editions.edition_id", ondelete="CASCADE"), nullable=False)
    metric_key: Mapped[str] = mapped_column(String(160), nullable=False)
    metric_value: Mapped[Decimal | None] = mapped_column(Numeric(18, 4))
    operator: Mapped[str] = mapped_column(String(5), nullable=False, default="=")
    unit: Mapped[str] = mapped_column(String(80), nullable=False)
    stage: Mapped[str | None] = mapped_column(String(120))
    population_definition: Mapped[str] = mapped_column(Text, nullable=False)
    geography_scope: Mapped[str | None] = mapped_column(String(120))
    quality_label: Mapped[str] = mapped_column(String(100), nullable=False)
    is_derived: Mapped[bool] = mapped_column(nullable=False, default=False)
    formula: Mapped[str | None] = mapped_column(Text)
    source_ids: Mapped[list] = mapped_column(JSON_TYPE, nullable=False, default=list)
    notes: Mapped[str | None] = mapped_column(Text)

    edition: Mapped[CompetitionEdition] = relationship(back_populates="metrics")


class CompetitionRound(Base):
    __tablename__ = "competition_rounds"
    __table_args__ = (
        UniqueConstraint("edition_id", "round_order", name="uq_round_edition_order"),
        Index("ix_round_edition_order", "edition_id", "round_order"),
    )

    round_id: Mapped[int] = mapped_column(BigInteger().with_variant(Integer, "sqlite"), Identity(), primary_key=True)
    edition_id: Mapped[str] = mapped_column(ForeignKey("competition_editions.edition_id", ondelete="CASCADE"), nullable=False)
    round_order: Mapped[int] = mapped_column(SmallInteger, nullable=False)
    round_name: Mapped[str] = mapped_column(String(255), nullable=False)
    format: Mapped[str | None] = mapped_column(Text)
    deliverables: Mapped[list] = mapped_column(JSON_TYPE, nullable=False, default=list)
    source_ids: Mapped[list] = mapped_column(JSON_TYPE, nullable=False, default=list)

    edition: Mapped[CompetitionEdition] = relationship(back_populates="rounds")


class RubricCriterion(Base):
    __tablename__ = "rubric_criteria"
    __table_args__ = (Index("ix_rubric_edition_stage", "edition_id", "stage"),)

    rubric_id: Mapped[int] = mapped_column(BigInteger().with_variant(Integer, "sqlite"), Identity(), primary_key=True)
    edition_id: Mapped[str] = mapped_column(ForeignKey("competition_editions.edition_id", ondelete="CASCADE"), nullable=False)
    stage: Mapped[str | None] = mapped_column(String(120))
    criterion_name: Mapped[str] = mapped_column(String(255), nullable=False)
    criterion_description: Mapped[str | None] = mapped_column(Text)
    max_points: Mapped[Decimal | None] = mapped_column(Numeric(10, 2))
    weight_pct: Mapped[Decimal | None] = mapped_column(Numeric(6, 3))
    official_numeric: Mapped[bool] = mapped_column(nullable=False, default=False)
    source_ids: Mapped[list] = mapped_column(JSON_TYPE, nullable=False, default=list)
    notes: Mapped[str | None] = mapped_column(Text)

    edition: Mapped[CompetitionEdition] = relationship(back_populates="rubric_criteria")
    skill_mappings: Mapped[list["RubricSkillMapping"]] = relationship(
        back_populates="rubric", cascade="all, delete-orphan", passive_deletes=True
    )


class CompetitionOutcome(Base):
    __tablename__ = "competition_outcomes"

    outcome_id: Mapped[int] = mapped_column(BigInteger().with_variant(Integer, "sqlite"), Identity(), primary_key=True)
    edition_id: Mapped[str] = mapped_column(ForeignKey("competition_editions.edition_id", ondelete="CASCADE"), nullable=False)
    rank: Mapped[int | None] = mapped_column(SmallInteger)
    team_name: Mapped[str | None] = mapped_column(String(255))
    institution_name: Mapped[str | None] = mapped_column(String(255))
    award: Mapped[str | None] = mapped_column(String(160))
    advancement_stage: Mapped[str | None] = mapped_column(String(120))
    source_ids: Mapped[list] = mapped_column(JSON_TYPE, nullable=False, default=list)

    edition: Mapped[CompetitionEdition] = relationship(back_populates="outcomes")
