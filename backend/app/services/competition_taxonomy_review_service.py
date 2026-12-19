from __future__ import annotations

from datetime import datetime, timezone
from uuid import UUID

from fastapi import HTTPException
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models import Competition, CompetitionTaxonomyMapping, CompetitionTaxonomyReviewEvent


def _assert_pending(row: CompetitionTaxonomyMapping) -> None:
    if row.review_status != "pending_review":
        raise HTTPException(
            status_code=409,
            detail=f"Mapping {row.mapping_id} has already been reviewed ({row.review_status}).",
        )


def _apply_review(
    db: Session,
    row: CompetitionTaxonomyMapping,
    reviewer_id: UUID,
    decision: str,
    reviewer_note: str,
    relationship_type: str | None = None,
) -> CompetitionTaxonomyReviewEvent:
    previous_status = row.review_status
    previous_relationship_type = row.relationship_type
    if relationship_type is not None:
        row.relationship_type = relationship_type
    row.review_status = decision
    row.mapping_method = "human_validated"
    row.reviewer_note = reviewer_note.strip()
    row.reviewed_at = datetime.now(timezone.utc)

    event = CompetitionTaxonomyReviewEvent(
        mapping_id=row.mapping_id,
        reviewer_id=reviewer_id,
        previous_status=previous_status,
        new_status=decision,
        previous_relationship_type=previous_relationship_type,
        new_relationship_type=row.relationship_type,
        reviewer_note=reviewer_note.strip(),
    )
    db.add(event)
    return event


def review_one_mapping(
    db: Session,
    slug: str,
    mapping_id: int,
    reviewer_id: UUID,
    *,
    decision: str,
    reviewer_note: str,
    relationship_type: str | None = None,
) -> CompetitionTaxonomyMapping:
    competition = db.scalar(select(Competition).where(Competition.slug == slug))
    if competition is None:
        raise HTTPException(status_code=404, detail="Competition not found.")
    row = db.scalar(
        select(CompetitionTaxonomyMapping)
        .where(
            CompetitionTaxonomyMapping.mapping_id == mapping_id,
            CompetitionTaxonomyMapping.competition_id == competition.competition_id,
        )
        .with_for_update()
    )
    if row is None:
        raise HTTPException(status_code=404, detail="Taxonomy mapping not found for this competition.")
    _assert_pending(row)
    _apply_review(db, row, reviewer_id, decision, reviewer_note, relationship_type)
    db.commit()
    db.refresh(row)
    return row


def review_mapping_batch(
    db: Session,
    slug: str,
    mapping_ids: list[int],
    reviewer_id: UUID,
    *,
    decision: str,
    reviewer_note: str,
) -> list[CompetitionTaxonomyMapping]:
    if len(set(mapping_ids)) != len(mapping_ids):
        raise HTTPException(status_code=422, detail="mapping_ids must not contain duplicates.")
    competition = db.scalar(select(Competition).where(Competition.slug == slug))
    if competition is None:
        raise HTTPException(status_code=404, detail="Competition not found.")
    rows = list(db.scalars(
        select(CompetitionTaxonomyMapping)
        .where(
            CompetitionTaxonomyMapping.competition_id == competition.competition_id,
            CompetitionTaxonomyMapping.mapping_id.in_(mapping_ids),
        )
        .order_by(CompetitionTaxonomyMapping.mapping_id)
        .with_for_update()
    ).all())
    if len(rows) != len(mapping_ids):
        found = {row.mapping_id for row in rows}
        missing = sorted(set(mapping_ids) - found)
        raise HTTPException(status_code=404, detail={"message": "Some mappings were not found for this competition.", "missing_mapping_ids": missing})
    already_reviewed = [row.mapping_id for row in rows if row.review_status != "pending_review"]
    if already_reviewed:
        raise HTTPException(
            status_code=409,
            detail={"message": "Batch review is atomic; all selected mappings must be pending_review.", "already_reviewed_mapping_ids": already_reviewed},
        )
    for row in rows:
        _apply_review(db, row, reviewer_id, decision, reviewer_note)
    db.commit()
    for row in rows:
        db.refresh(row)
    return rows


def list_mapping_review_events(db: Session, slug: str, mapping_id: int) -> list[CompetitionTaxonomyReviewEvent]:
    competition = db.scalar(select(Competition).where(Competition.slug == slug))
    if competition is None:
        raise HTTPException(status_code=404, detail="Competition not found.")
    mapping_exists = db.scalar(select(CompetitionTaxonomyMapping.mapping_id).where(
        CompetitionTaxonomyMapping.mapping_id == mapping_id,
        CompetitionTaxonomyMapping.competition_id == competition.competition_id,
    ))
    if mapping_exists is None:
        raise HTTPException(status_code=404, detail="Taxonomy mapping not found for this competition.")
    return list(db.scalars(
        select(CompetitionTaxonomyReviewEvent)
        .where(CompetitionTaxonomyReviewEvent.mapping_id == mapping_id)
        .order_by(CompetitionTaxonomyReviewEvent.created_at, CompetitionTaxonomyReviewEvent.event_id)
    ).all())
