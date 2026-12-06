# Changelog

The release notes for the RAES Lite kit, one entry per tag, newest first. Each entry lists every contract change, the slices it contains, and the design decisions (L-IDs) each slice applied, with the decision's one-line summary. The full decision log is `docs/decisions.md` in the raes-lite repository, which isn't part of the kit.

The contracts are the slice declaration line and its body fields, the lite artifact paths (`AGENTS.md`, `docs/pipeline.md`, `docs/decisions.md`), the scripts' JSON output and the `validation.json` they read, the scripts' command-line flags, and what a release archive contains. Until 1.0, a MINOR version may change a contract.

## Unreleased

### Contract changes

All are additions. None removes or renames anything.

- **Release archive:** `skills/raes-slice/` now also contains `VERSION`. `git archive` writes the tag into it (git 2.32 or later), so an installed kit names its own version. In a git checkout it reads `$Format:%(describe)$` (S-0018).

### Slices

- **S-0018:** added `VERSION`, filled in by `git archive`. The README, `reference.md` and the Claude Code adapter say where the installed version is. Applied no decision.
- **S-0019:** the bootstrap prompt says to copy the skill folder from a release archive, so `VERSION` names the installed version, and lists everything in the folder. Applied no decision.

## v0.1.1

Everything since `v0.1.0`.

### Contract changes

All are additions. None removes or renames anything.

- **Inspection JSON:** the repository state has a new `ignored_files` map. Untracked gitignored files go there instead of into `files`, and they're left out of the fingerprint and the change lists (S-0003).
- **New warning code:** `IGNORED_PATH_CHANGED`, a non-blocking warning for each untracked gitignored path that changed between baseline and inspection (S-0003).
- **Release archive:** `skills/raes-slice/` now also contains `reference.md` and `CHANGELOG.md` (S-0016).

### Slices

- **S-0001:** removed the `Write(AGENTS.md)` deny rule from `adapters/claude-code/settings.example.json`. `Edit(...)` rules already cover writes, and `Write(...)` rules cause a startup warning. Applied no decision.
- **S-0002:** replaced the README's table of design decisions with a link to the decision log. Applied L-001 to L-005, which moved out of the README into the log (L-006: `docs/decisions.md` is the single canonical decision log). In `v0.1.0`, the README listed them:
  - L-001: slices use stable IDs, `- [ ] <id> | <type> | <label>`.
  - L-002: two slice types, execution and review. A review slice may run commands, read-only queries and disposable environments.
  - L-003: the orientation slice (S-0000) is how RAES is applied to an existing repo.
  - L-004: the pipeline file is frozen during a slice. `accept_slice.py` ticks the checkbox, and the handoff note is written afterwards.
  - L-005: `allowed_paths` (globs the scripts check) is a separate body line from `scope` (prose for people).
- **S-0003:** inspection reports untracked gitignored files separately, so caches such as `__pycache__/` never block a slice or make evidence stale (see Contract changes). Applied no decision.
- **S-0004:** the decisions template's columns are now `ID | Status | Decision | Why | Confirm or overturn when | Date`. Applied no decision.
- **S-0005:** the decisions template defines the four statuses, and the README says any decision can be overturned. Applied L-009: statuses are `proposed`, `accepted`, `superseded by` and `promoted`, `provisional` is dropped, and every accepted entry names what would confirm or overturn it.
- **S-0006:** the scripts no longer write `__pycache__/`, whether or not `PYTHONDONTWRITEBYTECODE` is set. Applied no decision.
- **S-0007:** the README says what a version number promises. Applied L-011: before 1.0, PATCH covers fixes and additions that break no contract, MINOR may break a contract, and release notes list every contract change.
- **S-0008:** at the review gate, `SKILL.md` lists every `IGNORED_PATH_CHANGED` warning first, or says there are none. Applied no decision.
- **S-0012:** `SKILL.md` has a "Git around a slice" section, and the AGENTS template forbids pushing and tagging. Applied L-012: each slice runs on its own branch; nobody stages, commits or switches branches between inspection and acceptance; one commit per slice, made by the agent only when asked; pushing, PRs, merging and tagging are human steps.
- **S-0015:** the bootstrap prompt installs the whole `skills/raes-slice/` folder, not only `SKILL.md`, so the scripts are installed too. Applied no decision.
- **S-0016:** added `reference.md` and this changelog. `SKILL.md` links to `reference.md`, and the README links to the changelog. Applied L-007 (the scripts need Python 3.10 or later), L-012 (git around a slice, restated in `reference.md`), L-013 (shipped docs are split by where they're read; the docs for running a slice ship inside `skills/raes-slice/`) and L-014 part 3 (each changelog entry lists its slices and the L-IDs they applied). File locations follow L-015, a decision about this repository.
- **S-0017:** moved the README's developer material (how to run the tests, which release archives don't contain, and the roadmap) to `CONTRIBUTING.md` in the raes-lite repository, which isn't part of the kit. The README links to it, and its link to the decision log names `v0.1.1` instead of `main`. The repository's release checklist gained items for this changelog and for user docs. Applied L-013 points 4 and 5 (developer material leaves the README; the release checklist covers the changelog entry and updating user docs for every contract change and kit decision) and L-014 parts 4 and 5 (the README's link to the decision log names the tag; before tagging, every accepted kit decision is in the changelog or listed as not yet in the kit). The file's location follows L-015, a decision about this repository.

### Other changes

- `d9a555b`: the README says that `AGENTS.md`, `CLAUDE.md`, `docs/` and `.claude/` are for developing the kit and are left out of releases.
- `9279a39`: removed a reference to an unknown project from the README's next steps.

### Accepted, not yet in the kit

- **L-008:** S-0000 (orientation) runs outside the scripted flow, with no preflight, baseline or inspection. No shipped file says so yet.
- **L-010:** in the decision log, "append-only" means no existing entry is edited or deleted, except that a human may change its Status cell; adding entries is always allowed. The decisions template states the rule but not this definition.

## v0.1.0

The first release.
