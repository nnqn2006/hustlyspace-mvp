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
    RubricCriterion,
    RubricSkillMapping,
    Skill,
    SkillAlias,
    SkillCategory,
    SkillProficiencyLevel,
)


@pytest.fixture()
def skill_client():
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
        category = SkillCategory(
            category_id="finance_investment",
            name_en="Finance & Investment",
            name_vi="Tài chính & Đầu tư",
            description_en="Finance skills.",
            description_vi="Kỹ năng tài chính.",
            display_order=1,
        )
        skill = Skill(
            skill_id="equity_valuation",
            category_id="finance_investment",
            name_en="Equity Valuation",
            name_vi="Định giá cổ phiếu",
            description_en="Valuing equity securities.",
            description_vi="Định giá chứng khoán vốn.",
            skill_type="domain",
            is_active=True,
        )
        session.add_all([category, skill])
        session.add(SkillAlias(skill_id="equity_valuation", alias="Valuation", language="en"))
        for item in [
            (1, "beginner", "Beginner", "Mới bắt đầu"),
            (2, "basic", "Basic", "Cơ bản"),
            (3, "working", "Working proficiency", "Có thể thực hành độc lập"),
            (4, "advanced", "Advanced", "Nâng cao"),
            (5, "expert", "Expert", "Chuyên sâu"),
        ]:
            level, code, name_en, name_vi = item
            session.add(SkillProficiencyLevel(
                level=level,
                code=code,
                name_en=name_en,
                name_vi=name_vi,
                description_en=f"Level {level} description.",
                description_vi=f"Mô tả cấp độ {level}.",
            ))

        competition = Competition(
            competition_id="TEST_CFA",
            slug="test-cfa",
            name="Test CFA Competition",
            aliases=[], domains=["finance"], difficulty_level=5,
            difficulty_label="Expert", difficulty_is_official=False, skill_tags=["valuation"],
        )
        edition = CompetitionEdition(
            edition_id="TEST_CFA_2025",
            competition_id="TEST_CFA",
            season_label="2025",
            status="completed",
            geography_scope="Vietnam",
            data_quality_flags=[],
            edition_metadata={},
        )
        criterion = RubricCriterion(
            edition_id="TEST_CFA_2025",
            stage="written_report",
            criterion_name="Valuation",
            criterion_description="Assess valuation work.",
            max_points=20,
            weight_pct=None,
            official_numeric=True,
            source_ids=[],
        )
        session.add_all([competition, edition, criterion])
        session.flush()
        session.add(RubricSkillMapping(
            rubric_id=criterion.rubric_id,
            skill_id="equity_valuation",
            relationship_type="primary",
            verification_status="pending_review",
            mapping_method="curated_proposal",
            rationale="Suggested semantic mapping; requires human review.",
            recommended_target_level=None,
        ))
        session.commit()

    with TestClient(app) as client:
        yield client

    app.dependency_overrides.clear()
    Base.metadata.drop_all(engine)
    engine.dispose()


def test_skill_categories_returns_bilingual_category_and_count(skill_client):
    response = skill_client.get("/api/v1/skills/categories")
    assert response.status_code == 200
    payload = response.json()
    assert len(payload) == 1
    assert payload[0]["category_id"] == "finance_investment"
    assert payload[0]["skill_count"] == 1
    assert payload[0]["name_vi"] == "Tài chính & Đầu tư"


def test_skill_list_supports_category_and_search(skill_client):
    response = skill_client.get("/api/v1/skills", params={"category_id": "finance_investment", "q": "valuation"})
    assert response.status_code == 200
    payload = response.json()
    assert payload["total"] == 1
    assert payload["items"][0]["skill_id"] == "equity_valuation"


def test_skill_detail_returns_aliases(skill_client):
    response = skill_client.get("/api/v1/skills/equity_valuation")
    assert response.status_code == 200
    payload = response.json()
    assert payload["name_en"] == "Equity Valuation"
    assert payload["aliases"] == [{"alias": "Valuation", "language": "en"}]


def test_unknown_skill_returns_404(skill_client):
    response = skill_client.get("/api/v1/skills/not-a-skill")
    assert response.status_code == 404


def test_proficiency_scale_has_five_levels(skill_client):
    response = skill_client.get("/api/v1/skills/proficiency-scale")
    assert response.status_code == 200
    payload = response.json()
    assert [row["level"] for row in payload] == [1, 2, 3, 4, 5]


def test_skill_mapping_is_pending_and_not_eligible_for_matching(skill_client):
    response = skill_client.get("/api/v1/competitions/test-cfa/skill-mappings")
    assert response.status_code == 200
    payload = response.json()
    assert payload["mapping_count"] == 1
    mapping = payload["editions"][0]["criteria"][0]["mappings"][0]
    assert mapping["verification_status"] == "pending_review"
    assert mapping["is_eligible_for_matching"] is False
    assert mapping["recommended_target_level"] is None


def test_skill_mapping_can_filter_approved_only(skill_client):
    response = skill_client.get(
        "/api/v1/competitions/test-cfa/skill-mappings",
        params={"verification_status": "approved"},
    )
    assert response.status_code == 200
    payload = response.json()
    assert payload["mapping_count"] == 0
    assert payload["pending_review_count"] == 0


def test_unknown_competition_mapping_returns_404(skill_client):
    response = skill_client.get("/api/v1/competitions/no-such-competition/skill-mappings")
    assert response.status_code == 404


def test_unknown_edition_mapping_returns_404(skill_client):
    response = skill_client.get(
        "/api/v1/competitions/test-cfa/skill-mappings",
        params={"edition_id": "UNKNOWN"},
    )
    assert response.status_code == 404
