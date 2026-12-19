from uuid import UUID

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.main import app
from app.db.session import get_db
from app.models import Base, Skill, SkillCategory, SkillProficiencyLevel

USER_ID = "0f6e1d0d-3f2d-4f10-9a8b-7fd9f4f15a01"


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
            category_id="business_strategy", name_en="Business & Strategy", name_vi="Kinh doanh",
            description_en="Business", description_vi="Kinh doanh", display_order=1,
        ))
        for level, code in [(1, "beginner"), (2, "basic"), (3, "working"), (4, "advanced"), (5, "expert")]:
            session.add(SkillProficiencyLevel(level=level, code=code, name_en=code, name_vi=code,
                description_en=code, description_vi=code))
        session.add(Skill(skill_id="market_research", category_id="business_strategy", name_en="Market Research",
            name_vi="Nghien cuu thi truong", description_en="Research", description_vi="Research",
            skill_type="domain", is_active=True))
        session.commit()

    headers = {"X-Dev-User-ID": USER_ID}
    with TestClient(app) as test_client:
        yield test_client, headers
    app.dependency_overrides.clear()
    Base.metadata.drop_all(engine)
    engine.dispose()


def setup_profile(test_client, headers):
    response = test_client.post("/api/v1/profile", headers=headers, json={"display_name": "Portfolio Student"})
    assert response.status_code == 201
    test_client.post("/api/v1/profile/skills", headers=headers, json={"skill_id": "market_research", "self_assessed_level": 3})


def test_experience_create_list_update_delete(client):
    test_client, headers = client
    setup_profile(test_client, headers)
    created = test_client.post("/api/v1/profile/experiences", headers=headers, json={
        "experience_type": "project", "title": "Retail Analytics Dashboard", "organization": "UEL",
        "role": "Business Analyst", "start_date": "2026-01-01", "end_date": "2026-03-01",
        "skills_used": ["market_research"], "outcome": "Course project", "visibility": "private"
    })
    assert created.status_code == 201, created.text
    record_id = created.json()["experience_id"]
    assert created.json()["skills_used"] == ["market_research"]
    assert len(test_client.get("/api/v1/profile/experiences", headers=headers).json()) == 1
    updated = test_client.patch(f"/api/v1/profile/experiences/{record_id}", headers=headers, json={"outcome": "Presented to instructor"})
    assert updated.status_code == 200
    assert updated.json()["outcome"] == "Presented to instructor"
    deleted = test_client.delete(f"/api/v1/profile/experiences/{record_id}", headers=headers)
    assert deleted.status_code == 204
    assert test_client.get("/api/v1/profile/experiences", headers=headers).json() == []


def test_experience_rejects_unowned_skill(client):
    test_client, headers = client
    setup_profile(test_client, headers)
    response = test_client.post("/api/v1/profile/experiences", headers=headers, json={
        "experience_type": "project", "title": "Test project", "skills_used": ["financial_modeling"]
    })
    assert response.status_code == 422


def test_experience_rejects_invalid_date_order(client):
    test_client, headers = client
    setup_profile(test_client, headers)
    response = test_client.post("/api/v1/profile/experiences", headers=headers, json={
        "experience_type": "internship", "title": "Analyst Internship",
        "start_date": "2026-05-01", "end_date": "2026-04-01"
    })
    assert response.status_code == 422


def test_experience_user_isolation(client):
    test_client, headers = client
    setup_profile(test_client, headers)
    other_headers = {"X-Dev-User-ID": "df6e1d0d-3f2d-4f10-9a8b-7fd9f4f15a02"}
    test_client.post("/api/v1/profile", headers=other_headers, json={"display_name": "Other Student"})
    created = test_client.post("/api/v1/profile/experiences", headers=headers, json={
        "experience_type": "research", "title": "Student research"})
    record_id = created.json()["experience_id"]
    assert test_client.get("/api/v1/profile/experiences", headers=other_headers).json() == []
    assert test_client.delete(f"/api/v1/profile/experiences/{record_id}", headers=other_headers).status_code == 404


def test_achievement_create_list_update_delete(client):
    test_client, headers = client
    setup_profile(test_client, headers)
    created = test_client.post("/api/v1/profile/achievements", headers=headers, json={
        "achievement_type": "award", "title": "Runner-up AIS4EE", "issuer": "AIS4EE",
        "achieved_on": "2026-06-01", "credential_url": "https://example.com/certificate"
    })
    assert created.status_code == 201, created.text
    record_id = created.json()["achievement_id"]
    assert len(test_client.get("/api/v1/profile/achievements", headers=headers).json()) == 1
    updated = test_client.patch(f"/api/v1/profile/achievements/{record_id}", headers=headers, json={"issuer": "Competition Organizer"})
    assert updated.status_code == 200
    assert updated.json()["issuer"] == "Competition Organizer"
    assert test_client.delete(f"/api/v1/profile/achievements/{record_id}", headers=headers).status_code == 204


def test_achievement_user_isolation(client):
    test_client, headers = client
    setup_profile(test_client, headers)
    other_headers = {"X-Dev-User-ID": "df6e1d0d-3f2d-4f10-9a8b-7fd9f4f15a02"}
    test_client.post("/api/v1/profile", headers=other_headers, json={"display_name": "Other Student"})
    created = test_client.post("/api/v1/profile/achievements", headers=headers, json={
        "achievement_type": "certificate", "title": "SQL Certificate"})
    record_id = created.json()["achievement_id"]
    assert test_client.get("/api/v1/profile/achievements", headers=other_headers).json() == []
    assert test_client.delete(f"/api/v1/profile/achievements/{record_id}", headers=other_headers).status_code == 404


def test_portfolio_requires_profile(client):
    test_client, headers = client
    response = test_client.post("/api/v1/profile/experiences", headers=headers, json={
        "experience_type": "project", "title": "Orphan project"})
    assert response.status_code == 404


def test_deleting_skill_clears_experience_skill_links(client):
    test_client, headers = client
    setup_profile(test_client, headers)
    created = test_client.post("/api/v1/profile/experiences", headers=headers, json={
        "experience_type": "project", "title": "Research Dashboard", "skills_used": ["market_research"]
    })
    assert created.status_code == 201
    assert test_client.delete("/api/v1/profile/skills/market_research", headers=headers).status_code == 204
    remaining = test_client.get("/api/v1/profile/experiences", headers=headers).json()
    assert remaining[0]["skills_used"] == []
