# Hustlyspace — UX Improvement Decisions & Differentiation (v0.3.3)

## Confirmed UX decisions

| Area | Decision | Rationale |
|---|---|---|
| Sign up | First-time students complete the 3-step profile wizard. | Collect enough context to support personalized discovery. |
| Sign in | Returning students go directly to Home. Profile completion is optional and can be done later from the avatar menu. | Do not block access to the platform because a profile is incomplete. |
| Profile | Extend the current Hustlyspace profile rather than introducing a separate workspace. | Preserve familiar student profile, project and competition history surfaces. |
| Competition cards | The whole card opens Competition Detail. Bookmark remains an independent control. | Reduce friction and make the card's primary action obvious. |
| Preparation checklist | Save task status immediately and show progress under Your Activities. | Give students a reliable place to resume preparation. |

## What the expanded profile captures

- Public introduction: name, tagline, bio, avatar and cover image URLs, selected Hustly tribe, public-profile visibility.
- Academic details: university, major, domain, academic year and province/city.
- Portfolio links: CV, Instagram, Facebook, LinkedIn and portfolio/GitHub.
- Skill profile: up to five selected skills, proficiency, evidence type and optional proof URL.
- Competition intent: competition experience, interest areas, goals, availability, preferred format and challenge preference.
- Evidence of experience: project records and competition records/results.
- Birthday and gender are optional. They are explicitly excluded from competition-fit scoring.

The prototype accepts image/CV links, not real file uploads. Real uploads require authenticated storage, validation, file-size limits and access control.

## Where preparation checklist data lives

### Current prototype

The application writes the following keys to browser `localStorage`:

| Key | Contents | Survives page refresh? | Syncs across devices? |
|---|---|---:|---:|
| `hustlyspace.profile` | Student profile | Yes | No |
| `hustlyspace.savedCompetitions` | Saved competition IDs | Yes | No |
| `hustlyspace.preparingCompetitions` | Competition IDs with a preparation plan | Yes | No |
| `hustlyspace.preparationProgress` | Completed task indexes grouped by competition ID | Yes | No |

This is suitable for a local demo only. It is not a substitute for authenticated, server-side persistence. Clearing browser data will remove it.

### Recommended production model

- `student_profile`: `user_id`, `tagline`, `bio`, `university_id`, `major`, `academic_year`, `location`, `domain`, `availability`, `preferences`, `visibility`.
- `user_skill`: `id`, `user_id`, `skill_id`, `proficiency_level`, `evidence_type`, `evidence_url`, `verification_status`, `updated_at`.
- `saved_competition`: `user_id`, `competition_id`, `saved_at`, `interest_status`.
- `preparation_plan`: `id`, `user_id`, `competition_id`, `generated_at`, `plan_version`, `status`, `deadline_snapshot`, `weekly_hours_snapshot`.
- `preparation_task`: `id`, `plan_id`, `rubric_criterion_id`, `title`, `description`, `due_at`, `status`, `completed_at`, `resource_url`, `sort_order`.
- `competition_outcome`: `id`, `user_id`, `competition_id`, `round_reached`, `result`, `feedback`, `recorded_at`, `evidence_url`.

Every plan and task must be scoped to the authenticated `user_id`. Persist task completion immediately, make plan updates idempotent, and retain plan versions when a student regenerates a plan so history is not silently overwritten.

## Differentiation ideas — prioritised

### 1. Skill Evidence Passport — strongest near-term differentiator

A profile should not only state “I know Python” or “I can pitch.” It should show the evidence: a project, a competition deliverable, a certificate, a portfolio artifact or an explicitly self-assessed claim. Keep the evidence state transparent: `Self-assessed`, `Demonstrated`, `Peer-endorsed` or `Verified`. Only use `Verified` when an actual verification process exists.

**Why it matters:** recommendation quality improves when skills are evidence-backed. It also gives students a concrete action: build evidence for a missing skill rather than merely selecting another tag.

### 2. Team Complementarity Match — next iteration

Extend the existing Team Pool. Instead of recommending only students with similar interests, identify the role/skill gaps in a team and explain how a candidate complements current members. Example: “The team already has two developers; your research and pitching experience fills two open needs.” Show the explanation, not just a score.

### 3. Adaptive Preparation Roadmap — next iteration

Recalculate task priority when the deadline, weekly availability, skill assessment or task completion changes. Tie every task to a rubric criterion and estimate effort. This is more useful than a static 14-day checklist.

### 4. Competition Outcome Reflection — later iteration

After the event, invite students to record the round reached, result, feedback and artifacts produced. With consent, aggregate outcomes into Competition Intelligence and use them to improve the next recommendation. Do not treat an external registration click as proof of application or participation.

## Product narrative to communicate

The distinctive loop is **Evidence → Opportunity Fit → Skill Gap → Preparation → Outcome → Stronger Evidence**. Hustlyspace can become more than a competition listing board: it helps students make informed choices, prove what they can do, prepare against real evaluation criteria and carry learning into the next opportunity.

For the MVP, lead with the Skill Evidence Passport and persistent preparation tracker. Keep Team Complementarity and adaptive roadmap in the next iteration, and outcome reflection for the later data flywheel.
