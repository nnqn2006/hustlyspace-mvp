from sqlalchemy import select
from sqlalchemy.orm import Session, joinedload

from app.models import Competition, CompetitionTaxonomyMapping

MAPPING_METHODOLOGY_NOTES = [
    "Domain-to-category and skill-tag-to-skill links are separate mapping types.",
    "All mappings created from this seed are proposals and remain pending_review.",
    "These mappings are editorial semantic interpretations of competition-level seed metadata, not official organizer skill requirements.",
    "Only explicitly approved mappings may be considered as relevance signals; none may be used as a hard eligibility rule.",
    "Rubric-derived scoring requirements must come from separately reviewed rubric_skill_mappings, not from competition skill tags.",
]


def get_competition_taxonomy_mappings(
    db: Session,
    slug: str,
    *,
    source_type: str | None = None,
    review_status: str | None = None,
) -> tuple[Competition | None, list[CompetitionTaxonomyMapping]]:
    competition = db.scalar(select(Competition).where(Competition.slug == slug))
    if competition is None:
        return None, []

    stmt = (
        select(CompetitionTaxonomyMapping)
        .where(CompetitionTaxonomyMapping.competition_id == competition.competition_id)
        .options(
            joinedload(CompetitionTaxonomyMapping.target_category),
            joinedload(CompetitionTaxonomyMapping.target_skill),
        )
        .order_by(
            CompetitionTaxonomyMapping.source_type,
            CompetitionTaxonomyMapping.source_term,
            CompetitionTaxonomyMapping.relationship_type,
            CompetitionTaxonomyMapping.mapping_id,
        )
    )
    if source_type:
        stmt = stmt.where(CompetitionTaxonomyMapping.source_type == source_type)
    if review_status:
        stmt = stmt.where(CompetitionTaxonomyMapping.review_status == review_status)
    return competition, list(db.scalars(stmt).unique().all())
