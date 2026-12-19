from __future__ import annotations

from datetime import datetime

from sqlalchemy import (
    BigInteger,
    CheckConstraint,
    DateTime,
    ForeignKey,
    Identity,
    Index,
    Integer,
    SmallInteger,
    String,
    Text,
    UniqueConstraint,
    func,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models.base import Base


class SkillCategory(Base):
    __tablename__ = "skill_categories"

    category_id: Mapped[str] = mapped_column(String(80), primary_key=True)
    name_en: Mapped[str] = mapped_column(String(160), nullable=False)
    name_vi: Mapped[str] = mapped_column(String(160), nullable=False)
    description_en: Mapped[str] = mapped_column(Text, nullable=False)
    description_vi: Mapped[str] = mapped_column(Text, nullable=False)
    display_order: Mapped[int] = mapped_column(SmallInteger, nullable=False, default=0)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, server_default=func.now()
    )

    skills: Mapped[list[Skill]] = relationship(
        back_populates="category", cascade="all, delete-orphan", passive_deletes=True
    )


class Skill(Base):
    __tablename__ = "skills"
    __table_args__ = (
        CheckConstraint("skill_type IN ('domain', 'transferable')", name="ck_skill_type"),
        Index("ix_skills_category_active", "category_id", "is_active"),
    )

    skill_id: Mapped[str] = mapped_column(String(100), primary_key=True)
    category_id: Mapped[str] = mapped_column(
        ForeignKey("skill_categories.category_id", ondelete="RESTRICT"), nullable=False
    )
    name_en: Mapped[str] = mapped_column(String(180), nullable=False)
    name_vi: Mapped[str] = mapped_column(String(180), nullable=False)
    description_en: Mapped[str] = mapped_column(Text, nullable=False)
    description_vi: Mapped[str] = mapped_column(Text, nullable=False)
    skill_type: Mapped[str] = mapped_column(String(30), nullable=False, default="domain")
    parent_skill_id: Mapped[str | None] = mapped_column(
        ForeignKey("skills.skill_id", ondelete="SET NULL")
    )
    is_active: Mapped[bool] = mapped_column(nullable=False, default=True, server_default="true")
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, server_default=func.now()
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, server_default=func.now(), onupdate=func.now()
    )

    category: Mapped[SkillCategory] = relationship(back_populates="skills")
    parent: Mapped[Skill | None] = relationship(
        remote_side=[skill_id], back_populates="children"
    )
    children: Mapped[list[Skill]] = relationship(back_populates="parent")
    aliases: Mapped[list[SkillAlias]] = relationship(
        back_populates="skill", cascade="all, delete-orphan", passive_deletes=True
    )
    rubric_mappings: Mapped[list[RubricSkillMapping]] = relationship(
        back_populates="skill", cascade="all, delete-orphan", passive_deletes=True
    )


class SkillAlias(Base):
    __tablename__ = "skill_aliases"
    __table_args__ = (
        UniqueConstraint("skill_id", "alias", "language", name="uq_skill_alias_language"),
        Index("ix_skill_alias_lookup", "language", "alias"),
    )

    alias_id: Mapped[int] = mapped_column(
        BigInteger().with_variant(Integer, "sqlite"), Identity(), primary_key=True
    )
    skill_id: Mapped[str] = mapped_column(
        ForeignKey("skills.skill_id", ondelete="CASCADE"), nullable=False
    )
    alias: Mapped[str] = mapped_column(String(180), nullable=False)
    language: Mapped[str] = mapped_column(String(8), nullable=False, default="en")

    skill: Mapped[Skill] = relationship(back_populates="aliases")


class SkillProficiencyLevel(Base):
    __tablename__ = "skill_proficiency_levels"

    level: Mapped[int] = mapped_column(SmallInteger, primary_key=True)
    code: Mapped[str] = mapped_column(String(40), nullable=False, unique=True)
    name_en: Mapped[str] = mapped_column(String(100), nullable=False)
    name_vi: Mapped[str] = mapped_column(String(100), nullable=False)
    description_en: Mapped[str] = mapped_column(Text, nullable=False)
    description_vi: Mapped[str] = mapped_column(Text, nullable=False)


class RubricSkillMapping(Base):
    __tablename__ = "rubric_skill_mappings"
    __table_args__ = (
        UniqueConstraint("rubric_id", "skill_id", name="uq_rubric_skill_mapping"),
        CheckConstraint(
            "relationship_type IN ('primary', 'supporting')",
            name="ck_rubric_skill_relationship_type",
        ),
        CheckConstraint(
            "verification_status IN ('pending_review', 'approved', 'rejected')",
            name="ck_rubric_skill_verification_status",
        ),
        CheckConstraint(
            "mapping_method IN ('curated_proposal', 'ai_suggested', 'human_validated')",
            name="ck_rubric_skill_mapping_method",
        ),
        CheckConstraint(
            "recommended_target_level IS NULL OR recommended_target_level BETWEEN 1 AND 5",
            name="ck_rubric_skill_target_level",
        ),
        Index("ix_rubric_skill_status", "verification_status", "rubric_id"),
    )

    mapping_id: Mapped[int] = mapped_column(
        BigInteger().with_variant(Integer, "sqlite"), Identity(), primary_key=True
    )
    rubric_id: Mapped[int] = mapped_column(
        ForeignKey("rubric_criteria.rubric_id", ondelete="CASCADE"), nullable=False
    )
    skill_id: Mapped[str] = mapped_column(
        ForeignKey("skills.skill_id", ondelete="RESTRICT"), nullable=False
    )
    relationship_type: Mapped[str] = mapped_column(String(20), nullable=False)
    verification_status: Mapped[str] = mapped_column(
        String(30), nullable=False, default="pending_review", server_default="pending_review"
    )
    mapping_method: Mapped[str] = mapped_column(
        String(40), nullable=False, default="curated_proposal", server_default="curated_proposal"
    )
    rationale: Mapped[str] = mapped_column(Text, nullable=False)
    recommended_target_level: Mapped[int | None] = mapped_column(SmallInteger)
    reviewer_note: Mapped[str | None] = mapped_column(Text)
    reviewed_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, server_default=func.now()
    )

    rubric: Mapped["RubricCriterion"] = relationship(back_populates="skill_mappings")
    skill: Mapped[Skill] = relationship(back_populates="rubric_mappings")
