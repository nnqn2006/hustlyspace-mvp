from sqlalchemy import select
from sqlalchemy.orm import Session, selectinload

from app.models import Competition, CompetitionEdition


METHODOLOGY_NOTES = [
    "Metrics from different editions are not automatically summed because their populations, units, stages, or geographic scopes may differ.",
    "A selection rate should only be calculated when numerator and denominator refer to the same unit, edition, stage context, and eligible population.",
    "Derived metrics describe historical observations; they are not a prediction or probability of an individual student's acceptance or victory.",
    "Rubric criteria without official numeric weights remain qualitative; the API does not infer or invent score weights.",
]


def get_competition_historical(db: Session, slug: str) -> Competition | None:
    statement = (
        select(Competition)
        .where(Competition.slug == slug)
        .options(
            selectinload(Competition.editions).selectinload(CompetitionEdition.metrics),
            selectinload(Competition.editions).selectinload(CompetitionEdition.rounds),
            selectinload(Competition.editions).selectinload(CompetitionEdition.rubric_criteria),
            selectinload(Competition.editions).selectinload(CompetitionEdition.outcomes),
            selectinload(Competition.editions).selectinload(CompetitionEdition.sources),
        )
    )
    return db.scalar(statement)


def build_historical_overview(competition: Competition) -> dict:
    editions = competition.editions
    unique_sources = {
        source.source_id
        for edition in editions
        for source in edition.sources
    }

    metric_count = sum(len(edition.metrics) for edition in editions)
    round_count = sum(len(edition.rounds) for edition in editions)
    rubric_count = sum(len(edition.rubric_criteria) for edition in editions)
    outcome_count = sum(len(edition.outcomes) for edition in editions)
    editions_with_metrics = sum(bool(edition.metrics) for edition in editions)

    limitations: list[str] = []
    for edition in editions:
        if edition.data_quality_flags:
            for flag in edition.data_quality_flags:
                if flag not in limitations:
                    limitations.append(flag)
        if not edition.metrics:
            note = f"Edition {edition.season_label} ({edition.edition_id}) has no recorded historical metrics."
            if note not in limitations:
                limitations.append(note)
        if not edition.rubric_criteria:
            note = f"Edition {edition.season_label} ({edition.edition_id}) has no recorded rubric criteria."
            if note not in limitations:
                limitations.append(note)

    has_any_detail = any(
        (edition.metrics or edition.rounds or edition.rubric_criteria or edition.outcomes)
        for edition in editions
    )

    return {
        "edition_count": len(editions),
        "editions_with_metrics": editions_with_metrics,
        "metric_count": metric_count,
        "round_count": round_count,
        "rubric_criterion_count": rubric_count,
        "outcome_count": outcome_count,
        "source_count": len(unique_sources),
        "coverage_status": "available" if has_any_detail else "limited",
        "limitations": limitations,
    }
