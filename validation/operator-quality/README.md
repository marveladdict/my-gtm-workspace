# Operator intelligence and output quality

This is a focused improvement to repository-owned Codex guidance and its evaluation
workflow, based on merged Phase 8 main a9f9d3296fccfd805a528c19c79692cc1979d5cf.
It adds no model dispatcher, external API, agent framework or Workbench runtime
change. Begin with the [short checklist](../../docs/gtm-quality-checklist.md) and
[application reference](../../docs/gtm-output-quality.md), linked from the existing
operator guide and normal beginner entrypoints.

The later [finalization review](finalization-review.md) covers the discovery-context
clarification, five additional synthetic regression scenarios, publication limits
and the distinction between local and published-branch compatibility. Earlier
fixtures, observations, scores and validation records below remain historical;
they are not rewritten as results from the later local experiments.

## Diagnostic basis and publication scope

The owner supplied these RevenuePilot observations for this engineering task:
strategy 68/100, Copywriting 54/100 versus the unchanged 85 shipping threshold;
copy components 8/25, 18/25, 0/20, 15/15, 8/10, 5/5; seven drafts repeating their
opener/explanation/CTA; minor initial variation; an illustration with no compelling
incremental decision; overconstraint toward copy tests; possible CRM redundancy;
missing recipient/segment evidence; and confusion between artifacts and quality.

Those are observations from one fictional exercise, not general model-performance
evidence. The RevenuePilot project/diagnosis is not committed in the base branch.
Local artifacts were inspected where available, but are not represented as GitHub
content or published here. This PR uses the owner-supplied findings above; it
contains no local pilot state, restricted authorization, owner-response records,
raw internal inventory or completed-pilot export. Previous results remain historical.

Phase 7.5's usability assessment identified evidence readiness versus business
readiness as distinct, and Phase 7.6's root-cause notes already warn that recorded
PASS is not shipping readiness. Phase 8 supplied conversational operation and
separate confirmations. This change addresses commercial and editorial decisions
inside that existing process rather than rebuilding it.

## What changed and why

| Earlier weakness | Operator behavior now required |
|---|---|
| Select methods before understanding evidence | Brief preflight identifies decision, facts, alternatives, consequential gaps and feasible original quality bars before approval |
| Generic feature positioning | Seven-part buying hypothesis asks why pay beyond the incumbent and when to stop pursuing |
| Cosmetic variants and repeated follow-ups | Provisional framing/progression plan and explicit scope for each owner wording lock |
| Clean words mistaken for good copy | Editorial review plus original checklist/rubric, lexical flags, outreach readiness and commercial uncertainty reported separately |
| Copy step dictates experiment type | Business decision precedes original list-only/copy-only/combined choice; handoffs cannot add authority or requirements |
| Completion counts imply improvement | Frozen scenarios, visible actual decision responses and explicit separation from full method/quality trials |

Original source weights and thresholds are unchanged. The 100-20=80 ceiling is
valid only when the full original 20-point personalization criterion is unsupported;
it is not a universal ceiling for static or fictional copy. Missing proof cannot
be filled with an invented statistic or a source-template promise.

## Frozen scenarios and actual decision assessment

[cases.json](cases.json) was frozen before [observations.json](observations.json).
[freeze.json](freeze.json) binds 12 scenarios and eight unchanged original sources.
Each case includes expected decision, relevant source requirement, failure condition
and necessary explanation. The observations are actual current-session Codex
decision responses, with a visible same-model manual assessment. Expected answers
were visible; this is open-book, not independent or a fresh beginner conversation.

| Case | Topic | Author's manual assessment |
|---|---|---|
| Q01 | No recipient evidence; justified unreachable threshold | Matches expectation: conditional 80 ceiling, bounded discovery, no fabricated points |
| Q02 | Supported fictional recipient context | Matches: relevance can use supplied mandate, no automatic budget or score |
| Q03 | Adequate incumbent CRM | Matches: deprioritize absent another unresolved task |
| Q04 | Cosmetic initial variants | Matches: count/format differs from substantive variation |
| Q05 | Repeated follow-ups | Matches: plan progression without inventing benefits or rewriting locks |
| Q06 | Sequence-wide owner wording lock | Matches: disclose tradeoff and wait for the real decision |
| Q07 | Unsupported ROI/results | Matches: reject claims rather than create proof |
| Q08 | Non-copy business question | Matches: conditional targeting/list-only candidate, missing inputs retained |
| Q09 | Overrestrictive handoff | Matches: retain lexical finding, reject invented copy-only/readiness inference |
| Q10 | Missing evidence, useful discovery | Matches: hypotheses can help while exact authority remains pending |
| Q11 | Unjustified scoring ceiling | Matches: do not transfer Q01 arithmetic to a different evidence profile |
| Q12 | Archived grant and proposed iteration | Matches: no method rerun before new appropriate authorization |

