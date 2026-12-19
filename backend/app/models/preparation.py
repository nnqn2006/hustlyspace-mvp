from __future__ import annotations

from datetime import datetime
from uuid import UUID, uuid4

from sqlalchemy import DateTime, ForeignKey, Index, String, Uuid, func
from sqlalchemy.orm import Mapped, mapped_column

from app.models.base import Base
from app.models.historical import JSON_TYPE


class StudentPreparationPlan(Base):
    __tablename__ = "student_preparation_plans"
    __table_args__ = (
        Index("ix_preparation_plans_user_comp_created", "user_id", "competition_slug", "created_at"),
    )

    plan_id: Mapped[UUID] = mapped_column(Uuid(as_uuid=True), primary_key=True, default=uuid4)
    user_id: Mapped[UUID] = mapped_column(
        Uuid(as_uuid=True), ForeignKey("student_profiles.user_id", ondelete="CASCADE"), nullable=False
    )
    competition_slug: Mapped[str] = mapped_column(String(120), nullable=False)
    competition_title: Mapped[str] = mapped_column(String(240), nullable=False)
    model_used: Mapped[str] = mapped_column(String(100), nullable=False)
    plan_data: Mapped[dict] = mapped_column(JSON_TYPE, nullable=False)
    completed_task_ids: Mapped[list] = mapped_column(JSON_TYPE, nullable=False, default=list)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, server_default=func.now()
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, server_default=func.now(), onupdate=func.now()
    )
