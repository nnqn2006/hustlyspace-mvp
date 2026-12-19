from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, Field


class PreparationPlanGenerateIn(BaseModel):
    competition_slug: str = Field(min_length=1, max_length=120)
    competition_title: str = Field(min_length=2, max_length=240)
    competition_description: str | None = Field(default=None, max_length=5000)
    required_skills: list[str] = Field(default_factory=list, max_length=30)
    rubric_criteria: list[dict] = Field(default_factory=list, max_length=30)
    deadline_label: str | None = Field(default=None, max_length=120)


class PreparationTaskUpdateIn(BaseModel):
    completed: bool


class PreparationPlanOut(BaseModel):
    plan_id: UUID
    competition_slug: str
    competition_title: str
    model_used: str
    plan_data: dict
    completed_task_ids: list[str]
    created_at: datetime
    updated_at: datetime

    @classmethod
    def from_model(cls, plan):
        return cls(
            plan_id=plan.plan_id,
            competition_slug=plan.competition_slug,
            competition_title=plan.competition_title,
            model_used=plan.model_used,
            plan_data=plan.plan_data,
            completed_task_ids=plan.completed_task_ids or [],
            created_at=plan.created_at,
            updated_at=plan.updated_at,
        )
