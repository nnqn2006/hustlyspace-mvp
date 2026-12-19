# Hustlyspace Enhanced – Product Journey & Screen Map

Version: 0.3  
Product direction: **Enhance**  
Primary user: **Student**  
Product boundary: The three intelligence/readiness capabilities are integrated into Hustlyspace's existing student journey. They are not a standalone Compass product.

## 1. Confirmed UX decisions

| Decision | Confirmed approach | UX implication |
|---|---|---|
| Navigation | Integrated | No standalone Compass tab or separate workspace. |
| Student profile | Wizard | After sign-up / first login, guide the student through a three-step profile completion flow. |
| Preparation | Automatic proposal | When a student chooses to save/express interest in a competition through the detail page, save it and immediately generate/show readiness analysis and a preparation plan. |

## 2. End-to-end student journey

```mermaid
flowchart TD
  A[Public Landing Page] --> B[Sign Up / Log In]
  B --> C{Profile complete?}
  C -->|No| D[Student Profile Wizard]
  C -->|Yes| E[Home / Competition Discovery]
  D --> E
  E --> F[Search, Filters and Recommendations]
  F --> G[Competition Detail]
  G --> H[Overview + Eligibility + Profile Fit]
  G --> I[Historical Competition Intelligence]
  G --> J[Evaluation Rubric and Skill Requirements]
  H --> K[Save & Analyze My Readiness]
  I --> K
  J --> K
  K --> L[Skill Gap Analysis]
  L --> M[Personalized Preparation Plan]
  M --> N[Your Activities / Preparation Progress]
  N --> O[Find Teammates in Existing Team Pool]
  N --> P[Register on Official Organizer Website]
  P --> Q[Student may confirm application in Activities]
```

### Journey principles

- The public landing page introduces Hustlyspace as a whole: competitions, projects and teammates. It may explain the new ability to assess fit and prepare, but should not introduce Compass as a separate product.
- Authentication is shared across Hustlyspace. The demo sign-up/login screens are local-only and are not connected to a real identity service.
- The profile wizard extends the existing profile, rather than creating a second account or an independent Compass profile.
- Home remains the central competition discovery page. Search, filters, competition cards, trending opportunities and deadlines remain in the main experience.
- Competition Detail is the key point where existing competition information is enhanced by fit analysis, historical context and rubric/skill information.
- Save & Analyze My Readiness saves the selected competition and automatically routes to readiness analysis. A student may separately use Save for later if they only want to bookmark an opportunity.
- Register continues to the organizer's official registration website when a verified URL exists. A click-out is not proof that the student completed registration.
- Find Teammates continues to the existing competition Team Pool. The prototype does not replace the existing teammate matching workflow.
- Projects and Your Activities remain top-level Hustlyspace destinations.

## 3. Screen inventory

| ID | Screen | Status | Purpose | Key actions |
|---|---|---|---|---|
| S00 | Public Landing | New / reconstructed | Introduce the complete Hustlyspace value proposition | Sign up, log in, explore |
| S01 | Sign Up / Log In | Demo reconstruction | Shared account entry | Create account, log in |
| S02 | Student Profile Wizard – About You | New enhancement | Collect academic and personal context | Continue, back |
| S03 | Student Profile Wizard – Skills & Experience | New enhancement | Collect skills, proficiency, evidence type and competition experience | Add/remove skills, set level |
| S04 | Student Profile Wizard – Goals & Availability | New enhancement | Collect interests, goals, weekly availability, format and challenge preference | Complete profile |
| S05 | Home / Competition Discovery | Existing + enhanced | Central discovery experience | Search, filter, sort, open detail, save |
| S06 | Competition Detail – Overview | Existing + enhanced | Present competition facts and personalized fit | View intelligence, save, analyze readiness, find teammates, register externally |
| S07 | Competition Detail – Historical Insights | New enhancement within detail | Show prior season scale/progression with source context | Compare seasons |
| S08 | Competition Detail – Evaluation Rubric | New enhancement within detail | Show judging criteria and related skills | Review skill requirements |
| S09 | Skill Gap Analysis | New enhancement | Compare current student profile with requirements | Review gaps, update profile |
| S10 | Personalized Preparation Plan | New enhancement, paired with S09 | Turn gaps/rubric/deadline into actions | Check off tasks, continue |
| S11 | Your Activities | Existing + enhanced | Track saved competitions and preparation in progress | Reopen detail, resume plan |
| S12 | Projects | Existing workflow representation | Discover/create projects and roles | Explore projects |
| S13 | Profile | Existing + enhanced | Manage profile and Competition Profile fields | Edit and save profile |
| S14 | Competition Team Pool | Existing workflow representation | Continue teammate search for selected competition | Explore teams |

