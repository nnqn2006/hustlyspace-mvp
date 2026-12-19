from __future__ import annotations

from uuid import UUID

from fastapi import HTTPException, status
from sqlalchemy import func, select
from sqlalchemy.orm import Session, selectinload

from app.models import (
    Skill,
    SkillEvidence,
    SkillProficiencyLevel,
    StudentInterest,
    StudentPreference,
    StudentProfile,
    StudentSkill,
    StudentAchievement,
    StudentExperience,
)

MAX_PROFILE_SKILLS = 5


def get_profile(db: Session, user_id: UUID) -> StudentProfile | None:
    return db.get(StudentProfile, user_id)


def create_profile(db: Session, user_id: UUID, data: dict) -> StudentProfile:
    if db.get(StudentProfile, user_id) is not None:
        raise HTTPException(status_code=409, detail="Student profile already exists.")
    profile = StudentProfile(user_id=user_id, **data)
    db.add(profile)
    db.commit()
    db.refresh(profile)
    return profile


def update_profile(db: Session, user_id: UUID, data: dict) -> StudentProfile:
    profile = db.get(StudentProfile, user_id)
    if profile is None:
        raise HTTPException(status_code=404, detail="Student profile not found. Create it first.")
    for key, value in data.items():
        setattr(profile, key, value)
    db.commit()
    db.refresh(profile)
    return profile


def get_preferences(db: Session, user_id: UUID) -> StudentPreference | None:
    return db.get(StudentPreference, user_id)


def upsert_preferences(db: Session, user_id: UUID, data: dict) -> StudentPreference:
    if db.get(StudentProfile, user_id) is None:
        raise HTTPException(status_code=404, detail="Create student profile before preferences.")
    preferences = db.get(StudentPreference, user_id)
    if preferences is None:
        preferences = StudentPreference(user_id=user_id, **data)
        db.add(preferences)
    else:
        for key, value in data.items():
            setattr(preferences, key, value)
    db.commit()
    db.refresh(preferences)
    return preferences


def replace_interests(db: Session, user_id: UUID, items: list[dict]) -> list[StudentInterest]:
    if db.get(StudentProfile, user_id) is None:
        raise HTTPException(status_code=404, detail="Create student profile before adding interests.")
    keys = [item["domain_key"] for item in items]
    if len(keys) != len(set(keys)):
        raise HTTPException(status_code=422, detail="Duplicate domain_key values are not allowed.")
    db.query(StudentInterest).filter(StudentInterest.user_id == user_id).delete(synchronize_session=False)
    rows = [StudentInterest(user_id=user_id, **item) for item in items]
    db.add_all(rows)
    db.commit()
    return list(db.scalars(
        select(StudentInterest).where(StudentInterest.user_id == user_id).order_by(StudentInterest.priority.desc(), StudentInterest.domain_key)
    ).all())


def list_interests(db: Session, user_id: UUID) -> list[StudentInterest]:
    return list(db.scalars(
        select(StudentInterest).where(StudentInterest.user_id == user_id).order_by(StudentInterest.priority.desc(), StudentInterest.domain_key)
    ).all())


def _serialize_student_skill(row: StudentSkill) -> dict:
    level = row.self_assessed_level
    evidence = sorted(row.evidence, key=lambda item: item.created_at, reverse=True)
    return {
        "student_skill_id": row.student_skill_id,
        "skill_id": row.skill_id,
        "category_id": row.skill.category_id,
        "name_en": row.skill.name_en,
        "name_vi": row.skill.name_vi,
        "self_assessed_level": level,
        "proficiency_label_en": row._proficiency.name_en if hasattr(row, "_proficiency") else str(level),
        "proficiency_label_vi": row._proficiency.name_vi if hasattr(row, "_proficiency") else str(level),
        "is_highlighted": row.is_highlighted,
        "assessment_status": row.assessment_status,
        "evidence_count": len(evidence),
        "verified_evidence_count": sum(item.review_status == "verified" for item in evidence),
        "evidence": evidence,
        "created_at": row.created_at,
        "updated_at": row.updated_at,
    }


def list_student_skills(db: Session, user_id: UUID) -> list[dict]:
    rows = list(db.scalars(
        select(StudentSkill)
        .where(StudentSkill.user_id == user_id)
        .options(selectinload(StudentSkill.skill), selectinload(StudentSkill.evidence))
        .order_by(StudentSkill.is_highlighted.desc(), StudentSkill.created_at)
    ).all())
    levels = {x.level: x for x in db.scalars(select(SkillProficiencyLevel)).all()}
    result = []
    for row in rows:
        payload = _serialize_student_skill(row)
        level = levels.get(row.self_assessed_level)
        if level:
            payload["proficiency_label_en"] = level.name_en
            payload["proficiency_label_vi"] = level.name_vi
        result.append(payload)
    return result


