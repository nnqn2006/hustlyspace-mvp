# Changelog

## v0.3.0 – Integrated Hustlyspace student journey

- Removed standalone Compass tab and separate Compass workspace.
- Added public Hustlyspace landing page.
- Added demo Sign Up / Log In flow.
- Added 3-step student profile completion wizard.
- Rebuilt Home discovery around the existing Hustlyspace layout.
- Integrated profile-alignment hints and experience filters into Home.
- Enhanced competition detail with profile fit, historical insights and evaluation rubric.
- Added automatic save → readiness analysis → preparation plan flow.
- Preserved Projects, Your Activities, Profile, external organizer registration and Team Pool as Hustlyspace workflows.
- Added product journey and screen map documentation.


## v0.3.1 — hotfix
- Removed unused Lucide icon imports that could fail module resolution with the pinned 0.468.x dependency.
- Added a visible React error-boundary fallback with a reload action.

## v0.3.2 — Home render hotfix
- Fixed the missing shared `Pill` component that caused a render exception immediately after profile setup when Home rendered competition cards.
- Added the runtime error message to the fallback screen to make future render failures diagnosable.
- Persisted completed student profiles in browser local storage so a later reload does not require profile setup again.

## v0.3.3 — Student journey and profile enhancement

- Sign-in bypasses the profile wizard and opens Home; sign-up retains first-time profile setup.
- Entire competition cards open Competition Detail, while bookmark clicks remain independent.
- Expanded Profile editor to reflect the current Hustlyspace profile surface and competition-readiness attributes.
- Added Skill Evidence Passport fields: proficiency, evidence type and optional proof link.
- Persisted saved competitions, active preparation plans and checklist completion to browser localStorage.
- Added plan progress in Your Activities and explicit storage-scope messaging.
- Updated product journey documentation with production storage entities and feature differentiation roadmap.
