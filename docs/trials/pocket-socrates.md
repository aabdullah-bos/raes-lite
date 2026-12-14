# Trial: delegated gate with subagent slices in pocket-socrates-chat-prod

A field trial of running RAES Lite slices as sequential subagents from one orchestrating session, with the human's acceptance delegated in advance under stated conditions. It deliberately bends three RAES rules (see "Rules bent"). The aim is to learn whether a mechanical gate plus pull-request review can replace a per-slice yes without losing the evidence trail.

- **Repo:** `pocket-socrates-chat-prod`, a TypeScript monorepo: Express server (`apps/server`), Blind Spot web, and two debate games (Change My Mind, Me Fighter) with separate frontends and one shared game-rounds backend.
- **Kit:** v0.1.2, from a release archive, at `.claude/skills/raes-slice/`.
- **Layout:** lite, rooted at the repository root (the repo's D-002). Before S-0000 the repo mixed a heavyweight config layout for Me Fighter (`apps/mefighter-frontend/raes.config.yaml`, `raes.workspace.yaml`), an older-schema config for Change My Mind (`docs/raes.config.yaml`), and the lite skill.
- **Intent:** make the shared game backend explicitly configurable per game (daily limit, personas, attribution of saved data) and harden it for token cost.
- **Backlog:** SRV-001 to SRV-004 (shared backend), CMM-001 to CMM-004 (carried over from Change My Mind's Milestone 4).

## Procedure (the repo's D-004)

For each slice, in order, one at a time:

1. The human has merged the previous slice. A slice branch is created from an up-to-date `main`.
2. **Dry run** by an executor subagent: preflight, the selected slice, its planned checks, and the files it expects to change.
3. **Pre-execution review** by a separate reviewer subagent, which sorts the plan's decisions against the Flag list in `AGENTS.md`. Any Flag goes to the human, with the exact steps they need to take, and the slice waits. With no Flag, execution proceeds.
4. **Execution** by an executor subagent through baseline, work, validation and inspection. It stops at the review gate.
5. **Mechanical acceptance check** by the orchestrator. Accept without asking only if inspection is `validated` with scope `in_scope`, there are no `IGNORED_PATH_CHANGED` warnings, the changed files match the dry run's prediction, and no new Flag came up. Otherwise escalate to the human with the evidence.
6. `accept_slice.py`, the handoff note, and one commit on the slice branch. Pushing, the pull request and merging stay with the human, whose PR review is the final gate.

Reversible recommendations are recorded in the repo's `docs/decisions.md` as `proposed`, for the human to promote or overturn at PR time.

## Rules bent

1. **"Never mark a slice complete without the human's explicit confirmation."** Confirmation is delegated in advance, under the conditions in step 5.
2. **"Propose decisions; don't promote them."** The orchestrator acts on reversible recommendations without asking. They are still logged as `proposed`.
3. **"Work exactly one slice, then stop."** The session runs several slices; each subagent runs one.

Unchanged: the Stuck rule, no pushing or tagging, never ticking a checkbox by hand, and the deny rules in `.claude/settings.json`.

## Prediction

Of the slices run, 1 or 2 escalate to the human before execution (Flags), none escalate after execution, and no slice accepted under the delegated gate needs rework at PR review.

Expected escalations before execution: SRV-003 (changes Change My Mind's API: Flag 1), SRV-004 (needs a production dump only the human can provide), CMM-003 (where Exit leads is undecided: Flag 3), possibly SRV-002 (expiring rounds changes what a stale round returns). SRV-001 should pass straight through.

**Falsified if** any slice accepted under the delegated gate needs rework at PR review, or the human has to read the full diff to trust a summary.

**Also measured:** the human's time at each escalation and each PR review, and the number of subagents per slice.

## Status

| Date | Slice | Result |
|---|---|---|
| 2026-12-14 | S-0000 orientation (root alignment) | Merged as `fa300e0` (PR #99). Outside the scripted flow (L-008), reviewed by the human in full. Root preflight `ready`, lite layout, next slice SRV-001; root baseline about 7 s with `node_modules` set aside as ignored. |

## Observations so far

1. **Mixing the heavyweight and lite kits made the rules hard to follow.** The root `AGENTS.md` held the heavyweight working rules (read `system.md`, `execution-guidance.md`, `validation.md`), while the installed skill followed the lite contract. Change My Mind's config used an older schema that v0.1.2 can't read, and its pipeline had no slice IDs, so the kit couldn't see its backlog at all. The root `AGENTS.md` also made the repository root look like an incomplete lite project.
2. **Inspection only sees inside the project root.** With the project rooted at `apps/mefighter-frontend`, changes to `apps/server`, `prisma/`, `packages/` and `Dockerfile` were invisible to inspection, so `allowed_paths` couldn't police them and they couldn't make evidence stale. Earlier slices (MF-019, MF-020) worked around this with a manual repo-root `git status` check. This is what moved the project to the root. A kit option for a project root inside a larger git tree, with inspection covering the whole tree, would make subfolder projects safe.
3. **The deny rules worked as intended during orientation.** The orchestrating agent tried to write `AGENTS.md` and `.claude/settings.json` and was blocked (in raes-lite's own session settings). It saved both as proposals outside the repo, and the human reviewed and copied them in. This is the designed path, but the bootstrap prompt says "write the files only after I approve them", which assumes the agent can write `AGENTS.md`.
4. **An unmerged kit upgrade ran the old scripts.** The v0.1.2 upgrade sat on a branch; on `main`, a read-only baseline ran the v0.1.0 scripts, which counted `node_modules` as tracked and wrote `__pycache__/`. Nothing warns when the installed kit is older than expected. The agent noticed only because the output lacked `ignored_files`.
5. **S-0000 was ticked by the agent while drafting.** The tick was part of the reviewed diff and became real only when the human committed it. Same open question as yaci friction 3: no shipped file says how S-0000 is accepted.
