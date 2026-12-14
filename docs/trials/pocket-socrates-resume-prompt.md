# Resume prompt: pocket-socrates delegated-gate trial

Use this to start a fresh session that picks up the trial in `pocket-socrates.md`.

## Before you start
- Merge any pending pocket-socrates branch that changes `docs/pipeline.md` (as of 2026-12-14: `cmm-002-widen`).
- Close vim buffers in both repos. Swap files make slice evidence stale.

## Start Claude Code
Start in `raes-lite` so the saved memory loads, with pocket-socrates added as a working directory:

```sh
cd ~/devel/projects/raes-lite
claude --add-dir ~/devel/projects/pocket-socrates-chat-prod
```

## Prompt

```text
We're continuing the RAES Lite delegated-gate trial on pocket-socrates-chat-prod
(added as a working directory). Before doing anything, read:

1. raes-lite: docs/trials/pocket-socrates.md (the trial: procedure, rules bent,
   prediction, status rows, observations), on branch trial-notes-pocket-socrates.
2. pocket-socrates-chat-prod: AGENTS.md, docs/decisions.md (especially D-005, the
   gate) and docs/pipeline.md (backlog and handoff notes for SRV-001..005, CMM-001).

How we work (D-005), one slice at a time, one local branch per slice from main:
- Dry-run subagent (read-only) -> reviewer subagent that classifies every decision
  strictly by the AGENTS.md Flag list (never offer it a way around a Flag) ->
  if anything is Human required, ask me as self-contained multiple-choice questions
  with a recommended option -> executor subagent that stops after inspection with
  --scope-decision unreviewed.
- Then you verify the evidence yourself (diffs, inspection warnings, rerun checks),
  rerun inspection with in_scope, and ask me before accept_slice.py when D-005
  sends it to me (any IGNORED_PATH_CHANGED outside .turbo/ or node_modules/.vite/,
  e.g. generated/prisma/).
- After acceptance: handoff note in docs/pipeline.md, commit on the slice branch,
  and give me any AGENTS.md change as an applyable patch file (you can't edit
  AGENTS.md). I push, review, merge and deploy.
- After each merge, add a row and observations to the trial log and commit.

Where we are: CMM-002 (widened: limit reset, key, env-var configuration, owner
bypass without auth, global spend cap) is next, pending the merge of branch
cmm-002-widen. Proposed, not in the backlog: an SRV slice fixing the judgment-retry
409 trap (D-013). Start by confirming main is up to date and cmm-002-widen is
merged, then run the CMM-002 dry run.
```

Update "Where we are" whenever you stop at a different point.
