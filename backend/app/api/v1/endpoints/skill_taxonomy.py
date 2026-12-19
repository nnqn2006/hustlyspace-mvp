from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.schemas.skill_taxonomy import (
    CompetitionSkillMappingsOut,
    ProficiencyLevelOut,
    SkillCategoryOut,
    SkillDetailOut,
    SkillListOut,
    SkillSummaryOut,
)
from app.services.skill_taxonomy_service import (
    SKILL_MAPPING_METHODOLOGY_NOTES,
    get_competition_skill_mappings,
    get_skill,
    list_proficiency_levels,
    list_skill_categories,
    list_skills,
)

skills_router = APIRouter(prefix="/skills", tags=["skill-taxonomy"])
competition_skill_router = APIRouter(prefix="/competitions", tags=["skill-mappings"])


@skills_router.get("/categories", response_model=list[SkillCategoryOut])
def get_skill_categories(db: Session = Depends(get_db)):
    categories = list_skill_categories(db)
    return [
        SkillCategoryOut(
            category_id=item.category_id,
            name_en=item.name_en,
            name_vi=item.name_vi,
            description_en=item.description_en,
            description_vi=item.description_vi,
            display_order=item.display_order,
            skill_count=sum(skill.is_active for skill in item.skills),
        )
        for item in categories
    ]


@skills_router.get("/proficiency-scale", response_model=list[ProficiencyLevelOut])
def get_proficiency_scale(db: Session = Depends(get_db)):
    return list_proficiency_levels(db)


@skills_router.get("", response_model=SkillListOut)
def get_skills(
    category_id: str | None = Query(default=None),
    skill_type: str | None = Query(default=None, pattern="^(domain|transferable)$"),
    q: str | None = Query(default=None, min_length=1, max_length=100),
    limit: int = Query(default=50, ge=1, le=100),
    offset: int = Query(default=0, ge=0),
    db: Session = Depends(get_db),
):
    total, items = list_skills(
        db,
        category_id=category_id,
        skill_type=skill_type,
        q=q,
        limit=limit,
        offset=offset,
    )
    return SkillListOut(
        total=total,
        limit=limit,
        offset=offset,
        items=[SkillSummaryOut.model_validate(item) for item in items],
    )


@skills_router.get("/{skill_id}", response_model=SkillDetailOut)
def get_skill_detail(skill_id: str, db: Session = Depends(get_db)):
    skill = get_skill(db, skill_id)
    if skill is None:
        raise HTTPException(status_code=404, detail="Skill not found")
    payload = SkillSummaryOut.model_validate(skill).model_dump()
    payload["aliases"] = [
        {"alias": item.alias, "language": item.language}
        for item in sorted(skill.aliases, key=lambda alias: (alias.language, alias.alias))
    ]
    return SkillDetailOut(**payload)


@competition_skill_router.get("/{slug}/skill-mappings", response_model=CompetitionSkillMappingsOut)
def get_competition_skill_map(
    slug: str,
    edition_id: str | None = Query(default=None),
    verification_status: str | None = Query(
        default=None,
        pattern="^(pending_review|approved|rejected)$",
        description="Filter mappings by review status. By default all statuses are returned.",
    ),
    db: Session = Depends(get_db),
):
    payload = get_competition_skill_mappings(
        db,
        slug,
        edition_id=edition_id,
        verification_status=verification_status,
    )
    if payload is None:
        raise HTTPException(status_code=404, detail="Competition not found")
    if payload is False:
        raise HTTPException(status_code=404, detail="Competition edition not found")
    return payload
