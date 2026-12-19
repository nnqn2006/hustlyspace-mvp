from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, Query, Response, status
from sqlalchemy.orm import Session

from app.api.deps.current_user import get_current_user_id
from app.db.session import get_db
from app.schemas.student_profile import (
    ProfileCreate,
    ProfileUpdate,
    SkillEvidenceCreate,
    SkillEvidenceOut,
    StudentInterestOut,
    StudentInterestReplace,
    StudentPreferenceOut,
    StudentPreferenceUpsert,
    StudentProfileOut,
    StudentSkillCreate,
    StudentSkillOut,
    StudentSkillUpdate,
    StudentExperienceCreate, StudentExperienceOut, StudentExperienceUpdate,
    StudentAchievementCreate, StudentAchievementOut, StudentAchievementUpdate,
)
from app.services import student_profile_service as service

router = APIRouter(prefix="/profile", tags=["student-profile"])


@router.get("", response_model=StudentProfileOut)
def read_profile(
    user_id: UUID = Depends(get_current_user_id), db: Session = Depends(get_db)
):
    profile = service.get_profile(db, user_id)
    if profile is None:
        raise HTTPException(status_code=404, detail="Student profile not found.")
    return profile


@router.post("", response_model=StudentProfileOut, status_code=status.HTTP_201_CREATED)
def create_profile(
    payload: ProfileCreate,
    user_id: UUID = Depends(get_current_user_id),
    db: Session = Depends(get_db),
):
    return service.create_profile(db, user_id, payload.model_dump())


@router.patch("", response_model=StudentProfileOut)
def patch_profile(
    payload: ProfileUpdate,
    user_id: UUID = Depends(get_current_user_id),
    db: Session = Depends(get_db),
):
    data = payload.model_dump(exclude_unset=True)
    if not data:
        raise HTTPException(status_code=422, detail="At least one profile field must be provided.")
    return service.update_profile(db, user_id, data)


@router.get("/preferences", response_model=StudentPreferenceOut)
def read_preferences(
    user_id: UUID = Depends(get_current_user_id), db: Session = Depends(get_db)
):
    preferences = service.get_preferences(db, user_id)
    if preferences is None:
        raise HTTPException(status_code=404, detail="Student preferences not found.")
    return preferences


@router.put("/preferences", response_model=StudentPreferenceOut)
def put_preferences(
    payload: StudentPreferenceUpsert,
    user_id: UUID = Depends(get_current_user_id),
    db: Session = Depends(get_db),
):
    return service.upsert_preferences(db, user_id, payload.model_dump())


@router.get("/interests", response_model=list[StudentInterestOut])
def read_interests(
    user_id: UUID = Depends(get_current_user_id), db: Session = Depends(get_db)
):
    return service.list_interests(db, user_id)


@router.put("/interests", response_model=list[StudentInterestOut])
def put_interests(
    payload: StudentInterestReplace,
    user_id: UUID = Depends(get_current_user_id),
    db: Session = Depends(get_db),
):
    return service.replace_interests(db, user_id, [item.model_dump() for item in payload.items])


@router.get("/skills", response_model=list[StudentSkillOut])
def read_student_skills(
    user_id: UUID = Depends(get_current_user_id), db: Session = Depends(get_db)
):
    return service.list_student_skills(db, user_id)


@router.post("/skills", response_model=StudentSkillOut, status_code=status.HTTP_201_CREATED)
def post_student_skill(
    payload: StudentSkillCreate,
    user_id: UUID = Depends(get_current_user_id),
    db: Session = Depends(get_db),
):
    return service.add_student_skill(db, user_id, payload.model_dump())


@router.patch("/skills/{skill_id}", response_model=StudentSkillOut)
def patch_student_skill(
    skill_id: str,
    payload: StudentSkillUpdate,
    user_id: UUID = Depends(get_current_user_id),
    db: Session = Depends(get_db),
):
    data = payload.model_dump(exclude_unset=True)
    if not data:
        raise HTTPException(status_code=422, detail="At least one skill field must be provided.")
    return service.update_student_skill(db, user_id, skill_id, data)


