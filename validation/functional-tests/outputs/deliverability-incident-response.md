# Deliverability triage — fictional domain snapshot

No live inventory, DNS, placement or blacklist check occurred. All domains use reserved `.example` names. Counts are supplied in-window attributed samples. Recommendations below are not executed pauses, repairs, cancellations or purchases.

## Apply code classification first

5.7.26 → SENDER auth; 5.1.1 → LIST; 5.7.606 → BURNED; 4.7.0 → THROTTLE. In the supplied noisy DSN, the first code is 5.7.133; later documentation quotes 5.7.606. Classify that DSN as NOISE, not sender damage. Repeated/example codes must not create a second bounce or override its actual first status.

## Domain decisions

Eligible share denominator = SENDER + LIST + BURNED; noise and throttle excluded. Sample floor is 30 attributed classified bounces; rate floor is 50 sends. Both are source heuristics, not statistical guarantees.

| Domain | Bounce rate | Sample / eligible denominator | Sender share / burned share | Source-tree recommendation |
| --- | ---: | ---: | --- | --- |
| a.example | 50/2000 = 2.5% | 40 / 35 | 2/35=5.7%; 28/35=80.0% | BURNED candidate: evaluate burned share first even below 3% bounce rate; lifecycle review, not automatic cancellation |
| b.example | 60/1000 = 6.0% | 40 / 30 | 24/30=80.0%; 0% | Immediate stop recommendation because >5%; then SENDER_AUTH repair for supplied incomplete DKIM; do not replace a fixable domain |
| c.example | 40/1000 = 4.0% | 30 / 5 | 0%; 0% | List-quality branch; restricted-group noise is not sender damage. Only five eligible permanent failures: treat composition inference cautiously |
| d.example | 40/2000 = 2.0% | 20 / 20 | Not used for verdict | Insufficient attributed sample; do not issue a confident list/reputation decision |
| e.example | 40/1000 = 4.0% | 30 / 0 | Undefined, not 0% | All sampled failures temporary; throttle branch, proposed 50% volume reduction for a week; never cancel from 4.x alone |

## Prioritized recommendation plan

1. Recommend stopping b.example's affected campaign before further investigation, then verify the missing authentication evidence and recheck after the source's seven-day interval. No DNS record is changed here.
2. Send a.example's attributed blocklist-code evidence to a separately reviewed lifecycle decision. It has a burned-share signal inside this fixture, not an independently confirmed external blacklist result.
3. For c.example, distinguish bad addresses from the dominant restricted distribution groups. Recommend list review; avoid portraying 25 noise events as authentication damage.
4. For d.example, obtain a balanced in-window sample that reaches the floor; no verdict from an unmeasured domain. For e.example, inspect rate-limiting context instead of replacing it.

If collecting later, sample across the in-window roster, attribute via message history, filter historical rows by send date and record unresolved DSNs. The absent operational helpers and missing lifecycle implementation are not required to write this supplied-evidence triage, but block any claim of completed remediation. Recovery would require new evidence after an appropriate observation period; no recovered status is asserted.
