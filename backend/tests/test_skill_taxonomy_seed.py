from sqlalchemy import create_engine, func, select
from sqlalchemy.orm import sessionmaker

from app.models import (
    Base,
    RubricSkillMapping,
    Skill,
    SkillCategory,
    SkillProficiencyLevel,
)
from scripts.seed_historical import load_seed
from scripts.seed_skills import seed_taxonomy


def test_skill_taxonomy_seed_is_complete_and_idempotent():
    engine = create_engine("sqlite://")
    Base.metadata.create_all(engine)
    factory = sessionmaker(bind=engine, autoflush=False, expire_on_commit=False)

    try:
        with factory() as session:
            load_seed(session)
            first = seed_taxonomy(session)

            assert first["categories_created"] == 9
            assert first["skills_created"] == 53
            assert first["proficiency_levels_created"] == 5
            assert first["mapping_proposals_created"] == 99
            assert first["unmatched_rubric_groups"] == 0

            assert session.scalar(select(func.count()).select_from(SkillCategory)) == 9
            assert session.scalar(select(func.count()).select_from(Skill)) == 53
            assert session.scalar(select(func.count()).select_from(SkillProficiencyLevel)) == 5
            assert session.scalar(select(func.count()).select_from(RubricSkillMapping)) == 99
            assert session.scalar(
                select(func.count()).select_from(RubricSkillMapping).where(
                    RubricSkillMapping.verification_status == "pending_review"
                )
            ) == 99

            second = seed_taxonomy(session)
            assert second["categories_created"] == 0
            assert second["skills_created"] == 0
            assert second["mapping_proposals_created"] == 0
            assert session.scalar(select(func.count()).select_from(RubricSkillMapping)) == 99
    finally:
        Base.metadata.drop_all(engine)
        engine.dispose()


def test_seeded_competition_skill_mapping_api_keeps_proposals_unapproved():
    from fastapi.testclient import TestClient

    from app.db.session import get_db
    from app.main import app

    from sqlalchemy.pool import StaticPool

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
    try:
        with factory() as session:
            load_seed(session)
            seed_taxonomy(session)

        with TestClient(app) as client:
            response = client.get("/api/v1/competitions/cfa_research_challenge/skill-mappings")
            assert response.status_code == 200
            payload = response.json()
            assert payload["mapping_count"] > 0
            assert payload["approved_mapping_count"] == 0
            assert payload["pending_review_count"] == payload["mapping_count"]
            assert payload["editions"]
            mapped_criteria = [
                criterion
                for edition in payload["editions"]
                for criterion in edition["criteria"]
                if criterion["mappings"]
            ]
            mapping = mapped_criteria[0]["mappings"][0]
            assert mapping["verification_status"] == "pending_review"
            assert mapping["is_eligible_for_matching"] is False
    finally:
        app.dependency_overrides.clear()
        Base.metadata.drop_all(engine)
        engine.dispose()
