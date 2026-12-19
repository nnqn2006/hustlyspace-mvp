from decimal import Decimal
from pydantic import BaseModel, ConfigDict, Field


class CompetitionListItem(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    competition_id: str
    slug: str
    name: str
    organizer: str | None = None
    geography_scope: str | None = None
    difficulty_level: int | None = None
    difficulty_label: str | None = None
    domains: list[str] = Field(default_factory=list)
    official_url: str | None = None


class CompetitionMetricOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    metric_key: str
    metric_value: Decimal | None = None
    operator: str
    unit: str
    stage: str | None = None
    population_definition: str
    quality_label: str
    is_derived: bool
    formula: str | None = None
    source_ids: list[str] = Field(default_factory=list)


class CompetitionEditionOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    edition_id: str
    season_label: str
    status: str
    geography_scope: str
    data_quality_flags: list[str] = Field(default_factory=list)
