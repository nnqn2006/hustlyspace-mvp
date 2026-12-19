from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.schemas.competition_intelligence import (
    CompetitionRubricOut,
    CompetitionRoundsOut,
    CompetitionSourcesOut,
    CompetitionSourceOut,
    EditionRefOut,
    EditionRubricOut,
    EditionRoundsOut,
    SourceEditionLinkOut,
)
from app.schemas.historical import (
    HistoricalCompetitionSummaryOut,
    HistoricalRoundOut,
    HistoricalRubricCriterionOut,
    HistoricalSourceOut,
)
from app.services.competition_intelligence_service import (
    INTELLIGENCE_METHODOLOGY_NOTES,
    build_source_edition_links,
    get_competition_with_intelligence,
    select_editions,
)

router = APIRouter(prefix="/competitions", tags=["competition-intelligence"])


def _get_competition_or_404(db: Session, slug: str):
    competition = get_competition_with_intelligence(db, slug)
    if competition is None:
        raise HTTPException(status_code=404, detail="Competition not found")
    return competition


def _get_editions_or_404(competition, edition_id: str | None):
    editions = select_editions(competition, edition_id)
    if editions is None:
        raise HTTPException(status_code=404, detail="Competition edition not found")
    return editions


def _edition_ref(edition) -> EditionRefOut:
    return EditionRefOut(
        edition_id=edition.edition_id,
        season_label=edition.season_label,
        status=edition.status,
        geography_scope=edition.geography_scope,
    )


@router.get("/{slug}/rubric", response_model=CompetitionRubricOut)
def get_competition_rubric(
    slug: str,
    edition_id: str | None = Query(default=None, description="Limit results to one competition edition."),
    stage: str | None = Query(default=None, description="Optional exact stage filter, e.g. semifinal or final."),
    official_only: bool = Query(default=False, description="Return only criteria with recorded official numeric scoring."),
    db: Session = Depends(get_db),
) -> CompetitionRubricOut:
    """Return edition-specific rubric criteria without inventing missing weights."""
    competition = _get_competition_or_404(db, slug)
    editions = _get_editions_or_404(competition, edition_id)

    edition_results: list[EditionRubricOut] = []
    total_criteria = 0
    total_official_numeric = 0
    total_qualitative = 0

    for edition in editions:
        criteria = sorted(
            edition.rubric_criteria,
            key=lambda item: ((item.stage or "").casefold(), item.rubric_id),
        )
        if stage is not None:
            stage_value = stage.strip().casefold()
            criteria = [item for item in criteria if (item.stage or "").casefold() == stage_value]
        if official_only:
            criteria = [item for item in criteria if item.official_numeric]

        official_count = sum(bool(item.official_numeric) for item in criteria)
        qualitative_count = len(criteria) - official_count
        total_criteria += len(criteria)
        total_official_numeric += official_count
        total_qualitative += qualitative_count

        edition_results.append(
            EditionRubricOut(
                **_edition_ref(edition).model_dump(),
                rubric_criteria=[HistoricalRubricCriterionOut.model_validate(item) for item in criteria],
                criterion_count=len(criteria),
                official_numeric_count=official_count,
                qualitative_count=qualitative_count,
            )
        )

    return CompetitionRubricOut(
        competition=HistoricalCompetitionSummaryOut.model_validate(competition),
        edition_count=len(editions),
        rubric_criterion_count=total_criteria,
        official_numeric_count=total_official_numeric,
        qualitative_count=total_qualitative,
        editions=edition_results,
        methodology_notes=INTELLIGENCE_METHODOLOGY_NOTES,
    )


@router.get("/{slug}/rounds", response_model=CompetitionRoundsOut)
def get_competition_rounds(
    slug: str,
    edition_id: str | None = Query(default=None, description="Limit results to one competition edition."),
    db: Session = Depends(get_db),
) -> CompetitionRoundsOut:
    """Return ordered rounds and captured deliverables grouped by edition."""
    competition = _get_competition_or_404(db, slug)
    editions = _get_editions_or_404(competition, edition_id)

    edition_results: list[EditionRoundsOut] = []
    total_rounds = 0
    for edition in editions:
        rounds = sorted(edition.rounds, key=lambda item: (item.round_order, item.round_id))
        total_rounds += len(rounds)
        edition_results.append(
            EditionRoundsOut(
                **_edition_ref(edition).model_dump(),
                rounds=[HistoricalRoundOut.model_validate(item) for item in rounds],
                round_count=len(rounds),
            )
        )

    return CompetitionRoundsOut(
        competition=HistoricalCompetitionSummaryOut.model_validate(competition),
        edition_count=len(editions),
        round_count=total_rounds,
        editions=edition_results,
        methodology_notes=INTELLIGENCE_METHODOLOGY_NOTES,
    )


@router.get("/{slug}/sources", response_model=CompetitionSourcesOut)
def get_competition_sources(
    slug: str,
    edition_id: str | None = Query(default=None, description="Limit sources to those linked to one competition edition."),
    source_type: str | None = Query(default=None, description="Optional exact source type filter."),
    authority: str | None = Query(default=None, description="Optional exact authority filter."),
    db: Session = Depends(get_db),
) -> CompetitionSourcesOut:
    """Return deduplicated source records and the editions each source supports."""
    competition = _get_competition_or_404(db, slug)
    editions = _get_editions_or_404(competition, edition_id)
    source_links = build_source_edition_links(editions)

    source_objects = {
        source.source_id: source
        for edition in editions
        for source in edition.sources
    }

    selected_sources = list(source_objects.values())
    if source_type is not None:
        expected_type = source_type.strip().casefold()
        selected_sources = [
            source for source in selected_sources
            if (source.source_type or "").casefold() == expected_type
        ]
    if authority is not None:
        expected_authority = authority.strip().casefold()
        selected_sources = [
            source for source in selected_sources
            if (source.authority or "").casefold() == expected_authority
        ]

    selected_sources.sort(key=lambda item: (item.publisher.casefold(), item.title.casefold(), item.source_id))

    source_results: list[CompetitionSourceOut] = []
    for source in selected_sources:
        base_source = HistoricalSourceOut.model_validate(source).model_dump()
        linked_editions = [
            SourceEditionLinkOut(
                edition_id=edition.edition_id,
                season_label=edition.season_label,
                status=edition.status,
                geography_scope=edition.geography_scope,
            )
            for edition in source_links.get(source.source_id, [])
        ]
        source_results.append(
            CompetitionSourceOut(
                **base_source,
                linked_editions=linked_editions,
            )
        )

    return CompetitionSourcesOut(
        competition=HistoricalCompetitionSummaryOut.model_validate(competition),
        edition_count=len(editions),
        source_count=len(source_results),
        editions_in_scope=[_edition_ref(edition) for edition in editions],
        sources=source_results,
        methodology_notes=INTELLIGENCE_METHODOLOGY_NOTES,
    )
