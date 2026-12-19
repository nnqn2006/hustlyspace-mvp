# Competition Taxonomy Mapping v1.0

## Mapping layers

| Source field | Mapping target | Intended use | Must not be interpreted as |
|---|---|---|---|
| Competition domain | Skill category | Broad interest/domain relevance | A specific skill requirement |
| Competition skill tag | Canonical skill | Candidate skill relevance | An official rubric criterion |
| Edition rubric criterion | Canonical skill via `rubric_skill_mappings` | Evaluated-skill evidence after human approval | A target proficiency level unless separately set and evidenced |

## Why two crosswalks exist

A domain such as `finance` or `logistics` describes the subject area of a competition. A skill tag such as `financial_modeling` or `presentation` describes a capability associated with it. A category is broad; a canonical skill is more specific. Mapping a domain directly to a skill would create false precision, while mapping a skill tag only to a category would discard useful detail.

## Status policy

- `pending_review`: candidate only; excluded from relevance scoring.
- `approved`: human-reviewed; may become a relevance signal within the stated scope.
- `rejected`: retained for audit; excluded from matching.

Approval of a competition-level skill tag still does not turn it into an official organizer requirement. Official requirement status needs direct evidence from a specific edition's organizer rules or rubric. The current patch writes `is_official_requirement=false` for every proposal.

## Relationship policy

- `primary`: closer semantic alignment.
- `supporting`: adjacent or partial relationship; if later used in scoring, it must receive a lower contribution than a primary link.

The relationship label is itself a proposal and must be reviewed. It is not a numeric weight.

## Current taxonomy gaps identified

The current taxonomy has no directly equivalent canonical skills for some competition tags, including e-commerce, product design, engineering, ethics, design thinking and traction. These tags are preserved in `unmapped_source_terms.csv`; they should not be forced into unrelated skills just to maximize coverage.

## Data provenance limits

The proposals were derived from `competitions_seed.json` values (`domains` and `skill_tags`) and mapped against `skill_taxonomy_seed.json`. They are editorial seed metadata, not direct proof from organizers. Edition-level source links and rubric records remain separate. The API returns source references and rationales so reviewers can trace each proposal.

## Matching policy

1. Pending and rejected mappings never affect matching.
2. Approved domain mappings can contribute to broad interest relevance only.
3. Approved skill-tag mappings can contribute to skill relevance only as general competition metadata signals.
4. Official evaluated-skill scoring must rely on separately approved `rubric_skill_mappings` linked to the relevant edition.
5. A mapping is never an eligibility rule. Eligibility must be derived from season-specific organizer rules and student data.
