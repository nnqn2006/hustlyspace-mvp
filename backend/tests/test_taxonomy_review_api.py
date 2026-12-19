from uuid import UUID

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine, select
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.main import app
from app.db.session import get_db
from app.api.deps.current_user import get_current_user_id
from app.models import Base, Competition, CompetitionTaxonomyMapping, CompetitionTaxonomyReviewEvent, Skill, SkillCategory

REVIEWER_ID = UUID("aaaaaaaa-aaaa-4aaa-8aaa-aaaaaaaaaaaa")


@pytest.fixture()
def review_client():
    engine = create_engine("sqlite://", connect_args={"check_same_thread": False}, poolclass=StaticPool)
    Base.metadata.create_all(engine)
    factory = sessionmaker(bind=engine, autoflush=False, expire_on_commit=False)

    def override_get_db():
        with factory() as session:
            yield session

    app.dependency_overrides[get_db] = override_get_db
    app.dependency_overrides[get_current_user_id] = lambda: REVIEWER_ID

    with factory() as db:
        db.add(SkillCategory(category_id="marketing_growth", name_en="Marketing & Growth", name_vi="Marketing", description_en="desc", description_vi="desc", display_order=1))
        db.add(Skill(skill_id="digital_marketing", category_id="marketing_growth", name_en="Digital Marketing", name_vi="Digital Marketing", description_en="desc", description_vi="desc", skill_type="domain", is_active=True))
        db.add(Competition(competition_id="DBC", slug="dbc", name="Digital Business Contest", aliases=[], domains=["digital_marketing"], difficulty_level=2, difficulty_label="Intermediate", difficulty_is_official=False, skill_tags=["digital_marketing"]))
        db.flush()
        for mapping_id, source_type, source_term, target_type, target_key, relationship_type in [
            (1, "domain", "digital_marketing", "skill_category", "marketing_growth", "primary"),
            (2, "skill_tag", "digital_marketing", "skill", "digital_marketing", "primary"),
        ]:
            db.add(CompetitionTaxonomyMapping(
                mapping_id=mapping_id, competition_id="DBC", source_type=source_type,
                source_term=source_term, target_type=target_type, target_key=target_key,
                target_category_id="marketing_growth" if target_type == "skill_category" else None,
                target_skill_id="digital_marketing" if target_type == "skill" else None,
                relationship_type=relationship_type, review_status="pending_review",
                mapping_method="curated_proposal", rationale="Reviewer candidate.",
                evidence_scope="competition_seed_metadata", source_reference="seed.json#source",
                is_official_requirement=False,
            ))
        db.commit()

    with TestClient(app) as client:
        yield client
    app.dependency_overrides.clear()
    Base.metadata.drop_all(engine)
    engine.dispose()


def test_single_mapping_review_creates_audit_and_never_marks_official(review_client):
    response = review_client.patch(
        "/api/v1/competitions/dbc/taxonomy-mappings/1/review",
        json={"decision": "approved", "reviewer_note": "Reviewed; domain/category relationship is relevant."},
    )
    assert response.status_code == 200, response.text
    payload = response.json()
    assert payload["review_status"] == "approved"
    assert payload["is_eligible_for_relevance_matching"] is True
    assert payload["is_official_requirement"] is False

    history = review_client.get("/api/v1/competitions/dbc/taxonomy-mappings/1/history")
    assert history.status_code == 200
    assert len(history.json()) == 1
    assert history.json()[0]["reviewer_id"] == str(REVIEWER_ID)
    assert history.json()[0]["previous_status"] == "pending_review"
    assert history.json()[0]["new_status"] == "approved"


def test_batch_review_is_atomic_and_reviews_all_selected(review_client):
    response = review_client.post(
        "/api/v1/competitions/dbc/taxonomy-mappings/review-batch",
        json={"mapping_ids": [1, 2], "decision": "approved", "reviewer_note": "Reviewed as relevant metadata mappings."},
    )
    assert response.status_code == 200, response.text
    payload = response.json()
    assert payload["reviewed_count"] == 2
    assert {row["mapping_id"] for row in payload["results"]} == {1, 2}
    assert all(row["is_official_requirement"] is False for row in payload["results"])


def test_review_cannot_be_applied_twice(review_client):
    first = review_client.patch(
        "/api/v1/competitions/dbc/taxonomy-mappings/1/review",
        json={"decision": "rejected", "reviewer_note": "Not sufficiently aligned for relevance."},
    )
    assert first.status_code == 200
    second = review_client.patch(
        "/api/v1/competitions/dbc/taxonomy-mappings/1/review",
        json={"decision": "approved", "reviewer_note": "Attempt to reverse final decision."},
    )
    assert second.status_code == 409


def test_batch_review_rejects_duplicate_ids(review_client):
    response = review_client.post(
        "/api/v1/competitions/dbc/taxonomy-mappings/review-batch",
        json={"mapping_ids": [1, 1], "decision": "approved", "reviewer_note": "Duplicate ids should fail."},
    )
    assert response.status_code == 422


def test_review_requires_reviewer_identity():
    engine = create_engine("sqlite://", connect_args={"check_same_thread": False}, poolclass=StaticPool)
    Base.metadata.create_all(engine)
    factory = sessionmaker(bind=engine, autoflush=False, expire_on_commit=False)
    def override_get_db():
        with factory() as session:
            yield session
    app.dependency_overrides[get_db] = override_get_db
    # Explicitly remove the fixture identity override; the real dependency requires X-Dev-User-ID.
    app.dependency_overrides.pop(get_current_user_id, None)
    with TestClient(app) as client:
        response = client.patch(
            "/api/v1/competitions/nope/taxonomy-mappings/1/review",
            json={"decision": "approved", "reviewer_note": "Reviewer identity is required."},
        )
    assert response.status_code == 401
    app.dependency_overrides.clear()
    Base.metadata.drop_all(engine)
    engine.dispose()


def test_batch_review_is_atomic_when_one_mapping_was_already_reviewed(review_client):
    first = review_client.patch(
        "/api/v1/competitions/dbc/taxonomy-mappings/1/review",
        json={"decision": "approved", "reviewer_note": "First decision is final."},
    )
    assert first.status_code == 200
    batch = review_client.post(
        "/api/v1/competitions/dbc/taxonomy-mappings/review-batch",
        json={"mapping_ids": [1, 2], "decision": "approved", "reviewer_note": "This batch must be atomic."},
    )
    assert batch.status_code == 409
    all_rows = review_client.get("/api/v1/competitions/dbc/taxonomy-mappings")
    statuses = {row["mapping_id"]: row["review_status"] for row in all_rows.json()["mappings"]}
    assert statuses[1] == "approved"
    assert statuses[2] == "pending_review"
