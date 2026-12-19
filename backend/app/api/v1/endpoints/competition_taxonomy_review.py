from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from uuid import UUID

from app.api.deps.current_user import get_current_user_id
from app.db.session import get_db
from app.models import CompetitionTaxonomyMapping
from app.schemas.competition_taxonomy_review import (
    MappingReviewBatchRequest,
    MappingReviewBatchResult,
    MappingReviewEventOut,
    MappingReviewRequest,
    MappingReviewResult,
)
from app.services import competition_taxonomy_review_service as service

router = APIRouter(prefix="/competitions", tags=["competition-taxonomy-review"])


def _to_result(row: CompetitionTaxonomyMapping, reviewer_id: UUID) -> MappingReviewResult:
    return MappingReviewResult(
        mapping_id=row.mapping_id,
        review_status=row.review_status,
        relationship_type=row.relationship_type,
        reviewer_id=reviewer_id,
        reviewer_note=row.reviewer_note or "",
        reviewed_at=row.reviewed_at,
        is_official_requirement=row.is_official_requirement,
        is_eligible_for_relevance_matching=row.review_status == "approved",
    )


@router.patch("/{slug}/taxonomy-mappings/{mapping_id}/review", response_model=MappingReviewResult)
def review_mapping(
    slug: str,
    mapping_id: int,
    payload: MappingReviewRequest,
    reviewer_id: UUID = Depends(get_current_user_id),
    db: Session = Depends(get_db),
):
    row = service.review_one_mapping(
        db, slug, mapping_id, reviewer_id,
        decision=payload.decision,
        reviewer_note=payload.reviewer_note,
        relationship_type=payload.relationship_type,
    )
    return _to_result(row, reviewer_id)


@router.post("/{slug}/taxonomy-mappings/review-batch", response_model=MappingReviewBatchResult)
def review_mapping_batch(
    slug: str,
    payload: MappingReviewBatchRequest,
    reviewer_id: UUID = Depends(get_current_user_id),
    db: Session = Depends(get_db),
):
    rows = service.review_mapping_batch(
        db, slug, payload.mapping_ids, reviewer_id,
        decision=payload.decision,
        reviewer_note=payload.reviewer_note,
    )
    return MappingReviewBatchResult(
        competition_slug=slug,
        decision=payload.decision,
        reviewed_count=len(rows),
        results=[_to_result(row, reviewer_id) for row in rows],
    )


@router.get("/{slug}/taxonomy-mappings/{mapping_id}/history", response_model=list[MappingReviewEventOut])
def read_mapping_review_history(
    slug: str,
    mapping_id: int,
    reviewer_id: UUID = Depends(get_current_user_id),
    db: Session = Depends(get_db),
):
    # The history is intentionally reviewer-only in this MVP; production roles must be enforced by JWT claims.
    return service.list_mapping_review_events(db, slug, mapping_id)
