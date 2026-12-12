# Pipeline

<!--
Slice format (one line per slice, under "## Slice Backlog"):
  - [ ] <stable-id> | <execution|review> | <label>
IDs are stable and never reused (for example S-0001). Use lowercase [x] for accepted slices.

Optional body lines, indented two spaces under the declaration:
  - scope: the edges the agent must stay inside
  - out_of_scope: what it must not touch
  - question: (review slices) the question this slice must answer with evidence
  - experiment: a falsifiable prediction, checked at the end of the slice
  - allowed_paths: comma-separated path globs the slice may change (checked at inspection)

A review slice may run commands, read-only queries and disposable local environments.
It may change only the decision log and its allowed_paths; anything else it creates is removed or kept outside the repo.
The pipeline file itself is not edited during a slice: acceptance ticks the checkbox, and the handoff note is written afterwards.
-->

## Slice Backlog

- [x] S-0000 | review | Orientation

  - scope: read-only inspection of the repo; draft the Repo map, Done checks and Unknowns for `AGENTS.md`; propose the next 2–3 slices
  - out_of_scope: any change to tracked code, infrastructure or config; any command that writes to a cloud account
  - question: what does this repo contain, how is it validated today, and what is still unknown?
  - experiment: the agent flags at least one Unknown rather than inventing a missing contract

