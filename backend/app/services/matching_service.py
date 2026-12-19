from __future__ import annotations

from collections import defaultdict
from uuid import UUID

from sqlalchemy import select
from sqlalchemy.orm import Session, selectinload

from app.models import (
    Competition,
    CompetitionTaxonomyMapping,
    StudentProfile,
    StudentSkill,
)

WEIGHTS = {"skill_alignment": 0.45, "interest_alignment": 0.35, "preference_fit": 0.20}
METHODOLOGY_NOTES = [
    "Matching v1 is a deterministic baseline, not a prediction of acceptance or winning probability.",
    "Only approved competition taxonomy mappings are used as relevance signals.",
    "Competition-level skill tags indicate related capabilities; they are not official required skills.",
    "Student skill levels are self-assessed unless verified evidence is separately recorded.",
    "Eligibility is not automatically decided because most eligibility information is currently unstructured free text.",
    "Difficulty preference is compared only when the competition difficulty is explicitly marked official.",
    "Unavailable scoring components are excluded and remaining weights are normalized; data coverage is reported separately.",
    "Confidence is a heuristic evidence-quality label, not a statistical probability; it considers scoring-component coverage and verified student-skill evidence.",
    "Student experience and achievement records are stored as portfolio context and are not scoring inputs in Matching v1.0.",
]


def _relationship_weight(value: str) -> float:
    return 1.0 if value == "primary" else 0.5


def _component(score: float | None, weight: float, explanation: str) -> dict:
    return {"score": round(score, 2) if score is not None else None, "weight": weight, "available": score is not None, "explanation": explanation}


def _interest_score(interests, mappings) -> tuple[float | None, list[str]]:
    if not interests or not mappings:
        return None, []
    denominator = sum(max(1, int(item.priority)) for item in interests)
    if denominator <= 0:
        return None, []
    numerator = 0.0
    reasons: list[str] = []
    for interest in interests:
        keys = {interest.domain_key.lower()}
        best_weight = 0.0
        best_term = None
        for mapping in mappings:
            if mapping.source_term.lower() in keys or mapping.target_key.lower() in keys:
                candidate = _relationship_weight(mapping.relationship_type)
                if candidate > best_weight:
                    best_weight = candidate
                    best_term = mapping.source_term
        numerator += max(1, int(interest.priority)) * best_weight
        if best_term:
            reasons.append(f"Interest '{interest.domain_key}' aligns with competition domain '{best_term}'.")
    return numerator / denominator * 100.0, reasons


def _skill_score(student_skills, mappings):
    if not student_skills or not mappings:
        return None, [], []
    # De-duplicate source aliases pointing to the same canonical skill; retain the strongest relationship.
    target_weights: dict[str, float] = {}
    mapping_relationship: dict[str, str] = {}
    for mapping in mappings:
        skill_id = mapping.target_key
        weight = _relationship_weight(mapping.relationship_type)
        if weight > target_weights.get(skill_id, 0):
            target_weights[skill_id] = weight
            mapping_relationship[skill_id] = mapping.relationship_type
    if not target_weights:
        return None, [], []

    student_by_id = {row.skill_id: row for row in student_skills}
    numerator = 0.0
    denominator = sum(target_weights.values())
    matched: list[dict] = []
    gaps: list[dict] = []
    for skill_id, weight in target_weights.items():
        student_skill = student_by_id.get(skill_id)
        if student_skill is None:
            skill_name = skill_id.replace("_", " ").title()
            gaps.append({
                "skill_id": skill_id,
                "skill_name": skill_name,
                "relationship_type": mapping_relationship[skill_id],
                "self_assessed_level": None,
                "verified_evidence_count": 0,
            })
            continue
        level = int(student_skill.self_assessed_level)
        numerator += weight * (level / 5.0)
        skill = student_skill.skill
        verified_count = sum(1 for evidence in student_skill.evidence if evidence.review_status == "verified")
        matched.append({
            "skill_id": skill_id,
            "skill_name": skill.name_en if skill else skill_id,
            "relationship_type": mapping_relationship[skill_id],
            "self_assessed_level": level,
            "verified_evidence_count": verified_count,
        })
    return numerator / denominator * 100.0, matched, gaps


def _preference_score(preferences, competition: Competition) -> tuple[float | None, list[str]]:
    if preferences is None:
        return None, []
    observations: list[float] = []
    reasons: list[str] = []
    team_size = preferences.preferred_team_size
    if team_size is not None and (competition.team_size_min is not None or competition.team_size_max is not None):
        lower = competition.team_size_min if competition.team_size_min is not None else team_size
        upper = competition.team_size_max if competition.team_size_max is not None else team_size
        if lower <= team_size <= upper:
            team_score = 100.0
            reasons.append("Preferred team size fits the recorded competition team-size range.")
        else:
            distance = lower - team_size if team_size < lower else team_size - upper
            team_score = max(0.0, 100.0 - 25.0 * distance)
            reasons.append("Preferred team size differs from the recorded competition team-size range.")
        observations.append(team_score)

    challenge = preferences.challenge_preference
    if challenge and challenge != "open" and competition.difficulty_is_official and competition.difficulty_level is not None:
        level = int(competition.difficulty_level)
        ranges = {"beginner": (1, 2), "intermediate": (2, 3), "advanced": (4, 5)}
        lower, upper = ranges[challenge]
        score = 100.0 if lower <= level <= upper else 50.0
        observations.append(score)
        reasons.append("Challenge preference was compared with an officially designated competition difficulty.")
    if not observations:
        return None, []
    return sum(observations) / len(observations), reasons


