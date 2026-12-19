import json
from pathlib import Path


def _load(relative_path: str):
    repo_root = Path(__file__).resolve().parents[2]
    return json.loads((repo_root / relative_path).read_text(encoding="utf-8-sig"))


def test_seed_pack_covers_seven_competitions():
    payload = _load("data/competition-taxonomy-mapping-v1/competition_taxonomy_mapping_proposals.json")
    assert payload["counts"]["competitions"] == 7
    assert len({row["competition_slug"] for row in payload["proposals"]}) == 7


def test_all_seed_mapping_proposals_are_pending_and_not_official_requirements():
    payload = _load("data/competition-taxonomy-mapping-v1/competition_taxonomy_mapping_proposals.json")
    assert payload["proposals"]
    assert all(row["review_status"] == "pending_review" for row in payload["proposals"])
    assert all(row["is_official_requirement"] is False for row in payload["proposals"])


def test_domain_and_skill_tag_mapping_types_target_correct_taxonomy_level():
    payload = _load("data/competition-taxonomy-mapping-v1/competition_taxonomy_mapping_proposals.json")
    for row in payload["proposals"]:
        if row["source_type"] == "domain":
            assert row["target_type"] == "skill_category"
        elif row["source_type"] == "skill_tag":
            assert row["target_type"] == "skill"
        else:
            raise AssertionError(f"Unexpected source_type: {row['source_type']}")


def test_unmapped_terms_are_explicitly_preserved():
    payload = _load("data/competition-taxonomy-mapping-v1/competition_taxonomy_mapping_proposals.json")
    assert payload["unmapped_source_terms"]
    assert any(row["source_term"] == "e_commerce" for row in payload["unmapped_source_terms"])
    assert any(row["source_term"] == "ethics" for row in payload["unmapped_source_terms"])
