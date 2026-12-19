from datetime import date, datetime
from decimal import Decimal
from typing import Any

from pydantic import BaseModel, ConfigDict, Field


class HistoricalMetricOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    metric_id: int
    metric_key: str
    metric_value: Decimal | None = None
    operator: str
    unit: str
    stage: str | None = None
    population_definition: str
    geography_scope: str | None = None
    quality_label: str
    is_derived: bool
    formula: str | None = None
    source_ids: list[str] = Field(default_factory=list)
    notes: str | None = None


class HistoricalRoundOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    round_id: int
    round_order: int
    round_name: str
    format: str | None = None
    deliverables: list[Any] = Field(default_factory=list)
    source_ids: list[str] = Field(default_factory=list)


class HistoricalRubricCriterionOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    rubric_id: int
    stage: str | None = None
    criterion_name: str
    criterion_description: str | None = None
    max_points: Decimal | None = None
    weight_pct: Decimal | None = None
    official_numeric: bool
    source_ids: list[str] = Field(default_factory=list)
    notes: str | None = None


class HistoricalOutcomeOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    outcome_id: int
    rank: int | None = None
    team_name: str | None = None
    institution_name: str | None = None
    award: str | None = None
    advancement_stage: str | None = None
    source_ids: list[str] = Field(default_factory=list)


class HistoricalSourceOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    source_id: str
    publisher: str
    title: str
    source_url: str
    published_at: date | None = None
    source_type: str | None = None
    authority: str | None = None
    claims: list[Any] = Field(default_factory=list)
    notes: str | None = None
    captured_at: datetime


class HistoricalEditionOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    edition_id: str
    season_label: str
    status: str
    geography_scope: str
    start_date: date | None = None
    end_date: date | None = None
    edition_metadata: dict[str, Any] = Field(default_factory=dict)
    data_quality_flags: list[str] = Field(default_factory=list)
    edition_notes: str | None = None
    metrics: list[HistoricalMetricOut] = Field(default_factory=list)
    rounds: list[HistoricalRoundOut] = Field(default_factory=list)
    rubric_criteria: list[HistoricalRubricCriterionOut] = Field(default_factory=list)
    outcomes: list[HistoricalOutcomeOut] = Field(default_factory=list)
    sources: list[HistoricalSourceOut] = Field(default_factory=list)


class HistoricalOverviewOut(BaseModel):
    edition_count: int
    editions_with_metrics: int
    metric_count: int
    round_count: int
    rubric_criterion_count: int
    outcome_count: int
    source_count: int
    coverage_status: str
    limitations: list[str] = Field(default_factory=list)


class HistoricalCompetitionSummaryOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    competition_id: str
    slug: str
    name: str
    organizer: str | None = None
    official_url: str | None = None
    geography_scope: str | None = None
    domains: list[str] = Field(default_factory=list)
    difficulty_level: int | None = None
    difficulty_label: str | None = None
    difficulty_is_official: bool
    difficulty_rationale: str | None = None
    eligibility_summary: str | None = None
    team_size_min: int | None = None
    team_size_max: int | None = None
    skill_tags: list[str] = Field(default_factory=list)


class CompetitionHistoricalOut(BaseModel):
    competition: HistoricalCompetitionSummaryOut
    overview: HistoricalOverviewOut
    editions: list[HistoricalEditionOut]
    methodology_notes: list[str] = Field(default_factory=list)