def add_student_skill(db: Session, user_id: UUID, data: dict) -> dict:
    if db.get(StudentProfile, user_id) is None:
        raise HTTPException(status_code=404, detail="Create student profile before adding skills.")
    skill = db.scalar(select(Skill).where(Skill.skill_id == data["skill_id"], Skill.is_active.is_(True)))
    if skill is None:
        raise HTTPException(status_code=404, detail="Active skill not found.")
    existing = db.scalar(select(StudentSkill).where(
        StudentSkill.user_id == user_id, StudentSkill.skill_id == data["skill_id"]
    ))
    if existing:
        raise HTTPException(status_code=409, detail="This skill is already in the student profile.")
    count = db.scalar(select(func.count()).select_from(StudentSkill).where(StudentSkill.user_id == user_id)) or 0
    if count >= MAX_PROFILE_SKILLS:
        raise HTTPException(status_code=409, detail=f"A student profile can contain at most {MAX_PROFILE_SKILLS} skills in this MVP.")
    row = StudentSkill(user_id=user_id, **data, assessment_status="self_assessed")
    db.add(row)
    db.commit()
    db.refresh(row)
    return next(
        item for item in list_student_skills(db, user_id)
        if item["skill_id"] == data["skill_id"]
    )


def update_student_skill(db: Session, user_id: UUID, skill_id: str, data: dict) -> dict:
    row = db.scalar(select(StudentSkill).where(
        StudentSkill.user_id == user_id, StudentSkill.skill_id == skill_id
    ).options(selectinload(StudentSkill.skill), selectinload(StudentSkill.evidence)))
    if row is None:
        raise HTTPException(status_code=404, detail="Student skill not found.")
    for key, value in data.items():
        setattr(row, key, value)
    db.commit()
    return next(item for item in list_student_skills(db, user_id) if item["skill_id"] == skill_id)


def delete_student_skill(db: Session, user_id: UUID, skill_id: str) -> None:
    row = db.scalar(select(StudentSkill).where(
        StudentSkill.user_id == user_id, StudentSkill.skill_id == skill_id
    ))
    if row is None:
        raise HTTPException(status_code=404, detail="Student skill not found.")
    # Remove the deleted canonical skill from portfolio skill-use references as well.
    # Experience records remain intact; only their dangling skill association is removed.
    for experience in db.scalars(select(StudentExperience).where(StudentExperience.user_id == user_id)).all():
        current = list(experience.skills_used or [])
        if skill_id in current:
            experience.skills_used = [item for item in current if item != skill_id]
    db.delete(row)
    db.commit()


def add_evidence(db: Session, user_id: UUID, data: dict) -> SkillEvidence:
    student_skill = db.scalar(select(StudentSkill).where(
        StudentSkill.user_id == user_id, StudentSkill.skill_id == data["skill_id"]
    ))
    if student_skill is None:
        raise HTTPException(status_code=404, detail="Add this skill to your profile before attaching evidence.")
    payload = {key: value for key, value in data.items() if key != "skill_id"}
    evidence = SkillEvidence(student_skill_id=student_skill.student_skill_id, **payload)
    db.add(evidence)
    db.commit()
    db.refresh(evidence)
    return evidence


def list_evidence(db: Session, user_id: UUID, skill_id: str | None = None) -> list[SkillEvidence]:
    statement = (
        select(SkillEvidence)
        .join(StudentSkill, StudentSkill.student_skill_id == SkillEvidence.student_skill_id)
        .where(StudentSkill.user_id == user_id)
        .order_by(SkillEvidence.created_at.desc())
    )
    if skill_id:
        statement = statement.where(StudentSkill.skill_id == skill_id)
    return list(db.scalars(statement).all())


def delete_evidence(db: Session, user_id: UUID, evidence_id: UUID) -> None:
    evidence = db.scalar(
        select(SkillEvidence)
        .join(StudentSkill, StudentSkill.student_skill_id == SkillEvidence.student_skill_id)
        .where(SkillEvidence.evidence_id == evidence_id, StudentSkill.user_id == user_id)
    )
    if evidence is None:
        raise HTTPException(status_code=404, detail="Evidence not found.")
    db.delete(evidence)
    db.commit()


# Persistent portfolio experience and achievement management.

MAX_PORTFOLIO_RECORDS = 100


def _require_profile(db: Session, user_id: UUID) -> None:
    if db.get(StudentProfile, user_id) is None:
        raise HTTPException(status_code=404, detail="Create student profile before adding portfolio records.")


