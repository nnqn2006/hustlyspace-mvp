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
    String,
    Text,
    UniqueConstraint,
    func,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models.base import Base


class CompetitionTaxonomyMapping(Base):
    """Human-reviewable crosswalk from competition metadata to the skill taxonomy.

    These mappings are relevance proposals, not official eligibility rules or proof
    that an organizer scores a skill in its rubric.
    """

    __tablename__ = "competition_taxonomy_mappings"
    __table_args__ = (
        UniqueConstraint(
            "competition_id", "source_type", "source_term", "target_key",
            name="uq_competition_taxonomy_mapping_target",
        ),
        CheckConstraint(
            "source_type IN ('domain', 'skill_tag')",
            name="ck_competition_taxonomy_source_type",
        ),
        CheckConstraint(
            "target_type IN ('skill_category', 'skill')",
            name="ck_competition_taxonomy_target_type",
        ),
        CheckConstraint(
            "(target_type = 'skill_category' AND target_category_id IS NOT NULL AND target_skill_id IS NULL) "
            "OR (target_type = 'skill' AND target_skill_id IS NOT NULL AND target_category_id IS NULL)",
            name="ck_competition_taxonomy_target_shape",
        ),
        CheckConstraint(
            "relationship_type IN ('primary', 'supporting')",
            name="ck_competition_taxonomy_relationship_type",
        ),
        CheckConstraint(
            "review_status IN ('pending_review', 'approved', 'rejected')",
            name="ck_competition_taxonomy_review_status",
        ),
        CheckConstraint(
            "mapping_method IN ('curated_proposal', 'ai_suggested', 'human_validated')",
            name="ck_competition_taxonomy_mapping_method",
        ),
        Index("ix_competition_taxonomy_review", "review_status", "source_type"),
        Index("ix_competition_taxonomy_competition", "competition_id", "source_type"),
    )

    mapping_id: Mapped[int] = mapped_column(
        BigInteger().with_variant(Integer, "sqlite"), Identity(), primary_key=True
    )
    competition_id: Mapped[str] = mapped_column(
        ForeignKey("competitions.competition_id", ondelete="CASCADE"), nullable=False
    )
    source_type: Mapped[str] = mapped_column(String(30), nullable=False)
    source_term: Mapped[str] = mapped_column(String(120), nullable=False)
    target_type: Mapped[str] = mapped_column(String(30), nullable=False)
    target_key: Mapped[str] = mapped_column(String(120), nullable=False)
    target_category_id: Mapped[str | None] = mapped_column(
        ForeignKey("skill_categories.category_id", ondelete="RESTRICT")
    )
    target_skill_id: Mapped[str | None] = mapped_column(
        ForeignKey("skills.skill_id", ondelete="RESTRICT")
    )
    relationship_type: Mapped[str] = mapped_column(String(20), nullable=False)
    review_status: Mapped[str] = mapped_column(
        String(30), nullable=False, default="pending_review", server_default="pending_review"
    )
    mapping_method: Mapped[str] = mapped_column(
        String(40), nullable=False, default="curated_proposal", server_default="curated_proposal"
    )
    rationale: Mapped[str] = mapped_column(Text, nullable=False)
    evidence_scope: Mapped[str] = mapped_column(
        String(80), nullable=False, default="competition_seed_metadata", server_default="competition_seed_metadata"
    )
    source_reference: Mapped[str] = mapped_column(Text, nullable=False)
    is_official_requirement: Mapped[bool] = mapped_column(nullable=False, default=False, server_default="false")
    reviewer_note: Mapped[str | None] = mapped_column(Text)
    reviewed_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, server_default=func.now()
    )

    competition = relationship("Competition")
    target_category = relationship("SkillCategory")
    target_skill = relationship("Skill")
