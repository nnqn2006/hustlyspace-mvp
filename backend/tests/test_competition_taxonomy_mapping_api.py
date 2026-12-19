import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.main import app
from app.db.session import get_db
from app.models import Base, Competition, CompetitionTaxonomyMapping, Skill, SkillCategory


@pytest.fixture()
def taxonomy_mapping_client():
    engine = create_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    Base.metadata.create_all(engine)
    factory = sessionmaker(bind=engine, autoflush=False, expire_on_commit=False)

    def override_get_db():
        with factory() as session:
            yield session

    app.dependency_overrides[get_db] = override_get_db

    with factory() as session:
        session.add(SkillCategory(
            category_id="marketing_growth",
            name_en="Marketing & Growth",
            name_vi="Marketing & Tăng trưởng",
            description_en="Marketing capabilities.",
            description_vi="Năng lực marketing.",
            display_order=1,
        ))
        session.add(Skill(
            skill_id="digital_marketing",
            category_id="marketing_growth",
            name_en="Digital Marketing",
            name_vi="Digital Marketing",
            description_en="Digital marketing skill.",
            description_vi="Kỹ năng digital marketing.",
            skill_type="domain",
            is_active=True,
        ))
        session.add(Competition(
            competition_id="TEST_DBC",
            slug="test-dbc",
            name="Test Digital Business Contest",
            aliases=[], domains=["digital_marketing"],
            difficulty_level=2, difficulty_label="Intermediate",
            difficulty_is_official=False, skill_tags=["digital_marketing"],
        ))
        session.flush()
        session.add_all([
            CompetitionTaxonomyMapping(
                competition_id="TEST_DBC", source_type="domain", source_term="digital_marketing",
                target_type="skill_category", target_key="marketing_growth",
                target_category_id="marketing_growth", target_skill_id=None,
                relationship_type="primary", review_status="pending_review",
                mapping_method="curated_proposal", rationale="Direct category alignment.",
                evidence_scope="competition_seed_metadata", source_reference="seed.json#domains",
                is_official_requirement=False,
            ),
            CompetitionTaxonomyMapping(
                competition_id="TEST_DBC", source_type="skill_tag", source_term="digital_marketing",
                target_type="skill", target_key="digital_marketing",
                target_category_id=None, target_skill_id="digital_marketing",
                relationship_type="primary", review_status="approved",
                mapping_method="human_validated", rationale="Reviewer approved this relevance link.",
                evidence_scope="competition_seed_metadata", source_reference="seed.json#skill_tags",
                is_official_requirement=False,
            ),
        ])
        session.commit()

    with TestClient(app) as client:
        yield client

    app.dependency_overrides.clear()
    Base.metadata.drop_all(engine)
    engine.dispose()


def test_taxonomy_mapping_endpoint_returns_distinct_mapping_types(taxonomy_mapping_client):
    response = taxonomy_mapping_client.get("/api/v1/competitions/test-dbc/taxonomy-mappings")
    assert response.status_code == 200
    payload = response.json()
    assert payload["domain_mapping_count"] == 1
    assert payload["skill_tag_mapping_count"] == 1
    assert payload["approved_count"] == 1
    assert payload["pending_review_count"] == 1
    domain = next(row for row in payload["mappings"] if row["source_type"] == "domain")
    skill = next(row for row in payload["mappings"] if row["source_type"] == "skill_tag")
    assert domain["target_key"] == "marketing_growth"
    assert domain["target_name_en"] == "Marketing & Growth"
    assert domain["review_status"] == "pending_review"
    assert domain["is_eligible_for_relevance_matching"] is False
    assert skill["target_key"] == "digital_marketing"
    assert skill["target_name_en"] == "Digital Marketing"
    assert skill["is_eligible_for_relevance_matching"] is True
    assert domain["is_official_requirement"] is False


def test_taxonomy_mapping_endpoint_can_filter_pending_skill_tags(taxonomy_mapping_client):
    response = taxonomy_mapping_client.get(
        "/api/v1/competitions/test-dbc/taxonomy-mappings",
        params={"source_type": "skill_tag", "review_status": "pending_review"},
    )
    assert response.status_code == 200
    assert response.json()["mappings"] == []
    assert response.json()["skill_tag_mapping_count"] == 0


def test_taxonomy_mapping_endpoint_returns_404_for_unknown_competition(taxonomy_mapping_client):
    response = taxonomy_mapping_client.get("/api/v1/competitions/no-such-competition/taxonomy-mappings")
    assert response.status_code == 404