@router.delete("/skills/{skill_id}", status_code=status.HTTP_204_NO_CONTENT)
def remove_student_skill(
    skill_id: str,
    user_id: UUID = Depends(get_current_user_id),
    db: Session = Depends(get_db),
):
    service.delete_student_skill(db, user_id, skill_id)
    return Response(status_code=status.HTTP_204_NO_CONTENT)


@router.get("/evidence", response_model=list[SkillEvidenceOut])
def read_student_evidence(
    skill_id: str | None = Query(default=None),
    user_id: UUID = Depends(get_current_user_id),
    db: Session = Depends(get_db),
):
    return service.list_evidence(db, user_id, skill_id)


@router.post("/evidence", response_model=SkillEvidenceOut, status_code=status.HTTP_201_CREATED)
def post_student_evidence(
    payload: SkillEvidenceCreate,
    user_id: UUID = Depends(get_current_user_id),
    db: Session = Depends(get_db),
):
    return service.add_evidence(db, user_id, payload.model_dump())


@router.delete("/evidence/{evidence_id}", status_code=status.HTTP_204_NO_CONTENT)
def remove_student_evidence(
    evidence_id: UUID,
    user_id: UUID = Depends(get_current_user_id),
    db: Session = Depends(get_db),
):
    service.delete_evidence(db, user_id, evidence_id)
    return Response(status_code=status.HTTP_204_NO_CONTENT)


@router.get("/experiences", response_model=list[StudentExperienceOut])
def read_experiences(
    user_id: UUID = Depends(get_current_user_id), db: Session = Depends(get_db)
):
    return service.list_experiences(db, user_id)


@router.post("/experiences", response_model=StudentExperienceOut, status_code=status.HTTP_201_CREATED)
def post_experience(
    payload: StudentExperienceCreate,
    user_id: UUID = Depends(get_current_user_id), db: Session = Depends(get_db)
):
    return service.add_experience(db, user_id, payload.model_dump())


@router.patch("/experiences/{experience_id}", response_model=StudentExperienceOut)
def patch_experience(
    experience_id: UUID, payload: StudentExperienceUpdate,
    user_id: UUID = Depends(get_current_user_id), db: Session = Depends(get_db)
):
    data = payload.model_dump(exclude_unset=True)
    if not data:
        raise HTTPException(status_code=422, detail="At least one experience field must be provided.")
    return service.update_experience(db, user_id, experience_id, data)


@router.delete("/experiences/{experience_id}", status_code=status.HTTP_204_NO_CONTENT)
def remove_experience(
    experience_id: UUID, user_id: UUID = Depends(get_current_user_id), db: Session = Depends(get_db)
):
    service.delete_experience(db, user_id, experience_id)
    return Response(status_code=status.HTTP_204_NO_CONTENT)


@router.get("/achievements", response_model=list[StudentAchievementOut])
def read_achievements(
    user_id: UUID = Depends(get_current_user_id), db: Session = Depends(get_db)
):
    return service.list_achievements(db, user_id)


@router.post("/achievements", response_model=StudentAchievementOut, status_code=status.HTTP_201_CREATED)
def post_achievement(
    payload: StudentAchievementCreate,
    user_id: UUID = Depends(get_current_user_id), db: Session = Depends(get_db)
):
    return service.add_achievement(db, user_id, payload.model_dump())


@router.patch("/achievements/{achievement_id}", response_model=StudentAchievementOut)
def patch_achievement(
    achievement_id: UUID, payload: StudentAchievementUpdate,
    user_id: UUID = Depends(get_current_user_id), db: Session = Depends(get_db)
):
    data = payload.model_dump(exclude_unset=True)
    if not data:
        raise HTTPException(status_code=422, detail="At least one achievement field must be provided.")
    return service.update_achievement(db, user_id, achievement_id, data)


@router.delete("/achievements/{achievement_id}", status_code=status.HTTP_204_NO_CONTENT)
def remove_achievement(
    achievement_id: UUID, user_id: UUID = Depends(get_current_user_id), db: Session = Depends(get_db)
):
    service.delete_achievement(db, user_id, achievement_id)
    return Response(status_code=status.HTTP_204_NO_CONTENT)