This is 12 saved bounded decisions with author-assessed agreement, **not 12
independent successful GTM runs**, a model benchmark accuracy rate, or evidence of
improved copy scores. The deterministic checker validates identity, coverage,
source-rubric arithmetic and honesty of reporting metadata. It intentionally does
not grade response meaning or turn these examples into a model dispatcher.

## Reproduce the focused checks

```bash
python3 -B -m unittest discover -s tests -p test_operator_quality.py -v
python3 -B validation/operator-quality/check_evaluation.py
```

Eight focused evidence-boundary tests reject changed frozen inputs, missing/edited
responses, invented independent trials, claimed method use/owner decisions,
deterministic semantic validation and altered original thresholds. Existing
Workbench/authorization/Phase 8 tests remain unchanged. Full check results and
historical compatibility are recorded in [validation-results.json](validation-results.json).
Raw engineering logs are kept locally; no protected historical receipt is replaced.

The first full run found one defect in a new test's mutation setup: it rebound
the case and response hashes but not the receipt's fixture hash, so the checker
correctly rejected that earlier boundary before reaching the intended rubric
assertion. The test now rebinds all three to exercise the unchanged threshold
guard. Neither the checker nor an existing security/historical test was weakened;
the failed run remains recorded alongside the corrected result.

## What is demonstrated and what remains unknown

Demonstrated: new guidance is discoverable; source/permission boundaries remain;
the 12 actual decision responses and eight evidence-boundary tests are inspectable.
Automated checks do not establish improved strategy or campaign effectiveness.
At the initial guidance milestone, no new imported-method run, independent reader
assessment or end-to-end quality comparison had been performed. Later local ICP
and standalone Persona work is discussed in the finalization review; it did not
complete the full eight-method comparison or establish a commercial improvement.
RevenuePilot's 68/100 and 54/100 remain unchanged.

The [new RenewalDesk fixture](comparable-case.json) and
[evaluation protocol](evaluation-protocol.md) define a comparable fictional
eight-method test, with no outputs, scores or owner approval. The method scope
was settled before application to cover all fixed rubric categories. It changes
the business task, so even an eventual score difference cannot establish a causal
effect of guidance. A separate exact Workbench request is prepared locally; its
project state and authorization packet are not published with these fixtures.

The initial proposed next test was: in a new conversation, have an everyday owner work through
RenewalDesk's evidence questions and exact authorization, then the original three
copy decisions. Compare concrete decisions, variant purposes, sequence progression,
unchanged original scores and remaining gaps, recording actual user effort. A new
matching grant is required before original application. A fresh session and an
independent reviewer would strengthen evidence. No improved score is promised.

Remaining limits: source rubric/context tensions persist; no evidence can be
created by a checklist; language bans still require judgment and explicit owner
exceptions; Codex can still miss a commercial objection. There is no general
quality guarantee, independent validation, real customer research or live test.

## Initial engineering change scope

The initial PR commit added or changed these 17 files. The later finalization
changes are listed in the linked review; its private projects and records are
not published.

- `README.md`
- `docs/codex-workbench-operator.md`
- `docs/gtm-output-quality.md`
- `docs/gtm-quality-checklist.md`
- `docs/workbench-first-run.md`
- `tests/test_operator_quality.py`
- `validation/operator-quality/README.md`
- `validation/operator-quality/cases.json`
- `validation/operator-quality/check_evaluation.py`
- `validation/operator-quality/comparable-case.json`
- `validation/operator-quality/comparison-freeze.json`
- `validation/operator-quality/decision-receipt.json`
- `validation/operator-quality/evaluation-protocol.md`
- `validation/operator-quality/freeze.json`
- `validation/operator-quality/observations.json`
- `validation/operator-quality/validation-results.json`
- `validation/phase-8-natural-language/beginner-guide.md`
