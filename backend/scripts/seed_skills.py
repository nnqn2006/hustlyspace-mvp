from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[2]
DATA_DIR = REPO_ROOT / "data" / "skill-taxonomy-v1" / "data"
TAXONOMY_FILE = DATA_DIR / "skill_taxonomy_seed.json"
MAPPING_FILE = DATA_DIR / "rubric_skill_mapping_proposals.json"

BACKEND_ROOT = Path(__file__).resolve().parents[1]
if str(BACKEND_ROOT) not in sys.path:
    sys.path.insert(0, str(BACKEND_ROOT))

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.db.session import get_session_factory
from app.models import (
    RubricCriterion,
    RubricSkillMapping,
    Skill,
    SkillAlias,
    SkillCategory,
    SkillProficiencyLevel,
)


def load_json(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8-sig"))


def seed_taxonomy(session: Session, *, include_mapping_proposals: bool = True) -> dict[str, int]:
    taxonomy = load_json(TAXONOMY_FILE)
    counts = {"categories_created": 0, "skills_created": 0, "aliases_created": 0, "proficiency_levels_created": 0, "mapping_proposals_created": 0, "mapping_proposals_skipped": 0, "unmatched_rubric_groups": 0}

    for item in taxonomy["categories"]:
        existing = session.get(SkillCategory, item["category_id"])
        if existing is None:
            session.add(SkillCategory(**item))
            counts["categories_created"] += 1
    session.flush()

    for item in taxonomy["proficiency_levels"]:
        existing = session.get(SkillProficiencyLevel, item["level"])
        if existing is None:
            session.add(SkillProficiencyLevel(**item))
            counts["proficiency_levels_created"] += 1
    session.flush()

    for item in taxonomy["skills"]:
        skill = session.get(Skill, item["skill_id"])
        if skill is None:
            values = {key: value for key, value in item.items() if key != "aliases"}
            skill = Skill(**values)
            session.add(skill)
            counts["skills_created"] += 1
            session.flush()
        for alias, language in item.get("aliases", []):
            exists = session.scalar(
                select(SkillAlias.alias_id).where(
                    SkillAlias.skill_id == item["skill_id"],
                    SkillAlias.alias == alias,
                    SkillAlias.language == language,
                )
            )
            if exists is None:
                session.add(SkillAlias(skill_id=item["skill_id"], alias=alias, language=language))
                counts["aliases_created"] += 1
    session.flush()

    if include_mapping_proposals:
        mapping_payload = load_json(MAPPING_FILE)
        # Track pairs in memory as well as in the database so duplicate proposal
        # groups in the JSON cannot enqueue the same (rubric, skill) pair twice
        # before SQLAlchemy flushes pending rows.
        seen_pairs = set(session.execute(
            select(RubricSkillMapping.rubric_id, RubricSkillMapping.skill_id)
        ).all())
        for group in mapping_payload["proposals"]:
            criteria = list(session.scalars(
                select(RubricCriterion).where(
                    RubricCriterion.edition_id == group["edition_id"],
                    RubricCriterion.criterion_name == group["criterion_name"],
                )
            ).all())
            if not criteria:
                counts["unmatched_rubric_groups"] += 1
                continue
            for criterion in criteria:
                for suggestion in group["suggestions"]:
                    skill_id = suggestion["skill_id"]
                    pair = (criterion.rubric_id, skill_id)
                    if pair in seen_pairs:
                        counts["mapping_proposals_skipped"] += 1
                        continue
                    session.add(RubricSkillMapping(
                        rubric_id=criterion.rubric_id,
                        skill_id=skill_id,
                        relationship_type=suggestion["relationship_type"],
                        verification_status="pending_review",
                        mapping_method="curated_proposal",
                        rationale=suggestion["rationale"],
                        recommended_target_level=None,
                    ))
                    seen_pairs.add(pair)
                    counts["mapping_proposals_created"] += 1
    session.commit()
    return counts


def main() -> None:
    parser = argparse.ArgumentParser(description="Seed the canonical skill taxonomy and unapproved rubric-skill mapping proposals.")
    parser.add_argument("--taxonomy-only", action="store_true", help="Do not create rubric-to-skill mapping proposals.")
    args = parser.parse_args()

    factory = get_session_factory()
    with factory() as session:
        counts = seed_taxonomy(session, include_mapping_proposals=not args.taxonomy_only)
    print("Skill taxonomy seed completed (idempotent):")
    for key, value in counts.items():
        print(f"  {key}: {value}")
    print("  note: mapping proposals remain pending_review and are not eligible for matching.")


if __name__ == "__main__":
    main()
