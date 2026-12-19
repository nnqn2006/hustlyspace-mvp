from uuid import UUID

from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session

from app.api.deps.current_user import get_current_user_id
from app.db.session import get_db
from app.schemas.preparation import (
    PreparationPlanGenerateIn,
    PreparationPlanOut,
    PreparationTaskUpdateIn,
)
from app.services import preparation_service as service

router = APIRouter(prefix="/preparation", tags=["AI preparation plans"])


@router.get("/plans", response_model=list[PreparationPlanOut])
def read_plans(
    competition_slug: str | None = None,
    user_id: UUID = Depends(get_current_user_id),
    db: Session = Depends(get_db),
):
    return [PreparationPlanOut.from_model(item) for item in service.list_plans(db, user_id, competition_slug)]


@router.get("/plans/{plan_id}", response_model=PreparationPlanOut)
def read_plan(
    plan_id: UUID,
    user_id: UUID = Depends(get_current_user_id),
    db: Session = Depends(get_db),
):
    return PreparationPlanOut.from_model(service.get_plan(db, user_id, plan_id))


@router.post("/plans/generate", response_model=PreparationPlanOut, status_code=status.HTTP_201_CREATED)
def create_plan(
    payload: PreparationPlanGenerateIn,
    user_id: UUID = Depends(get_current_user_id),
    db: Session = Depends(get_db),
):
    plan = service.generate_plan(db, user_id, payload.model_dump())
    return PreparationPlanOut.from_model(plan)


@router.patch("/plans/{plan_id}/tasks/{task_id}", response_model=PreparationPlanOut)
def patch_task(
    plan_id: UUID,
    task_id: str,
    payload: PreparationTaskUpdateIn,
    user_id: UUID = Depends(get_current_user_id),
    db: Session = Depends(get_db),
):
    plan = service.set_task_completion(db, user_id, plan_id, task_id, payload.completed)
    return PreparationPlanOut.from_model(plan)
