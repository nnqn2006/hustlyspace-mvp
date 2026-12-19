from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy import select
from sqlalchemy.orm import Session, selectinload

from app.db.session import get_db
from app.models import Competition, CompetitionEdition
from app.schemas.competition import CompetitionEditionOut, CompetitionListItem

router = APIRouter(prefix="/competitions", tags=["competitions"])


@router.get("", response_model=list[CompetitionListItem])
def list_competitions(
    domain: str | None = Query(default=None),
    difficulty: int | None = Query(default=None, ge=1, le=5),
    db: Session = Depends(get_db),
) -> list[Competition]:
    """List competitions with optional domain and editorial difficulty filters."""
    statement = select(Competition).order_by(Competition.name)
    if difficulty is not None:
        statement = statement.where(Competition.difficulty_level == difficulty)
    competitions = list(db.scalars(statement).all())
    if domain:
        competitions = [item for item in competitions if domain in (item.domains or [])]
    return competitions


@router.get("/{slug}/editions", response_model=list[CompetitionEditionOut])
def list_competition_editions(slug: str, db: Session = Depends(get_db)) -> list[CompetitionEdition]:
    competition = db.scalar(
        select(Competition)
        .where(Competition.slug == slug)
        .options(selectinload(Competition.editions))
    )
    if competition is None:
        raise HTTPException(status_code=404, detail="Competition not found")
    return sorted(competition.editions, key=lambda item: item.season_label, reverse=True)
