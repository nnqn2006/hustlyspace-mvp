from __future__ import annotations

from sqlalchemy import select
from sqlalchemy.orm import Session, selectinload

from app.models import Competition, CompetitionEdition


INTELLIGENCE_METHODOLOGY_NOTES = [
    "Rubric criteria are returned as recorded for each edition; criteria are not assumed to apply to other seasons.",
    "A criterion is marked official_numeric only when the stored source data explicitly records an official numeric score or weight.",
    "Rounds and deliverables are edition-specific. Missing deliverables mean they were not captured in the current dataset, not necessarily that the round has none.",
    "Sources are deduplicated by source_id and linked only to editions recorded in the edition_source_links relationship.",
    "Source authority describes the publisher/source category; it does not independently verify every claim attributed to that source.",
]


def get_competition_with_intelligence(db: Session, slug: str) -> Competition | None:
    statement = (
        select(Competition)
        .where(Competition.slug == slug)
        .options(
            selectinload(Competition.editions).selectinload(CompetitionEdition.rubric_criteria),
            selectinload(Competition.editions).selectinload(CompetitionEdition.rounds),
            selectinload(Competition.editions).selectinload(CompetitionEdition.sources),
        )
    )
    return db.scalar(statement)


def select_editions(
    competition: Competition,
    edition_id: str | None = None,
) -> list[CompetitionEdition] | None:
    """Return editions in descending season order; None means requested edition is absent."""
    editions = list(competition.editions)
    if edition_id is not None:
        editions = [edition for edition in editions if edition.edition_id == edition_id]
        if not editions:
            return None
    return sorted(
        editions,
        key=lambda item: (item.season_label, item.edition_id),
        reverse=True,
    )


def build_source_edition_links(editions: list[CompetitionEdition]) -> dict[str, list[CompetitionEdition]]:
    links: dict[str, list[CompetitionEdition]] = {}
    for edition in editions:
        for source in edition.sources:
            links.setdefault(source.source_id, []).append(edition)
    for source_id in links:
        links[source_id].sort(
            key=lambda item: (item.season_label, item.edition_id),
            reverse=True,
        )
    return links
