from uuid import UUID

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine, select, func
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.main import app
from app.db.session import get_db
from app.models import (
    Base,
    Skill,
    SkillCategory,
    SkillProficiencyLevel,
    StudentProfile,
    StudentSkill,
)

DEV_USER = "0f6e1d0d-3f2d-4f10-9a8b-7fd9f4f15a01"


@pytest.fixture()
def client():
    engine = create_engine("sqlite://", connect_args={"check_same_thread": False}, poolclass=StaticPool)
    Base.metadata.create_all(engine)
    factory = sessionmaker(bind=engine, autoflush=False, expire_on_commit=False)

    def override_get_db():
        with factory() as session:
            yield session

    app.dependency_overrides[get_db] = override_get_db
    with factory() as session:
        session.add(SkillCategory(
            category_id="business_strategy", name_en="Business & Strategy", name_vi="Kinh doanh và chiến lược",
            description_en="Business skills", description_vi="Kỹ năng kinh doanh", display_order=1,
        ))
        session.add(SkillProficiencyLevel(level=1, code="beginner", name_en="Beginner", name_vi="Mới bắt đầu", description_en="Basic", description_vi="Cơ bản"))
        session.add(SkillProficiencyLevel(level=2, code="basic", name_en="Basic", name_vi="Cơ bản", description_en="Basic tasks", description_vi="Tác vụ cơ bản"))
        session.add(SkillProficiencyLevel(level=3, code="working", name_en="Working", name_vi="Thực hành độc lập", description_en="Independent", description_vi="Độc lập"))
        session.add(SkillProficiencyLevel(level=4, code="advanced", name_en="Advanced", name_vi="Nâng cao", description_en="Complex", description_vi="Phức tạp"))
        session.add(SkillProficiencyLevel(level=5, code="expert", name_en="Expert", name_vi="Chuyên gia", description_en="Lead", description_vi="Dẫn dắt"))
        for skill_id, name_en, name_vi in [
            ("market_research", "Market Research", "Nghiên cứu thị trường"),
            ("business_model_design", "Business Model Design", "Thiết kế mô hình kinh doanh"),
            ("presentation", "Presentation", "Thuyết trình"),
            ("data_analysis", "Data Analysis", "Phân tích dữ liệu"),
            ("digital_marketing", "Digital Marketing", "Tiếp thị số"),
            ("financial_modeling", "Financial Modeling", "Mô hình hóa tài chính"),
        ]:
            session.add(Skill(
                skill_id=skill_id, category_id="business_strategy", name_en=name_en, name_vi=name_vi,
                description_en=name_en, description_vi=name_vi, skill_type="domain", is_active=True,
            ))
        session.commit()

    headers = {"X-Dev-User-ID": DEV_USER}
    with TestClient(app) as test_client:
        yield test_client, headers, factory

    app.dependency_overrides.clear()
    Base.metadata.drop_all(engine)
    engine.dispose()


def test_profile_requires_dev_identity(client):
    test_client, _, _ = client
    response = test_client.get("/api/v1/profile")
    assert response.status_code == 401


def test_create_and_get_profile(client):
    test_client, headers, _ = client
    payload = {"display_name": "Student One", "university": "UEL", "major": "MIS", "study_year": 3}
    created = test_client.post("/api/v1/profile", headers=headers, json=payload)
    assert created.status_code == 201
    assert created.json()["display_name"] == "Student One"
    assert created.json()["profile_visibility"] == "private"

    fetched = test_client.get("/api/v1/profile", headers=headers)
    assert fetched.status_code == 200
    assert fetched.json()["university"] == "UEL"


def test_duplicate_profile_returns_conflict(client):
    test_client, headers, _ = client
    payload = {"display_name": "Student One"}
    assert test_client.post("/api/v1/profile", headers=headers, json=payload).status_code == 201
    assert test_client.post("/api/v1/profile", headers=headers, json=payload).status_code == 409


def test_patch_profile_validates_and_updates(client):
    test_client, headers, _ = client
    test_client.post("/api/v1/profile", headers=headers, json={"display_name": "Student One"})
    response = test_client.patch("/api/v1/profile", headers=headers, json={"tagline": "MIS student"})
    assert response.status_code == 200
    assert response.json()["tagline"] == "MIS student"
    invalid = test_client.patch("/api/v1/profile", headers=headers, json={"study_year": 99})
    assert invalid.status_code == 422


def test_preferences_and_interests(client):
    test_client, headers, _ = client
    test_client.post("/api/v1/profile", headers=headers, json={"display_name": "Student One"})
    pref = test_client.put("/api/v1/profile/preferences", headers=headers, json={
        "primary_goal": "build_competition_portfolio", "challenge_preference": "intermediate",
        "available_hours_per_week": 8, "open_to_team_matching": True,
        "preferred_competition_types": ["case_competition", "hackathon"],
    })
    assert pref.status_code == 200
    assert pref.json()["available_hours_per_week"] == 8

    interests = test_client.put("/api/v1/profile/interests", headers=headers, json={
        "items": [{"domain_key": "digital_marketing", "priority": 5}, {"domain_key": "finance", "priority": 3}]
    })
    assert interests.status_code == 200
    assert len(interests.json()) == 2

    duplicate = test_client.put("/api/v1/profile/interests", headers=headers, json={
        "items": [{"domain_key": "finance", "priority": 3}, {"domain_key": "finance", "priority": 4}]
    })
    assert duplicate.status_code == 422


