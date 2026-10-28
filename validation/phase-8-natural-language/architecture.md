# Smallest practical interaction layer

Phase 8 uses Codex's existing conversation as the interpreter/operator. It adds
repository instructions and evidence, with no runtime changes or dependencies.
`AGENTS.md` directs new GTM sessions to the operator guide; README and first-run
instructions offer a conversation-first entrypoint. The beginner describes the
objective and makes required decisions. Codex performs valid CLI operations.

| Journey stage | Existing support reused | Phase 8 addition |
|---|---|---|
| Interpret request | Codex reasoning; bounded Hub interpretation | Explicit intake, supplied-fact reuse and ambiguity rules |
| Discover skills | Phase 7.6 task facets and complements | Guidance to translate deliverables, explain selection and reject irrelevant top hits |
| Prepare workflow | overview, atomic prepare, discovery membership, DAG and brief checks | Operator-owned minimal design and plain-language summary |
| Authorize | Exact approval packet, reviewed registry, current capability checks | Readable scope/duration request and explicit pause; no self-issued approval |
| Apply originals | Full-source reviews, begin, actual inputs and handoffs | Mandatory full reading and substantive Codex application procedure |
| Confirm decisions | Persistent ordered checkpoint/respond with exact request binding | Conversation rules for separate actual responses and no inferred assent |
| Review and deliver | record, synthesis, finalize, exports, evidence annotations, correct | User-facing artifact links, quality/claim checks and incomplete-result language |
| Resume | list, resume, overview, hash chains, saved inputs, current grants | Reconstruct committed context; distinguish duplicate names, pending decisions and expired grants |

No new semantic parser, selector, skill copies, orchestration framework, approval
system, grant editor CLI or model API was needed. No Hub or Workbench source code
was changed. Existing automated security/checkpoint tests remain authoritative for
software behavior; new evidence probes test only the declared bounded assertions.

The genuine gap was discoverability and a complete reusable operating contract.
Phase 7.5 already demonstrated a beginner speaking through Codex without typing
CLI commands. Phase 7.6 already reduced setup calls and exposed decisions. Phase 8
packages that operator experience for subsequent sessions; it does not invent it
or claim a measured new reduction in user decisions.
