from datetime import datetime, timezone
from uuid import UUID

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.main import app
from app.db.session import get_db
from app.api.deps.current_user import get_current_user_id
from app.models import (
    Base, Competition, CompetitionTaxonomyMapping, SkillCategory, Skill,
    SkillProficiencyLevel, StudentProfile, StudentPreference, StudentInterest, StudentSkill,
)

STUDENT_ID = UUID("bbbbbbbb-bbbb-4bbb-8bbb-bbbbbbbbbbbb")


@pytest.fixture()
def matching_client():
    engine = create_engine("sqlite://", connect_args={"check_same_thread": False}, poolclass=StaticPool)
    Base.metadata.create_all(engine)
    factory = sessionmaker(bind=engine, autoflush=False, expire_on_commit=False)

    def override_get_db():
        with factory() as session:
            yield session

    app.dependency_overrides[get_db] = override_get_db
    app.dependency_overrides[get_current_user_id] = lambda: STUDENT_ID

    with factory() as db:
        db.add(SkillCategory(category_id="marketing_growth", name_en="Marketing & Growth", name_vi="Marketing", description_en="desc", description_vi="desc", display_order=1))
        db.add_all([
            Skill(skill_id="digital_marketing", category_id="marketing_growth", name_en="Digital Marketing", name_vi="Digital Marketing", description_en="desc", description_vi="desc", skill_type="domain", is_active=True),
            Skill(skill_id="presentation", category_id="marketing_growth", name_en="Presentation", name_vi="Thuyết trình", description_en="desc", description_vi="desc", skill_type="transferable", is_active=True),
        ])
        db.add_all([
            SkillProficiencyLevel(level=i, code=f"level_{i}", name_en=f"Level {i}", name_vi=f"Mức {i}", description_en="desc", description_vi="desc")
            for i in range(1, 6)
        ])
        db.add_all([
            Competition(competition_id="DBC", slug="dbc", name="Digital Business Contest", aliases=[], domains=["digital_marketing"], difficulty_level=2, difficulty_label="Intermediate", difficulty_is_official=False, skill_tags=["digital_marketing", "presentation"], team_size_min=2, team_size_max=5, eligibility_summary="For students."),
            Competition(competition_id="NO-MAP", slug="no-map", name="Competition without reviewed mappings", aliases=[], domains=[], difficulty_level=3, difficulty_label="Intermediate", difficulty_is_official=False, skill_tags=[]),
        ])
        db.add(StudentProfile(user_id=STUDENT_ID, display_name="Demo Student", university="UEL", major="MIS", study_year=3))
        db.flush()
        db.add(StudentPreference(user_id=STUDENT_ID, preferred_team_size=3, challenge_preference="intermediate", open_to_team_matching=True, preferred_competition_types=[]))
        db.add(StudentInterest(user_id=STUDENT_ID, domain_key="marketing_growth", priority=5))
        db.add(StudentSkill(user_id=STUDENT_ID, skill_id="digital_marketing", self_assessed_level=4, is_highlighted=True, assessment_status="self_assessed"))
        db.add_all([
            CompetitionTaxonomyMapping(competition_id="DBC", source_type="domain", source_term="digital_marketing", target_type="skill_category", target_key="marketing_growth", target_category_id="marketing_growth", target_skill_id=None, relationship_type="primary", review_status="approved", mapping_method="human_validated", rationale="Approved relevance signal.", evidence_scope="competition_seed_metadata", source_reference="seed.json#domains", is_official_requirement=False),
            CompetitionTaxonomyMapping(competition_id="DBC", source_type="skill_tag", source_term="digital_marketing", target_type="skill", target_key="digital_marketing", target_category_id=None, target_skill_id="digital_marketing", relationship_type="primary", review_status="approved", mapping_method="human_validated", rationale="Approved relevance signal.", evidence_scope="competition_seed_metadata", source_reference="seed.json#skill_tags", is_official_requirement=False),
            CompetitionTaxonomyMapping(competition_id="DBC", source_type="skill_tag", source_term="presentation", target_type="skill", target_key="presentation", target_category_id=None, target_skill_id="presentation", relationship_type="primary", review_status="pending_review", mapping_method="curated_proposal", rationale="Not yet reviewed; excluded.", evidence_scope="competition_seed_metadata", source_reference="seed.json#skill_tags", is_official_requirement=False),
        ])
        db.commit()

    with TestClient(app) as client:
        yield client
    app.dependency_overrides.clear()
    Base.metadata.drop_all(engine)
    engine.dispose()


def test_matching_uses_approved_mappings_and_returns_explanations(matching_client):
    response = matching_client.get("/api/v1/matching/recommendations")
    assert response.status_code == 200, response.text
    payload = response.json()
    assert payload["algorithm_version"] == "matching_v1.0"
    assert payload["total_competitions_considered"] == 2
    assert any("experience and achievement" in note.lower() for note in payload["methodology_notes"])
    dbc = next(row for row in payload["recommendations"] if row["competition_slug"] == "dbc")
    assert dbc["match_score"] == 91.0
    assert dbc["data_coverage_percent"] == 100.0
    assert dbc["evidence_coverage_percent"] == 0.0
    assert dbc["confidence_level"] == "medium"
    assert "self-assessment" in dbc["confidence_note"]
    assert dbc["skill_alignment"]["score"] == 80.0
    assert dbc["interest_alignment"]["score"] == 100.0
    assert dbc["preference_fit"]["score"] == 100.0
    assert [item["skill_id"] for item in dbc["matched_skills"]] == ["digital_marketing"]
    # Pending mapping for presentation must not create a related skill gap.
    assert dbc["related_skill_gaps"] == []
    assert dbc["eligibility_status"] == "needs_confirmation"
    assert any("experience and achievement" in note.lower() for note in dbc["limitations"])
    no_map = next(row for row in payload["recommendations"] if row["competition_slug"] == "no-map")
    assert no_map["match_score"] is None
    assert no_map["score_status"] == "insufficient_data"


def test_matching_requires_existing_profile():
    engine = create_engine("sqlite://", connect_args={"check_same_thread": False}, poolclass=StaticPool)
    Base.metadata.create_all(engine)
    factory = sessionmaker(bind=engine, autoflush=False, expire_on_commit=False)
    def override_get_db():
        with factory() as session:
            yield session
    app.dependency_overrides[get_db] = override_get_db
    app.dependency_overrides[get_current_user_id] = lambda: STUDENT_ID
    with TestClient(app) as client:
        response = client.get("/api/v1/matching/recommendations")
    assert response.status_code == 200
    assert response.json()["recommendations"] == []
    app.dependency_overrides.clear()
    Base.metadata.drop_all(engine)
    engine.dispose()
