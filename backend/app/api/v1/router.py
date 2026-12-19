from fastapi import APIRouter

from app.api.v1.endpoints.health import router as health_router
from app.api.v1.endpoints.competitions import router as competitions_router
from app.api.v1.endpoints.historical import router as historical_router
from app.api.v1.endpoints.competition_intelligence import router as competition_intelligence_router
from app.api.v1.endpoints.skill_taxonomy import skills_router, competition_skill_router
from app.api.v1.endpoints.student_profile import router as student_profile_router
from app.api.v1.endpoints.competition_taxonomy_mappings import router as competition_taxonomy_mappings_router
from app.api.v1.endpoints.competition_taxonomy_review import router as competition_taxonomy_review_router
from app.api.v1.endpoints.matching import router as matching_router
from app.api.v1.endpoints.onboarding import router as onboarding_router
from app.api.v1.endpoints.preparation import router as preparation_router

api_router = APIRouter()
api_router.include_router(health_router)
api_router.include_router(competitions_router)
api_router.include_router(historical_router)
api_router.include_router(competition_intelligence_router)
api_router.include_router(skills_router)
api_router.include_router(competition_skill_router)
api_router.include_router(student_profile_router)
api_router.include_router(competition_taxonomy_mappings_router)
api_router.include_router(competition_taxonomy_review_router)
api_router.include_router(matching_router)
api_router.include_router(onboarding_router)
api_router.include_router(preparation_router)
