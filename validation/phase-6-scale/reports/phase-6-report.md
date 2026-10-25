# Phase 6 report — offline scale and reliability

**Execution evidence complete for the four requested layers; overall readiness PARTIAL.** The Hub is useful for bounded offline discovery and Codex-operated fictional strategy work. It is not a contradiction-aware autonomous GTM operator,and none of the fictional commercial strategies has proven market effectiveness.

Starting/latest checked main: `b87cc27df64cf33ef54241fb3ababd16abba420c`. Working branch: `phase-6-offline-scale-validation`. User-facing date: October24,2026,America/Los_Angeles. Original158 imported skills,catalog,standing reviews,repository instructions and prior evidence remain unchanged. Only the three Hub modules receive narrow schema/graph fixes; the workflow registry adds eight archived run grants.

## Evidence by layer

| Layer | Observed outcome | Evidence |
| --- | --- | --- |
| A — discovery |120 unique requests;100 supported primaries,20 abstention/clarification cases; actual CLI responses | [fixtures](../discovery/cases.json),[raw initial](../discovery/initial-raw.json),[metrics](../discovery/initial-metrics.json) |
| B — planning |30/30 expected structural outcomes,before and after fixes; no claimed execution | [cases](../planning/cases.json),[results](../planning/post-fix-results.json) |
| C — Codex applications |8 complete fictional text workflows,4 distinct original skills,32 applications,48 skill handoffs,32 final contributions | [applications](../applications/index.json),[checks](workflow-checks.json),[quality reviews](quality-assessments.json) |
| D — failure/stress |54 security/integrity/reliability tests pass;680 warm discovery+680 warm planner calls,including500-request batches per layer | [negative results](../failures/negative-results.json),[performance](../stress/warm-results.json) |

The layers are not combined into a single success score. Discovery returned28 distinct skill references; that does not mean28 skills were executed. This phase applied only ICP Definer,Persona Definer,Offer Definer and Trigger Finder,once each per business. The older42 functional cases were revalidated,not reapplied; their38 PASS/4 PARTIAL judgments are retained.

## Discovery accuracy and limitations

| Metric | Result | Denominator |
| --- | ---: | --- |
| Primary top-one accuracy |99.0% |99/100 supported-primary requests |
| Primary top-five recall |99.0% |99/100 supported-primary requests |
| Required complement recall |100% |15/15 required occurrences |
| Appropriate abstention |75.0% |15/20 cases expecting clarification/abstention |
| Outside frozen relevance sets |6.82% |12/176 returned recommendations |
| CLI exceptions/errors |0 |120 initial requests |

All three families for missing information,ordinary ambiguity and out-of-scope requests abstained5/5. All five conflict cases failed the desired abstention behavior and produced eight recommendations. The other miss,D015,“Segment accounts for a fictional niche engineering staffing business,”returned no match; its four sibling staffing phrasings hit. Thus paraphrase reliability is uneven even in this curated set.

No ranking changes were made. Post-fix replay returned identical ranks. The frozen untouched12-case post-fix holdout hit11/11 supported primaries and abstained1/1. Its primary-only relevance labels count8/19 additional references outside the set; this42.1% figure is deliberately narrower and not comparable to the main allowed-set rate. The holdout is an untouched control for these software fixes,not an independently authored domain benchmark. The author read matcher architecture before freezing either set.

## Planning and permission behavior

The30 simulations include14 normal designs,one missing-input case,one awaiting-design case,10 clean invalid/unsupported rejections,and4 resource/scope/grant blocks. All expected selected IDs,dependency ordering,statuses and nonexecution declarations passed. Circular graphs,unknown IDs,duplicate steps/skills,unreturned selections,missing reasons,malformed requirements,forged grants and historical grant replay were exercised. Unavailable email verification stayed blocked.

Eight actual applications used newly registered grants bound to run identity,directory,objective,brief,design,source and review hashes. Each stage checked the current grant. All grants were archived after completion; the checker verifies each archived grant cannot authorize new work. Old Phase5 grants and the pre-existing standing ICP approval were preserved. Registry policy is a repository trust anchor,not a signed authorization service; untrusted input flags cannot change it.

## Actual reasoning and quality

Eight fictional businesses cover SaaS market entry,staffing,consulting,industrial technology,fintech,healthcare administration,cybersecurity and professional training. Each has three scored ICP hypotheses,two developed company cards,three scored role hypotheses,two role cards,an outcome ladder/three-level offer,channel drafts,five strategic trigger cards and a consolidated strategy. Codex read all four originals in full and authored the substantive outputs. Utilities saved and checked evidence; they did not generate GTM answers.

The48 source-to-output handoffs and32 final contributions passed hash,order,excerpt and full-upstream-snapshot checks. Numerical scoring arithmetic,24 subject lengths,8 two-sentence openers,8 short LinkedIn drafts and40 trigger cards passed targeted checks. These are structural findings,not semantic proof.

The frozen eight-dimension rubric produced28/32 for runs1,2,4 and29/32 for runs3,5,6,7,8. Each dimension has an explanation in its run's evaluation. All are **same-model assessments**,performed separately after production; there was no independent human or model reviewer. Method fidelity received3/4 because contact-list feasibility,source vendor availability and external proof remain unmeasured. Reusing four relevant methods across eight industries demonstrates bounded application,not broad method coverage.

