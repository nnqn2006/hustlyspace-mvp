from datetime import datetime
from typing import Literal
from uuid import UUID

from pydantic import BaseModel, Field, ConfigDict, field_validator


class MappingReviewRequest(BaseModel):
    decision: Literal["approved", "rejected"]
    reviewer_note: str = Field(min_length=5, max_length=2000)
    relationship_type: Literal["primary", "supporting"] | None = None

    @field_validator("reviewer_note")
    @classmethod
    def validate_note(cls, value: str) -> str:
        value = value.strip()
        if len(value) < 5:
            raise ValueError("reviewer_note must contain at least 5 non-whitespace characters.")
        return value


class MappingReviewBatchRequest(BaseModel):
    mapping_ids: list[int] = Field(min_length=1, max_length=100)
    decision: Literal["approved", "rejected"]
    reviewer_note: str = Field(min_length=5, max_length=2000)

    @field_validator("reviewer_note")
    @classmethod
    def validate_note(cls, value: str) -> str:
        value = value.strip()
        if len(value) < 5:
            raise ValueError("reviewer_note must contain at least 5 non-whitespace characters.")
        return value


class MappingReviewResult(BaseModel):
    mapping_id: int
    review_status: str
    relationship_type: str
    reviewer_id: UUID
    reviewer_note: str
    reviewed_at: datetime
    is_official_requirement: bool
    is_eligible_for_relevance_matching: bool


class MappingReviewBatchResult(BaseModel):
    competition_slug: str
    decision: str
    reviewed_count: int
    results: list[MappingReviewResult]


class MappingReviewEventOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    event_id: UUID
    mapping_id: int
    reviewer_id: UUID
    previous_status: str
    new_status: str
    previous_relationship_type: str
    new_relationship_type: str
    reviewer_note: str
    created_at: datetime
