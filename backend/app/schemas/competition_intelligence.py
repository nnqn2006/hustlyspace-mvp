from datetime import date, datetime
from typing import Any

from pydantic import BaseModel, ConfigDict, Field

from app.schemas.historical import (
    HistoricalCompetitionSummaryOut,
    HistoricalRoundOut,
    HistoricalRubricCriterionOut,
    HistoricalSourceOut,
)


class EditionRefOut(BaseModel):
    edition_id: str
    season_label: str
    status: str
    geography_scope: str


class EditionRubricOut(EditionRefOut):
    rubric_criteria: list[HistoricalRubricCriterionOut] = Field(default_factory=list)
    criterion_count: int = 0
    official_numeric_count: int = 0
    qualitative_count: int = 0


class CompetitionRubricOut(BaseModel):
    competition: HistoricalCompetitionSummaryOut
    edition_count: int
    rubric_criterion_count: int
    official_numeric_count: int
    qualitative_count: int
    editions: list[EditionRubricOut] = Field(default_factory=list)
    methodology_notes: list[str] = Field(default_factory=list)


class EditionRoundsOut(EditionRefOut):
    rounds: list[HistoricalRoundOut] = Field(default_factory=list)
    round_count: int = 0


class CompetitionRoundsOut(BaseModel):
    competition: HistoricalCompetitionSummaryOut
    edition_count: int
    round_count: int
    editions: list[EditionRoundsOut] = Field(default_factory=list)
    methodology_notes: list[str] = Field(default_factory=list)


class SourceEditionLinkOut(EditionRefOut):
    pass


class CompetitionSourceOut(HistoricalSourceOut):
    linked_editions: list[SourceEditionLinkOut] = Field(default_factory=list)


class CompetitionSourcesOut(BaseModel):
    competition: HistoricalCompetitionSummaryOut
    edition_count: int
    source_count: int
    editions_in_scope: list[EditionRefOut] = Field(default_factory=list)
    sources: list[CompetitionSourceOut] = Field(default_factory=list)
    methodology_notes: list[str] = Field(default_factory=list)