- [x] S-0001 | execution | Remove Write deny rules from the Claude Code settings example

  - scope: delete the `Write(...)` entries from `adapters/claude-code/settings.example.json`, since `Edit(...)` rules already cover Write and `Write(...)` rules trigger a startup warning; adjust `adapters/claude-code/README.md` only if it mentions them
  - out_of_scope: `.claude/settings.json`, the pinned skill, every other deny rule, any other adapter
  - experiment: the example stays valid JSON, it has no `Write(` entries, and every rule that remains is unchanged (the only diff lines in the example are removals)
  - allowed_paths: adapters/claude-code/**

- [x] S-0002 | execution | Move design decisions L-001 to L-005 into docs/decisions.md

  - scope: move the L-001 to L-005 rows from the README's Design decisions table into `docs/decisions.md` with their wording unchanged and their status unchanged except that `provisional` becomes `accepted` (L-009), and replace the README table with a link to the log. Map the README columns into the log's format (`ID | Status | Decision | Why | Confirm or overturn when | Date`): Revisit when becomes Confirm or overturn when, Why is left as "—", and Date is the date the decision first appeared in git history
  - out_of_scope: changing what any decision says, any status change other than `provisional` to `accepted`, L-006 and later entries, any other README section, templates
  - experiment: every L-001 to L-005 row appears exactly once in `docs/decisions.md`, none remain in `README.md`, and the test suite still passes
  - allowed_paths: README.md, docs/decisions.md

- [x] S-0003 | execution | Report gitignored changes separately in inspection

  - scope: in `skills/raes-slice/scripts/inspect_result.py`, keep untracked gitignored paths (from `git ls-files --others --ignored --exclude-standard`) out of the `files` map, the fingerprint and the change lists, so they never block a slice or make evidence stale. Snapshot them separately, and report each one that changed between baseline and inspection as a non-blocking `IGNORED_PATH_CHANGED` warning. Repos without git keep walking every file. Write failing tests first
  - out_of_scope: the pinned copy in `.claude/skills/`, the other scripts, how tracked and untracked (not ignored) files are reported, removing or renaming existing JSON fields (adding fields is allowed)
  - experiment: tests show that (1) a new `__pycache__` file between baseline and inspection doesn't block a review slice or change the fingerprint, (2) editing an ignored file such as `.env` produces an `IGNORED_PATH_CHANGED` warning, and (3) a tracked file that matches an ignore rule is still reported as modified. All existing tests still pass
  - allowed_paths: skills/raes-slice/**

- [x] S-0004 | execution | Put Status second in the decisions template

  - scope: reorder the table header and the example row in `templates/decisions.template.md` to `ID | Status | Decision | Why | Confirm or overturn when | Date`
  - out_of_scope: the explanatory text above the table, `docs/decisions.md`, every other template
  - experiment: the template has the new header, the example row has the same six values in the new order, and the test suite still passes
  - allowed_paths: templates/decisions.template.md

- [x] S-0005 | execution | Define decision statuses in the kit

  - scope: apply L-009 to the shipped kit. In `templates/decisions.template.md`, replace the text above the table with the status definitions and the Status-cell editing rule from `docs/decisions.md`, and change the example row's status from `provisional` to `accepted`. In the README's Decision rights section, replace "Decisions can be provisional" with "Any decision can be overturned: record the evidence that would confirm or overturn it, then supersede it with a new entry"
  - out_of_scope: the table header and column order (S-0004), `docs/decisions.md`, every other README section, `AGENTS.template.md`, `SKILL.md`
  - experiment: no shipped file except git history uses `provisional` as a status, the template lists exactly the four statuses in L-009, and the test suite still passes
  - allowed_paths: templates/decisions.template.md, README.md

- [x] S-0006 | execution | Stop the scripts from writing bytecode

  - scope: make `preflight.py`, `inspect_result.py` and `accept_slice.py` set `sys.dont_write_bytecode = True` before they import each other, so running them never creates `__pycache__/` next to the scripts, whether or not `PYTHONDONTWRITEBYTECODE` is set. Write a failing test first
  - out_of_scope: the pinned copy in `.claude/skills/`, the scripts' behavior and JSON output, `SKILL.md`, the tests' own bytecode
  - experiment: a test that copies the scripts to a temporary folder and runs each one without `PYTHONDONTWRITEBYTECODE` finds no `__pycache__/` there afterwards; it fails before the change and passes after. All existing tests still pass
  - allowed_paths: skills/raes-slice/**

- [x] S-0007 | execution | Tell users what a version number promises

  - scope: in the README's "Using this kit" section, after the paragraph about using a tagged release, add: "Until 1.0, a MINOR version may change a contract: the slice format, the artifact paths, or the scripts' JSON and flags. Pin a tag, and read the release notes before upgrading." (L-011)
  - out_of_scope: every other README section and paragraph, `docs/release.md`, the templates, the scripts
  - experiment: the sentence appears exactly once in `README.md`, directly after the tagged-release paragraph, no other line of the README changes, and the test suite still passes
  - allowed_paths: README.md

- [x] S-0008 | execution | Show ignored-path warnings at the review gate

  - scope: in `skills/raes-slice/SKILL.md`, step 5 (Review gate and acceptance), require the summary to list every `IGNORED_PATH_CHANGED` warning from inspection, with its path, before anything else, and to say plainly when there are none. These are the only signal that a slice wrote to a gitignored file such as `.env`, and `git diff` never shows them (S-0003)
  - out_of_scope: the scripts and their JSON output, every other step of `SKILL.md`, the other warning codes, the pinned copy in `.claude/skills/`
  - experiment: `SKILL.md` names `IGNORED_PATH_CHANGED` in step 5, and the first S-0004 or later slice run after the pinned copy is refreshed lists ignored-path warnings (or says there are none) at the top of its review summary. The test suite still passes
  - allowed_paths: skills/raes-slice/SKILL.md

- [x] S-0009 | review | Settle what the kit expects of the local git repository

  - question: what does RAES Lite assume about git around a slice: which branch a slice starts from, whether the tree must be clean or committed before baseline and after acceptance, who commits (agent or human) and when, and how pushes and PRs fit, given that AGENTS.md forbids pushing? Where does the kit state this today, and where is it silent?
  - scope: read-only inspection of README.md, skills/raes-slice/SKILL.md, the scripts, templates/, AGENTS.md and git history (including how S-0001 to S-0006 were actually branched and merged); propose a decision
  - out_of_scope: changing any script, SKILL.md, template or AGENTS.md; creating branches, commits, tags or PRs
  - experiment: the kit says nothing about branches or commits, and the scripts only check working-tree state, so the answer is a new proposed decision rather than a pointer to existing text
  - allowed_paths: docs/decisions.md

- [x] S-0010 | execution | Fail the tests when a script contract changes

  - scope: add `skills/raes-slice/tests/test_contract_snapshot.py` and a golden file `skills/raes-slice/tests/fixtures/contract.json` recording the scripts' contracts as listed in `docs/release.md`: the slice declaration format and body field names, the lite artifact paths, every script's subcommands and flags (taken from its argparse parser), the JSON keys each script writes (gathered by running it against the existing fixtures, nested keys included), the keys `inspect_result.py` reads from `validation.json`, every warning, error and status code, and `SCHEMA_VERSION` and `SUPPORTED_CONTRACT_VERSION`. The test rebuilds the snapshot from the current scripts and fails with a readable diff when it differs from the golden file. Write the test first, against a golden file that leaves out one known flag, and watch it fail
  - out_of_scope: the scripts and their behavior, `SKILL.md`, `docs/release.md`, the archive contents contract (`.gitattributes`), any check that compares two git tags, the pinned copy in `.claude/skills/`
  - experiment: the new test passes on the current scripts. In a scratch copy, renaming a JSON key, removing a flag or adding a warning code each makes it fail with a diff naming that item. All existing tests still pass
  - allowed_paths: skills/raes-slice/tests/**


- [x] S-0013 | execution | Document the contract snapshot in the release checklist

  - scope: in `docs/release.md`, under "Versions", add a short paragraph: `skills/raes-slice/tests/test_contract_snapshot.py` fails when a contract changes; if the change is intended, regenerate the golden file with `cd skills/raes-slice/tests && RAES_UPDATE_CONTRACT=1 PYTHONDONTWRITEBYTECODE=1 python3 -m unittest test_contract_snapshot`, review the diff of `tests/fixtures/contract.json`, decide PATCH or MINOR, and note the change in the slice's handoff note. Under "2. Before tagging", add a checklist item: list every contract change in the release notes, using `git diff <previous-tag> -- skills/raes-slice/tests/fixtures/contract.json`
  - out_of_scope: `README.md`, the test and the golden file, the scripts, `SKILL.md`, the pinned copy in `.claude/skills/`
  - experiment: `docs/release.md` names the test, the update command and the golden-file diff, the Before-tagging list has the new item, no other file changes, and the test suite still passes
  - allowed_paths: docs/release.md

- [x] S-0014 | review | Decide what the shipped kit documents for users, and where

  - question: which audiences does `README.md` serve today, what do adopters need to know that only export-ignored files say (for example git expectations from L-012, `VALIDATION_STATE_STALE` causes, the review gate, upgrading and release notes), where should user docs live in the release archive given that `docs/` is export-ignored, where should developer-only material (roadmap, how to run the tests) go, and what release step keeps user docs current (a checklist item, a shipped changelog, generated docs, or a test)?
  - scope: read-only inspection of `README.md`, `bootstrap-prompt.md`, `templates/`, `adapters/`, `skills/raes-slice/SKILL.md`, `.gitattributes`, `docs/release.md`, `docs/decisions.md`, the handoff notes in `docs/pipeline.md`, and the contents of `git archive` for the latest tag; propose a decision, and name the follow-up execution slices
  - out_of_scope: writing or moving any documentation, changing `README.md`, `docs/release.md`, `.gitattributes`, the templates, the scripts, `SKILL.md` or `AGENTS.md`; changing any status or existing entry in the decision log
  - experiment: at least three things an adopter needs to run a slice safely appear only in export-ignored files, and `README.md` contains at least one instruction that is wrong for someone using a release archive, so the answer is a new proposed decision about doc layout rather than small README fixes
  - allowed_paths: docs/decisions.md

- [x] S-0015 | execution | Make the bootstrap prompt install the whole skill folder

  - scope: in `bootstrap-prompt.md` step 5, replace "installing the skill at `.claude/skills/raes-slice/SKILL.md`" with wording that copies the whole `skills/raes-slice/` folder (`SKILL.md` and `scripts/`) to `.claude/skills/raes-slice/`, matching `adapters/claude-code/README.md:10`. The scripts the skill runs live in `scripts/`, so installing only `SKILL.md` leaves them missing (S-0014)
  - out_of_scope: every other line of `bootstrap-prompt.md`, `adapters/`, `README.md`, `SKILL.md`, the scripts, the doc layout in L-013, the pinned copy in `.claude/skills/`
  - experiment: `bootstrap-prompt.md` no longer names `.claude/skills/raes-slice/SKILL.md` as the install target, names the `skills/raes-slice/` folder and its `scripts/`, only step 5 changes, and the test suite still passes
  - allowed_paths: bootstrap-prompt.md

- [x] S-0011 | review | Decide how a decision travels into the shipped kit

  - question: when an accepted decision in `docs/decisions.md` changes the shipped kit, how is that recorded? Specifically: how an entry marks whether it concerns the kit or only this repo; how it links to the slice and the release that applied it (a column, a new status, or release notes that cite L-IDs); and whether adopters get any form of the kit's design decisions, given that `docs/` is export-ignored (L-006). The status `promoted` already means "an invariant in `AGENTS.md`" (L-009), so it must not be reused for this
  - scope: read-only inspection of `docs/decisions.md`, `docs/release.md`, `README.md`, `templates/decisions.template.md`, `.gitattributes` and git history, including how S-0002, S-0005 and S-0007 applied L-001 to L-005, L-009 and L-011; propose a decision
  - out_of_scope: changing any status or existing entry in the decision log, the templates, `README.md`, `docs/release.md`, the scripts, `AGENTS.md`
  - experiment: at least one accepted decision (L-009 or L-011) can't be traced from the log alone to the slice and release that shipped it, so the answer needs a new proposed decision and not just a rule for wording entries
  - allowed_paths: docs/decisions.md

- [x] S-0012 | execution | Tell adopters what the kit expects of git

  - scope: apply L-012 to the shipped kit. In `skills/raes-slice/SKILL.md`, state that the human starts the slice on its own branch before preflight, that nothing is staged, committed or switched between inspection and acceptance (and why: the fingerprint covers `HEAD` and the index), and that the slice's changes, the ticked checkbox and the handoff note go into one commit after step 6, which the agent makes only when the human asks. In `templates/AGENTS.template.md`, add "No pushing, and no creating or moving git tags." to the Forbidden list
  - out_of_scope: the scripts and their JSON output, `adapters/` (including `settings.example.json`), `bootstrap-prompt.md`, `docs/release.md`, every other step of `SKILL.md`, `README.md` (L-015), the pinned copy in `.claude/skills/`
  - experiment: each of L-012's five points appears in `SKILL.md`, the template's Forbidden list includes no pushing, and the test suite still passes
  - allowed_paths: skills/raes-slice/SKILL.md, templates/AGENTS.template.md

- [x] S-0016 | execution | Add the skill's reference file and changelog

  - scope: apply L-013, L-014 part (3) and L-015 to the shipped kit. Add `skills/raes-slice/reference.md` for the person or agent running a slice: the git expectations (L-012, consistent with `SKILL.md`'s "Git around a slice"), the Python 3.10 minimum (L-007), the causes of `VALIDATION_STATE_STALE`, and how to upgrade an installed kit. Add `skills/raes-slice/CHANGELOG.md` with one entry covering everything from `v0.1.0` to the next tag (L-015 point 7): the slices it contains, the L-IDs each applied with the decision's one-line summary, every contract change, S-0002's removal of L-001 to L-005 from the README, and any `Kit` decision accepted but not yet in the kit, listed under "Accepted, not yet in the kit". In `SKILL.md`, add one line pointing to `reference.md`. In `README.md`, make the "read the release notes" sentence link to the changelog with a relative path (L-015 point 3)
  - out_of_scope: the scripts, their JSON output and tests, every other line of `README.md` (including the link to the log on `main`), every other line of `SKILL.md`, `docs/release.md` and its checklist items (a later slice), `CONTRIBUTING.md` (a later slice), `bootstrap-prompt.md`, `adapters/`, `templates/`, `.gitattributes`, the decision log, the pinned copy in `.claude/skills/`
  - experiment: both files exist inside `skills/raes-slice/` and are not export-ignored; `reference.md` covers all four topics; the changelog names every execution slice since `v0.1.0` that changed a shipped file, with the L-IDs it applied; `SKILL.md` and `README.md` each gain only the one link; and the test suite still passes
  - allowed_paths: skills/raes-slice/reference.md, skills/raes-slice/CHANGELOG.md, skills/raes-slice/SKILL.md, README.md

- [x] S-0017 | execution | Finish the doc split and add the release-checklist items

  - scope: apply L-013 points 4 and 5, L-014 parts (4) and (5), and L-015 point 2 to the shipped kit. (1) Add an export-ignored `CONTRIBUTING.md` at the root (add `CONTRIBUTING.md export-ignore` to `.gitattributes`) holding the developer material: how to run the tests (the done check from `AGENTS.md`), the roadmap now in the README's "Next steps for the kit" section, that this repo is built with its own pinned last release, and a pointer to `docs/release.md`. (2) In `README.md`, replace the "Next steps for the kit" section with one sentence pointing to `CONTRIBUTING.md` in the raes-lite repository by full URL, because a relative link breaks in release archives. Make the decision-log link name the tag `v0.1.1` instead of `main`: all contract changes since `v0.1.0` are additions, so L-011 makes the next release a PATCH. (3) In `docs/release.md` under "2. Before tagging", add items: rename `## Unreleased` in `skills/raes-slice/CHANGELOG.md` to the new tag; every `Kit` decision accepted since the previous tag is in the changelog with the slice that applied it, or listed under "Accepted, not yet in the kit" (L-014 part 5); `README.md`, `skills/raes-slice/SKILL.md` and `skills/raes-slice/reference.md` are updated for every contract change and every accepted decision that changes the kit (L-013 point 5). Extend the existing install-example item so that the README's decision-log link also names the new tag. (4) In `skills/raes-slice/CHANGELOG.md`, add S-0017 to the Unreleased entry with the L-IDs it applied, and remove the parts of L-013 and L-014 that it applies from "Accepted, not yet in the kit"
  - out_of_scope: the scripts and tests, `SKILL.md`, `reference.md`, every other README section (including install, quickstart, the principles and the slice contract, which `bootstrap-prompt.md:3` relies on), `bootstrap-prompt.md`, `adapters/`, `templates/`, the decision log, `AGENTS.md` (propose its repo-map update in the handoff note), the pinned copy in `.claude/skills/`, creating the tag
  - experiment: `CONTRIBUTING.md` exists and `git check-attr export-ignore` reports it as set; `README.md` no longer has "Next steps for the kit" or the instruction to run the tests, and its decision-log link names `v0.1.1`, not `main`; `docs/release.md` has the three new items and the extended install-example item; the changelog lists S-0017, and its "Accepted, not yet in the kit" list no longer names L-013 or L-014; and the test suite still passes
  - allowed_paths: CONTRIBUTING.md, .gitattributes, README.md, docs/release.md, skills/raes-slice/CHANGELOG.md

- [x] S-0018 | execution | Ship a VERSION file in the release archive

  - scope: add `skills/raes-slice/VERSION` containing `$Format:%(describe)$` and mark it `export-subst` in `.gitattributes`, so `git archive <tag>` writes the tag into it. Check in a throwaway clone that `git archive` of a test tag yields that tag. Update the install and upgrade steps in `README.md`, `skills/raes-slice/reference.md` and `adapters/claude-code/README.md` to say the version is in `VERSION`; add `VERSION` to the archive list in `docs/release.md` step 3; add a new `## Unreleased` entry to the changelog listing S-0018 and its contract change (a new archive file)
  - out_of_scope: the scripts and tests, `SKILL.md`, `bootstrap-prompt.md`, `templates/`, the decision log, the pinned copy in `.claude/skills/`, creating tags
  - experiment: `git archive` of a tag in a scratch clone produces a `VERSION` file containing exactly that tag; the unittest suite still passes
  - allowed_paths: skills/raes-slice/VERSION, .gitattributes, README.md, skills/raes-slice/reference.md, adapters/claude-code/README.md, docs/release.md, skills/raes-slice/CHANGELOG.md

- [x] S-0019 | execution | Make the bootstrap prompt install the skill from a release archive

  - scope: in `bootstrap-prompt.md` step 5, say that the `skills/raes-slice/` folder is copied from a release archive (the output of `git archive <tag>`), not from a git checkout, so its `VERSION` file names the installed version instead of the `$Format:%(describe)$` placeholder (S-0018). Bring the folder's contents list up to date (`SKILL.md`, `reference.md`, `CHANGELOG.md`, `VERSION` and `scripts/`). Add S-0019 to the changelog's `## Unreleased` entry
  - out_of_scope: every other line of `bootstrap-prompt.md`, `README.md`, `reference.md`, `adapters/`, `templates/`, the scripts and tests, `SKILL.md`, the decision log, the pinned copy in `.claude/skills/`, creating tags
  - experiment: `bootstrap-prompt.md` step 5 names a release archive and `VERSION`, lists all five items in the folder, and is the only part of the file that changes; the changelog lists S-0019; the unittest suite still passes
  - allowed_paths: bootstrap-prompt.md, skills/raes-slice/CHANGELOG.md

- [x] S-0020 | review | Test running a slice with every RAES file locally excluded

  - scope: create a disposable git repo with `mktemp -d`, outside this one; using the v0.1.2 scripts run from outside that repo with `PYTHONDONTWRITEBYTECODE=1`, run preflight, baseline, inspection and acceptance for one execution slice and one review slice in two variants: (A) lite layout, with `AGENTS.md`, `docs/pipeline.md` and `docs/decisions.md` at their default paths, all listed in `.git/info/exclude`; (B) config layout, with `raes.config.yaml` at the root and every source role pointing into `.raes/`, all listed in `.git/info/exclude`; record every status, error and warning, and what each variant costs a repo that already has an `AGENTS.md` or `docs/`
  - out_of_scope: any change to scripts, templates or adapters; hash tracking; a versioned sidecar; agents other than Claude Code
  - question: can the full slice flow run unchanged when every RAES file is excluded through `.git/info/exclude`, in the lite layout and in the config layout, and what breaks or gets weaker in each?
  - experiment: in both variants, preflight, inspection and acceptance all succeed; an edit to the excluded decision log shows only as an `IGNORED_PATH_CHANGED` warning; `git status` in the disposable repo shows only the slice's own change
  - allowed_paths: docs/decisions.md

## Handoff Notes

### S-0000

Drafted `AGENTS.md`, `docs/pipeline.md` and `docs/decisions.md` for this repo. The human approved them with edits and renamed `AGENTS.draft.md` to `AGENTS.md`. This slice ran outside the scripts (no preflight, baseline or inspection) and was ticked by hand, as L-008 describes.

- Validation: preflight on a scratch copy returned `ready` and selected S-0000 as a review slice.
- Flags raised: the `Edit(AGENTS.md)` deny rule blocked writing `AGENTS.md`, so the agent wrote a draft for the human to rename. There were two decision logs, settled by L-006.
- Proposed decisions: L-006 (one canonical decision log), L-007 (Python 3.10 or later), L-008 (S-0000 runs outside the scripted flow).
- Experiment held: the agent raised Unknowns U1 to U8 instead of inventing contracts. U4, U5, U6 and U8 are still open.
- Next recommended slice: S-0001.

### S-0001

Removed `"Write(AGENTS.md)"`, the only `Write(` entry, from `adapters/claude-code/settings.example.json`. `adapters/claude-code/README.md` doesn't mention `Write(` rules, so it is unchanged.

- Validation: the example is valid JSON with no `Write(` entries (this failed before the edit). The remaining 11 deny rules match `HEAD` exactly. The unittest suite passes (64 tests). Inspection was `validated` with `in_scope`.
- Experiment held: the JSON stays valid and has no `Write(` entries, and the rules that remain are unchanged. `Write(AGENTS.md)` was the last entry, so the diff also shows the trailing comma coming off `Edit(AGENTS.md)`; the rule itself is unchanged.
- Flags raised:
  - The first acceptance attempt was blocked with `VALIDATION_STATE_STALE`. Running the pinned scripts without `PYTHONDONTWRITEBYTECODE=1` writes `.claude/skills/raes-slice/scripts/__pycache__/`, which is gitignored, and the snapshot picks it up. Rerunning inspection and acceptance with `PYTHONDONTWRITEBYTECODE=1` worked. Inspection still listed `__pycache__/inspect_result.cpython-312.pyc` as untracked. This is the problem S-0003 fixes. Until the pinned copy is refreshed, SKILL.md could tell agents to run the scripts with `PYTHONDONTWRITEBYTECODE=1`.
  - In `docs/decisions.md`, L-006 and L-007 have the status `accept`, but L-009's status list says `accepted`. A human needs to correct the Status cells.
- Proposed decisions: none.
- Next recommended slice: S-0003. It removes the bytecode problem behind the stale-state block above.

### S-0002

Moved L-001 to L-005 from the README's Design decisions table into `docs/decisions.md`, inserted above L-006 in ID order, with the decision wording unchanged. L-002 and L-003 changed from `provisional` to `accepted` (L-009). "Why" is "—", "Date" is 2026-11-09 (commit `657a74f`), and "Revisit when" became "Confirm or overturn when". The bridging sentence above the table was deleted. In `README.md`, the table under "## Design decisions" was replaced with plain text and the full GitHub URL of the log, because `docs/` is export-ignored and a relative link would break in release archives.

- Validation: the experiment check (each of L-001 to L-005 once in `docs/decisions.md`, none in `README.md`, bridging sentence gone, no non-accepted status on those rows) failed before the edits and passed after. The unittest suite passes (64 tests). Inspection was `validated` with `in_scope`.
- Experiment held: every L-001 to L-005 row appears exactly once in `docs/decisions.md`, none remain in `README.md`, and the test suite still passes.
- Flags raised (all settled by the human before the edits):
  - L-001 and L-005 had "—" in Revisit when, which L-009 doesn't allow for `accepted` entries. The human supplied the Confirm or overturn text.
  - Row placement: the human chose to insert above L-006 in ID order. This relies on L-010, which is still `proposed`; the human approved the placement for this slice directly.
  - The bridging sentence was deleted, as the human directed.
  - The README uses a full URL rather than a relative link, as the human directed.
- Proposed decisions: L-010 (append-only means no existing entry is edited or deleted, except the Status cell; adding entries is always allowed). It was added at the human's request, before the baseline.
- Proposed `AGENTS.md` change (the human will make it): line 10 currently reads "`README.md`: direction, principles, slice contract, and (for now) design decisions L-001 to L-005." Suggested: "`README.md`: direction, principles and slice contract. Design decisions live in `docs/decisions.md`."
- Next recommended slice: S-0003. It removes the bytecode problem behind the stale-state block in S-0001.

### S-0003

In `skills/raes-slice/scripts/inspect_result.py`, untracked gitignored paths (from `git ls-files --others --ignored --exclude-standard`) now go into a separate `ignored_files` map in the repository state. They are kept out of `files`, the fingerprint and the change lists. Any ignored path added, edited or deleted between baseline and inspection gets a non-blocking `IGNORED_PATH_CHANGED` warning in `scope_review.warnings`. Repos without git still walk every file. Added `skills/raes-slice/tests/test_ignored_paths.py` (7 tests).

- Validation: four of the new tests failed before the change (3 failures, 1 error) and all 7 pass after. The full unittest suite passes (71 tests: 64 existing plus 7 new). Inspection was `validated` with `in_scope`, with no warnings. All pinned scripts ran with `PYTHONDONTWRITEBYTECODE=1`.
- Experiment held: (1) a new `src/__pycache__/*.pyc` leaves a review slice `validated`, and the fingerprint matches the baseline; (2) editing `.env` produces `IGNORED_PATH_CHANGED` and doesn't appear in the change lists; (3) a force-tracked `settings.local` that matches `*.local` is still reported as `modified`. All existing tests still pass.
- Flags raised: none blocking. Points for the human:
  - The JSON output gained an `ignored_files` map in the repository state and a new `IGNORED_PATH_CHANGED` warning code. Nothing was removed or renamed, but it is a contract addition relevant to U6.
  - Baseline and inspection should come from the same script version. A v0.1.0 baseline still has ignored files in `files`, so the new inspection would report them as `deleted`. Refreshing the pinned copy after a release settles this.
  - Ignored files are still read and hashed for change detection, so large ignored folders cost the same time as before.
- Proposed decisions: none.
- Next recommended slice: S-0006 (stop the scripts from writing bytecode). The pinned copy keeps needing `PYTHONDONTWRITEBYTECODE=1` until the next release refreshes it.

### S-0004

Reordered the table header and the example row in `templates/decisions.template.md` to `ID | Status | Decision | Why | Confirm or overturn when | Date`, matching `docs/decisions.md`. The example row keeps the same six values, including `provisional`, which S-0005 replaces. The text above the table is unchanged.

- Validation: a check for the new header and the reordered example row failed before the edit and passed after. The unittest suite passes (71 tests). Inspection was `validated` with `in_scope`, with no warnings. All pinned scripts ran with `PYTHONDONTWRITEBYTECODE=1`.
- Experiment held: the template has the new header, the example row has the same six values in the new order, and the test suite still passes.
- Ignored-path warnings: none. The pinned copy predates S-0008, so this note doesn't count toward S-0008's experiment.
- Flags raised: none.
- Proposed decisions: none.
- Next recommended slice: S-0005 (define decision statuses in the kit). It edits the same template and depends on this column order.

### S-0005

In `templates/decisions.template.md`, replaced the text above the table with the four L-009 statuses and the Status-cell rule from `docs/decisions.md`, with one change: `superseded by D-xxx` instead of `L-xxx`, to match the template's `D-001` example row. The example row's status changed from `provisional` to `accepted`. The header and column order are unchanged. In `README.md`, the Decision rights bullet "**Decisions can be provisional.** …" was replaced in full with "**Any decision can be overturned:** record the evidence that would confirm or overturn it, then supersede it with a new entry."

- Validation: a check script (no `provisional` in any file `git archive HEAD` exports, the exact four-status list, the Status-cell rule, the example row, the header and the README bullet) failed before the edits (6 failures) and passed after. The unittest suite passes (71 tests). Inspection was `validated` with `in_scope`, with no warnings. All pinned scripts ran with `PYTHONDONTWRITEBYTECODE=1`.
- Experiment held: no shipped file uses `provisional`, the template lists exactly `proposed`, `accepted`, `superseded by D-xxx` and `promoted`, and the test suite still passes.
- Ignored-path warnings: none. The pinned copy predates S-0008, so this note doesn't count toward S-0008's experiment.
- Flags raised (both settled by the human before the edits):
  - README bullet: the human chose to replace the whole bullet and drop "The log stays append-only." The README no longer mentions append-only; the shipped template still states the rule. The new bullet uses a bold phrase and colon, unlike the period style of its neighbours.
  - ID prefix: the human chose `D-xxx` over `L-xxx` or a neutral `<ID>`. No script parses decision IDs, so this is wording only.
- Acceptance: the first attempt was blocked with `VALIDATION_STATE_STALE` (repository fingerprint mismatch). Right afterwards, the pinned `_repository_state` reproduced the inspection fingerprint exactly, and `git status --porcelain --ignored` showed only the two edited files. The second attempt was accepted. The cause wasn't found; something temporary seems to have existed in the repo during the first attempt. If it happens again, record what `git status --porcelain --ignored` shows at the moment of the block.
- Proposed decisions: none.
- Next recommended slice: S-0006 (stop the scripts from writing bytecode).

### S-0006

`preflight.py`, `inspect_result.py` and `accept_slice.py` in `skills/raes-slice/scripts/` each set `sys.dont_write_bytecode = True` after their standard-library imports and before any import of another script. Running them no longer creates `__pycache__/` next to the scripts, whether or not `PYTHONDONTWRITEBYTECODE` is set. The scripts' behavior and JSON output are unchanged. Added `skills/raes-slice/tests/test_no_bytecode.py`, which copies `scripts/` to a temporary folder, runs each script with `--help` with `PYTHONDONTWRITEBYTECODE` and `PYTHONPYCACHEPREFIX` unset, and checks that no `__pycache__/` appears.

- Validation: the new test failed before the change (2 failures) and passes after. The full unittest suite passes (72 tests: 71 existing plus 1 new). Inspection was `validated` with `in_scope`. All pinned scripts ran with `PYTHONDONTWRITEBYTECODE=1`.
- Experiment held, with one nuance. Before the change, `inspect_result.py` wrote `preflight.cpython-312.pyc` and `accept_slice.py` wrote `.pyc` files for both scripts it imports. After the change, neither writes anything. The `preflight.py` case passed even before the change, because it imports no other script. It got the line anyway, as the scope says, so it stays covered if it ever imports one.
- Ignored-path warnings: none. The pinned copy predates S-0008, so this note doesn't count toward S-0008's experiment.
- Flags raised: none blocking. A point for the human: `sys.dont_write_bytecode` applies to the whole process, so anything that imports a script as a module (today, only the test suite) also stops writing bytecode for the rest of that process. It has no effect when the scripts are run from the command line, which is how the skill uses them.
- Proposed decisions: none.
- Next recommended slice: S-0007 (tell users what a version number promises). Once a release includes S-0006 and the pinned copy is refreshed, agents no longer need `PYTHONDONTWRITEBYTECODE=1`.

### S-0007

In `README.md`'s "Using this kit" section, added one paragraph directly after the tagged-release paragraph: "Until 1.0, a MINOR version may change a contract: the slice format, the artifact paths, or the scripts' JSON and flags. Pin a tag, and read the release notes before upgrading." (L-011). It is its own paragraph, so no existing line changed.

- Validation: an experiment check (the sentence appears exactly once, as its own paragraph directly after the tagged-release paragraph; the `README.md` diff only adds lines; no other file changed) failed before the edit (count 0) and passed after. The unittest suite passes (72 tests). Inspection was `validated` with `in_scope`, with no warnings. All pinned scripts ran with `PYTHONDONTWRITEBYTECODE=1`.
- Experiment held: the sentence appears exactly once, directly after the tagged-release paragraph, the diff is two added lines (the sentence and a blank line), and the test suite still passes.
- Ignored-path warnings: none. The pinned copy predates S-0008, so this note doesn't count toward S-0008's experiment.
- Flags raised: none. A point for the human: the sentence's list of contracts (slice format, artifact paths, the scripts' JSON and flags) is narrower than L-011's wording. "Flags" is the only one L-011 doesn't name directly. The sentence was used word for word, as the scope gives it.
- Proposed decisions: none.
- Next recommended slice: S-0008 (show ignored-path warnings at the review gate).

### S-0008

In `skills/raes-slice/SKILL.md`, step 5 (Review gate and acceptance) now starts the summary with every `IGNORED_PATH_CHANGED` warning from inspection, with its path, or a plain statement that there are none. It gives the reason: these warnings are the only sign that a slice wrote to a gitignored file such as `.env`, and `git diff` never shows them. The riskiest change or open question and the inspection status follow. No other step and no script changed.

- Validation: an experiment check (step 5 names `IGNORED_PATH_CHANGED` and covers the no-warnings case, the diff stays inside step 5, no other file changes) failed before the edit (2 failures) and passed after. The unittest suite passes (72 tests). Inspection was `validated` with `in_scope`, with no warnings. All pinned scripts ran with `PYTHONDONTWRITEBYTECODE=1`.
- Experiment: partly checked. `SKILL.md` names `IGNORED_PATH_CHANGED` in step 5, and the test suite still passes. The rest, a review summary that leads with ignored-path warnings, can only be seen in the first slice run after the next release refreshes the pinned copy (S-0009 or later), as the human decided.
- Ignored-path warnings: none. The pinned v0.1.0 inspector predates S-0003 and can't emit them. `git status --porcelain --ignored` was empty before and after.
- Flags raised (both settled by the human before the edit):
  - Order: step 5 used to put the riskiest change first, and the slice puts ignored-path warnings before anything else. The human chose ignored-path warnings first, then the riskiest change or open question, then the inspection status.
  - The experiment's wording, "the first S-0004 or later slice", is stale, because S-0004 to S-0007 ran before this change. The human chose to read it as the first slice run after the pinned copy is refreshed.
- Proposed decisions: none.
- Next recommended slice: S-0009 (settle what the kit expects of the local git repository). If a release and a refresh of the pinned copy happen first, S-0009's summary also tests this slice's experiment.

### S-0009

Answered what RAES Lite assumes about git around a slice, and appended proposed decision L-012 to `docs/decisions.md`. The human agreed with its guidelines at the review gate. No other file changed.

Findings:
- **Branch:** the shipped kit says nothing. The closest it comes is `README.md:101` ("work on a branch"), and that is only for infrastructure work. This repo's flow is written only in `docs/release.md:29-37`, which is export-ignored: the human queues the slice on `main`, creates a `<slice-id>-<short-name>` branch, and commits, pushes and opens the PR after acceptance. In practice, S-0001 to S-0008 each went through a branch and PR, except S-0004, which was committed straight to `main` (`9839755`). Queue commits landed sometimes on `main` (`04cdd02`) and sometimes on slice branches (`d31da7b`, `ce73402`), although `docs/release.md` step 1 says `main`.
- **Clean or committed tree:** the kit says nothing, and the scripts require neither. Dirty state at baseline is recorded as `pre_existing_conditions` and doesn't block; only changes after the baseline count. After acceptance the tree is always dirty: the slice's changes, the ticked checkbox and the handoff note.
- **Fingerprint trap:** the inspection fingerprint includes `git_head` and `git_status`, so staging, committing or switching branches between inspection and acceptance blocks acceptance with `VALIDATION_STATE_STALE`. Inspection itself compares file contents, not `HEAD`, so a commit made before inspection still shows the change.
- **Who commits, push and PR:** the kit says nothing. `AGENTS.md` and `.claude/settings.json` in this repo forbid pushing and tagging, but not committing. The shipped AGENTS template and `settings.example.json` have no rule against pushing. Every commit has the human as author, and slice commits carry a Claude co-author trailer.

- Validation: `validation.json` recorded the slice's own checks: `git status --porcelain` showing only `docs/decisions.md`; the searches of the kit docs, scripts and history; and a throwaway-repo probe with the pinned scripts. The probe showed three things: (A) `git add` after inspection makes acceptance fail with `VALIDATION_STATE_STALE`; (B) a commit between baseline and inspection still reports the file as modified; (C) an untracked file present before baseline is recorded and doesn't block. Inspection was `validated` with `in_scope`. The only warning was `RAES_ARTIFACT_CHANGED` for `docs/decisions.md`, which is expected. Finding: the unittest suite passes (72 tests).
- Experiment partly held. The shipped kit does say nothing about branches or commits, and the answer is a new proposed decision (L-012). But "the scripts only check working-tree state" was wrong: the fingerprint also covers `HEAD` and the staging area.
- Acceptance: the first attempt failed with `VALIDATION_STATE_STALE` because `docs/.decisions.md.swp` appeared after inspection while the human had the file open in vim. After vim was closed, inspection and acceptance were rerun with the same `validation.json`, and the slice was accepted. A vim swap file is the likely cause of the unexplained stale block in S-0005, but that isn't confirmed.
- Ignored-path warnings: none. The pinned v0.1.0 inspector predates S-0003 and can't produce them, so this slice doesn't count toward S-0008's experiment.
- Flags raised: none blocking. At the review gate the human asked two questions (below). In the dry run the agent said the untracked `docs/.pipeline.md.swp` would block inspection. That was wrong: a file present before baseline only blocks if it changes during the slice. The human removed it anyway.
- Proposed decisions: L-012 (git around a slice).
- Proposed `AGENTS.md` change (the human will make it), under Unknowns: "**U9: Decision log and pipeline size.** Agents read `docs/decisions.md` (about 7 KB) and `docs/pipeline.md` (about 26 KB, mostly handoff notes) in full every slice. None yet: revisit when either passes about 20k tokens, or an agent misses a decision. Options: a short index with per-decision detail files, archiving superseded rows (needs a decision superseding L-010), or preflight returning only active entries (a script contract change)."
- Next recommended slices:
  1. A review slice to decide how a decision travels into the shipped kit: how an entry marks "kit" or "this repo only", how it links to the slice and release that applied it (a column, a new status, or release notes that cite L-IDs), and whether adopters get any form of the kit's decision record (`docs/` is export-ignored; see L-006). The status `promoted` already means "an invariant in `AGENTS.md`", so it shouldn't be reused.
  2. Then, once L-012 is accepted, an execution slice that applies it to the kit (README, `SKILL.md`, and "no pushing" in the AGENTS template's Forbidden list), as the first decision promoted the new way.

### S-0010

Added `skills/raes-slice/tests/test_contract_snapshot.py` and the golden file `skills/raes-slice/tests/fixtures/contract.json`. The test rebuilds a snapshot of the contracts listed in `docs/release.md` and fails with a unified diff when it differs from the golden file. The snapshot covers:
- each script's flags and subcommands, from `build_parser()`
- error codes, warning codes (`"code": "X"` dict literals) and result statuses, read from the script source
- the keys `_normalize_validation` reads from `validation.json`
- the slice declaration and body-field patterns, the body field names, the slice types and the backlog headings
- the lite artifact paths
- `SCHEMA_VERSION` and `SUPPORTED_CONTRACT_VERSION`
- the JSON key paths each script prints, nested keys included, collected from 10 runs on temporary copies of the fixtures (preflight ready in both layouts and blocked; baseline; inspect validated, with an invalid baseline, and with unreadable input; accept accepted, blocked, and with unreadable evidence)

Maps keyed by data (`repository.files`, `repository.ignored_files`, `slice.fields`) are recorded as `*`. At the human's request, the test has an update mode: `RAES_UPDATE_CONTRACT=1` rewrites the golden file. The failure message names it and says to list the change in the release notes. No script changed.

- Validation: against a golden file missing `--allowed-path`, the test failed with a diff adding `--allowed-path`. After the golden file was regenerated with the update mode, it passed. The full unittest suite passes (73 tests: 72 existing plus 1 new). Inspection was `validated` with `in_scope`, with no warnings. All pinned scripts ran with `PYTHONDONTWRITEBYTECODE=1`.
- Experiment held: in scratch copies outside the repo, each change failed the test with a diff naming it. Renaming `pending_count` to `pending` in `preflight.py` showed `pipeline.pending_count` → `pipeline.pending`, removing `--allowed-path` showed that flag, and adding a `NEW_TEST_WARNING` warning showed that code. All existing tests still pass.
- Ignored-path warnings: none. The pinned v0.1.0 inspector predates S-0003 and can't produce them, so this slice doesn't count toward S-0008's experiment.
- Flags raised (settled by the human before the slice): the human worried that a golden snapshot would slow down rapid iteration. They chose to keep the slice as written, with the update mode, so an intended contract change costs one command and a diff review. At baseline, codes and `validation.json` keys were taken from the source rather than only from the fixture runs, as recommended in the dry run.
- Limits, for the human:
  - The `errors[]` key lists come only from errors the fixture runs produce. Keys that appear only on rarer errors (`fix`, `declared_contract_version`, `supported_contract_version`) aren't in the snapshot. New error codes are still caught, because codes come from the source.
  - Any `UPPER_SNAKE` string literal in a script counts as an error code. A new constant of that shape that isn't a code fails the test until the golden file is regenerated.
  - Flag entries record argparse class names (`_StoreAction`, `_AppendAction`), which are private to Python but long stable.
  - Not covered: the scripts' exit codes, and the `inspection.json` keys that `accept_slice.py` reads as evidence. `docs/release.md` doesn't list either as a contract.
- Proposed decisions: none.
- Next recommended slice: S-0011 (decide how a decision travels into the shipped kit). A possible later slice: decide whether exit codes and the evidence keys `accept_slice.py` reads belong in `docs/release.md`'s contract list, and add them to the snapshot if so.

### S-0013

In `docs/release.md`, under "Versions", added a paragraph after the release-notes sentence. It names `skills/raes-slice/tests/test_contract_snapshot.py`, gives the update command (`cd skills/raes-slice/tests && RAES_UPDATE_CONTRACT=1 PYTHONDONTWRITEBYTECODE=1 python3 -m unittest test_contract_snapshot`), and says to review the diff of `tests/fixtures/contract.json`, decide PATCH or MINOR, and note the change in the slice's handoff note. Under "2. Before tagging", added a checklist item after the version-number item: "The release notes list every contract change", with `git diff <previous-tag> -- skills/raes-slice/tests/fixtures/contract.json` in a `sh` block. No other file changed.

- Validation: an experiment check (each required phrase in the "Versions" section, the checklist item with the `git diff` command in "2. Before tagging", and `git status` showing only `docs/release.md`) failed before the edit (6 failures) and passed after. The unittest suite passes (73 tests). Inspection was `validated` with `in_scope`, with no warnings. All pinned scripts ran with `PYTHONDONTWRITEBYTECODE=1`.
- Experiment held: `docs/release.md` names the test, the update command and the golden-file diff, the Before-tagging list has the new item, no other file changed, and the test suite still passes.
- Ignored-path warnings: none. The pinned v0.1.0 inspector predates S-0003 and can't produce them, so this slice doesn't count toward S-0008's experiment. `git status --porcelain --ignored` showed only `docs/release.md` at acceptance.
- Flags raised: none. A point for the human: the golden file was added after v0.1.0, so the first `git diff v0.1.0 -- …contract.json` shows the whole file as new rather than a list of changes. For that release, list the contract changes from the handoff notes of S-0003 (the `ignored_files` map and `IGNORED_PATH_CHANGED`) and S-0010 instead. The checklist wording was kept as the scope gives it.
- Proposed decisions: none.
- Next recommended slice: S-0011 (decide how a decision travels into the shipped kit).

### S-0014

Answered what the shipped kit should document for users, and where, and appended proposed decision L-013 to `docs/decisions.md`. No other file changed. L-013 stays `proposed`. At the review gate the human confirmed the slice, and was told that confirming it doesn't accept L-013.

Findings:
- **Who `README.md` serves:** three audiences, plus agents. Lines 1–131 are the reasoning behind the kit, for adopters weighing it. Lines 118–148 are layout and install, for users. Lines 150–159 are the roadmap and test instructions, for kit developers. `bootstrap-prompt.md:3` also sends the agent to the README for the principles and slice contract, so any restructure has to keep those there or update the bootstrap.
- **Adopter-critical facts that exist only in export-ignored files:**
  - the git rules (L-012)
  - Python 3.10 or later (L-007). Shipped files say only "python3".
  - the upgrade steps (`docs/release.md` step 5)
  - the contract list (`docs/release.md:11-16`; `README.md:137` names part of it)
  - the causes of `VALIDATION_STATE_STALE` (handoff notes only)
  - release notes: none ship. `README.md:137` says to read them, and `gh release create` is optional (`docs/release.md:67`).
- **Wrong for someone using a release archive:**
  - `README.md:156` says to run the tests, which `.gitattributes` leaves out.
  - `README.md:152` links to the decision log on `main`, not the installed version.
  - `bootstrap-prompt.md:14` installs only `.claude/skills/raes-slice/SKILL.md`, while `adapters/claude-code/README.md:10` copies the whole folder, which the scripts need. Followed literally, the bootstrap gives an install without scripts.
- **Where docs are read:** after install, the adopter's repo holds only `AGENTS.md`, `docs/`, `CLAUDE.md` and `.claude/skills/raes-slice/`. The README and anything else at the kit's root stay wherever the kit was extracted. This is why L-013 puts the docs people need while running a slice inside `skills/raes-slice/`.
- **The v0.1.0 archive** has 23 entries, the same as the archive of `HEAD`.

- Validation: `validation.json` recorded the slice's own checks:
  - `git status --porcelain --ignored` showed only `docs/decisions.md`
  - the decision-log diff removed no lines (L-010)
  - the v0.1.0 and `HEAD` archive listings ran
  - searches of the extracted archive for each topic ran
  - every planned read ran

  Inspection was `validated` with `in_scope`. The only warning was `RAES_ARTIFACT_CHANGED` for `docs/decisions.md`, which is expected. Finding: the unittest suite passes (73 tests).
- Experiment held: five adopter-critical facts live only in export-ignored files (at least three were predicted), and `README.md:156` is wrong for archive users. Caveat: the agent knew about `README.md:156` and the export-ignored upgrade steps before writing the experiment, so that half was not a blind prediction. The Python 3.10 gap and the bootstrap mismatch were new.
- Ignored-path warnings: none. The pinned v0.1.0 inspector predates S-0003 and can't produce them.
- Flags raised: none blocking. `git tag --list` is denied by the local permission settings, so the latest tag came from `git describe --tags --abbrev=0` (`v0.1.0`, which matches the pinned `VERSION`).
- Proposed decisions: L-013 (shipped docs split by where they're read). The open choice for the human is where the docs for running slices go: inside `skills/raes-slice/` (recommended) or a top-level `guide/` folder.
- Effect on queued slices: if L-013 is accepted, S-0012's README paragraph about git should move to the skill's reference file. That needs a human edit to S-0012's scope.
- Next recommended slices:
  1. S-0011 (decide how a decision travels into the shipped kit), as queued.
  2. New execution slices to queue:
     - make `bootstrap-prompt.md:14` install the whole skill folder. This one doesn't depend on L-013.
     - once L-013 is accepted, add `skills/raes-slice/reference.md` (Python 3.10, causes of stale-state blocks, upgrading)
     - add a shipped `CHANGELOG.md` and the two release-checklist items
     - fix `README.md` for archive users, and move the developer sections to an export-ignored `CONTRIBUTING.md`

### S-0015

In `bootstrap-prompt.md` step 5 (line 14), replaced "installing the skill at `.claude/skills/raes-slice/SKILL.md`" with "copying the whole `skills/raes-slice/` folder (`SKILL.md` and `scripts/`) to `.claude/skills/raes-slice/`", matching `adapters/claude-code/README.md:10`. Followed literally, the bootstrap now installs the scripts the skill runs. No other line or file changed.

- Validation: an experiment check (step 5 doesn't name `.claude/skills/raes-slice/SKILL.md`, and does name `skills/raes-slice/`, `scripts/` and `.claude/skills/raes-slice/`; the diff is one hunk at line 14; `git status --porcelain --ignored` shows only `bootstrap-prompt.md`) failed before the edit (6 failures) and passed after. The first run after the edit failed on a bug in the check itself: it compared the git hunk header exactly, and git adds context text to the header. It was fixed to compare only the line ranges. The unittest suite passes (73 tests). Inspection was `validated` with `in_scope`, with no warnings. All pinned scripts ran with `PYTHONDONTWRITEBYTECODE=1`.
- Experiment held: `bootstrap-prompt.md` no longer names `.claude/skills/raes-slice/SKILL.md` as the install target, it names the `skills/raes-slice/` folder and its `scripts/`, only step 5 changed, and the test suite still passes.
- Ignored-path warnings: none. The pinned v0.1.0 inspector predates S-0003 and can't produce them. `git status --porcelain --ignored` showed only `bootstrap-prompt.md` before acceptance.
- Flags raised: none. A point for the human: "the whole `skills/raes-slice/` folder" includes `tests/` when it's copied from a git checkout, but not from a release archive, where `tests/` is export-ignored. The adapter README has the same ambiguity. The wording was kept parallel to it, inside the slice's scope. If L-013 is accepted, the skill's reference file or install notes could say that `tests/` isn't needed.
- Proposed decisions: none.
- Next recommended slice: S-0011 (decide how a decision travels into the shipped kit), as queued.

### S-0011

Answered how an accepted decision reaches the shipped kit, and appended proposed decision L-014 to `docs/decisions.md`. No other file changed. L-014 stays `proposed`. At the review gate the human confirmed the slice, and was told that confirming it doesn't accept L-014.

Findings:
- **Tracing L-009 and L-011:** neither can be traced from the log alone. L-009's row names no slice. L-011's row names S-0003, but only as evidence that contracts still change; S-0007 applied it. L-012 cites S-0004 and S-0009, also as evidence. So an S-ID in a row doesn't say whether that slice applied the decision. The only traces run backwards and outside the log: S-0005's scope and commit `35e7db3` say "apply L-009", and S-0007's scope and commit `027fc17` name L-011. S-0002 (`7e69ff9`) applied L-001 to L-005 by moving them out of the README.
- **Releases:** no release has shipped any accepted decision. `v0.1.0` (`7e2b275`) predates every slice, and the 55 commits since then change 8 shipped files with no new tag.
- **What adopters get:** in `v0.1.0`, adopters did get L-001 to L-005, as a table in `README.md`. S-0002 replaced it with a link to `main`. Today no shipped file names an L-ID, and L-007 (Python 3.10) appears in no shipped file.
- **Kit or repo:** adding a column would mean editing every existing row, which L-010 forbids. L-014's Why classifies the existing entries:
  - Repo: L-006
  - Kit and repo: L-010
  - Kit: all the others
- **Status:** a "shipped" status fails L-009's test, because it changes nothing an agent does. `promoted` stays reserved for invariants.

- Validation: `validation.json` recorded the slice's own checks:
  - `git status --porcelain --ignored` showed only `docs/decisions.md`
  - the decision-log diff added one line and removed none (L-010)
  - the history and tag queries ran
  - the S-ID and L-ID traces across the log, pipeline scopes and commit messages ran
  - the `v0.1.0` README and S-0002 diff were read
  - the archive search of `HEAD` and every planned read ran

  Inspection was `validated` with `in_scope`. The only warning was `RAES_ARTIFACT_CHANGED` for `docs/decisions.md`, which is expected. Finding: the unittest suite passes (73 tests).
- Experiment held: neither L-009 nor L-011 can be traced from the log to the slice and release that shipped it, so the answer is a new proposed decision (L-014), not a wording rule. A further finding: S-IDs that do appear in rows (L-011, L-012) point to evidence, not to the slice that applied the decision.
- Ignored-path warnings: none. The pinned v0.1.0 inspector predates S-0003 and can't produce them. `git status --porcelain --ignored` showed only `docs/decisions.md` before acceptance.
- Flags raised: at the start, the slice was on `main`, against L-012 point 1. The human created `s-0011-decision-travel` before preflight. In the dry run, the agent flagged that L-014 would depend on the still-proposed L-013. L-014 states that dependency: without a shipped `CHANGELOG.md` (L-013 point 3), its release link has no home.
- Proposed decisions: L-014 (how a decision reaches the shipped kit: a `Kit:`/`Repo:` prefix on new entries, "apply L-xxx" in the applying slice's scope and commit, L-IDs per slice in the shipped changelog, and a release-checklist item; no new status, no new column).
- Effect on queued slices: if L-014 is accepted, S-0012's scope already says "apply L-012 to the shipped kit", which matches part (2). Its commit message should name L-012.
- Next recommended slices:
  1. The human decides on L-013 and L-014. L-014 depends on L-013 point 3.
  2. S-0012 (tell adopters what the kit expects of git), as queued. Its README paragraph may move to the skill's reference file if L-013 is accepted, which needs a human edit to its scope.
  3. Once both are accepted, an execution slice to add `CHANGELOG.md` with a first entry covering the slices since `v0.1.0`, and the release-checklist items from L-013 and L-014 part (5).

### S-0012

Applied L-012 to the shipped kit. `skills/raes-slice/SKILL.md` has a new "Git around a slice" section between Setup and step 1, with all five of L-012's points: (1) the human starts each slice on its own branch, from an up-to-date default branch, before preflight; (2) the tree needn't be clean at baseline, because pre-existing changes are recorded as `pre_existing_conditions`; (3) nobody stages, commits or switches branches between inspection and acceptance, because the fingerprint covers `HEAD` and the index and any of these gives `VALIDATION_STATE_STALE`; (4) the changes, the ticked checkbox and the handoff note go into one commit after step 6, which the agent makes only when the human asks; (5) pushing, PRs, merging and tagging are human steps. Step 6 gained one line pointing to the section. `templates/AGENTS.template.md` gained "No pushing, and no creating or moving git tags." in its Forbidden list. No other step of `SKILL.md` changed.

- Validation: the experiment check (a scratch script that looks for each point inside the section, checks where the section sits, checks the step 6 pointer and the template line) failed with 8 failures before the edits and passed after. The unittest suite passes (73 tests). Inspection was `validated` with `in_scope`, with no warnings. Only the two allowed paths changed.
- Experiment held: all five of L-012's points appear in `SKILL.md`, the template's Forbidden list includes no pushing, and the test suite still passes.
- Ignored-path warnings: none. `git status --porcelain --ignored` showed only the two allowed files before acceptance.
- Flags raised: in the dry run, the agent flagged that the scope named three of L-012's points while the experiment required all five, and that "every other step of `SKILL.md`" didn't say where the text could go. The human chose all five points in one section after Setup, plus a one-line pointer in step 6.
- Open point: preflight doesn't check the branch, so point (1) is guidance only. Enforcing it would be a script change.
- Proposed decisions: none.
- Commit: per L-014 part (2), the commit message should name L-012.
- Next recommended slice: none is queued. Suggested: an execution slice that applies L-013 and L-015 to the shipped kit by adding `skills/raes-slice/reference.md` (git expectations, the Python 3.10 minimum, causes of `VALIDATION_STATE_STALE`, upgrading) and `skills/raes-slice/CHANGELOG.md` with a first entry covering everything since `v0.1.0`. The pinned copy in `.claude/skills/` still lacks this section until the next release refreshes it.

### S-0016

Applied L-013, L-014 part (3) and L-015 to the shipped kit, and carried L-007 and L-012 into it. Added `skills/raes-slice/reference.md` with four sections: git around a slice (L-012's five points, with the reasons), the Python 3.10 minimum (L-007), the causes of `VALIDATION_STATE_STALE`, and how to upgrade an installed kit. Added `skills/raes-slice/CHANGELOG.md` with an `## Unreleased` entry covering everything since `v0.1.0`. It has four sections:
- **Contract changes:** all additions. S-0003 added `ignored_files` and `IGNORED_PATH_CHANGED`, and this slice adds two files to the archive.
- **Slices:** all 11 execution slices that changed a shipped file, each with the L-IDs it applied and their one-line summaries. Under S-0002 it lists the L-001 to L-005 that were removed from the README.
- **Other changes:** commits `d9a555b` and `9279a39`.
- **Accepted, not yet in the kit:** L-008, L-010, the rest of L-013, and L-014 part 4.

It ends with a stub `## v0.1.0` entry. `SKILL.md` gained one line at the end of Setup, pointing to `reference.md`. `README.md:137` now links "release notes" to `skills/raes-slice/CHANGELOG.md` with a relative path.

- Validation: a scratch experiment check had 37 failures before the edits and passed after. It checked that both files exist and aren't export-ignored, the four topics, every slice and its L-IDs, the accepted-not-yet list, the one-line diffs in `SKILL.md` and `README.md`, and that only the allowed paths changed. The unittest suite passes (73 tests). Inspection was `validated` with `in_scope`, with no warnings.
- Experiment held: both files are inside `skills/raes-slice/` and `git check-attr export-ignore` leaves them unspecified. `reference.md` covers all four topics. The changelog names S-0001 to S-0008, S-0012, S-0015 and S-0016 with their L-IDs (S-0010 and S-0013 changed only export-ignored files). `SKILL.md` and `README.md` each gained only the one link. The test suite still passes.
- Ignored-path warnings: none. The pinned `v0.1.0` inspector can't produce them. `git status --porcelain --ignored` showed only the four allowed files before acceptance.
- Flags raised (all settled by the human before baseline, who chose the agent's recommendations):
  - The changelog heading is `## Unreleased`, to be renamed at tag time. All contract changes are additions, so L-011 makes the next tag a PATCH (`v0.1.1`).
  - The changelog lists S-0016 as applying L-007, L-012, L-013 and L-014 part 3, and describes L-015 as the repo decision that chose the file locations. The scope said "apply" only for L-013, L-014(3) and L-015 (L-015 point 6).
  - Commits `d9a555b` and `9279a39` changed `README.md` without a slice. They're listed under "Other changes".
  - The "Accepted, not yet in the kit" list is the agent's judgment. L-008 is listed because no shipped file says S-0000 runs without the scripts.
- Correction during the slice: `reference.md` first blamed a "type annotation" for the Python 3.10 failure. `accept_slice.py:20` builds a type alias at module load, so the wording was fixed.
- Proposed decisions: none.
- Commit: per L-014 part (2), the commit message should name L-007, L-012, L-013, L-014 and L-015.
- Next recommended slices:
  1. Release-checklist items in `docs/release.md` (L-013 point 5 and L-014 part 5). These cover renaming `## Unreleased` at tag time, checking the accepted-not-yet list, and updating user docs for contract changes.
  2. `CONTRIBUTING.md`: move the README's developer material there and fix `README.md:156` for archive users (L-013 point 4, L-015 point 2).
  3. Make the README's decision-log link name a tag instead of `main` (L-014 part 4).

### S-0017

Applied L-013 points 4 and 5, L-014 parts 4 and 5, and L-015 point 2 to the shipped kit. Added `CONTRIBUTING.md` at the root, export-ignored through a new `.gitattributes` line. It covers how the repo is built with its own pinned release, the done check, a pointer to `docs/release.md`, and the roadmap from the README. The README's first "Next steps" bullet (where the scripts came from, and how to run their tests) became the "Running the tests" section. In `README.md`, "Next steps for the kit" is replaced by `## Contributing` with one sentence linking to `CONTRIBUTING.md` on `main` by full URL. The decision-log link now names `v0.1.1`. In `docs/release.md`, "2. Before tagging" gained three items (rename `## Unreleased`, account for every accepted `Kit` decision, update `README.md`, `SKILL.md` and `reference.md`), and the install-example item now also updates the decision-log link to the new tag. Step 3's list of files that shouldn't be in the archive now names `CONTRIBUTING.md`. The changelog gained an S-0017 entry, and "Accepted, not yet in the kit" now lists only L-008 and L-010.

- Validation: a scratch experiment check had 19 failures before the edits and passed after. It checked the `CONTRIBUTING.md` content and its export-ignore attribute, the README heading, links and the absence of `unittest`, the four checklist items and step 3, the changelog entry and accepted-not-yet list, and that only the allowed paths changed. The unittest suite passes (73 tests). Inspection was `validated` with `in_scope`, with no warnings.
- Experiment held: `git check-attr export-ignore CONTRIBUTING.md` reports `set`. The README no longer has "Next steps for the kit" or the test instruction, and its log link names `v0.1.1`. `docs/release.md` has the three new items and the extended install-example item. The changelog lists S-0017, its accepted-not-yet list no longer names L-013 or L-014, and the test suite still passes.
- Ignored-path warnings: none. The pinned `v0.1.0` inspector can't produce them. `git status --porcelain --ignored` showed only the five allowed files before acceptance.
- Flags raised (settled by the human before baseline): once `CONTRIBUTING.md` is export-ignored, `README.md:137` and `docs/release.md` step 3 would no longer list every file left out of releases. The human chose to update `release.md` step 3 in this slice and leave the README line for a follow-up. The human also approved the `## Contributing` heading and linking to `CONTRIBUTING.md` on `main`, not a tag.
- Open point: the `v0.1.1` log link is broken until that tag is pushed.
- Proposed decisions: none.
- Proposed `AGENTS.md` changes (the human will make them): in the Repo map, add "`CONTRIBUTING.md`: developer material (tests, roadmap, release pointer), export-ignored." In the `.gitattributes` line, add `CONTRIBUTING.md` to the list of export-ignored dev files.
- Commit: per L-014 part (2), the commit message should name L-013, L-014 and L-015.
- Next recommended slices:
  1. Add `CONTRIBUTING.md` to the list of files left out of releases in `README.md:137` ("Using this kit").
  2. Then release `v0.1.1` by following `docs/release.md`, and refresh the pinned copy.

### S-0018

Added `skills/raes-slice/VERSION` containing `$Format:%(describe)$`, marked `export-subst` in `.gitattributes`, so `git archive` writes the tag into it (git 2.32 or later). The README's install paragraph (`README.md:135`) now says the installed version is in `skills/raes-slice/VERSION`, replacing "Record the version you installed". In `reference.md`, the install list includes `VERSION`, a new paragraph says what it holds and that a git checkout shows the placeholder, and upgrade step 1 points to it. `adapters/claude-code/README.md` says to copy the skill from a release archive so `VERSION` names the version. In `docs/release.md`, step 3 checks that the archived `VERSION` reads `vX.Y.Z`, and step 4 no longer writes `VERSION` by hand. The changelog has a new `## Unreleased` entry with the contract change (a new archive file, an addition) and S-0018.

- Validation: a scratch experiment check had 11 failures before the edits and passed after. The unittest suite passes (73 tests). Inspection was `validated` with `in_scope`, with no warnings.
- Experiment held, tested indirectly as the human chose (option a), because creating a tag, even in a scratch repo, is forbidden. In a scratch clone with `VERSION` committed, `git archive HEAD` wrote `v0.1.1-2-g8750df1`, matching `git describe --tags`, while the checkout copy kept the placeholder. `git log -1 --format='%(describe)' v0.1.1` printed exactly `v0.1.1`, the same placeholder evaluated on a tagged commit. The direct check comes when `v0.1.2` is tagged, through the new item in `docs/release.md` step 3.
- Ignored-path warnings: none. The pinned `v0.1.0` inspector can't produce them. `git status --porcelain --ignored` showed only the seven allowed files before acceptance.
- Flags raised (settled by the human before baseline):
  - The experiment needed a test tag, which `AGENTS.md` forbids and the deny rules blocked. The human chose option (a), testing without a tag.
  - The human approved removing the now-redundant `echo vX.Y.Z > .claude/skills/raes-slice/VERSION` from `docs/release.md` step 4, which widened the scope's wording from step 3 to steps 3 and 4.
- Open points:
  - Unverified: whether GitHub's "Download ZIP" expands `%(describe)`. Adopters who download a ZIP instead of running `git archive` may see the placeholder.
  - `bootstrap-prompt.md` (out of scope) copies `skills/raes-slice/` without saying it must come from a release archive. From a git checkout, `VERSION` holds the placeholder.
  - The scratch clone used for the probe is still in the session scratchpad, outside the repo. The safety check stopped its removal.
- Proposed decisions: none.
- Next recommended slices:
  1. Refresh the pinned copy to `v0.1.1` (`docs/release.md` step 4, done by the human as its own change), so later slices get ignored-path warnings and don't need `PYTHONDONTWRITEBYTECODE=1`.
  2. Make `bootstrap-prompt.md` step 5 say to copy the skill from a release archive, so `VERSION` is filled in.

### S-0019

In `bootstrap-prompt.md` step 5 (line 14), the skill folder's contents list now reads `SKILL.md`, `reference.md`, `CHANGELOG.md`, `VERSION` and `scripts/`, up from `SKILL.md` and `scripts/`. A new sentence says to copy it from a release archive (the output of `git archive <tag>`), not from a git checkout, so that `VERSION` names the installed version instead of the `$Format:%(describe)$` placeholder (S-0018). The changelog's `## Unreleased` entry lists S-0019 under Slices. It's not a contract change. No other line or file changed.

- Validation: a scratch experiment check had 8 failures before the edits and passed after. It checked that step 5 names a release archive, `git archive`, a git checkout and all five items; that the `bootstrap-prompt.md` diff is one hunk at line 14; that S-0019 is in the changelog's Slices list and not under Contract changes; and that only the two allowed paths changed. The unittest suite passes (73 tests). Inspection was `validated` with `in_scope`, with no warnings.
- Experiment held: step 5 names a release archive and `VERSION` and lists all five items, it is the only part of the file that changed, the changelog lists S-0019, and the test suite still passes.
- Ignored-path warnings: none. The pinned `v0.1.0` inspector can't produce them. `git status --porcelain --ignored` showed only the two allowed files before acceptance.
- Flags raised: none.
- Open point: still unverified, whether GitHub's "Download ZIP" expands `%(describe)`. Step 5 names `git archive` explicitly for that reason.
- Proposed decisions: none.
- Next recommended slices:
  1. Refresh the pinned copy to `v0.1.1` (`docs/release.md` step 4, done by the human as its own change, writing `VERSION` by hand this once, because the `v0.1.1` archive has no `VERSION`).
  2. Release `v0.1.2` with S-0018 and S-0019, and check through step 3 that the archived `VERSION` reads `v0.1.2`. That is the direct test of S-0018's experiment.

### S-0020

Answered whether the full slice flow runs unchanged when every RAES file is excluded through `.git/info/exclude`, and appended proposed decision L-016 to `docs/decisions.md`. No other file changed. L-016 stays `proposed`. At the review gate the human confirmed the slice, and was told that confirming it doesn't accept L-016.

What ran: a probe script in the session scratchpad ran the pinned v0.1.2 scripts, from outside every repo and with `PYTHONDONTWRITEBYTECODE=1`, against throwaway repos made with `mktemp -d`. At the human's request, each variant also got a sub-case where the repo already tracks its own `AGENTS.md` and `docs/guide.md`. A lite run with tracked RAES files served as a control.
- Main runs (lite excluded and config excluded, each with and without that pre-existing `AGENTS.md` and `docs/`, plus the control): each ran an execution slice (S-0001, edits `src/app.py`), then a simulated human commit, then a review slice (S-0002, appends to the decision log).
- Negative runs (each excluded layout and the control): a review slice that edits `AGENTS.md`; a review slice that edits the pipeline; a decision-log edit after inspection; a review slice that writes to `src/`.

Findings:
- **Main runs:** every preflight was `ready`, every inspection `validated` with no errors, every acceptance `accepted`, and every checkbox was ticked. The review slice's decision-log edit gave only `IGNORED_PATH_CHANGED`. In the tracked control, the same edit gives `UNEXPLAINED_CHANGE` and `RAES_ARTIFACT_CHANGED`.
- **Weaker when excluded:**
  - A review slice that edits an excluded `AGENTS.md` (or `.raes/AGENTS.md`) is `validated` and accepted, with only `IGNORED_PATH_CHANGED`. The control was `blocked` with `REVIEW_SLICE_CHANGED_UNPERMITTED_PATH`. `RAES_ARTIFACT_CHANGED` never fires for an excluded artifact.
  - A decision-log edit after inspection doesn't block acceptance. The control was blocked with `VALIDATION_STATE_STALE`.
  - Ticked checkboxes, handoff notes and decisions never reach git. `git clean -ndX` lists them all for removal. A new worktree doesn't have them, so preflight there gives `MISSING_CONFIG`, or `MISSING_ARTIFACT` when a tracked `AGENTS.md` exists.
- **Still holds:** an edit to the excluded pipeline is blocked with `PIPELINE_CHANGED_BEFORE_ACCEPTANCE`, because the inspector compares the pipeline file's hash directly. A review slice that writes to tracked `src/` is still blocked.
- **Cost for a repo that already has an `AGENTS.md` or `docs/`:**
  - Lite: excluding a tracked `AGENTS.md` does nothing. RAES text merged into it showed ` M AGENTS.md` in every `git status`, and it was recorded as a pre-existing condition at every baseline. `docs/pipeline.md` and `docs/decisions.md` can be excluded on their own inside a tracked `docs/`.
  - Config: the tracked `AGENTS.md` and `docs/` stay untouched.

- Validation: `validation.json` recorded the slice's own checks:
  - `git status --porcelain --ignored` showed only `docs/decisions.md`
  - the decision-log diff added one line and removed none (L-010)
  - the probe ran all 8 cases
  - the 39 throwaway directories were all under `$TMPDIR`, outside the repo, and were removed

  Inspection was `validated` with `in_scope`. The only warning was `RAES_ARTIFACT_CHANGED` for `docs/decisions.md`, which is expected. Finding: the unittest suite passes (73 tests).
- Experiment: partly held.
  - Held: in both layouts, preflight, inspection and acceptance all succeed, and the decision-log edit shows only as `IGNORED_PATH_CHANGED`.
  - Held without a pre-existing tracked `AGENTS.md`: `git status` shows only the slice's own change (` M src/app.py` for the execution slice, nothing for the review slice).
  - Failed in the lite layout with a tracked `AGENTS.md`: ` M AGENTS.md` stays in `git status`.
  - The experiment didn't predict the three weaknesses above.
- Ignored-path warnings in this repo: none.
- Flags raised:
  - In the dry run, the rescope was uncommitted. The human committed it as `2c0ba29` after baseline and before inspection. The pipeline content matched preflight's hash, so inspection and acceptance weren't affected. The first `git status` check failed because it still expected the rescope to be uncommitted. The check was corrected and rerun.
  - The human asked for the sub-case with a pre-existing tracked `AGENTS.md` and `docs/` (dry-run flag 3).
- Open points:
  - Untested: how Claude Code finds `.raes/AGENTS.md` without a tracked `CLAUDE.md` that imports it.
  - The probe script and its results are in the session scratchpad, outside the repo.
- Proposed decisions: L-016 (excluding RAES files is supported but weaker; use the config layout under `.raes/`; document the weakened guarantees in `reference.md`; whether the inspector should snapshot ignored artifact paths is left to the human).
- Next recommended slices:
  1. The human decides on L-016, including its point (4).
  2. If L-016 is accepted, an execution slice that applies it to the shipped kit: a "Keeping RAES files out of git" section in `skills/raes-slice/reference.md`, and a changelog entry.
  3. A review slice on how Claude Code finds `.raes/AGENTS.md` without tracked files, for example from user-level memory or a local, untracked instructions file.
