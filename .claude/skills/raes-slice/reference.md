# RAES slice reference

This is for the person or agent running a slice. It sits next to `SKILL.md` and is copied with it, so it always matches the scripts you have installed. What changed in each version is in `CHANGELOG.md`, in this same folder.

## Git around a slice

These are the same rules as the "Git around a slice" section of `SKILL.md`, with the reasons.

1. **Start each slice on its own branch.** The human creates it from an up-to-date default branch, before preflight. Preflight doesn't check the branch.
2. **The tree doesn't have to be clean at baseline.** Anything already changed or untracked is recorded as `pre_existing_conditions`. Only changes made after the baseline count. A file that was there before the baseline blocks the slice only if it changes during the slice.
3. **Between inspection and acceptance, nobody stages, commits or switches branches.** The inspection fingerprint covers `HEAD` and the index (`git status`) as well as file contents, so any of these blocks acceptance with `VALIDATION_STATE_STALE`. A commit made before inspection is fine: inspection compares file contents, so the change still shows.
4. **One commit per slice, after the handoff note.** The slice's changes, the ticked checkbox and the handoff note go into one commit. The agent makes that commit only when the human asks.
5. **Pushing, PRs, merging and tagging are human steps.** The AGENTS template's Forbidden list says "No pushing, and no creating or moving git tags."

## Python version

The scripts need **Python 3.10 or later**, plus `git`. They use only the standard library. On older versions, `accept_slice.py` fails as soon as it loads, because it builds a type alias from `str | os.PathLike[str]` when the module loads. Check with `python3 --version`.

## Why acceptance fails with VALIDATION_STATE_STALE

`accept_slice.py` compares the repository with the snapshot taken at inspection. Any difference blocks acceptance with `VALIDATION_STATE_STALE`. The usual causes:

- **The pipeline file changed** after inspection. Don't edit `docs/pipeline.md` until acceptance has ticked the checkbox.
- **A file changed after inspection.** This covers every tracked file and every untracked file that isn't gitignored. Look for files your tools write without asking, such as editor swap files (vim's `.<name>.swp`) or a formatter run on save. Close the editor, or add the pattern to `.gitignore`.
- **Someone staged, committed or switched branches** after inspection (see point 3 above).

Untracked gitignored files don't count. When one changes during the slice, inspection reports it as a non-blocking `IGNORED_PATH_CHANGED` warning instead. In `v0.1.0`, gitignored files did count, so running the scripts without `PYTHONDONTWRITEBYTECODE=1` could cause this error by writing `__pycache__/`. Later versions don't write bytecode at all.

To find the cause, run `git status --porcelain --ignored` right after the failure. Fix it, then rerun inspection and acceptance. You can reuse the same `validation.json` if the checks are still true.

## Upgrading an installed kit

The kit is installed by copying this folder (`SKILL.md`, `reference.md`, `CHANGELOG.md`, `VERSION` and `scripts/`) into your repo, for example to `.claude/skills/raes-slice/`. `tests/` isn't needed and isn't in release archives.

`VERSION` holds the installed version, for example `v0.1.2`. `git archive` writes the tag into it (git 2.32 or later). In a git checkout of the kit it reads `$Format:%(describe)$` instead, so install from a release archive, as in step 3.

1. Read `CHANGELOG.md` in the new version, from your installed version (in `VERSION`) up. Before 1.0, a MINOR version may change a contract: the slice format, the artifact paths, or the scripts' JSON and flags.
2. Upgrade between slices, never during one. A baseline and an inspection must come from the same version of the scripts.
3. Replace the whole folder from the new tag:
   ```sh
   T=$(mktemp -d)
   git -C <kit-checkout> archive <tag> skills/raes-slice | tar -x -C "$T"
   rm -rf .claude/skills/raes-slice
   cp -R "$T/skills/raes-slice" .claude/skills/
   ```
4. Commit the change on its own, with the version in the commit message, so you always know which version each repo runs.
5. Check that preflight still returns `ready`: `python3 .claude/skills/raes-slice/scripts/preflight.py --project-root .`
