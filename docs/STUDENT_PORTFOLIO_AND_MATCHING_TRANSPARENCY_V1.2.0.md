# Student Portfolio & Matching Transparency — v1.2.0

## Data ownership and source of truth

The Profile screen now reads and writes the PostgreSQL Student Profile APIs. Browser LocalStorage remains for prototype navigation/state that is not part of the profile data model; it is no longer the source of truth for skills, interests, preferences, evidence, experiences or achievements on the Profile screen.

## Field-to-table map

| Profile UI section | API | PostgreSQL table(s) |
|---|---|---|
| Personal & academic | `GET/PATCH /profile` | `student_profiles` |
| Skills | `GET/POST/PATCH/DELETE /profile/skills` | `student_skills`, `skills` |
| Skill evidence | `GET/POST/DELETE /profile/evidence` | `skill_evidence` |
| Interests | `GET/PUT /profile/interests` | `student_interests` |
| Competition preferences | `GET/PUT /profile/preferences` | `student_preferences` |
| Experiences | `GET/POST/PATCH/DELETE /profile/experiences` | `student_experiences` |
| Achievements | `GET/POST/PATCH/DELETE /profile/achievements` | `student_achievements` |

## Matching input contract

Matching v1.0 uses only the following saved data as scoring inputs:

1. Skills: canonical skill IDs and self-assessed proficiency 1–5, evaluated against approved competition skill-tag mappings.
2. Interests: canonical category/domain keys and priority 1–5, evaluated against approved competition domain mappings.
3. Preferences: structured values comparable with competition metadata, such as preferred team size and official difficulty only where available.

It reports verified evidence coverage separately from scoring-component coverage. The presence of an experience record alone does not verify a skill.

## What is not scored yet

- Experience records (project, competition, internship, work, research, volunteering, leadership).
- Achievements, awards and certificates.
- Free-text profile biography and social links.
- Birthday and gender are not part of this portfolio integration or matching score.

Experience records can list up to five `skills_used` that must already exist in the student's saved canonical skill list. This relationship is for portfolio traceability. It does not increase Match Score in v1.0. This exclusion is also returned in the matching methodology notes and per-recommendation limitations.

## UI verification checklist

- Profile page says `PostgreSQL synced` after successful load.
- Profile fields reflect `GET /profile`.
- The selected skills match `GET /profile/skills`.
- Proficiency changes persist after browser refresh.
- Adding evidence creates a `pending_review` record.
- Adding experience persists to `GET /profile/experiences`.
- An experience can only reference skill IDs owned by that student.
- Achievement create/delete persists to `GET /profile/achievements`.
- Interests and preferences persist after refresh.
- The transparency section makes clear that experience/achievements are not scored by Matching v1.0.
- Home recommendations update after navigating back to Home and remounting the recommendation component.
