# Root causes and controlled changes

Starting main:`73d49eb743d3e7d4a2928668fb274b4208d2ff98`;PR8is merged in this exact commit. Its tree matches the completed Phase6tree. The new branch starts from this commit,preserving the prior local Phase6branch and all historical evidence.

## Contradictory requests

Phase6retrieval matched independent lexical facets but did not check whether required actions could coexist. Hence “write email text” and “do not draft email text” still ranked a copy skill. Offline-only requests for proven real-mailbox deliverability and sending without account access likewise reached subject retrieval;recommendations were not execution authorization,but the missing clarification was misleading.

`hub/contradictions.py` adds bounded,explainable conflict categories:required/prohibited email text,buyer roles,ICP targeting;channel execution without account access;single-factor tests changing multiple factors simultaneously;offline real-mailbox proof;and digit minimum/maximum inversions for matching quantities. Each finding returns a stable code,two requirement excerpts and explanation. The detector runs before discovery ranking. Conflicting discovery returns `clarification_needed`,no results and a clear next action. Template planning and discovery-backed workflow planning also stop,including contradictory decomposition queries. No permission is inferred from input.

Ordinary requests retain their prior output shape;an empty conflicts key is not added to all historical responses. Existing CLI JSON/Markdown routing remains. Harmless draft-without-sending,negated tasks,diagnostic “no replies”,quoted explanation,explicit alternatives and single-variable controls have regression coverage. A later conditional-alternative probe exposed a false positive;its actual before/after responses are saved,and the bounded conditional exclusion has its own regression test.

Two later exploratory probes exposed worded numeric bounds (“maximum of two/minimum of five”)and an “either/or”clause masking an unrelated contradiction. Their failing responses remain in `results/remaining-failures.json`. A subsequent controlled fix normalizes bounded number words zero–twenty only in quantity constraints and removes only the alternative/conditional clause,rather than suppressing the whole request. `results/exploratory-remediation.json` records both now clarifying with no recommendations;new regression controls also cover valid written bounds and unrelated conflicts after a conditional branch. These are defect regressions,not retroactively declared independent holdouts. The frozen cases/expectations are unchanged.

This remains bounded grammar,not general language understanding. Quantity units,number-word range,clause punctuation,anaphora,implicit conflicts and novel forms remain limited or unproven. No broad natural-language reliability claim follows from these targeted repairs.

## Account segmentation paraphrases

D015had no recognized facet:the matcher knew “ICP”,“company fit”and “which companies”,but not segment/group operations on accounts or companies. Generic metadata fallback declined the broad staffing words. The change adds operation+company-object patterns and account/company-segment noun phrases to the existing company-fit facet. It does not contain the failing sentence,a company name or an industry-specific rule. Segmenting poems or unrelated objects does not become ICP work. Existing ranking weights and other skill associations remain unchanged.

Forty new paraphrases were frozen before code changes across10skills and varied industries. Four account-segmentation variants improve;the other36primary rankings are retained. The original120replay changes exactlyD015andD116–D120. Expected relevance sets are never edited after predictions. Additional recommendations arise from the four newly matched segmentation cases;strict irrelevant count stays3in the40-case set.

## Historical evidence

The older functional checker correctly pins immutable original policy/code bytes. Phase5and later changed four pinned maintenance files;running the old checker directly against current code therefore fails,even though its42application records and original158sources remain intact. Rewriting hashes or deleting the assertion would weaken the evidence.

Instead,`hub/history.py`,`scripts/history.py`and the reviewed versioned profile in `hub/historical-evidence.json`check exact evidence inventories and Git provenance,reproduce the original snapshot in a temporary directory,and report historical/current statuses separately. No prior artifact or result is edited. See [design and limits](historical-validation.md). New tests reject evidence,checker,source and standing-policy drift;missing commits are BLOCKED.

## Skill diversity and unresolved proof

Six objectives use13distinct methods,not the same four-method strategy pipeline. Twelve complete their authorized fictional text scope. Cold Call Scripts remains PARTIAL because its fourth step requires customer social proof absent from the inputs. The value inventory specifically identified this gap before the call application. No invented testimonial,placement or numerical result fills it. This is an input/method limitation,not an authorization bypass or software success.
