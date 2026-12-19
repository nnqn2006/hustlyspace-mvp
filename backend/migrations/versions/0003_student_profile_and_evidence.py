"""Add student profile, preferences, interests, skills and evidence.

Revision ID: 0003_student_profile
Revises: 0002_skill_taxonomy
"""
from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

revision = "0003_student_profile"
down_revision = "0002_skill_taxonomy"
branch_labels = None
depends_on = None

UUID = postgresql.UUID(as_uuid=True)
JSONB = postgresql.JSONB(astext_type=sa.Text())


def upgrade() -> None:
    op.create_table(
        "student_profiles",
        sa.Column("user_id", UUID, primary_key=True),
        sa.Column("display_name", sa.String(120), nullable=False),
        sa.Column("tagline", sa.String(180)),
        sa.Column("bio", sa.Text()),
        sa.Column("avatar_url", sa.Text()),
        sa.Column("cover_url", sa.Text()),
        sa.Column("university", sa.String(200)),
        sa.Column("major", sa.String(160)),
        sa.Column("study_year", sa.SmallInteger()),
        sa.Column("graduation_year", sa.SmallInteger()),
        sa.Column("province", sa.String(120)),
        sa.Column("linkedin_url", sa.Text()),
        sa.Column("github_url", sa.Text()),
        sa.Column("portfolio_url", sa.Text()),
        sa.Column("instagram_url", sa.Text()),
        sa.Column("facebook_url", sa.Text()),
        sa.Column("cv_url", sa.Text()),
        sa.Column("profile_visibility", sa.String(20), nullable=False, server_default="private"),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()),
        sa.CheckConstraint("study_year IS NULL OR study_year BETWEEN 1 AND 8", name="ck_student_profile_study_year"),
        sa.CheckConstraint("graduation_year IS NULL OR graduation_year BETWEEN 2000 AND 2100", name="ck_student_profile_graduation_year"),
        sa.CheckConstraint("profile_visibility IN ('private', 'public')", name="ck_student_profile_visibility"),
    )
    op.create_table(
        "student_preferences",
        sa.Column("user_id", UUID, sa.ForeignKey("student_profiles.user_id", ondelete="CASCADE"), primary_key=True),
        sa.Column("primary_goal", sa.String(80)),
        sa.Column("challenge_preference", sa.String(20)),
        sa.Column("available_hours_per_week", sa.SmallInteger()),
        sa.Column("preferred_team_size", sa.SmallInteger()),
        sa.Column("open_to_team_matching", sa.Boolean(), nullable=False, server_default=sa.true()),
        sa.Column("preferred_competition_types", JSONB, nullable=False, server_default=sa.text("'[]'::jsonb")),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()),
        sa.CheckConstraint("available_hours_per_week IS NULL OR available_hours_per_week BETWEEN 0 AND 80", name="ck_student_preference_available_hours"),
        sa.CheckConstraint("challenge_preference IS NULL OR challenge_preference IN ('beginner', 'intermediate', 'advanced', 'open')", name="ck_student_preference_challenge"),
        sa.CheckConstraint("preferred_team_size IS NULL OR preferred_team_size BETWEEN 1 AND 10", name="ck_student_preference_team_size"),
    )
    op.create_table(
        "student_interests",
        sa.Column("interest_id", UUID, primary_key=True, server_default=sa.text("gen_random_uuid()")),
        sa.Column("user_id", UUID, sa.ForeignKey("student_profiles.user_id", ondelete="CASCADE"), nullable=False),
        sa.Column("domain_key", sa.String(100), nullable=False),
        sa.Column("priority", sa.SmallInteger(), nullable=False, server_default="3"),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()),
        sa.UniqueConstraint("user_id", "domain_key", name="uq_student_interest_domain"),
        sa.CheckConstraint("priority BETWEEN 1 AND 5", name="ck_student_interest_priority"),
    )
    op.create_index("ix_student_interests_user_priority", "student_interests", ["user_id", "priority"])
    op.create_table(
        "student_skills",
        sa.Column("student_skill_id", UUID, primary_key=True, server_default=sa.text("gen_random_uuid()")),
        sa.Column("user_id", UUID, sa.ForeignKey("student_profiles.user_id", ondelete="CASCADE"), nullable=False),
        sa.Column("skill_id", sa.String(100), sa.ForeignKey("skills.skill_id", ondelete="RESTRICT"), nullable=False),
        sa.Column("self_assessed_level", sa.SmallInteger(), sa.ForeignKey("skill_proficiency_levels.level", ondelete="RESTRICT"), nullable=False),
        sa.Column("is_highlighted", sa.Boolean(), nullable=False, server_default=sa.false()),
        sa.Column("assessment_status", sa.String(30), nullable=False, server_default="self_assessed"),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()),
        sa.UniqueConstraint("user_id", "skill_id", name="uq_student_skill_user_skill"),
        sa.CheckConstraint("self_assessed_level BETWEEN 1 AND 5", name="ck_student_skill_self_level"),
    )
    op.create_index("ix_student_skills_user", "student_skills", ["user_id"])
    op.create_table(
        "skill_evidence",
        sa.Column("evidence_id", UUID, primary_key=True, server_default=sa.text("gen_random_uuid()")),
        sa.Column("student_skill_id", UUID, sa.ForeignKey("student_skills.student_skill_id", ondelete="CASCADE"), nullable=False),
        sa.Column("title", sa.String(180), nullable=False),
        sa.Column("evidence_type", sa.String(30), nullable=False),
        sa.Column("description", sa.Text()),
        sa.Column("evidence_url", sa.Text()),
        sa.Column("issuer", sa.String(200)),
        sa.Column("issued_on", sa.Date()),
        sa.Column("visibility", sa.String(20), nullable=False, server_default="private"),
        sa.Column("review_status", sa.String(30), nullable=False, server_default="pending_review"),
        sa.Column("reviewer_note", sa.Text()),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()),
        sa.CheckConstraint("evidence_type IN ('project', 'certificate', 'competition_result', 'portfolio', 'work_sample', 'course', 'other')", name="ck_skill_evidence_type"),
        sa.CheckConstraint("review_status IN ('pending_review', 'verified', 'rejected')", name="ck_skill_evidence_review_status"),
        sa.CheckConstraint("visibility IN ('private', 'public')", name="ck_skill_evidence_visibility"),
    )
    op.create_index("ix_skill_evidence_student_skill", "skill_evidence", ["student_skill_id"])


def downgrade() -> None:
    op.drop_index("ix_skill_evidence_student_skill", table_name="skill_evidence")
    op.drop_table("skill_evidence")
    op.drop_index("ix_student_skills_user", table_name="student_skills")
    op.drop_table("student_skills")
    op.drop_index("ix_student_interests_user_priority", table_name="student_interests")
    op.drop_table("student_interests")
    op.drop_table("student_preferences")
    op.drop_table("student_profiles")
