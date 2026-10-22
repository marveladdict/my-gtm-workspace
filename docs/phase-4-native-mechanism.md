# Codex native skills: inspection and limits

**Current policy:** the mechanism inspection below remains valid, but its historical blanket block on imported instruction use is superseded by [the three-capability policy](skill-review-and-activation.md). Reviewed originals can be applied by explicitly reading their existing paths; native installation is unnecessary. Original icp-definer was directly applied in [the new test](../experiments/imported-icp-application/result.md). Source/license uncertainty remains documented, and no redistribution grant is claimed. The independent workshop described below is a distinct earlier implementation.

## What was inspected

The already installed CLI reports `codex-cli 0.163.0`. Only its version/help were run; no second Codex agent, model process, or external-model API was launched. No packages were installed.

The official [skills documentation](https://developers.openai.com/codex/skills/) was blocked with HTTP 403. The official repository's [docs/skills.md](https://github.com/openai/codex/blob/ffda54f5b8d5595eb0963594de32e206f98cc77f/docs/skills.md) points there. Public source was inspected read-only in a temporary no-checkout Git clone at commit `ffda54f5b8d5595eb0963594de32e206f98cc77f`:

- [host_roots.rs](https://github.com/openai/codex/blob/ffda54f5b8d5595eb0963594de32e206f98cc77f/codex-rs/ext/skills/src/host_roots.rs) defines `.agents` / `skills`, probes repository directories, and registers repo-scoped skill roots.
- [loader/discovery.rs](https://github.com/openai/codex/blob/ffda54f5b8d5595eb0963594de32e206f98cc77f/codex-rs/ext/skills/src/loader/discovery.rs) discovers skill instruction files.
- [loader/host.rs](https://github.com/openai/codex/blob/ffda54f5b8d5595eb0963594de32e206f98cc77f/codex-rs/ext/skills/src/loader/host.rs) reads the instruction text and parses skill frontmatter metadata.

This establishes the repository-native file mechanism in reviewed public source. It is not a live automatic-discovery test of this cloud chat client or proof that the installed binary exactly matches that source commit. Client configuration and session discovery can differ.

## Historical design choice: independent workshop

A reviewed repo-local SKILL.md can guide Codex's own reasoning directly. Markdown is not an executable binary; the assistant follows the instructions under user/system/tool boundaries. A custom Python engine is unnecessary for conversational ICP ideation. Native skills are not an OS sandbox or an authorization service.

The earlier correction provided [an independently authored native workflow](../.agents/skills/fictional-icp-workshop/SKILL.md) while blocking imported use. Its conversation read/applied that independent file to three descriptions. No automatic discovery was tested. The current AGENTS.md now routes ICP work to reviewed original icp-definer, read directly in place; unresolved source/license is documented separately from the owner's narrow private instruction-use authorization.

Only that exact original path/hash is accepted in the native area. The original collection remains 158 records, and the imported execution allowlist remains empty. Tests continue rejecting unapproved native-area content, symlinks, altered workflow bytes, changed source hashes, and unapproved imported execution. This narrow policy update replaces a blanket ban on all native files; it does not activate imports or weaken their gates.

## What is genuinely dynamic

The current Codex model reasons from the new description, derives relevant buying jobs/roles, and explains evidence and assumptions. Python does not infer segments or pick an industry scenario. The stored responses are captured outputs of this conversation, not a response lookup table used for new inputs.

`icp-brief` is explicitly a preparation command, and `icp-check` is explicitly a structural/evidence checker. Neither calls a model. They do not turn a terminal without Codex into an AI ICP generator. The old HarborOps counter remains preserved and labeled as a legacy example.

## Source and redistribution rights remain unresolved

Local import history and a related public ColdIQ collection do not establish the creator/license of this particular icp-definer. The related `define-icp` file differs from it; no use grant was established. No upstream instruction or source-code file was copied into the new native workflow. See [the focused source review](phase-4-icp-skill-review.md).
