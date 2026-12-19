from datetime import datetime

from pydantic import BaseModel, ConfigDict


class CompetitionTaxonomyMappingOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    mapping_id: int
    source_type: str
    source_term: str
    target_type: str
    target_key: str
    target_name_en: str
    target_name_vi: str
    relationship_type: str
    review_status: str
    mapping_method: str
    rationale: str
    evidence_scope: str
    source_reference: str
    is_official_requirement: bool
    is_eligible_for_relevance_matching: bool
    reviewer_note: str | None
    reviewed_at: datetime | None
    created_at: datetime


class CompetitionTaxonomyMappingsOut(BaseModel):
    competition_slug: str
    competition_name: str
    domain_mapping_count: int
    skill_tag_mapping_count: int
    approved_count: int
    pending_review_count: int
    rejected_count: int
    mappings: list[CompetitionTaxonomyMappingOut]
    methodology_notes: list[str]
