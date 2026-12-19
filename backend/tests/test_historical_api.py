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
    CompetitionMetric,
    CompetitionOutcome,
    CompetitionRound,
    DataSource,
    RubricCriterion,
)


@pytest.fixture()
def historical_client():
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
            competition_id="TEST_HIST_1",
            slug="test-historical",
            name="Test Historical Competition",
            aliases=[],
            domains=["finance"],
            difficulty_level=3,
            difficulty_label="Intermediate",
            difficulty_is_official=False,
            skill_tags=["analysis"],
        )
        edition = CompetitionEdition(
            edition_id="TEST_HIST_2025",
            competition_id="TEST_HIST_1",
            season_label="2025",
            status="completed",
            geography_scope="Vietnam",
            data_quality_flags=["Test fixture data; not real competition statistics."],
            edition_metadata={"team_size": {"min": 2, "max": 4}},
        )
        source = DataSource(
            source_id="SRC_TEST_HIST",
            publisher="Test Publisher",
            title="Test official rulebook",
            source_url="https://example.org/test-rulebook",
            source_type="rulebook",
            authority="organizer",
            claims=["team size"],
            notes="Fixture only",
        )
        edition.sources = [source]
        edition.metrics = [CompetitionMetric(
            metric_key="registered_teams",
            metric_value=100,
            operator="=",
            unit="teams",
            stage="registration",
            population_definition="All registered teams",
            geography_scope="Vietnam",
            quality_label="test_fixture",
            is_derived=False,
            source_ids=["SRC_TEST_HIST"],
        )]
        edition.rounds = [CompetitionRound(
            round_order=1,
            round_name="Preliminary",
            deliverables=["Business proposal"],
            source_ids=["SRC_TEST_HIST"],
        )]
        edition.rubric_criteria = [RubricCriterion(
            stage="final",
            criterion_name="Feasibility",
            max_points=None,
            weight_pct=None,
            official_numeric=False,
            source_ids=["SRC_TEST_HIST"],
        )]
        edition.outcomes = [CompetitionOutcome(
            rank=1,
            team_name="Example Team",
            institution_name="Example University",
            award="Winner",
            advancement_stage="final",
            source_ids=["SRC_TEST_HIST"],
        )]
        session.add(competition)
        session.add(edition)
        session.commit()

    with TestClient(app) as client:
        yield client

    app.dependency_overrides.clear()
    Base.metadata.drop_all(engine)
    engine.dispose()


def test_historical_endpoint_returns_edition_detail_and_provenance(historical_client):
    response = historical_client.get("/api/v1/competitions/test-historical/historical")
    assert response.status_code == 200
    payload = response.json()
    assert payload["competition"]["slug"] == "test-historical"
    assert payload["overview"]["edition_count"] == 1
    assert payload["overview"]["metric_count"] == 1
    assert payload["overview"]["round_count"] == 1
    assert payload["overview"]["rubric_criterion_count"] == 1
    assert payload["overview"]["outcome_count"] == 1
    edition = payload["editions"][0]
    assert edition["metrics"][0]["metric_key"] == "registered_teams"
    assert edition["rubric_criteria"][0]["criterion_name"] == "Feasibility"
    assert edition["sources"][0]["source_id"] == "SRC_TEST_HIST"
    assert any("not a prediction" in note for note in payload["methodology_notes"])


def test_historical_endpoint_returns_404_for_unknown_competition(historical_client):
    response = historical_client.get("/api/v1/competitions/unknown/historical")
    assert response.status_code == 404


def test_specific_edition_endpoint_returns_detail(historical_client):
    response = historical_client.get(
        "/api/v1/competitions/test-historical/editions/TEST_HIST_2025/historical"
    )
    assert response.status_code == 200
    assert response.json()["edition_id"] == "TEST_HIST_2025"


def test_specific_edition_endpoint_returns_404_for_unknown_edition(historical_client):
    response = historical_client.get(
        "/api/v1/competitions/test-historical/editions/MISSING/historical"
    )
    assert response.status_code == 404
