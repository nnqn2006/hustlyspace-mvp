from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[2]
DATA_FILE = (
    REPO_ROOT
    / "data"
    / "competition-taxonomy-mapping-v1"
    / "competition_taxonomy_mapping_proposals.json"
)
BACKEND_ROOT = Path(__file__).resolve().parents[1]
if str(BACKEND_ROOT) not in sys.path:
    sys.path.insert(0, str(BACKEND_ROOT))

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.db.session import get_session_factory
from app.models import (
    Competition,
    CompetitionTaxonomyMapping,
    Skill,
    SkillCategory,
)


def load_payload() -> dict:
    return json.loads(DATA_FILE.read_text(encoding="utf-8-sig"))


def seed_mappings(session: Session, *, dry_run: bool = False) -> dict[str, int]:
    payload = load_payload()
    counts = {
        "proposals_in_file": len(payload["proposals"]),
        "created": 0,
        "already_present": 0,
        "missing_competition": 0,
        "missing_target": 0,
    }

    existing = set(session.execute(
        select(
            CompetitionTaxonomyMapping.competition_id,
            CompetitionTaxonomyMapping.source_type,
            CompetitionTaxonomyMapping.source_term,
            CompetitionTaxonomyMapping.target_key,
        )
    ).all())

    for proposal in payload["proposals"]:
        competition = session.scalar(
            select(Competition).where(Competition.slug == proposal["competition_slug"])
        )
        if competition is None:
            counts["missing_competition"] += 1
            continue

        target_type = proposal["target_type"]
        target_key = proposal["target_key"]
        target_category_id = target_key if target_type == "skill_category" else None
        target_skill_id = target_key if target_type == "skill" else None
        target_exists = (
            session.get(SkillCategory, target_category_id) is not None
            if target_category_id
            else session.get(Skill, target_skill_id) is not None
        )
        if not target_exists:
            counts["missing_target"] += 1
            continue

        identity = (
            competition.competition_id,
            proposal["source_type"],
            proposal["source_term"],
            target_key,
        )
        if identity in existing:
            counts["already_present"] += 1
            continue

        session.add(CompetitionTaxonomyMapping(
            competition_id=competition.competition_id,
            source_type=proposal["source_type"],
            source_term=proposal["source_term"],
            target_type=target_type,
            target_key=target_key,
            target_category_id=target_category_id,
            target_skill_id=target_skill_id,
            relationship_type=proposal["relationship_type"],
            review_status="pending_review",
            mapping_method="curated_proposal",
            rationale=proposal["rationale"],
            evidence_scope=proposal["evidence_scope"],
            source_reference=proposal["source_reference"],
            is_official_requirement=False,
        ))
        existing.add(identity)
        counts["created"] += 1

    if dry_run:
        session.rollback()
    else:
        session.commit()
    return counts


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Seed competition domain/category and skill-tag/canonical-skill mapping proposals."
    )
    parser.add_argument("--dry-run", action="store_true", help="Validate and count without inserting records.")
    args = parser.parse_args()

    with get_session_factory()() as session:
        counts = seed_mappings(session, dry_run=args.dry_run)

    print("Competition taxonomy mapping seed:")
    for key, value in counts.items():
        print(f"  {key}: {value}")
    print("  review_status: pending_review for every newly inserted proposal")
    print("  official_requirement: false for every proposal")
    if args.dry_run:
        print("  mode: dry-run (no database changes committed)")


if __name__ == "__main__":
    main()
