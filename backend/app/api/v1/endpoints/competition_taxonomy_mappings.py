from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.schemas.competition_taxonomy_mapping import (
    CompetitionTaxonomyMappingOut,
    CompetitionTaxonomyMappingsOut,
)
from app.services.competition_taxonomy_mapping_service import (
    MAPPING_METHODOLOGY_NOTES,
    get_competition_taxonomy_mappings,
)

router = APIRouter(prefix="/competitions", tags=["competition-taxonomy-mappings"])


@router.get("/{slug}/taxonomy-mappings", response_model=CompetitionTaxonomyMappingsOut)
def get_taxonomy_mappings(
    slug: str,
    source_type: str | None = Query(default=None, pattern="^(domain|skill_tag)$"),
    review_status: str | None = Query(default=None, pattern="^(pending_review|approved|rejected)$"),
    db: Session = Depends(get_db),
) -> CompetitionTaxonomyMappingsOut:
    """Return reviewable, non-authoritative competition-to-taxonomy crosswalk proposals."""
    competition, mappings = get_competition_taxonomy_mappings(
        db, slug, source_type=source_type, review_status=review_status
    )
    if competition is None:
        raise HTTPException(status_code=404, detail="Competition not found")

    rows = []
    for mapping in mappings:
        if mapping.target_type == "skill_category":
            target = mapping.target_category
        else:
            target = mapping.target_skill
        rows.append(CompetitionTaxonomyMappingOut(
            mapping_id=mapping.mapping_id,
            source_type=mapping.source_type,
            source_term=mapping.source_term,
            target_type=mapping.target_type,
            target_key=mapping.target_key,
            target_name_en=target.name_en,
            target_name_vi=target.name_vi,
            relationship_type=mapping.relationship_type,
            review_status=mapping.review_status,
            mapping_method=mapping.mapping_method,
            rationale=mapping.rationale,
            evidence_scope=mapping.evidence_scope,
            source_reference=mapping.source_reference,
            is_official_requirement=mapping.is_official_requirement,
            is_eligible_for_relevance_matching=(mapping.review_status == "approved"),
            reviewer_note=mapping.reviewer_note,
            reviewed_at=mapping.reviewed_at,
            created_at=mapping.created_at,
        ))

    return CompetitionTaxonomyMappingsOut(
        competition_slug=competition.slug,
        competition_name=competition.name,
        domain_mapping_count=sum(row.source_type == "domain" for row in rows),
        skill_tag_mapping_count=sum(row.source_type == "skill_tag" for row in rows),
        approved_count=sum(row.review_status == "approved" for row in rows),
        pending_review_count=sum(row.review_status == "pending_review" for row in rows),
        rejected_count=sum(row.review_status == "rejected" for row in rows),
        mappings=rows,
        methodology_notes=MAPPING_METHODOLOGY_NOTES,
    )
