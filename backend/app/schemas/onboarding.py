from pydantic import BaseModel, Field


class OnboardingSkill(BaseModel):
    skill_name: str = Field(min_length=1, max_length=180)
    self_assessed_level: int = Field(ge=1, le=5)


class StudentOnboardingIn(BaseModel):
    display_name: str = Field(min_length=1, max_length=120)
    university: str = Field(min_length=1, max_length=200)
    major: str = Field(min_length=1, max_length=160)
    study_year: int | None = Field(default=None, ge=1, le=8)
    province: str | None = Field(default=None, max_length=120)
    interests: list[str] = Field(default_factory=list, max_length=20)
    skills: list[OnboardingSkill] = Field(default_factory=list, max_length=5)
    goals: list[str] = Field(default_factory=list, max_length=10)
    experience_summary: str | None = Field(default=None, max_length=300)
    available_hours_per_week: int = Field(default=6, ge=0, le=80)
    preferred_team_format: str = Field(default="team", pattern="^(team|individual|either)$")
    challenge_preference: str = Field(default="intermediate", pattern="^(beginner|intermediate|advanced|open)$")


class StudentOnboardingOut(BaseModel):
    user_id: str
    display_name: str
    saved_skill_count: int
    unmatched_skills: list[str]
    saved_interest_count: int