def _build_recommendation(competition, approved_mappings, profile) -> dict:
    mappings = approved_mappings.get(competition.competition_id, [])
    domain_mappings = [m for m in mappings if m.source_type == "domain" and m.target_type == "skill_category"]
    skill_mappings = [m for m in mappings if m.source_type == "skill_tag" and m.target_type == "skill"]

    skill_score, matched_skills, skill_gaps = _skill_score(profile.skills, skill_mappings)
    interest_score, interest_reasons = _interest_score(profile.interests, domain_mappings)
    preference_score, preference_reasons = _preference_score(profile.preferences, competition)

    component_scores = {
        "skill_alignment": skill_score,
        "interest_alignment": interest_score,
        "preference_fit": preference_score,
    }
    available_weight = sum(WEIGHTS[key] for key, value in component_scores.items() if value is not None)
    if available_weight > 0:
        final_score = sum(WEIGHTS[key] * value for key, value in component_scores.items() if value is not None) / available_weight
    else:
        final_score = None
    coverage = available_weight * 100.0
    # Evidence coverage is distinct from scoring-component coverage. A complete
    # score can still be based entirely on self-assessed skills.
    evidence_coverage = (
        sum(1 for item in matched_skills if item["verified_evidence_count"] > 0) / len(matched_skills) * 100.0
        if matched_skills else None
    )
    if coverage < 50 or final_score is None:
        confidence = "low"
    elif coverage >= 80 and evidence_coverage is not None and evidence_coverage >= 70:
        confidence = "high"
    else:
        confidence = "medium"

    if evidence_coverage is None:
        confidence_note = "No matched student skills were available to evaluate evidence provenance."
    elif evidence_coverage == 0:
        confidence_note = "Matched skills have no verified evidence; the skill signal currently relies on self-assessment."
    elif evidence_coverage < 70:
        confidence_note = "Some matched skills have verified evidence, but evidence coverage is incomplete."
    else:
        confidence_note = "Most matched skills have verified evidence; this remains a heuristic relevance score, not a prediction."
    if coverage < 80:
        confidence_note += " One or more scoring components are unavailable."

    reasons = []
    if skill_score is not None:
        reasons.append(f"Skill alignment is {skill_score:.1f}/100 based on approved skill-tag mappings and self-assessed levels.")
    if interest_score is not None:
        reasons.extend(interest_reasons)
    if preference_score is not None:
        reasons.extend(preference_reasons)
    if not reasons:
        reasons.append("Not enough approved mappings and profile data are available to calculate a meaningful match score.")

    eligibility_note = (
        "Eligibility information is stored as unstructured competition text; confirm the current season's rules with the organizer."
        if competition.eligibility_summary
        else "No structured eligibility constraints are available in the database; confirm organizer rules before applying."
    )
    limitations = [
        "This score measures profile-to-competition relevance only; it does not estimate acceptance, advancement, or winning probability.",
        "A related skill gap is not an official competition requirement.",
        "Eligibility has not been verified against age, student status, nationality, or season-specific rules.",
        "Student experience and achievement records are not included in the Matching v1.0 score.",
    ]
    if skill_score is not None and any(item["verified_evidence_count"] == 0 for item in matched_skills):
        limitations.append("Some matched skills are based only on self-assessment and have no verified evidence.")

    return {
        "competition_slug": competition.slug,
        "competition_name": competition.name,
        "official_url": competition.official_url,
        "match_score": round(final_score, 2) if final_score is not None else None,
        "score_status": "scored" if final_score is not None else "insufficient_data",
        "data_coverage_percent": round(coverage, 2),
        "evidence_coverage_percent": round(evidence_coverage, 2) if evidence_coverage is not None else None,
        "confidence_level": confidence,
        "confidence_note": confidence_note,
        "eligibility_status": "needs_confirmation",
        "eligibility_note": eligibility_note,
        "skill_alignment": _component(skill_score, WEIGHTS["skill_alignment"], "Approved skill-tag links only; self-assessed proficiency is normalized from 1–5."),
        "interest_alignment": _component(interest_score, WEIGHTS["interest_alignment"], "Approved domain-to-category links only; student interest priority is used as a relevance weight."),
        "preference_fit": _component(preference_score, WEIGHTS["preference_fit"], "Only comparable structured preferences are scored; unofficial difficulty labels are ignored."),
        "matched_skills": matched_skills,
        "related_skill_gaps": skill_gaps,
        "explanation": reasons,
        "limitations": limitations,
    }


def get_recommendations(db: Session, user_id: UUID, limit: int = 50) -> dict:
    profile = db.scalar(
        select(StudentProfile)
        .where(StudentProfile.user_id == user_id)
        .options(
            selectinload(StudentProfile.interests),
            selectinload(StudentProfile.preferences),
            selectinload(StudentProfile.skills).selectinload(StudentSkill.skill),
            selectinload(StudentProfile.skills).selectinload(StudentSkill.evidence),
        )
    )
    if profile is None:
        return {"profile_user_id": str(user_id), "recommendations": [], "total_competitions_considered": 0}

    competitions = list(db.scalars(select(Competition).order_by(Competition.name)).all())
    mappings = list(db.scalars(
        select(CompetitionTaxonomyMapping).where(CompetitionTaxonomyMapping.review_status == "approved")
    ).all())
    grouped: dict[str, list] = defaultdict(list)
    for mapping in mappings:
        grouped[mapping.competition_id].append(mapping)

    results = [_build_recommendation(comp, grouped, profile) for comp in competitions]
    results.sort(key=lambda row: (
        row["match_score"] is None,
        -(row["match_score"] or 0),
        -row["data_coverage_percent"],
        row["competition_name"].lower(),
    ))
    return {
        "profile_user_id": str(user_id),
        "total_competitions_considered": len(competitions),
        "recommendations": results[:limit],
    }
