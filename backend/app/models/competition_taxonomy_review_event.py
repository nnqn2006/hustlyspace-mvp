from __future__ import annotations

from datetime import datetime
from uuid import UUID, uuid4

from sqlalchemy import BigInteger, DateTime, ForeignKey, Identity, Integer, String, Text, Uuid, func, Index
from sqlalchemy.orm import Mapped, mapped_column

from app.models.base import Base


class CompetitionTaxonomyReviewEvent(Base):
    """Append-only audit event for human review of a competition taxonomy mapping."""

    __tablename__ = "competition_taxonomy_review_events"
    __table_args__ = (
        Index("ix_taxonomy_review_events_mapping_created", "mapping_id", "created_at"),
    )

    event_id: Mapped[UUID] = mapped_column(Uuid(as_uuid=True), primary_key=True, default=uuid4)
    mapping_id: Mapped[int] = mapped_column(
        BigInteger().with_variant(Integer, "sqlite"),
        ForeignKey("competition_taxonomy_mappings.mapping_id", ondelete="CASCADE"),
        nullable=False,
    )
    reviewer_id: Mapped[UUID] = mapped_column(Uuid(as_uuid=True), nullable=False)
    previous_status: Mapped[str] = mapped_column(String(30), nullable=False)
    new_status: Mapped[str] = mapped_column(String(30), nullable=False)
    previous_relationship_type: Mapped[str] = mapped_column(String(20), nullable=False)
    new_relationship_type: Mapped[str] = mapped_column(String(20), nullable=False)
    reviewer_note: Mapped[str] = mapped_column(Text, nullable=False)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, server_default=func.now()
    )
