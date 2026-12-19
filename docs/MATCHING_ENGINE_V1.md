# Matching Engine v1.0 — scoring specification

## Scope

The engine is a deterministic, explainable baseline for ranking competitions by relevance to a student profile. It does not estimate acceptance probability, advancement, or winning probability.

## Components and weights

| Component | Weight | Source |
|---|---:|---|
| Skill alignment | 45% | Student self-assessed skills × approved competition skill-tag mappings |
| Interest alignment | 35% | Student interest priorities × approved competition domain-to-category mappings |
| Preference fit | 20% | Structured comparable preferences such as preferred team size and officially labelled difficulty |

If one or more components are unavailable, their weights are excluded and available weights are normalized:

`MatchScore = sum(weight_i * score_i) / sum(available weight_i)`

`data_coverage_percent = 100 * sum(available component weights)`

The confidence label is a heuristic derived from coverage: high >= 80%, medium >= 50%, otherwise low. It is not statistically calibrated.

## Component calculations

### Skill alignment

- Use only approved `skill_tag -> skill` mappings.
- Primary mapping weight = 1.0; supporting mapping weight = 0.5.
- Duplicate aliases targeting the same canonical skill are deduplicated using the strongest relationship.
- A mapped skill present in the student's profile contributes `self_assessed_level / 5 * 100` times its mapping weight.
- A mapped skill absent from the profile contributes zero and is returned as a `related_skill_gap`.
- A gap is not an official competition requirement. Verified evidence is reported separately and does not inflate self-assessed proficiency.

### Interest alignment

- Use only approved `domain -> skill_category` mappings.
- An interest matches when its `domain_key` exactly matches a mapping's source term or target category key.
- Primary relationship weight = 1.0; supporting = 0.5.
- Each student's interest priority weights its contribution. The strongest relationship is used per interest to prevent double counting.

### Preference fit

- Preferred team size is compared with recorded competition team-size bounds: 100 when inside the range; outside, score decreases by 25 points per person of distance, floored at zero.
- Challenge preference is compared only when `difficulty_is_official=true`: beginner levels 1–2, intermediate 2–3, advanced 4–5. Within range = 100; outside = 50.
- Unavailable comparisons are omitted. Competition types, workload, and goals are not scored until equivalent competition metadata exists.

## Eligibility

The engine always reports `needs_confirmation` in v1. Current eligibility data is mostly free text and may not capture all season-specific restrictions. Confirm age, education, geography, team composition, and other rules with the organizer before applying.

## Approved mapping semantics

An approved mapping is an internal editorial relevance association based on competition seed metadata. It is not an official organizer skill requirement, eligibility condition, rubric mapping, or score weight. Rubric criteria remain a separate evidence stream and require independently approved rubric-to-skill mappings.
