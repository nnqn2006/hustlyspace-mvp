from __future__ import annotations

from datetime import date, datetime
from uuid import UUID, uuid4

from sqlalchemy import (
    Boolean,
    CheckConstraint,
    Date,
    DateTime,
    ForeignKey,
    Index,
    SmallInteger,
    String,
    Text,
    UniqueConstraint,
    Uuid,
    func,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models.base import Base
from app.models.historical import JSON_TYPE


class StudentProfile(Base):
    """Student-owned profile. user_id is the UUID from Supabase Auth."""

    __tablename__ = "student_profiles"
    __table_args__ = (
        CheckConstraint(
            "study_year IS NULL OR study_year BETWEEN 1 AND 8",
            name="ck_student_profile_study_year",
        ),
        CheckConstraint(
            "graduation_year IS NULL OR graduation_year BETWEEN 2000 AND 2100",
            name="ck_student_profile_graduation_year",
        ),
        CheckConstraint(
            "profile_visibility IN ('private', 'public')",
            name="ck_student_profile_visibility",
        ),
    )

    user_id: Mapped[UUID] = mapped_column(Uuid(as_uuid=True), primary_key=True)
    display_name: Mapped[str] = mapped_column(String(120), nullable=False)
    tagline: Mapped[str | None] = mapped_column(String(180))
    bio: Mapped[str | None] = mapped_column(Text)
    avatar_url: Mapped[str | None] = mapped_column(Text)
    cover_url: Mapped[str | None] = mapped_column(Text)
    university: Mapped[str | None] = mapped_column(String(200))
    major: Mapped[str | None] = mapped_column(String(160))
    study_year: Mapped[int | None] = mapped_column(SmallInteger)
    graduation_year: Mapped[int | None] = mapped_column(SmallInteger)
    province: Mapped[str | None] = mapped_column(String(120))
    linkedin_url: Mapped[str | None] = mapped_column(Text)
    github_url: Mapped[str | None] = mapped_column(Text)
    portfolio_url: Mapped[str | None] = mapped_column(Text)
    instagram_url: Mapped[str | None] = mapped_column(Text)
    facebook_url: Mapped[str | None] = mapped_column(Text)
    cv_url: Mapped[str | None] = mapped_column(Text)
    goals: Mapped[list] = mapped_column(JSON_TYPE, nullable=False, default=list)
    experience_summary: Mapped[str | None] = mapped_column(Text)
    profile_visibility: Mapped[str] = mapped_column(
        String(20), nullable=False, default="private", server_default="private"
    )
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, server_default=func.now()
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, server_default=func.now(), onupdate=func.now()
    )

    preferences: Mapped[StudentPreference | None] = relationship(
        back_populates="profile", cascade="all, delete-orphan", uselist=False
    )
    interests: Mapped[list[StudentInterest]] = relationship(
        back_populates="profile", cascade="all, delete-orphan", order_by="StudentInterest.priority"
    )
    skills: Mapped[list[StudentSkill]] = relationship(
        back_populates="profile", cascade="all, delete-orphan", order_by="StudentSkill.created_at"
    )


class StudentPreference(Base):
    __tablename__ = "student_preferences"
    __table_args__ = (
        CheckConstraint(
            "available_hours_per_week IS NULL OR available_hours_per_week BETWEEN 0 AND 80",
            name="ck_student_preference_available_hours",
        ),
        CheckConstraint(
            "challenge_preference IS NULL OR challenge_preference IN ('beginner', 'intermediate', 'advanced', 'open')",
            name="ck_student_preference_challenge",
        ),
        CheckConstraint(
            "preferred_team_size IS NULL OR preferred_team_size BETWEEN 1 AND 10",
            name="ck_student_preference_team_size",
        ),
    )

    user_id: Mapped[UUID] = mapped_column(
        Uuid(as_uuid=True), ForeignKey("student_profiles.user_id", ondelete="CASCADE"), primary_key=True
    )
    primary_goal: Mapped[str | None] = mapped_column(String(80))
    challenge_preference: Mapped[str | None] = mapped_column(String(20))
    available_hours_per_week: Mapped[int | None] = mapped_column(SmallInteger)
    preferred_team_size: Mapped[int | None] = mapped_column(SmallInteger)
    open_to_team_matching: Mapped[bool] = mapped_column(Boolean, nullable=False, default=True, server_default="true")
    preferred_competition_types: Mapped[list] = mapped_column(JSON_TYPE, nullable=False, default=list)
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, server_default=func.now(), onupdate=func.now()
    )

    profile: Mapped[StudentProfile] = relationship(back_populates="preferences")


