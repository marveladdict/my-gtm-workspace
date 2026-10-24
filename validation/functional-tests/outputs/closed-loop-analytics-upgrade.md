# Readback: QueuePilot shorter-copy candidate — fictional test

## Verdict

Recommend rollback to the baseline copy pending a controlled retest. Do not promote. Positive reply rate wins descriptively, but complaints exceed the supplied 0.3% guardrail and corrections worsen. This is a recommendation only; no production file or campaign changed.

## Change tested

Owner: Tess, fictional fixture. Candidate: shorter copy. Baseline window: 2026-09-25–2026-10-08. Candidate: 2026-10-09–2026-10-22. Primary metric: positive replies / delivered contacts. Secondary: complaints, cost, runtime and correction rate. Metric winner: candidate for PRR only; overall promotion gate fails.

## Data pulled

| Source | Window | Status |
| --- | --- | --- |
| Supplied synthetic campaign/cost/runtime snapshot | Both windows above | Analyzed locally; no platform pull |
| Owner feedback | Not provided | Missing; not inferred |
| Attribution/independent replication | Not provided | Unproven |

## Baseline vs candidate

| Metric | Baseline | Candidate | Delta | Interpretation |
| --- | ---: | ---: | ---: | --- |
| Delivered contacts | 1,000 | 1,000 | 0 | Equal volume, different cohorts |
| Positive replies | 20 / 2.0% | 35 / 3.5% | +15; +1.5 percentage points; +75% relative | Descriptive primary winner |
| Spam complaints | 1 / 0.1% | 5 / 0.5% | +4; +0.4pp | Candidate breaches 0.3% guardrail |
| Processing cost | $4 | $6 | +$2; +50% | Higher cost |
| Draft runtime | 6 minutes | 4 minutes | −2; −33.3% | Faster |
| Human corrections per 100 drafts | 10 / 10% | 20 / 20% | +10; +10pp | Quality/control burden worsens |

## Caveats

Cohorts and sequential windows differ, so copy does not have an established causal effect. Complaint counts are small but sufficient to breach the preprovided operational guardrail; no statistical certainty claimed. Snapshot truth is assumed only inside this fictional test. Faster runtime is not a reason to ignore downside or attribution.

## Candidate patch — proposal only

“Before promoting a copy variant, require comparable cohorts, a mature observation window, PRR comparison, complaint guardrail check, human-correction rate and cost/runtime readback. A primary-metric gain with a breached guardrail cannot auto-promote. Retain the previous baseline and test a revised candidate in a controlled design.”

## Next readback

Proposed 2026-11-06, or later if a future authorized test's full observation window has not matured. Tess supplies matched baseline/candidate PRR, complaint rate and correction rate; decision remains unproven without those data. No actual follow-up was scheduled.
