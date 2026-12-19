from datetime import date, datetime
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field, field_validator


class ProfileCreate(BaseModel):
    display_name: str = Field(min_length=1, max_length=120)
    tagline: str | None = Field(default=None, max_length=180)
    bio: str | None = Field(default=None, max_length=2000)
    avatar_url: str | None = None
    cover_url: str | None = None
    university: str | None = Field(default=None, max_length=200)
    major: str | None = Field(default=None, max_length=160)
    study_year: int | None = Field(default=None, ge=1, le=8)
    graduation_year: int | None = Field(default=None, ge=2000, le=2100)
    province: str | None = Field(default=None, max_length=120)
    linkedin_url: str | None = None
    github_url: str | None = None
    portfolio_url: str | None = None
    instagram_url: str | None = None
    facebook_url: str | None = None
    cv_url: str | None = None
    goals: list[str] = Field(default_factory=list, max_length=10)
    experience_summary: str | None = Field(default=None, max_length=300)
    profile_visibility: str = Field(default="private", pattern="^(private|public)$")

    @field_validator(
        "avatar_url", "cover_url", "linkedin_url", "github_url", "portfolio_url",
        "instagram_url", "facebook_url", "cv_url"
    )
    @classmethod
    def validate_http_url(cls, value: str | None) -> str | None:
        if value is None or value == "":
            return value
        if len(value) > 2000 or not value.startswith(("https://", "http://")):
            raise ValueError("URL must start with http:// or https:// and be at most 2000 characters.")
        return value

    @field_validator("display_name")
    @classmethod
    def trim_display_name(cls, value: str) -> str:
        value = value.strip()
        if not value:
            raise ValueError("display_name cannot be blank")
        return value


class ProfileUpdate(BaseModel):
    display_name: str | None = Field(default=None, min_length=1, max_length=120)
    tagline: str | None = Field(default=None, max_length=180)
    bio: str | None = Field(default=None, max_length=2000)
    avatar_url: str | None = None
    cover_url: str | None = None
    university: str | None = Field(default=None, max_length=200)
    major: str | None = Field(default=None, max_length=160)
    study_year: int | None = Field(default=None, ge=1, le=8)
    graduation_year: int | None = Field(default=None, ge=2000, le=2100)
    province: str | None = Field(default=None, max_length=120)
    linkedin_url: str | None = None
    github_url: str | None = None
    portfolio_url: str | None = None
    instagram_url: str | None = None
    facebook_url: str | None = None
    cv_url: str | None = None
    goals: list[str] | None = Field(default=None, max_length=10)
    experience_summary: str | None = Field(default=None, max_length=300)
    profile_visibility: str | None = Field(default=None, pattern="^(private|public)$")

    @field_validator(
        "avatar_url", "cover_url", "linkedin_url", "github_url", "portfolio_url",
        "instagram_url", "facebook_url", "cv_url"
    )
    @classmethod
    def validate_http_url(cls, value: str | None) -> str | None:
        if value is None or value == "":
            return value
        if len(value) > 2000 or not value.startswith(("https://", "http://")):
            raise ValueError("URL must start with http:// or https:// and be at most 2000 characters.")
        return value


class StudentProfileOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    user_id: UUID
    display_name: str
    tagline: str | None
    bio: str | None
    avatar_url: str | None
    cover_url: str | None
    university: str | None
    major: str | None
    study_year: int | None
    graduation_year: int | None
    province: str | None
    linkedin_url: str | None
    github_url: str | None
    portfolio_url: str | None
    instagram_url: str | None
    facebook_url: str | None
    cv_url: str | None
    goals: list[str]
    experience_summary: str | None
    profile_visibility: str
    created_at: datetime
    updated_at: datetime