class StudentInterest(Base):
    __tablename__ = "student_interests"
    __table_args__ = (
        UniqueConstraint("user_id", "domain_key", name="uq_student_interest_domain"),
        CheckConstraint("priority BETWEEN 1 AND 5", name="ck_student_interest_priority"),
        Index("ix_student_interests_user_priority", "user_id", "priority"),
    )

    interest_id: Mapped[UUID] = mapped_column(Uuid(as_uuid=True), primary_key=True, default=uuid4)
    user_id: Mapped[UUID] = mapped_column(
        Uuid(as_uuid=True), ForeignKey("student_profiles.user_id", ondelete="CASCADE"), nullable=False
    )
    domain_key: Mapped[str] = mapped_column(String(100), nullable=False)
    priority: Mapped[int] = mapped_column(SmallInteger, nullable=False, default=3)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, server_default=func.now()
    )

    profile: Mapped[StudentProfile] = relationship(back_populates="interests")


class StudentSkill(Base):
    __tablename__ = "student_skills"
    __table_args__ = (
        UniqueConstraint("user_id", "skill_id", name="uq_student_skill_user_skill"),
        CheckConstraint("self_assessed_level BETWEEN 1 AND 5", name="ck_student_skill_self_level"),
        Index("ix_student_skills_user", "user_id"),
    )

    student_skill_id: Mapped[UUID] = mapped_column(Uuid(as_uuid=True), primary_key=True, default=uuid4)
    user_id: Mapped[UUID] = mapped_column(
        Uuid(as_uuid=True), ForeignKey("student_profiles.user_id", ondelete="CASCADE"), nullable=False
    )
    skill_id: Mapped[str] = mapped_column(
        String(100), ForeignKey("skills.skill_id", ondelete="RESTRICT"), nullable=False
    )
    self_assessed_level: Mapped[int] = mapped_column(
        SmallInteger, ForeignKey("skill_proficiency_levels.level", ondelete="RESTRICT"), nullable=False
    )
    is_highlighted: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False, server_default="false")
    assessment_status: Mapped[str] = mapped_column(
        String(30), nullable=False, default="self_assessed", server_default="self_assessed"
    )
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, server_default=func.now()
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, server_default=func.now(), onupdate=func.now()
    )

    profile: Mapped[StudentProfile] = relationship(back_populates="skills")
    skill = relationship("Skill")
    evidence: Mapped[list[SkillEvidence]] = relationship(
        back_populates="student_skill", cascade="all, delete-orphan", order_by="SkillEvidence.created_at.desc()"
    )


class SkillEvidence(Base):
    __tablename__ = "skill_evidence"
    __table_args__ = (
        CheckConstraint(
            "evidence_type IN ('project', 'certificate', 'competition_result', 'portfolio', 'work_sample', 'course', 'other')",
            name="ck_skill_evidence_type",
        ),
        CheckConstraint(
            "review_status IN ('pending_review', 'verified', 'rejected')",
            name="ck_skill_evidence_review_status",
        ),
        CheckConstraint(
            "visibility IN ('private', 'public')",
            name="ck_skill_evidence_visibility",
        ),
        Index("ix_skill_evidence_student_skill", "student_skill_id"),
    )

    evidence_id: Mapped[UUID] = mapped_column(Uuid(as_uuid=True), primary_key=True, default=uuid4)
    student_skill_id: Mapped[UUID] = mapped_column(
        Uuid(as_uuid=True), ForeignKey("student_skills.student_skill_id", ondelete="CASCADE"), nullable=False
    )
    title: Mapped[str] = mapped_column(String(180), nullable=False)
    evidence_type: Mapped[str] = mapped_column(String(30), nullable=False)
    description: Mapped[str | None] = mapped_column(Text)
    evidence_url: Mapped[str | None] = mapped_column(Text)
    issuer: Mapped[str | None] = mapped_column(String(200))
    issued_on: Mapped[date | None] = mapped_column(Date)
    visibility: Mapped[str] = mapped_column(String(20), nullable=False, default="private", server_default="private")
    review_status: Mapped[str] = mapped_column(
        String(30), nullable=False, default="pending_review", server_default="pending_review"
    )
    reviewer_note: Mapped[str | None] = mapped_column(Text)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, server_default=func.now()
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, server_default=func.now(), onupdate=func.now()
    )

    student_skill: Mapped[StudentSkill] = relationship(back_populates="evidence")
