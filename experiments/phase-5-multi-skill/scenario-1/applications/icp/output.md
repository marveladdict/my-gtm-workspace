# ReleaseLatch — ICP application

Fictional exercise, newly authored from brief.json. Product: source-linked release approval exception review from CSV. Price: $24,000/year. No customers. Constraints: US, English, two evaluations/month, synthetic metadata. All segment filters, stacks, scores, urgency and authority below are [ASSUMPTION]. E1 is an invented diagnostic fixture, not a customer result.

## Hypotheses and ranking

Scores are subjective 1–5 estimates, not observed purchase probabilities.

| Hypothesis | Firmographics / stage | Stack hypothesis | Trigger / buyer KPI | Pain | Budget | Reach | Timing | Total |
| --- | --- | --- | --- | ---: | ---: | ---: | ---: | ---: |
| H1 release ownership transition | US vertical SaaS, 80–180 staff, growth-funded or profitable | GitHub issues + CSV approval log | release quality lead hiring; Director Engineering, approval completeness | 5 | 3 | 4 | 5 | 17 |
| H2 approval system migration | US field-service SaaS, 150–250 staff, established growth | Jira + spreadsheets | approval-workflow migration; VP Engineering, exception backlog | 4 | 4 | 3 | 4 | 15 |
| H3 first formal release review | US vertical SaaS, 80–120 staff, bootstrapped | GitHub + ad hoc documents | first release-manager appointment; Engineering Manager, release readiness | 4 | 2 | 4 | 3 | 13 |
| H4 multi-product standardization | US vertical SaaS, 180–250 staff, growth-funded | mixed issue trackers | acquisition integration; VP Engineering, cross-product signoff consistency | 4 | 4 | 2 | 2 | 12 |

## Top card 1 — H1 release ownership transition

Score 17/20: Pain 5, Budget 3, Reach 4, Timing 5. Firmographics: US vertical B2B SaaS, 80–180 employees; funding is a filter hypothesis, not required proof. Stack: GitHub issue workflow plus an exportable approval log [ASSUMPTION]. Trigger: release quality lead opening explicitly mentioning exception ownership. Buyer: Director of Engineering; KPI is complete, reconstructable approval records per release [ASSUMPTION].

Core pain: a release can ship while nobody can identify who approved its exception. The director must reconstruct decisions before a review. Feature mapping: CSV import → missing-owner exceptions → source-linked review list. Messaging angle: ownership gaps persist after the build is ready. Proof hook: a sandbox reviewer should be able to trace a deliberately missing owner back to its source row; E1 contains 5 missing-owner checks out of 12, but is only a synthetic fixture. Customer outcome unknown.

List filters [ASSUMPTION]: titles Director of Engineering / Engineering Director / Director of Release Engineering; US; 80–180 employees; vertical SaaS; growth-funded or profitable if known; approval log export available; active release-quality role mentioning ownership. Exclude firms demanding live write integrations or regulated certification. AsterRail Cloud is a fictional candidate under E2, pending all budget/security checks.

## Top card 2 — H2 approval system migration

Score 15/20: Pain 4, Budget 4, Reach 3, Timing 4. Firmographics: US field-service SaaS, 150–250 employees, established growth [ASSUMPTION]. Stack: Jira plus legacy spreadsheets [ASSUMPTION]. Trigger: an announced approval migration. Buyer: VP Engineering, accountable for exception backlog and signoff continuity [ASSUMPTION].

Core pain: migration loses approval context across old and new processes. Feature mapping: imported CSVs preserve a review trail without changing the source system. Angle: a migrated workflow still needs an owner for every exception. Proof hook: compare source-row traceability before/after a sandbox import; no measured improvement exists. CinderMap is a fictional candidate under E4, not proof of need.

List filters [ASSUMPTION]: VP Engineering / VP Software Engineering; US field-service SaaS; 150–250 employees; migration announcement; exportable issue data; named migration owner. Funding and budget unknown until qualified. Exclude teams requiring automated write-back or source-code ingestion.

## Narrowing and qualification

H1 is the initial focus; H2 is a separate reserve cohort. Require product fit, US bounds, role-specific trigger and a person who owns exception review. Unknown trigger or export feasibility → hold for clarification, not an invented fit. No purchased lists or contacts were retrieved.

The source's 500–5,000-contact specificity test cannot be verified offline. The bounds are narrow enough to form a search hypothesis; actual contact counts and TAM remain unknown. Do not claim the example accounts establish market size. If an authorized future count is tiny, expand adjacent verticals before size; if excessive, require an explicit ownership trigger. Budget authority, tools and pain intensity remain unvalidated.
