import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.main import app
from app.db.session import get_db
from app.models import (
    Base,
    Competition,
    CompetitionEdition,
    CompetitionRound,
    DataSource,
    RubricCriterion,
)


@pytest.fixture()
def intelligence_client():
    engine = create_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    Base.metadata.create_all(engine)
    testing_session = sessionmaker(bind=engine, autoflush=False, expire_on_commit=False)

    def override_get_db():
        with testing_session() as session:
            yield session

    app.dependency_overrides[get_db] = override_get_db

    with testing_session() as session:
        competition = Competition(
            competition_id="TEST_INTEL_1",
            slug="test-intelligence",
            name="Test Intelligence Competition",
            aliases=[],
            domains=["business"],
            difficulty_level=2,
            difficulty_label="Intermediate",
            difficulty_is_official=False,
            skill_tags=["analysis"],
        )
        edition_2025 = CompetitionEdition(
            edition_id="TEST_INTEL_2025",
            competition_id="TEST_INTEL_1",
            season_label="2025",
            status="completed",
            geography_scope="Vietnam",
            data_quality_flags=[],
            edition_metadata={},
        )
        edition_2026 = CompetitionEdition(
            edition_id="TEST_INTEL_2026",
            competition_id="TEST_INTEL_1",
            season_label="2026",
            status="upcoming",
            geography_scope="Vietnam",
            data_quality_flags=[],
            edition_metadata={},
        )
        shared_source = DataSource(
            source_id="SRC_INTEL_SHARED",
            publisher="Test Organizer",
            title="Official competition guide",
            source_url="https://example.org/guide",
            source_type="official_rules",
            authority="organizer",
            claims=["rounds", "rubric"],
            notes=None,
        )
        edition_2025.sources = [shared_source]
        edition_2026.sources = [shared_source]
        edition_2025.rubric_criteria = [
            RubricCriterion(
                stage="final",
                criterion_name="Innovation",
                criterion_description="Novelty of solution",
                max_points=30,
                weight_pct=30,
                official_numeric=True,
                source_ids=["SRC_INTEL_SHARED"],
            ),
            RubricCriterion(
                stage="final",
                criterion_name="Team capability",
                criterion_description=None,
                max_points=None,
                weight_pct=None,
                official_numeric=False,
                source_ids=["SRC_INTEL_SHARED"],
            ),
        ]
        edition_2026.rubric_criteria = [
            RubricCriterion(
                stage="semifinal",
                criterion_name="Feasibility",
                criterion_description="Can the team execute the idea?",
                max_points=None,
                weight_pct=None,
                official_numeric=False,
                source_ids=["SRC_INTEL_SHARED"],
            )
        ]
        edition_2025.rounds = [
            CompetitionRound(
                round_order=2,
                round_name="Final",
                format="Presentation",
                deliverables=["Pitch deck"],
                source_ids=["SRC_INTEL_SHARED"],
            ),
            CompetitionRound(
                round_order=1,
                round_name="Preliminary",
                format=None,
                deliverables=[],
                source_ids=["SRC_INTEL_SHARED"],
            ),
        ]
        edition_2026.rounds = [
            CompetitionRound(
                round_order=1,
                round_name="Application review",
                format="Online review",
                deliverables=["Application form"],
                source_ids=["SRC_INTEL_SHARED"],
            )
        ]
        session.add(competition)
        session.add_all([edition_2025, edition_2026])
        session.commit()

    with TestClient(app) as client:
        yield client

    app.dependency_overrides.clear()
    Base.metadata.drop_all(engine)
    engine.dispose()


def test_rubric_endpoint_groups_criteria_by_edition(intelligence_client):
    response = intelligence_client.get("/api/v1/competitions/test-intelligence/rubric")
    assert response.status_code == 200
    payload = response.json()
    assert payload["edition_count"] == 2
    assert payload["rubric_criterion_count"] == 3
    assert payload["official_numeric_count"] == 1
    assert payload["qualitative_count"] == 2
    assert payload["editions"][0]["edition_id"] == "TEST_INTEL_2026"


def test_rubric_endpoint_supports_edition_stage_and_official_filters(intelligence_client):
    response = intelligence_client.get(
        "/api/v1/competitions/test-intelligence/rubric",
        params={"edition_id": "TEST_INTEL_2025", "stage": "FINAL", "official_only": "true"},
    )
    assert response.status_code == 200
    payload = response.json()
    assert payload["edition_count"] == 1
    assert payload["rubric_criterion_count"] == 1
    assert payload["editions"][0]["rubric_criteria"][0]["criterion_name"] == "Innovation"


def test_rounds_endpoint_sorts_rounds_by_round_order(intelligence_client):
    response = intelligence_client.get("/api/v1/competitions/test-intelligence/rounds")
    assert response.status_code == 200
    payload = response.json()
    assert payload["round_count"] == 3
    rounds_2025 = next(item for item in payload["editions"] if item["edition_id"] == "TEST_INTEL_2025")["rounds"]
    assert [item["round_name"] for item in rounds_2025] == ["Preliminary", "Final"]


def test_sources_endpoint_deduplicates_sources_and_lists_linked_editions(intelligence_client):
    response = intelligence_client.get("/api/v1/competitions/test-intelligence/sources")
    assert response.status_code == 200
    payload = response.json()
    assert payload["source_count"] == 1
    assert len(payload["sources"][0]["linked_editions"]) == 2


def test_sources_endpoint_filters_by_edition(intelligence_client):
    response = intelligence_client.get(
        "/api/v1/competitions/test-intelligence/sources",
        params={"edition_id": "TEST_INTEL_2025"},
    )
    assert response.status_code == 200
    payload = response.json()
    assert payload["edition_count"] == 1
    assert payload["source_count"] == 1
    assert [item["edition_id"] for item in payload["sources"][0]["linked_editions"]] == ["TEST_INTEL_2025"]


def test_competition_intelligence_endpoints_return_404_for_unknown_competition(intelligence_client):
    for endpoint in ("rubric", "rounds", "sources"):
        response = intelligence_client.get(f"/api/v1/competitions/missing/{endpoint}")
        assert response.status_code == 404


def test_competition_intelligence_endpoints_return_404_for_unknown_edition(intelligence_client):
    for endpoint in ("rubric", "rounds", "sources"):
        response = intelligence_client.get(
            f"/api/v1/competitions/test-intelligence/{endpoint}",
            params={"edition_id": "MISSING"},
        )
        assert response.status_code == 404
