from uuid import UUID

from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.api.deps.current_user import get_current_user_id
from app.db.session import get_db
from app.schemas.matching import MatchingRecommendationsOut
from app.services.matching_service import METHODOLOGY_NOTES, WEIGHTS, get_recommendations

router = APIRouter(prefix="/matching", tags=["personalized-matching"])


@router.get("/recommendations", response_model=MatchingRecommendationsOut)
def read_recommendations(
    limit: int = Query(default=50, ge=1, le=100),
    user_id: UUID = Depends(get_current_user_id),
    db: Session = Depends(get_db),
):
    payload = get_recommendations(db, user_id, limit=limit)
    payload["algorithm_version"] = "matching_v1.0"
    payload["scoring_weights"] = WEIGHTS
    payload["methodology_notes"] = METHODOLOGY_NOTES
    return payload
