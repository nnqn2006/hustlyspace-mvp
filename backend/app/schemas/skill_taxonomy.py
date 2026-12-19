from pydantic import BaseModel, ConfigDict, Field


class SkillCategoryOut(BaseModel):
    category_id: str
    name_en: str
    name_vi: str
    description_en: str
    description_vi: str
    display_order: int
    skill_count: int = 0


class SkillAliasOut(BaseModel):
    alias: str
    language: str


class SkillSummaryOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    skill_id: str
    category_id: str
    name_en: str
    name_vi: str
    description_en: str
    description_vi: str
    skill_type: str


class SkillDetailOut(SkillSummaryOut):
    aliases: list[SkillAliasOut] = Field(default_factory=list)


class SkillListOut(BaseModel):
    total: int
    limit: int
    offset: int
    items: list[SkillSummaryOut]


class ProficiencyLevelOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    level: int
    code: str
    name_en: str
    name_vi: str
    description_en: str
    description_vi: str


class SkillMappingOut(BaseModel):
    mapping_id: int
    relationship_type: str
    verification_status: str
    mapping_method: str
    rationale: str
    recommended_target_level: int | None
    is_eligible_for_matching: bool
    skill: SkillSummaryOut


class RubricCriterionSkillMappingsOut(BaseModel):
    rubric_id: int
    stage: str | None
    criterion_name: str
    official_numeric: bool
    mappings: list[SkillMappingOut]


class EditionSkillMappingsOut(BaseModel):
    edition_id: str
    season_label: str
    status: str
    geography_scope: str
    criteria: list[RubricCriterionSkillMappingsOut]
    criterion_count: int
    mapping_count: int
    approved_mapping_count: int


class CompetitionSkillMappingsOut(BaseModel):
    competition: dict
    edition_count: int
    mapping_count: int
    approved_mapping_count: int
    pending_review_count: int
    editions: list[EditionSkillMappingsOut]
    methodology_notes: list[str]
