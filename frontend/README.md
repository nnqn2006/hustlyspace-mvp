# Hustlyspace Enhanced – Student Journey Prototype v0.3

A code-first React + Vite prototype that reconstructs a coherent Hustlyspace student journey and integrates the three enhancement layers into existing pages. **Hustly Compass is not presented as a separate product or standalone workspace.**

## UX decisions implemented

1. **Integrated navigation:** the authenticated navigation contains Home, Projects, Your Activities and Profile. There is no standalone Compass tab.
2. **Profile wizard:** after sign-up (or first login in this demo), students complete a three-step profile wizard. It reuses Hustlyspace-style academic/profile fields and adds competition experience, skills/proficiency, goals, availability and challenge preference.
3. **Automatic readiness journey:** when a student opens a competition and chooses `Save & analyze my readiness`, the competition is saved and the prototype immediately opens Skill Gap Analysis and a preparation plan. There is no separate Compass workspace and no extra “Start Preparation” hub.
4. **Existing Hustlyspace actions remain distinct:** Register redirects to the organizer's official website when a verified URL is configured; Find Teammates opens the existing Competition Team Pool concept; Projects and Your Activities remain part of the main application.

## Student journey

Public Landing → Sign Up / Log In → Student Profile Wizard → Home / Competition Discovery → Competition Detail (profile fit + competition intelligence + rubric) → Save & Analyze Readiness → Skill Gap Analysis + Preparation Plan → Your Activities / Find Teammates / Register on official organizer website.

See `docs/PRODUCT_JOURNEY_AND_SCREEN_MAP.md` for the complete journey, screen inventory, states, interactions and product boundaries.

## Included screens

- Public Landing Page
- Sign Up / Log In
- Student Profile Wizard (3 steps)
- Home / Competition Discovery
- Competition Detail with Overview, Historical Insights and Evaluation Rubric tabs
- Skill Gap Analysis + Preparation Plan
- Projects
- Your Activities
- Profile Editor
- Competition Team Pool placeholder representing the existing Hustlyspace workflow

## Run on Windows PowerShell

Extract the ZIP. Open PowerShell in the folder that directly contains `package.json` and run:

```powershell
node --version
npm --version
Test-Path .\package.json
npm install
npm run dev
```

`Test-Path` should return `True`. Open the local URL printed by Vite, normally `http://localhost:5173`.

Build check:

```powershell
npm run build
npm run preview
```

## Project structure

```text
Hustlyspace_Enhanced_Prototype_v0.3.3/
├── public/assets/hustly-rocket.png
├── src/App.jsx
├── src/main.jsx
├── src/styles.css
├── docs/PRODUCT_JOURNEY_AND_SCREEN_MAP.md
├── index.html
├── package.json
└── .gitignore
```

## Demo data and limitations

- Competition records, historical season statistics, rubric weights, team cards and preparation tasks are illustrative prototype data.
- Historical values are explicitly labelled as demo data and must be replaced with official public or organizer-provided data before any external presentation as factual information.
- Match scores are illustrative profile-alignment indicators, not admission or winning probabilities.
- Authentication is a front-end demo only; credentials are not sent to a backend.
- Profile, saved competitions and preparation progress are held in browser localStorage. They survive refreshes in the same browser/device, but are not synced to an authenticated backend or across devices.
- Official registration URLs are intentionally unset. The prototype explains that registration occurs on the organizer website and does not invent external URLs.
- Team Pool, Projects and organizer operations are UI representations, not live Hustlyspace integrations.
- No personal data from actual Hustlyspace users is used.

## GitHub workflow

```powershell
git init
git add .
git commit -m "Build integrated Hustlyspace student journey v0.3.3"
git branch -M main
```

Create a new GitHub repository and add its URL as `origin` before pushing.

## v0.3.3 journey updates

- Sign in routes directly to the authenticated Home experience, even when the local demo has no saved profile. Profile completion is optional after sign-in; use the avatar menu to edit the profile. Sign up still opens the first-time profile wizard.
- The complete competition card is clickable and opens Competition Detail. The bookmark control remains an independent action.
- Student Profile now represents the current Hustlyspace profile surface more closely: public introduction, tagline, bio, avatar/cover URLs, tribe, academic/personal fields, CV and social links, domain, up to five skills with proficiency/evidence/proof URL, preferences, projects and competition history.
- Preparation task completion, saved competitions and active preparation plans are persisted in browser localStorage. They survive refreshes in the same browser but are not synced to a backend or across devices.
- Your Activities shows each preparation plan's task completion count and progress.

### Prototype storage keys

- `hustlyspace.profile` — student profile
- `hustlyspace.savedCompetitions` — saved competition IDs
- `hustlyspace.preparingCompetitions` — competition IDs with preparation plans
- `hustlyspace.preparationProgress` — checked task indexes by competition ID

These are local prototype keys only. A production implementation should persist the same records in an authenticated backend keyed by `user_id`, not rely on browser localStorage as the system of record.
