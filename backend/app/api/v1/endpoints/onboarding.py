import re
import unicodedata
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.api.deps.current_user import get_current_user_id
from app.db.session import get_db
from app.models import Skill, SkillAlias, StudentInterest, StudentPreference, StudentProfile, StudentSkill
from app.schemas.onboarding import StudentOnboardingIn, StudentOnboardingOut

router = APIRouter(prefix="/profile", tags=["student-onboarding"])


def _key(value: str) -> str:
    normalized = unicodedata.normalize("NFKD", value.strip().lower())
    normalized = "".join(ch for ch in normalized if not unicodedata.combining(ch))
    return re.sub(r"[^a-z0-9]+", "_", normalized).strip("_")


def _resolve_skill(db: Session, name: str) -> Skill | None:
    target = _key(name)
    skills = db.scalars(select(Skill).where(Skill.is_active.is_(True))).all()
    for skill in skills:
        if target in {_key(skill.name_en), _key(skill.name_vi), _key(skill.skill_id)}:
            return skill
        for alias in skill.aliases:
            if target == _key(alias.alias):
                return skill
    return None


@router.post("/onboarding", response_model=StudentOnboardingOut, status_code=status.HTTP_200_OK)
def save_onboarding(
    payload: StudentOnboardingIn,
    user_id: UUID = Depends(get_current_user_id),
    db: Session = Depends(get_db),
):
    profile = db.get(StudentProfile, user_id)
    profile_values = {
        "display_name": payload.display_name.strip(),
        "university": payload.university.strip(),
        "major": payload.major.strip(),
        "study_year": payload.study_year,
        "province": payload.province,
        "goals": payload.goals,
        "experience_summary": payload.experience_summary,
        "profile_visibility": "private",
    }

    resolved: list[tuple[Skill, int]] = []
    unmatched: list[str] = []
    seen: set[str] = set()
    for item in payload.skills:
        skill = _resolve_skill(db, item.skill_name)
        if skill is None:
            unmatched.append(item.skill_name)
            continue
        if skill.skill_id in seen:
            continue
        seen.add(skill.skill_id)
        resolved.append((skill, item.self_assessed_level))

    try:
        if profile is None:
            profile = StudentProfile(user_id=user_id, **profile_values)
            db.add(profile)
            db.flush()
        else:
            for key, value in profile_values.items():
                setattr(profile, key, value)

        # Replace onboarding interests with normalized taxonomy keys.
        db.query(StudentInterest).filter(StudentInterest.user_id == user_id).delete(synchronize_session=False)
        interest_items = []
        for priority, label in enumerate(payload.interests, start=1):
            key = _key(label)[:100]
            if key and key not in {item["domain_key"] for item in interest_items}:
                interest_items.append({"domain_key": key, "priority": min(priority, 5)})
        db.add_all([StudentInterest(user_id=user_id, **item) for item in interest_items])

        preference = db.get(StudentPreference, user_id)
        hours = payload.available_hours_per_week
        team_size = 1 if payload.preferred_team_format == "individual" else 3
        preference_values = {
            "primary_goal": _key(payload.goals[0])[:80] if payload.goals else None,
            "challenge_preference": payload.challenge_preference,
            "available_hours_per_week": hours,
            "preferred_team_size": team_size,
            "open_to_team_matching": payload.preferred_team_format != "individual",
            "preferred_competition_types": [],
        }
        if preference is None:
            db.add(StudentPreference(user_id=user_id, **preference_values))
        else:
            for key, value in preference_values.items():
                setattr(preference, key, value)

        # Upsert selected skills without deleting existing StudentSkill rows. Deleting a row
        # would cascade-delete its evidence records, so profile onboarding must be non-destructive.
        for index, (skill, level) in enumerate(resolved):
            existing_skill = db.scalar(
                select(StudentSkill).where(
                    StudentSkill.user_id == user_id,
                    StudentSkill.skill_id == skill.skill_id,
                )
            )
            if existing_skill is None:
                db.add(
                    StudentSkill(
                        user_id=user_id,
                        skill_id=skill.skill_id,
                        self_assessed_level=level,
                        is_highlighted=(index == 0),
                        assessment_status="self_assessed",
                    )
                )
            else:
                existing_skill.self_assessed_level = level
                existing_skill.is_highlighted = (index == 0)
                # Keep its assessment status and attached evidence unchanged.
        db.commit()
        return StudentOnboardingOut(
            user_id=str(user_id),
            display_name=profile.display_name,
            saved_skill_count=len(resolved),
            unmatched_skills=unmatched,
            saved_interest_count=len(interest_items),
        )
    except Exception:
        db.rollback()
        raise