## 4. Navigation map

### Public navigation

- Hustlyspace logo
- Opportunities
- How it works
- Community
- Log in
- Sign up

### Authenticated navigation

- Home
- Projects
- Your Activities
- Profile (avatar/menu)

There is **no Compass tab**. The enhanced capabilities are placed contextually:

| Capability | In-product location |
|---|---|
| Competition Intelligence | Competition Detail – Historical Insights / Rubric |
| Personalized Competition Matching | Home filters, personalized fit on competition cards and detail |
| Skill Gap & Preparation | Automatically reached from Save & Analyze My Readiness on Competition Detail |

## 5. Module boundaries and product ownership

### 01. Competition Intelligence

- Lives inside Competition Detail.
- Extends existing title, organizer, description, deadline, eligibility, rounds, prizes and team format.
- Adds historical season information, participation/advancement definitions, evaluation rubric, skill mapping and source provenance.
- Missing historical data must display “Not disclosed” / “Data unavailable”.
- Historical sample statistics must be explicitly labelled as mock data. Never infer or invent historical figures.

### 02. Personalized Competition Matching

- Lives in Home discovery and Competition Detail.
- Reuses current Hustlyspace profile fields: university, major/domain, skills, projects and competition history where available.
- Adds skill proficiency/evidence, interests, experience, goals, availability and challenge preference through the profile wizard.
- Uses eligibility as a gate/status, not something that can be compensated by a high match score.
- Explanations show which profile attributes and competition requirements influenced the recommendation.
- A match score is a profile-alignment heuristic, not a probability of admission or winning.

### 03. AI Skill Gap & Preparation Plan

- Begins when the student saves/expresses interest in a competition and chooses the readiness flow.
- Compares student skills with competition rubric/requirements.
- Separates self-assessed, demonstrated and unknown skills.
- Produces Strong / Developing / Priority Gap / Not Assessed states.
- Prioritizes skills based on rubric importance, current gap, time remaining and weekly availability.
- Generates preparation tasks, resources and a timeline that can be tracked in Your Activities.
- In this prototype, the generation is deterministic/mock logic; no live AI API is connected.

## 6. Screen-level specifications

### S00 – Public Landing

- Purpose: communicate the full Hustlyspace value proposition before authentication.
- Content: hero, competition discovery, teammate connection, competition-fit/preparation value, how-it-works journey, CTA.
- Actions: Sign up → S01; Log in → S01.
- Not in scope: separate Compass branding/navigation.

### S01 – Sign Up / Log In

- Purpose: enter the same Hustlyspace account experience.
- Demo fields: name (signup only), email, password.
- Action: sign-up → S02; login → S05 directly, regardless of local profile completeness; profile editing remains available from the avatar menu.
- Limitation: local demo only; no real auth provider.

### S02–S04 – Student Profile Wizard

- S02 About You: name, university, major/domain, academic year, location.
- S03 Skills & Experience: skills (up to 5 in the profile wizard and profile editor), proficiency level, evidence type, prior competition experience.
- S04 Goals & Availability: interest areas, goals, available hours/week, preferred format, challenge preference.
- Actions: previous/continue, complete → S05.
- Existing profile values should be reused in a production implementation rather than re-entered.

### S05 – Home / Competition Discovery

- Preserves the Hustlyspace discovery structure: search, status/type/category filters, competition cards, trending items, upcoming deadlines, profile strength.
- Adds experience-level filtering and profile-alignment hints.
- Clicking anywhere on a competition card opens S06; the bookmark control is a separate action and does not open the detail page.

### S06–S08 – Competition Detail

- S06 Overview: banner/title, organizer, description, deadline, location, team format, eligibility, profile fit, skills.
- S07 Historical Insights: season comparison, registered/valid/advanced/finalist counts where available, source and data status.
- S08 Rubric: criteria, weights and mapped skills.
- Actions: Save & Analyze My Readiness → S09/S10; Save for later → S11; Find Teammates → S14; Register → official external URL when verified.

### S09–S10 – Readiness and Preparation

- S09: current skill state, required level, gap status, priority and assessment caveat.
- S10: 7–14 day plan, tasks, learning resources/practice suggestions, completion state.
- Actions: toggle tasks; update profile; find teammates; external registration.
- In the current prototype these are shown together as one readiness page to keep the demo flow concise.

### S11 – Your Activities

