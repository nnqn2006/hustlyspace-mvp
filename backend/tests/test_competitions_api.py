import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.main import app
from app.db.session import get_db
from app.models import Base, Competition


@pytest.fixture()
def client():
    engine = create_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    Base.metadata.create_all(engine)
    TestingSessionLocal = sessionmaker(bind=engine, autoflush=False, expire_on_commit=False)

    def override_get_db():
        with TestingSessionLocal() as session:
            yield session

    app.dependency_overrides[get_db] = override_get_db
    with TestingSessionLocal() as session:
        session.add(Competition(
            competition_id="TEST_1",
            slug="test-competition",
            name="Test Competition",
            domains=["business"],
            difficulty_level=2,
            difficulty_label="Intermediate",
            difficulty_is_official=False,
            aliases=[],
            skill_tags=[],
        ))
        session.commit()

    with TestClient(app) as test_client:
        yield test_client

    app.dependency_overrides.clear()
    Base.metadata.drop_all(engine)
    engine.dispose()


def test_list_competitions(client):
    response = client.get("/api/v1/competitions")
    assert response.status_code == 200
    payload = response.json()
    assert len(payload) == 1
    assert payload[0]["slug"] == "test-competition"


def test_filter_competitions_by_difficulty(client):
    response = client.get("/api/v1/competitions?difficulty=2")
    assert response.status_code == 200
    assert len(response.json()) == 1


def test_list_editions_returns_404_for_unknown_slug(client):
    response = client.get("/api/v1/competitions/unknown/editions")
    assert response.status_code == 404