def test_student_skills_and_five_skill_limit(client):
    test_client, headers, _ = client
    test_client.post("/api/v1/profile", headers=headers, json={"display_name": "Student One"})
    for skill_id in ["market_research", "business_model_design", "presentation", "data_analysis", "digital_marketing"]:
        response = test_client.post("/api/v1/profile/skills", headers=headers, json={
            "skill_id": skill_id, "self_assessed_level": 3
        })
        assert response.status_code == 201
    extra = test_client.post("/api/v1/profile/skills", headers=headers, json={
        "skill_id": "financial_modeling", "self_assessed_level": 2
    })
    assert extra.status_code == 409
    listed = test_client.get("/api/v1/profile/skills", headers=headers)
    assert listed.status_code == 200
    assert len(listed.json()) == 5


def test_student_skill_duplicate_and_level_update(client):
    test_client, headers, _ = client
    test_client.post("/api/v1/profile", headers=headers, json={"display_name": "Student One"})
    payload = {"skill_id": "market_research", "self_assessed_level": 2}
    assert test_client.post("/api/v1/profile/skills", headers=headers, json=payload).status_code == 201
    assert test_client.post("/api/v1/profile/skills", headers=headers, json=payload).status_code == 409
    updated = test_client.patch("/api/v1/profile/skills/market_research", headers=headers, json={"self_assessed_level": 4})
    assert updated.status_code == 200
    assert updated.json()["self_assessed_level"] == 4


def test_evidence_creation_is_pending_and_owner_scoped(client):
    test_client, headers, _ = client
    test_client.post("/api/v1/profile", headers=headers, json={"display_name": "Student One"})
    test_client.post("/api/v1/profile/skills", headers=headers, json={"skill_id": "market_research", "self_assessed_level": 3})
    evidence = test_client.post("/api/v1/profile/evidence", headers=headers, json={
        "skill_id": "market_research", "title": "Market research project", "evidence_type": "project",
        "description": "A course project", "evidence_url": "https://example.com/project", "visibility": "private"
    })
    assert evidence.status_code == 201
    assert evidence.json()["review_status"] == "pending_review"
    evidence_id = evidence.json()["evidence_id"]
    listed = test_client.get("/api/v1/profile/evidence?skill_id=market_research", headers=headers)
    assert listed.status_code == 200
    assert len(listed.json()) == 1
    deleted = test_client.delete(f"/api/v1/profile/evidence/{evidence_id}", headers=headers)
    assert deleted.status_code == 204


def test_cannot_attach_evidence_to_unowned_skill(client):
    test_client, headers, _ = client
    test_client.post("/api/v1/profile", headers=headers, json={"display_name": "Student One"})
    response = test_client.post("/api/v1/profile/evidence", headers=headers, json={
        "skill_id": "market_research", "title": "Evidence", "evidence_type": "project"
    })
    assert response.status_code == 404


def test_deleting_student_skill_cascades_evidence(client):
    test_client, headers, _ = client
    test_client.post("/api/v1/profile", headers=headers, json={"display_name": "Student One"})
    test_client.post("/api/v1/profile/skills", headers=headers, json={"skill_id": "market_research", "self_assessed_level": 3})
    test_client.post("/api/v1/profile/evidence", headers=headers, json={
        "skill_id": "market_research", "title": "Evidence", "evidence_type": "project"
    })
    removed = test_client.delete("/api/v1/profile/skills/market_research", headers=headers)
    assert removed.status_code == 204
    assert test_client.get("/api/v1/profile/evidence", headers=headers).json() == []


def test_student_data_is_isolated_by_user_id(client):
    test_client, headers, _ = client
    second_headers = {"X-Dev-User-ID": "df6e1d0d-3f2d-4f10-9a8b-7fd9f4f15a02"}
    test_client.post("/api/v1/profile", headers=headers, json={"display_name": "Student One"})
    test_client.post("/api/v1/profile", headers=second_headers, json={"display_name": "Student Two"})
    test_client.post("/api/v1/profile/skills", headers=headers, json={"skill_id": "market_research", "self_assessed_level": 3})

    first_user_skills = test_client.get("/api/v1/profile/skills", headers=headers)
    second_user_skills = test_client.get("/api/v1/profile/skills", headers=second_headers)
    assert first_user_skills.status_code == 200
    assert len(first_user_skills.json()) == 1
    assert second_user_skills.status_code == 200
    assert second_user_skills.json() == []