class StudentPreferenceUpsert(BaseModel):
    primary_goal: str | None = Field(default=None, max_length=80)
    challenge_preference: str | None = Field(default=None, pattern="^(beginner|intermediate|advanced|open)$")
    available_hours_per_week: int | None = Field(default=None, ge=0, le=80)
    preferred_team_size: int | None = Field(default=None, ge=1, le=10)
    open_to_team_matching: bool = True
    preferred_competition_types: list[str] = Field(default_factory=list, max_length=20)


class StudentPreferenceOut(StudentPreferenceUpsert):
    model_config = ConfigDict(from_attributes=True)
    user_id: UUID
    updated_at: datetime


class StudentInterestItem(BaseModel):
    domain_key: str = Field(min_length=2, max_length=100, pattern="^[a-z0-9_]+$")
    priority: int = Field(default=3, ge=1, le=5)


class StudentInterestOut(StudentInterestItem):
    model_config = ConfigDict(from_attributes=True)
    interest_id: UUID
    user_id: UUID
    created_at: datetime


class StudentInterestReplace(BaseModel):
    items: list[StudentInterestItem] = Field(default_factory=list, max_length=20)


class StudentSkillCreate(BaseModel):
    skill_id: str = Field(min_length=2, max_length=100)
    self_assessed_level: int = Field(ge=1, le=5)
    is_highlighted: bool = False


class StudentSkillUpdate(BaseModel):
    self_assessed_level: int | None = Field(default=None, ge=1, le=5)
    is_highlighted: bool | None = None


class SkillEvidenceCreate(BaseModel):
    skill_id: str = Field(min_length=2, max_length=100)
    title: str = Field(min_length=1, max_length=180)
    evidence_type: str = Field(pattern="^(project|certificate|competition_result|portfolio|work_sample|course|other)$")
    description: str | None = Field(default=None, max_length=3000)
    evidence_url: str | None = None
    issuer: str | None = Field(default=None, max_length=200)
    issued_on: date | None = None
    visibility: str = Field(default="private", pattern="^(private|public)$")

    @field_validator("evidence_url")
    @classmethod
    def validate_evidence_url(cls, value: str | None) -> str | None:
        if value is None or value == "":
            return value
        if len(value) > 2000 or not value.startswith(("https://", "http://")):
            raise ValueError("evidence_url must start with http:// or https://.")
        return value


class SkillEvidenceOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    evidence_id: UUID
    student_skill_id: UUID
    title: str
    evidence_type: str
    description: str | None
    evidence_url: str | None
    issuer: str | None
    issued_on: date | None
    visibility: str
    review_status: str
    reviewer_note: str | None
    created_at: datetime


class StudentSkillOut(BaseModel):
    student_skill_id: UUID
    skill_id: str
    category_id: str
    name_en: str
    name_vi: str
    self_assessed_level: int
    proficiency_label_en: str
    proficiency_label_vi: str
    is_highlighted: bool
    assessment_status: str
    evidence_count: int
    verified_evidence_count: int
    evidence: list[SkillEvidenceOut] = Field(default_factory=list)
    created_at: datetime
    updated_at: datetime


class StudentExperienceCreate(BaseModel):
    experience_type: str = Field(pattern="^(project|competition|internship|work|research|volunteering|leadership|other)$")
    title: str = Field(min_length=1, max_length=180)
    organization: str | None = Field(default=None, max_length=180)
    role: str | None = Field(default=None, max_length=120)
    description: str | None = Field(default=None, max_length=5000)
    start_date: date | None = None
    end_date: date | None = None
    is_current: bool = False
    outcome: str | None = Field(default=None, max_length=300)
    evidence_url: str | None = None
    skills_used: list[str] = Field(default_factory=list, max_length=5)
    visibility: str = Field(default="private", pattern="^(private|public)$")

    @field_validator("title")
    @classmethod
    def trim_title(cls, value: str) -> str:
        value = value.strip()
        if not value:
            raise ValueError("title cannot be blank")
        return value

    @field_validator("evidence_url")
    @classmethod
    def validate_evidence_url(cls, value: str | None) -> str | None:
        if value and (len(value) > 2000 or not value.startswith(("https://", "http://"))):
            raise ValueError("evidence_url must start with http:// or https://.")
        return value

    @field_validator("skills_used")
    @classmethod
    def unique_skills(cls, value: list[str]) -> list[str]:
        if len(value) != len(set(value)):
            raise ValueError("skills_used cannot contain duplicate skill IDs")
        return value

    @field_validator("end_date")
    @classmethod
    def date_order(cls, value: date | None, info):
        start = info.data.get("start_date")
        if value and start and value < start:
            raise ValueError("end_date must be on or after start_date")
        return value