- Sections: saved/interested competitions; preparation in progress; future registration status.
- Only mark Applied/Registered when confirmed by the user or a valid integration; an outbound click is not confirmation.

### S12 – Projects

- Preserve as an existing Hustlyspace workflow. Do not merge project recruitment with competition team matching.

### S13 – Profile

- Preserve the current Hustlyspace-style public profile: tagline, bio, avatar/cover, tribe, social links, projects, competitions, birthday/gender/province, university and CV.
- Extend the profile with domain, academic year, competition experience, goals, interests, availability and challenge preference.
- Allow up to five selected skills in the edit profile, each with proficiency, evidence type and an optional proof URL. Sensitive personal fields are optional and are not inputs to fit scoring.
- Display profile completeness and a public-profile visibility toggle.

### S14 – Competition Team Pool

- Preserve existing Hustlyspace Team Pool concept: teams, required roles/skills, rounds, announcements and discussion.
- Do not rebuild a separate teammate network within the MVP.

## 7. Preparation plan persistence

### Prototype behavior

The current browser prototype persists the following in `localStorage`:

- `hustlyspace.savedCompetitions`: saved competition IDs.
- `hustlyspace.preparingCompetitions`: competitions with an active preparation plan.
- `hustlyspace.preparationProgress`: checked task indexes grouped by competition ID.
- `hustlyspace.profile`: the profile record.

This survives a refresh in the same browser/device, but it is not a secure account database and does not sync across devices.

### Production recommendation

Store the checklist under the authenticated Hustlyspace account. Suggested entities:

- `preparation_plan`: `id`, `user_id`, `competition_id`, `generated_at`, `plan_version`, `status`, `deadline_snapshot`, `weekly_hours_snapshot`.
- `preparation_task`: `id`, `plan_id`, `rubric_criterion_id`, `title`, `description`, `due_at`, `status`, `completed_at`, `resource_url`, `sort_order`.
- `saved_competition`: `user_id`, `competition_id`, `saved_at`, `interest_status`.

Use a unique active-plan constraint on `(user_id, competition_id)` or retain version history deliberately. A task update should be saved immediately, then reflected in the plan progress and Your Activities.

## 8. Differentiation opportunities

### MVP differentiator: Skill Evidence Passport

Move beyond a self-declared skill list. For each skill, record proficiency, evidence type and an optional link to a project, certificate, competition deliverable or portfolio item. Clearly label evidence as self-assessed, demonstrated or verified; do not call a skill verified without an actual verification process. This makes profile matching more trustworthy and helps a student understand what evidence to build next.

### Next iteration: Team Complementarity Match

Extend the existing Team Pool rather than replacing it. Compare the team's required roles/skills with a student's demonstrated skills and show complementary gaps (for example: a team already has developers but needs research or pitching). Explain the contribution a candidate could bring; do not rank people solely by a single score.

### Next iteration: Adaptive Preparation Plan

Recalculate the plan when the deadline changes, a task is completed, weekly availability changes or a skill is reassessed. Prioritize rubric-weighted gaps and offer realistic task durations. Each task should explain which criterion or skill it supports.

### Later: Competition Outcome Reflection

After a competition, invite students to record the round reached, result, feedback received and artifacts created. With consent and appropriate aggregation, this can enrich their evidence portfolio and improve future competition intelligence. Do not infer outcomes from clicking an external registration link.

## 9. Prototype data rules

- Use only public data or clearly marked synthetic data in the hackathon prototype.
- Do not use personal data from actual Hustlyspace users.
- Historical participation numbers, rubrics and sample team records are illustrative unless a source URL and season are attached.
- Keep source status and last-verified date alongside historical records in a production data model.
- External registration links remain unset until a verified organizer URL is supplied.

## 10. Acceptance criteria for the integrated student journey

1. A first-time visitor can understand Hustlyspace from the public landing page.
2. A student can sign up and complete the profile wizard.
3. The student lands on the existing-style Home discovery page; no separate Compass workspace appears.
4. Search, filters and competition cards work in the local prototype.
5. A selected competition detail page displays overview and personalized profile-fit context.
6. The user can inspect historical insights and rubric from within the same competition detail.
7. Clicking Save & Analyze My Readiness saves the competition and opens skill gap analysis/preparation automatically.
8. Preparation tasks can be checked, remain completed after a browser refresh on the same device, and progress is visible in Your Activities.
9. Find Teammates opens the existing-style Team Pool destination.
10. Register clearly indicates an external organizer flow and does not claim an application was completed.
11. Projects, Your Activities and Profile remain accessible from the main Hustlyspace navigation.
12. No top-level Compass product tab or separate Compass account is present.
