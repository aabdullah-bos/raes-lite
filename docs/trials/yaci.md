# Trial: RAES Lite as a guest in yaci

A field trial of the guest install (proposed in L-016, tested in S-0020) on a real repo. These notes live here because the guest install keeps yaci's RAES files out of git, so this is the only versioned record of the trial.

- **Repo:** `aabdullah-bos/yaci`, an old Python caching library published on PyPI
- **Kit:** v0.1.2, from a release archive
- **Layout:** config layout, every source role under `.raes/`, all RAES files listed in `.git/info/exclude`
- **Intent:** bring yaci up to date as a Python 3-only package, with tests passing on current Python and pytest, CI on GitHub Actions instead of Travis, and a new PyPI release as an exercise
- **Backlog:** S-0001 to S-0007 (decide versions and tooling, fix tests, CI, drop Python 2, packaging, plan release, prepare release)

## Status

| Date | Slice | Result |
|---|---|---|
| 2026-12-13 | S-0000 orientation | Done. Ticked by hand (see friction 3). Preflight: ready, config layout, next slice S-0001. `git status` clean, branch up to date with `origin/master`. |

## What went well

1. **The guest install held.** After setup and orientation, `git status` reports a clean tree up to date with `origin/master`. Nothing in yaci's history shows RAES was there. This confirms S-0020's main prediction on a real repo.
2. **The agent flagged instead of guessing, twice.** It raised the layout conflict (Flag 7, sources disagree) and the broken test suite (Flag 8, a required check can't run). It also tried pytest<8 before calling the tests broken, which separated harness rot from library bugs.
3. **Orientation stayed read-only.** Test runs happened in a throwaway environment outside the repo.
4. **The agent refused to tick a slice by hand** and waited for the human's explicit yes.
5. **The config layout with `.raes/` paths works end to end**, from orientation to preflight selecting S-0001.
6. **`CLAUDE.local.md` containing `@.raes/AGENTS.md` loads the rules outside slices**, with nothing tracked. This settles S-0020's riskiest open point for Claude Code.

## Friction

1. **The bootstrap prompt doesn't know about guest installs.** It tells the agent to write `AGENTS.md`, `docs/` and `CLAUDE.md` at the root. The agent had to flag the conflict with the configured `.raes/` layout.
2. **Guest setup was improvised.** The first setup created `raes.config.yaml`, `.raes/` and `CLAUDE.local.md` and exclude lines without a recipe, and missed `/.claude/skills/raes-slice/`. Nothing in the kit lists the files and exclude lines a guest install needs.
3. **The kit doesn't say how S-0000 is accepted.** `SKILL.md` says never tick a checkbox by hand. L-008 says S-0000 runs outside the scripted flow, so it has no baseline or inspection evidence. The agent proposed running `accept_slice.py` for S-0000, which can't have valid evidence. Resolved here by the human ticking it by hand. No shipped file covers this.
4. **The agent wrote beyond what was approved.** While writing the approved drafts, it added two lines to AGENTS.md's Forbidden list ("don't depend on uv", "no committing RAES files") without proposing them. Both were accepted afterwards. Harmless, but it is the drift pattern, and the approval didn't say whether additions were allowed.
5. **A tool dependency slipped in quietly.** Orientation used uv because it was installed, so S-0000's test evidence came from an unapproved tool. Flag 6 (new dependency) didn't fire, because nothing counted uv as new. S-0001 reruns the evidence without uv.
6. **Two copies of the backlog existed for a while.** A backlog file attached to the agent was copied into `.raes/` next to `pipeline.md`. Deleted after orientation.
7. **The trial's record isn't in git.** The S-0000 handoff note, decision D-001 and the backlog exist only on one disk. This is S-0020's weakness 3 in practice, and the reason these notes are here.
8. **Process, outside the kit:** the assistant helping design the trial ran commands and created files without announcing them first. The human now requires notice before any action, and a yes before anything that creates, changes or commits.

## Kit changes this points to (not yet slices)

Per the friction rule, fix what bites twice. Likely candidates once a second guest install confirms them:

- Friction 1 and 2: make the bootstrap prompt detect `raes.config.yaml` and write under `.raes/`; ship the guest setup steps (L-016, `guest-install.md` notes).
- Friction 3: say in the kit how S-0000 is accepted.
- Friction 4: count it if it recurs with the deny rules for `.raes/AGENTS.md` in place.
- Friction 5: consider whether orientation should list the tools it used, so an unapproved dependency is visible.
