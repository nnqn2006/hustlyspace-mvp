from __future__ import annotations

from sqlalchemy import func, or_, select
from sqlalchemy.orm import Session, selectinload

from app.models import (
    Competition,
    CompetitionEdition,
    RubricCriterion,
    RubricSkillMapping,
    Skill,
    SkillAlias,
    SkillCategory,
    SkillProficiencyLevel,
)

SKILL_MAPPING_METHODOLOGY_NOTES = [
    "A rubric-to-skill mapping is an interpretation of a rubric criterion, not an official organizer-issued skill requirement.",
    "Mappings with verification_status='pending_review' are proposals and must not contribute to matching scores.",
    "Only mappings explicitly approved by an authorised reviewer are eligible for downstream matching.",
    "recommended_target_level is null until Hustlyspace defines and validates a level requirement; rubric points are not automatically converted to proficiency levels.",
    "A rubric criterion may map to multiple skills, and one skill may appear in multiple criteria or competitions.",
]


def list_skill_categories(db: Session) -> list[SkillCategory]:
    return list(
        db.scalars(
            select(SkillCategory)
            .options(selectinload(SkillCategory.skills))
            .order_by(SkillCategory.display_order, SkillCategory.category_id)
        ).all()
    )


def list_proficiency_levels(db: Session) -> list[SkillProficiencyLevel]:
    return list(
        db.scalars(
            select(SkillProficiencyLevel).order_by(SkillProficiencyLevel.level)
        ).all()
    )


def list_skills(
    db: Session,
    *,
    category_id: str | None = None,
    skill_type: str | None = None,
    q: str | None = None,
    limit: int = 50,
    offset: int = 0,
) -> tuple[int, list[Skill]]:
    filters = [Skill.is_active.is_(True)]
    if category_id:
        filters.append(Skill.category_id == category_id)
    if skill_type:
        filters.append(Skill.skill_type == skill_type)
    if q:
        term = f"%{q.strip()}%"
        alias_match = select(SkillAlias.alias_id).where(
            SkillAlias.skill_id == Skill.skill_id,
            SkillAlias.alias.ilike(term),
        ).exists()
        filters.append(
            or_(
                Skill.skill_id.ilike(term),
                Skill.name_en.ilike(term),
                Skill.name_vi.ilike(term),
                alias_match,
            )
        )

    count_stmt = select(func.count()).select_from(Skill).where(*filters)
    total = db.scalar(count_stmt) or 0
    items = list(
        db.scalars(
            select(Skill)
            .where(*filters)
            .options(selectinload(Skill.aliases))
            .order_by(Skill.category_id, Skill.name_en)
            .limit(limit)
            .offset(offset)
        ).all()
    )
    return total, items


def get_skill(db: Session, skill_id: str) -> Skill | None:
    return db.scalar(
        select(Skill)
        .where(Skill.skill_id == skill_id, Skill.is_active.is_(True))
        .options(selectinload(Skill.aliases))
    )


def get_competition_skill_mappings(
    db: Session,
    slug: str,
    *,
    edition_id: str | None = None,
    verification_status: str | None = None,
):
    competition = db.scalar(
        select(Competition)
        .where(Competition.slug == slug)
        .options(
            selectinload(Competition.editions)
            .selectinload(CompetitionEdition.rubric_criteria)
            .selectinload(RubricCriterion.skill_mappings)
            .selectinload(RubricSkillMapping.skill)
        )
    )
    if competition is None:
        return None

    editions = sorted(competition.editions, key=lambda item: (item.season_label, item.edition_id))
    if edition_id is not None:
        editions = [item for item in editions if item.edition_id == edition_id]
        if not editions:
            return False

    results = []
    total_mapping_count = 0
    total_approved_count = 0
    total_pending_count = 0

    for edition in editions:
        criteria_out = []
        edition_mapping_count = 0
        edition_approved_count = 0
        for criterion in sorted(edition.rubric_criteria, key=lambda item: (item.stage or "", item.rubric_id)):
            mappings = sorted(criterion.skill_mappings, key=lambda item: (item.relationship_type, item.skill_id))
            if verification_status:
                mappings = [item for item in mappings if item.verification_status == verification_status]
            mapping_out = []
            for mapping in mappings:
                if not mapping.skill or not mapping.skill.is_active:
                    continue
                skill = mapping.skill
                mapping_out.append({
                    "mapping_id": mapping.mapping_id,
                    "relationship_type": mapping.relationship_type,
                    "verification_status": mapping.verification_status,
                    "mapping_method": mapping.mapping_method,
                    "rationale": mapping.rationale,
                    "recommended_target_level": mapping.recommended_target_level,
                    "is_eligible_for_matching": mapping.verification_status == "approved",
                    "skill": {
                        "skill_id": skill.skill_id,
                        "category_id": skill.category_id,
                        "name_en": skill.name_en,
                        "name_vi": skill.name_vi,
                        "description_en": skill.description_en,
                        "description_vi": skill.description_vi,
                        "skill_type": skill.skill_type,
                    },
                })
            edition_mapping_count += len(mapping_out)
            edition_approved_count += sum(x["verification_status"] == "approved" for x in mapping_out)
            criteria_out.append({
                "rubric_id": criterion.rubric_id,
                "stage": criterion.stage,
                "criterion_name": criterion.criterion_name,
                "official_numeric": criterion.official_numeric,
                "mappings": mapping_out,
            })
        total_mapping_count += edition_mapping_count
        total_approved_count += edition_approved_count
        total_pending_count += sum(
            len([m for m in c["mappings"] if m["verification_status"] == "pending_review"])
            for c in criteria_out
        )
        results.append({
            "edition_id": edition.edition_id,
            "season_label": edition.season_label,
            "status": edition.status,
            "geography_scope": edition.geography_scope,
            "criteria": criteria_out,
            "criterion_count": len(criteria_out),
            "mapping_count": edition_mapping_count,
            "approved_mapping_count": edition_approved_count,
        })

    return {
        "competition": {
            "competition_id": competition.competition_id,
            "slug": competition.slug,
            "name": competition.name,
            "organizer": competition.organizer,
            "official_url": competition.official_url,
            "geography_scope": competition.geography_scope,
        },
        "edition_count": len(editions),
        "mapping_count": total_mapping_count,
        "approved_mapping_count": total_approved_count,
        "pending_review_count": total_pending_count,
        "editions": results,
        "methodology_notes": SKILL_MAPPING_METHODOLOGY_NOTES,
    }
