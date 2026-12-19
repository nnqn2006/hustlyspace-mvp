from datetime import datetime, timezone
from uuid import UUID

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.api.deps.current_user import get_current_user_id
from app.core.config import settings
from app.db.session import get_db
from app.main import app
from app.models import Base, StudentPreparationPlan, StudentProfile

USER_ID = UUID("abababab-abab-4bab-8bab-abababababab")


@pytest.fixture()
def preparation_client(monkeypatch):
    engine = create_engine("sqlite://", connect_args={"check_same_thread": False}, poolclass=StaticPool)
    Base.metadata.create_all(engine)
    factory = sessionmaker(bind=engine, autoflush=False, expire_on_commit=False)

    def override_db():
        with factory() as db:
            yield db

    app.dependency_overrides[get_db] = override_db
    app.dependency_overrides[get_current_user_id] = lambda: USER_ID
    with factory() as db:
        db.add(StudentProfile(user_id=USER_ID, display_name="Plan Student", university="UEL", major="MIS"))
        db.add(StudentPreparationPlan(
            user_id=USER_ID, competition_slug="demo-comp", competition_title="Demo Competition",
            model_used="gpt-test", plan_data={"plan_title": "Test plan", "roadmap": [
                {"task_id": "task-1", "title": "Review brief"},
            ]}, completed_task_ids=[],
        ))
        db.commit()

    with TestClient(app) as client:
        yield client
    app.dependency_overrides.clear()
    Base.metadata.drop_all(engine)
    engine.dispose()


def test_preparation_plan_list_and_persisted_task_progress(preparation_client):
    client = preparation_client
    rows = client.get("/api/v1/preparation/plans?competition_slug=demo-comp")
    assert rows.status_code == 200, rows.text
    plan = rows.json()[0]
    assert plan["completed_task_ids"] == []

    updated = client.patch(
        f"/api/v1/preparation/plans/{plan['plan_id']}/tasks/task-1",
        json={"completed": True},
    )
    assert updated.status_code == 200, updated.text
    assert updated.json()["completed_task_ids"] == ["task-1"]

    unchecked = client.patch(
        f"/api/v1/preparation/plans/{plan['plan_id']}/tasks/task-1",
        json={"completed": False},
    )
    assert unchecked.status_code == 200
    assert unchecked.json()["completed_task_ids"] == []


def test_preparation_task_rejects_unknown_id(preparation_client):
    client = preparation_client
    plan = client.get("/api/v1/preparation/plans").json()[0]
    response = client.patch(
        f"/api/v1/preparation/plans/{plan['plan_id']}/tasks/not-a-real-task",
        json={"completed": True},
    )
    assert response.status_code == 404


def test_generation_requires_openai_key(preparation_client, monkeypatch):
    monkeypatch.setattr(settings, "openai_api_key", None)
    response = preparation_client.post("/api/v1/preparation/plans/generate", json={
        "competition_slug": "demo-comp", "competition_title": "Demo Competition",
        "required_skills": ["Market Research"],
    })
    assert response.status_code == 503
    assert "OPENAI_API_KEY" in response.json()["detail"]