class StudentExperienceUpdate(BaseModel):
    experience_type: str | None = Field(default=None, pattern="^(project|competition|internship|work|research|volunteering|leadership|other)$")
    title: str | None = Field(default=None, min_length=1, max_length=180)
    organization: str | None = Field(default=None, max_length=180)
    role: str | None = Field(default=None, max_length=120)
    description: str | None = Field(default=None, max_length=5000)
    start_date: date | None = None
    end_date: date | None = None
    is_current: bool | None = None
    outcome: str | None = Field(default=None, max_length=300)
    evidence_url: str | None = None
    skills_used: list[str] | None = Field(default=None, max_length=5)
    visibility: str | None = Field(default=None, pattern="^(private|public)$")

    @field_validator("evidence_url")
    @classmethod
    def validate_evidence_url(cls, value: str | None) -> str | None:
        if value and (len(value) > 2000 or not value.startswith(("https://", "http://"))):
            raise ValueError("evidence_url must start with http:// or https://.")
        return value


class StudentExperienceOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    experience_id: UUID
    user_id: UUID
    experience_type: str
    title: str
    organization: str | None
    role: str | None
    description: str | None
    start_date: date | None
    end_date: date | None
    is_current: bool
    outcome: str | None
    evidence_url: str | None
    skills_used: list[str]
    visibility: str
    created_at: datetime
    updated_at: datetime


class StudentAchievementCreate(BaseModel):
    achievement_type: str = Field(pattern="^(award|certificate|publication|scholarship|recognition|other)$")
    title: str = Field(min_length=1, max_length=180)
    issuer: str | None = Field(default=None, max_length=180)
    description: str | None = Field(default=None, max_length=3000)
    achieved_on: date | None = None
    credential_url: str | None = None
    visibility: str = Field(default="private", pattern="^(private|public)$")

    @field_validator("title")
    @classmethod
    def trim_achievement_title(cls, value: str) -> str:
        value = value.strip()
        if not value:
            raise ValueError("title cannot be blank")
        return value

    @field_validator("credential_url")
    @classmethod
    def validate_credential_url(cls, value: str | None) -> str | None:
        if value and (len(value) > 2000 or not value.startswith(("https://", "http://"))):
            raise ValueError("credential_url must start with http:// or https://.")
        return value


class StudentAchievementUpdate(BaseModel):
    achievement_type: str | None = Field(default=None, pattern="^(award|certificate|publication|scholarship|recognition|other)$")
    title: str | None = Field(default=None, min_length=1, max_length=180)
    issuer: str | None = Field(default=None, max_length=180)
    description: str | None = Field(default=None, max_length=3000)
    achieved_on: date | None = None
    credential_url: str | None = None
    visibility: str | None = Field(default=None, pattern="^(private|public)$")

    @field_validator("credential_url")
    @classmethod
    def validate_credential_url(cls, value: str | None) -> str | None:
        if value and (len(value) > 2000 or not value.startswith(("https://", "http://"))):
            raise ValueError("credential_url must start with http:// or https://.")
        return value


class StudentAchievementOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    achievement_id: UUID
    user_id: UUID
    achievement_type: str
    title: str
    issuer: str | None
    description: str | None
    achieved_on: date | None
    credential_url: str | None
    visibility: str
    created_at: datetime
    updated_at: datetime