def _validate_owned_skill_ids(db: Session, user_id: UUID, skill_ids: list[str]) -> None:
    if len(skill_ids) != len(set(skill_ids)):
        raise HTTPException(status_code=422, detail="Duplicate skill IDs are not allowed.")
    if not skill_ids:
        return
    owned = set(db.scalars(select(StudentSkill.skill_id).where(
        StudentSkill.user_id == user_id, StudentSkill.skill_id.in_(skill_ids)
    )).all())
    missing = sorted(set(skill_ids) - owned)
    if missing:
        raise HTTPException(
            status_code=422,
            detail={"message": "Experience skills must already exist in the student's skill profile.", "unknown_or_unowned_skill_ids": missing},
        )


def list_experiences(db: Session, user_id: UUID) -> list[StudentExperience]:
    return list(db.scalars(
        select(StudentExperience).where(StudentExperience.user_id == user_id)
        .order_by(StudentExperience.start_date.desc().nullslast(), StudentExperience.created_at.desc())
    ).all())


def add_experience(db: Session, user_id: UUID, data: dict) -> StudentExperience:
    _require_profile(db, user_id)
    _validate_owned_skill_ids(db, user_id, data.get("skills_used") or [])
    count = db.scalar(select(func.count()).select_from(StudentExperience).where(StudentExperience.user_id == user_id)) or 0
    if count >= MAX_PORTFOLIO_RECORDS:
        raise HTTPException(status_code=409, detail="A student profile can contain at most 100 experience records.")
    if data.get("is_current") is True:
        data["end_date"] = None
    row = StudentExperience(user_id=user_id, **data)
    db.add(row)
    db.commit()
    db.refresh(row)
    return row


def update_experience(db: Session, user_id: UUID, experience_id: UUID, data: dict) -> StudentExperience:
    row = db.scalar(select(StudentExperience).where(
        StudentExperience.experience_id == experience_id, StudentExperience.user_id == user_id
    ))
    if row is None:
        raise HTTPException(status_code=404, detail="Experience not found.")
    if "skills_used" in data and data["skills_used"] is not None:
        _validate_owned_skill_ids(db, user_id, data["skills_used"])
    merged_start = data.get("start_date", row.start_date)
    merged_end = data.get("end_date", row.end_date)
    if data.get("is_current") is True:
        merged_end = None
        data["end_date"] = None
    if merged_start and merged_end and merged_end < merged_start:
        raise HTTPException(status_code=422, detail="end_date must be on or after start_date.")
    for key, value in data.items():
        setattr(row, key, value)
    db.commit()
    db.refresh(row)
    return row


def delete_experience(db: Session, user_id: UUID, experience_id: UUID) -> None:
    row = db.scalar(select(StudentExperience).where(
        StudentExperience.experience_id == experience_id, StudentExperience.user_id == user_id
    ))
    if row is None:
        raise HTTPException(status_code=404, detail="Experience not found.")
    db.delete(row)
    db.commit()


def list_achievements(db: Session, user_id: UUID) -> list[StudentAchievement]:
    return list(db.scalars(
        select(StudentAchievement).where(StudentAchievement.user_id == user_id)
        .order_by(StudentAchievement.achieved_on.desc().nullslast(), StudentAchievement.created_at.desc())
    ).all())


def add_achievement(db: Session, user_id: UUID, data: dict) -> StudentAchievement:
    _require_profile(db, user_id)
    count = db.scalar(select(func.count()).select_from(StudentAchievement).where(StudentAchievement.user_id == user_id)) or 0
    if count >= MAX_PORTFOLIO_RECORDS:
        raise HTTPException(status_code=409, detail="A student profile can contain at most 100 achievement records.")
    row = StudentAchievement(user_id=user_id, **data)
    db.add(row)
    db.commit()
    db.refresh(row)
    return row


def update_achievement(db: Session, user_id: UUID, achievement_id: UUID, data: dict) -> StudentAchievement:
    row = db.scalar(select(StudentAchievement).where(
        StudentAchievement.achievement_id == achievement_id, StudentAchievement.user_id == user_id
    ))
    if row is None:
        raise HTTPException(status_code=404, detail="Achievement not found.")
    for key, value in data.items():
        setattr(row, key, value)
    db.commit()
    db.refresh(row)
    return row


def delete_achievement(db: Session, user_id: UUID, achievement_id: UUID) -> None:
    row = db.scalar(select(StudentAchievement).where(
        StudentAchievement.achievement_id == achievement_id, StudentAchievement.user_id == user_id
    ))
    if row is None:
        raise HTTPException(status_code=404, detail="Achievement not found.")
    db.delete(row)
    db.commit()
