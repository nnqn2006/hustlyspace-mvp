from __future__ import annotations

import argparse
import json
import sys
from datetime import date
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[2]
DATA_FILE = REPO_ROOT / "data" / "historical-insights-v1" / "data" / "competitions_seed.json"
if str(Path(__file__).resolve().parents[1]) not in sys.path:
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from sqlalchemy import delete, func, select
from sqlalchemy.orm import Session

from app.db.session import get_session_factory
from app.models import (
    Competition,
    CompetitionEdition,
    CompetitionMetric,
    CompetitionOutcome,
    CompetitionRound,
    DataSource,
    RubricCriterion,
)


def parse_date(value: str | None):
    if not value:
        return None
    try:
        return date.fromisoformat(value)
    except ValueError:
        return None


def load_seed(session: Session, replace: bool = False) -> dict[str, int]:
    payload = json.loads(DATA_FILE.read_text(encoding="utf-8-sig"))
    competitions_payload = payload["competitions"]
    source_payload = payload["sources"]

    competition_ids = [item["competition_id"] for item in competitions_payload]
    source_ids = [item["source_id"] for item in source_payload]
    existing = session.scalar(select(func.count()).select_from(Competition)) or 0
    if existing and not replace:
        raise RuntimeError(
            "Competition data already exists. Re-run with --replace only if you intend to replace the seed competitions."
        )

    if replace:
        session.execute(delete(Competition).where(Competition.competition_id.in_(competition_ids)))
        session.execute(delete(DataSource).where(DataSource.source_id.in_(source_ids)))
        session.flush()

    sources: dict[str, DataSource] = {}
    for item in source_payload:
        obj = DataSource(
            source_id=item["source_id"],
            competition_slug=item.get("competition"),
            publisher=item["publisher"],
            title=item["title"],
            source_url=item["url"],
            published_at=parse_date(item.get("published_at")),
            source_type=item.get("source_type"),
            authority=item.get("authority"),
            claims=item.get("claims") or [],
            notes=item.get("notes"),
        )
        session.add(obj)
        sources[obj.source_id] = obj

    counts = {"competitions": 0, "editions": 0, "metrics": 0, "rounds": 0, "rubric_criteria": 0, "outcomes": 0, "sources": len(sources)}

    for item in competitions_payload:
        difficulty = item.get("difficulty") or {}
        team_size = item.get("team_size") or {}
        competition = Competition(
            competition_id=item["competition_id"],
            slug=item["slug"],
            name=item["name"],
            aliases=item.get("aliases") or [],
            organizer=item.get("organizer"),
            official_url=item.get("official_url"),
            geography_scope=item.get("geography_scope"),
            domains=item.get("domains") or [],
            difficulty_level=difficulty.get("level"),
            difficulty_label=difficulty.get("label"),
            difficulty_is_official=bool(difficulty.get("official", False)),
            difficulty_rationale=difficulty.get("rationale"),
            eligibility_summary=item.get("eligibility_summary"),
            team_size_min=team_size.get("min"),
            team_size_max=team_size.get("max"),
            skill_tags=item.get("skill_tags") or [],
        )
        session.add(competition)
        counts["competitions"] += 1

        for ed in item.get("editions", []):
            ed_team_size = ed.get("team_size") or {}
            metadata = {
                key: ed[key]
                for key in ("tracks", "categories", "team_size", "eligibility_age", "prep_effort_reference")
                if key in ed
            }
            if ed_team_size:
                metadata["team_size"] = ed_team_size
            edition = CompetitionEdition(
                edition_id=ed["edition_id"],
                competition_id=item["competition_id"],
                season_label=str(ed.get("season", "Unknown")),
                status=ed.get("status", "unknown"),
                geography_scope=ed.get("scope", item.get("geography_scope") or "unknown"),
                data_quality_flags=ed.get("data_quality_flags") or [],
                edition_notes=ed.get("edition_notes"),
                edition_metadata=metadata,
            )
            edition.sources = [sources[sid] for sid in ed.get("source_ids", []) if sid in sources]
            session.add(edition)
            counts["editions"] += 1

            for metric in ed.get("metrics", []):
                session.add(CompetitionMetric(
                    edition_id=edition.edition_id,
                    metric_key=metric["key"],
                    metric_value=metric.get("value"),
                    operator=metric.get("operator", "="),
                    unit=metric["unit"],
                    stage=metric.get("stage"),
                    population_definition=metric.get("population", "Not specified in source"),
                    geography_scope=metric.get("geography_scope", ed.get("scope")),
                    quality_label=metric.get("quality", "unverified"),
                    is_derived=bool(metric.get("derived", False)),
                    formula=metric.get("formula"),
                    source_ids=metric.get("source_ids") or [],
                    notes=metric.get("notes"),
                ))
                counts["metrics"] += 1

            for order, round_item in enumerate(ed.get("rounds", []), start=1):
                if isinstance(round_item, str):
                    round_name, round_extra = round_item, {}
                else:
                    round_extra = round_item
                    round_name = round_item.get("name") or round_item.get("round_name") or f"Round {order}"
                session.add(CompetitionRound(
                    edition_id=edition.edition_id,
                    round_order=round_item.get("round_order", order) if isinstance(round_item, dict) else order,
                    round_name=round_name,
                    format=round_extra.get("format"),
                    deliverables=round_extra.get("deliverables") or [],
                    source_ids=round_extra.get("source_ids") or ed.get("source_ids", []),
                ))
                counts["rounds"] += 1

            for rubric in ed.get("rubric", []):
                session.add(RubricCriterion(
                    edition_id=edition.edition_id,
                    stage=rubric.get("stage"),
                    criterion_name=rubric.get("criterion") or rubric.get("criterion_name") or "Unnamed criterion",
                    criterion_description=rubric.get("description"),
                    max_points=rubric.get("max_points"),
                    weight_pct=rubric.get("weight_pct", rubric.get("weight")),
                    official_numeric=bool(rubric.get("official_numeric", False)),
                    source_ids=rubric.get("source_ids") or ed.get("source_ids", []),
                    notes=rubric.get("note") or rubric.get("notes"),
                ))
                counts["rubric_criteria"] += 1

            for outcome in ed.get("outcomes", []):
                session.add(CompetitionOutcome(
                    edition_id=edition.edition_id,
                    rank=outcome.get("rank"),
                    team_name=outcome.get("team") or outcome.get("team_name"),
                    institution_name=outcome.get("institution") or outcome.get("institution_name"),
                    award=outcome.get("award"),
                    advancement_stage=outcome.get("advancement_stage"),
                    source_ids=outcome.get("source_ids") or ed.get("source_ids", []),
                ))
                counts["outcomes"] += 1

    session.commit()
    return counts


def main() -> None:
    parser = argparse.ArgumentParser(description="Load the reviewed Historical Insights seed data.")
    parser.add_argument("--replace", action="store_true", help="Replace seed competition/source rows with this pack.")
    args = parser.parse_args()

    factory = get_session_factory()
    with factory() as session:
        counts = load_seed(session, replace=args.replace)
    print("Historical seed loaded successfully:")
    for key, value in counts.items():
        print(f"  {key}: {value}")


if __name__ == "__main__":
    main()