Material findings include: a six-week recruitment scope does not guarantee filling a vacancy before commissioning;a three-entity simulation does not prove readiness for a fourth;industrial review coverage is not field detection accuracy;administrative tokens are not patient outcomes;an eight-week security engagement may not fit a ten-day response deadline;and training requires release time and seat-capacity decisions. Unknown commercial proof was never replaced with invented results.

## Batch performance

Warm sequential in-process calls on Python3.12.14,with `tracemalloc` enabled. Values below round saved measurements; p95 uses nearest rank. Total includes bookkeeping; mean request latency excludes some outer-loop work. Expected planner rejection/blocker outcomes are not software failures.

| Layer | Requests | Total seconds | Mean ms | Median ms | p95 ms | Peak traced KiB | Unexpected errors |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Discovery |10 |0.262 |26.16 |21.38 |68.96 |574.0 |0 |
| Discovery |50 |1.079 |21.55 |21.36 |23.96 |857.8 |0 |
| Discovery |120 |2.609 |21.70 |21.37 |25.01 |876.7 |0 |
| Discovery |500 |13.057 |26.06 |22.94 |41.00 |1003.8 |0 |
| Planner |10 |0.223 |22.24 |21.85 |25.81 |490.7 |0 |
| Planner |50 |1.205 |24.07 |22.69 |36.55 |859.8 |0 |
| Planner |120 |2.656 |22.10 |21.93 |24.33 |885.6 |0 |
| Planner |500 |11.172 |22.31 |22.06 |24.97 |906.0 |0 |

The extended discovery workload reuses120 labeled cases; planner reuses30. Whitespace variation creates load strings,not new quality labels. Both500-request batches had500 expected-behavior successes,zero unexpected failures and zero inconsistent repeated inputs. The planner500 comprised238 review-required,17 needs-information,17 awaiting-design,164 expected invalid-design rejections and64 blocks. Fifty explicit identical discovery repeats also matched. Ten cold CLI calls averaged171.15ms,median170.64ms,p95180.71ms,zero errors. No Codex skill application was rerun for load.

Peak traced memory covers Python allocations during each batch,not total process RSS or system capacity. One local sequential process,short workloads,OS scheduling and tracing overhead limit interpretation. No production throughput,concurrency ceiling,long-duration stability or advanced infrastructure claim is made.

## Defects and validation totals

Three reproducible defect groups were fixed: nonobject JSON causing uncaught attribute errors;explicit invalid falsy steps treated as absent;and malformed graph nodes indexed/hashed before validation. Before evidence contains10 failed subtests and14 errored subtests across four new test methods. After fixes,all12 new methods passed and the full regression suite passed152/152,zero skips. [Defect details and original outputs](../failures/defects.md).

| Check | Result |
| --- | --- |
| Starting unit suite |140 passed,0 failed |
| Post-fix/final unit suite |152 passed,0 failed |
| Focused negative/integrity suite |54 passed,0 failed; subset of152,not additional tests |
| Hub and catalog current validation |PASS,158 records |
| Phase5 evidence validation |PASS,two runs,9 applications,13 handoffs |
| Phase6 evidence validation |PASS,8 runs,32 applications,48 handoffs,32 final contributions |
| Old functional checker against current tree |FAIL already at baseline: historical AGENTS/code hashes differ |
| Untouched old checker against exact historical snapshot |PASS,42 records with original38 PASS/4 PARTIAL statuses |

The historical checker pins immutable files rather than supporting later policy/code changes. Its failure is retained; no old assertion or evidence was edited to manufacture current success. `revalidate_history.py` verifies restored historical file hashes in a temporary snapshot and runs the unchanged checker there. Current source/history preservation is checked independently against the Phase6 starting commit. Therefore the strict acceptance condition that every legacy checker pass directly on the current checkout remains **PARTIAL**,even though current unit,Hub,catalog,Phase5 and Phase6 suites pass.

## Remaining priorities and readiness

P1: conflicting-objective clarification is unreliable. P2: segmentation paraphrase gaps,legacy checker version pinning,narrow four-method coverage,same-model evaluation,editable policy trust and unavailable external verification. P3: blocker display precedence and limited performance sampling. [Ranked findings](../failures/defects.md).

Ready: offline catalog/hash inspection,bounded task retrieval,discovery-backed workflow design,DAG validation,explicit run authorization,Codex application of reviewed compatible text methods,artifact handoffs and deterministic integrity/load testing.

Not yet ready: contradiction-aware autonomous selection,unattended skill execution,real prospecting/research,live enrichment/email verification,CRM/account operations,sending,publishing GTM material,independent strategy validation,proven market outcomes or production-scale throughput commitments. New workflows need new applicable grants; all completed Phase6 permissions are archived.

## Acceptance record

Criteria1–8 and10 are demonstrated:120 discovery cases,30 planning simulations,eight completed fictional text workflows,real saved handoffs,500-request loads,negative permission/artifact/input cases,unchanged imports,Phase5 regression preservation,and transparent limitations. Criterion9 is PARTIAL for the untouched historical checker on current files,with exact-snapshot reproduction passing. This is an executed evaluation with honest failures,not a blanket readiness PASS.

No imported code,third-party Python package,paid API,real business/personal data,web research,contact enrichment or outbound message was used. Only explicitly requested GitHub repository delivery is external. Shell Git networking was unavailable; the connected GitHub app handles delivery without proxy bypass. All results are linked from this evidence tree; see the [reproduction instructions](../README.md).
