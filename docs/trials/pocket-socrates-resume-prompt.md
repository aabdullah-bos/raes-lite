# Resume prompt: pocket-socrates delegated-gate trial

Use this to start a fresh session that picks up the trial in `pocket-socrates.md`.

## Before you start
- Push and merge raes-lite branch `trial-notes-pocket-socrates-2` (trial rows for CMM-002 to OPS-003, observations 32 to 42), or keep working on it.
- In pocket-socrates, `main` should be at `181a355` or later, with nothing pending that changes `docs/pipeline.md`.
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

1. raes-lite: docs/trials/pocket-socrates.md (procedure, rules bent, status rows,
   observations 1-42), on branch trial-notes-pocket-socrates-2 (or main if merged).
2. pocket-socrates-chat-prod: AGENTS.md, docs/repo.md (agent-maintained facts,
   D-022), docs/decisions.md (especially D-005, the gate) and docs/pipeline.md
   (backlog and the handoff notes, latest OPS-003).

How we work (D-005), one slice at a time, one local branch per slice from main:
- Dry-run subagent (read-only). It saves its evidence (inventories, drafts) to the
  scratchpad.
- Reviewer subagent. It verifies the dry run's saved artifacts (spot-checks cited
  lines, recounts totals) and searches the repo only to settle a specific doubt;
  it does NOT redo the dry run's search. It classifies every decision strictly by
  the AGENTS.md Flag list and is never offered a way around a Flag.
- If anything is Human required, ask me with AskUserQuestion: at most 4
  self-contained multiple-choice questions, each with a recommended option. Check
  facts you can check read-only (e.g. gh repo view) before asking me.
- Executor subagent; it stops after inspection with --scope-decision unreviewed.
- You verify the evidence yourself (diffs, warnings, rerun the check script with
  its arguments), rerun inspection with in_scope, and accept unless D-005 sends it
  to me (any IGNORED_PATH_CHANGED outside .turbo/ or node_modules/.vite/, e.g.
  generated/prisma/). If a slice needs an outside run (e.g. CI on GitHub), commit
  first, I push and report, then rerun inspection against the original baseline
  and accept.
- After acceptance: handoff note in docs/pipeline.md, commit on the slice branch,
  and give me exact commands for anything only I can do: pushing, PRs, AGENTS.md
  patches (checked with git apply --check against my working tree), and decision
  status changes (only a human changes a status). I push, review, merge, deploy.
- After each merge (verify the merge commit on origin first): add a row and
  observations to the trial log and commit.

Rules every subagent prompt states explicitly:
- Never read, print or copy a .env file: grep with --exclude='.env*', or search
  only git ls-files output. Names only, never values.
- No push, tag, commit (except where I asked you to commit), prisma reset/db push,
  Railway or production access, live LLM calls (OPENAI_API_KEY=test), or edits to
  AGENTS.md, .claude/skills/raes-slice/ or .claude/settings.json.
- Say when an ordering or priority choice is yours rather than mine.

Where we are: next is SRV-008 (refuse to start in production without a real
SESSION_SECRET), then OPS-004 (CI paths-ignore for docs-only changes), SRV-006,
CMM-003, CMM-004. SRV-008 is the first reviewer under the verify-artifacts rule:
record its time against OPS-003's reviewer (about 55 minutes). Before SRV-008
merges I check in Railway that the production secret is long and random.
Open for me: D-023 and D-024 are proposed (accepting D-024 lets a slice mark U6
settled); whether to rotate the secrets in apps/server/.env (observation 39).
Start by confirming main is up to date, then run the SRV-008 dry run.
```

Update "Where we are" whenever you stop at a different point.
