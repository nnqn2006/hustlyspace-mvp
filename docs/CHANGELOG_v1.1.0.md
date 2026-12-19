# Hustlyspace v1.1.0 – Frontend Matching Integration

## Included
- Live matching recommendations widget on the Home screen.
- Development API client using `VITE_API_BASE_URL` and `VITE_DEV_USER_ID`.
- Recommendation score, component coverage, evidence coverage, confidence note, eligibility caveat, matched skills, related gaps, explanations and limitations.
- Confidence-quality correction in Matching Engine: complete score inputs alone no longer imply high confidence.

## Validation
- Backend unit test expectation updated to verify 100% scoring-component coverage with 0% verified-evidence coverage yields `medium` confidence.
- Frontend build should be verified on the user's Windows machine after `npm install` because `node_modules` is not included in the patch.

## Explicit limitations
- Profile wizard and profile editor still use browser local storage; they are not yet synchronized bidirectionally with Student Profile API.
- Preparation-plan tasks remain prototype/local storage and are not persisted by backend.
- Dev header authentication is local-only and must not be deployed.
