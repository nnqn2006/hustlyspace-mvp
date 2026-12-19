from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.schemas.historical import (
    CompetitionHistoricalOut,
    HistoricalEditionOut,
    HistoricalCompetitionSummaryOut,
)
from app.services.historical_service import (
    METHODOLOGY_NOTES,
    build_historical_overview,
    get_competition_historical,
)

router = APIRouter(prefix="/competitions", tags=["historical-insights"])


@router.get("/{slug}/historical", response_model=CompetitionHistoricalOut)
def get_competition_historical_insights(
    slug: str,
    db: Session = Depends(get_db),
) -> CompetitionHistoricalOut:
    """Return edition-specific historical metrics, rounds, rubric, outcomes and sources."""
    competition = get_competition_historical(db, slug)
    if competition is None:
        raise HTTPException(status_code=404, detail="Competition not found")

    editions = sorted(
        competition.editions,
        key=lambda edition: (edition.season_label, edition.edition_id),
        reverse=True,
    )

    return CompetitionHistoricalOut(
        competition=HistoricalCompetitionSummaryOut.model_validate(competition),
        overview=build_historical_overview(competition),
        editions=[HistoricalEditionOut.model_validate(edition) for edition in editions],
        methodology_notes=METHODOLOGY_NOTES,
    )


@router.get("/{slug}/editions/{edition_id}/historical", response_model=HistoricalEditionOut)
def get_edition_historical_insights(
    slug: str,
    edition_id: str,
    db: Session = Depends(get_db),
) -> HistoricalEditionOut:
    """Return historical detail for one specific edition."""
    competition = get_competition_historical(db, slug)
    if competition is None:
        raise HTTPException(status_code=404, detail="Competition not found")

    edition = next(
        (item for item in competition.editions if item.edition_id == edition_id),
        None,
    )
    if edition is None:
        raise HTTPException(status_code=404, detail="Competition edition not found")

    return HistoricalEditionOut.model_validate(edition)
