import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine, select
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool
from uuid import UUID

from app.api.deps.current_user import get_current_user_id
from app.core.config import settings
from app.db.session import get_db
from app.main import app
from app.models import Base, Skill, SkillCategory, SkillProficiencyLevel, SkillEvidence, StudentInterest, StudentProfile, StudentSkill

USER_ID = "0f6e1d0d-3f2d-4f10-9a8b-7fd9f4f15a01"


@pytest.fixture()
def onboarding_client(monkeypatch):
    engine = create_engine("sqlite://", connect_args={"check_same_thread": False}, poolclass=StaticPool)
    Base.metadata.create_all(engine)
    factory = sessionmaker(bind=engine, autoflush=False, expire_on_commit=False)

    def override_db():
        with factory() as db:
            yield db

    previous_env = settings.app_env
    settings.app_env = "development"
    app.dependency_overrides[get_db] = override_db
    with factory() as db:
        db.add(SkillCategory(category_id="business_strategy", name_en="Business & Strategy", name_vi="Kinh doanh", description_en="desc", description_vi="desc", display_order=1))
        for level, code in [(1, "beginner"), (2, "basic"), (3, "working"), (4, "advanced"), (5, "expert")]:
            db.add(SkillProficiencyLevel(level=level, code=code, name_en=code, name_vi=code, description_en=code, description_vi=code))
        db.add_all([
            Skill(skill_id="market_research", category_id="business_strategy", name_en="Market Research", name_vi="Nghiên cứu thị trường", description_en="desc", description_vi="desc", skill_type="domain", is_active=True),
            Skill(skill_id="presentation", category_id="business_strategy", name_en="Presentation", name_vi="Thuyết trình", description_en="desc", description_vi="desc", skill_type="transferable", is_active=True),
        ])
        db.commit()

    with TestClient(app) as client:
        yield client, {"X-Dev-User-ID": USER_ID}, factory

    app.dependency_overrides.clear()
    settings.app_env = previous_env
    Base.metadata.drop_all(engine)
    engine.dispose()


def test_onboarding_persists_profile_preferences_interests_and_taxonomy_skills(onboarding_client):
    client, headers, factory = onboarding_client
    response = client.post("/api/v1/profile/onboarding", headers=headers, json={
        "display_name": "Student Demo", "university": "UEL", "major": "MIS", "study_year": 3,
        "province": "Ho Chi Minh City", "interests": ["Business & Economics", "Technology & Engineering"],
        "skills": [
            {"skill_name": "Market Research", "self_assessed_level": 3},
            {"skill_name": "Presentation", "self_assessed_level": 2},
            {"skill_name": "A skill not in taxonomy", "self_assessed_level": 1},
        ],
        "goals": ["Build my portfolio", "Challenge myself"], "experience_summary": "Participated in 1–2 competitions",
        "available_hours_per_week": 6, "preferred_team_format": "team", "challenge_preference": "intermediate",
    })
    assert response.status_code == 200, response.text
    body = response.json()
    assert body["saved_skill_count"] == 2
    assert body["saved_interest_count"] == 2
    assert body["unmatched_skills"] == ["A skill not in taxonomy"]

    with factory() as db:
        profile = db.get(StudentProfile, UUID(USER_ID))
        assert profile.display_name == "Student Demo"
        assert profile.goals == ["Build my portfolio", "Challenge myself"]
        assert profile.experience_summary == "Participated in 1–2 competitions"
        assert len(db.scalars(select(StudentInterest).where(StudentInterest.user_id == UUID(USER_ID))).all()) == 2
        saved_skills = db.scalars(select(StudentSkill).where(StudentSkill.user_id == UUID(USER_ID))).all()
        assert {row.skill_id for row in saved_skills} == {"market_research", "presentation"}


def test_dev_identity_is_not_accepted_outside_development(monkeypatch):
    from app.core.config import settings
    from fastapi.testclient import TestClient
    from app.main import app

    monkeypatch.setattr(settings, "app_env", "production")
    with TestClient(app) as client:
        response = client.get("/api/v1/profile", headers={"X-Dev-User-ID": USER_ID})
    assert response.status_code == 401


def test_re_onboarding_preserves_existing_skill_evidence(onboarding_client):
    client, headers, factory = onboarding_client
    first = client.post("/api/v1/profile/onboarding", headers=headers, json={
        "display_name": "Student Demo", "university": "UEL", "major": "MIS", "study_year": 3,
        "skills": [{"skill_name": "Market Research", "self_assessed_level": 3}],
        "available_hours_per_week": 6,
    })
    assert first.status_code == 200, first.text
    with factory() as db:
        student_skill = db.scalar(select(StudentSkill).where(StudentSkill.user_id == UUID(USER_ID)))
        db.add(SkillEvidence(
            student_skill_id=student_skill.student_skill_id,
            title="Research project report", evidence_type="project",
            description="Evidence added before re-onboarding", review_status="verified",
        ))
        db.commit()

    second = client.post("/api/v1/profile/onboarding", headers=headers, json={
        "display_name": "Student Demo Updated", "university": "UEL", "major": "MIS", "study_year": 3,
        "skills": [{"skill_name": "Market Research", "self_assessed_level": 4}],
        "available_hours_per_week": 8,
    })
    assert second.status_code == 200, second.text
    with factory() as db:
        student_skill = db.scalar(select(StudentSkill).where(StudentSkill.user_id == UUID(USER_ID)))
        assert student_skill.self_assessed_level == 4
        assert student_skill.assessment_status == "self_assessed"
        evidence = db.query(SkillEvidence).filter(SkillEvidence.student_skill_id == student_skill.student_skill_id).one()
        assert evidence.title == "Research project report"
        assert evidence.review_status == "verified"
