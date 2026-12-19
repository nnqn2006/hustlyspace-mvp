from pydantic import BaseModel, Field


class MatchComponentOut(BaseModel):
    score: float | None
    weight: float
    available: bool
    explanation: str


class SkillSignalOut(BaseModel):
    skill_id: str
    skill_name: str
    relationship_type: str
    self_assessed_level: int | None = None
    verified_evidence_count: int = 0


class MatchRecommendationOut(BaseModel):
    competition_slug: str
    competition_name: str
    official_url: str | None
    match_score: float | None
    score_status: str
    data_coverage_percent: float
    evidence_coverage_percent: float | None = None
    confidence_level: str
    confidence_note: str = ""
    eligibility_status: str
    eligibility_note: str
    skill_alignment: MatchComponentOut
    interest_alignment: MatchComponentOut
    preference_fit: MatchComponentOut
    matched_skills: list[SkillSignalOut] = Field(default_factory=list)
    related_skill_gaps: list[SkillSignalOut] = Field(default_factory=list)
    explanation: list[str] = Field(default_factory=list)
    limitations: list[str] = Field(default_factory=list)


class MatchingRecommendationsOut(BaseModel):
    algorithm_version: str
    profile_user_id: str
    total_competitions_considered: int
    scoring_weights: dict[str, float]
    methodology_notes: list[str]
    recommendations: list[MatchRecommendationOut]
