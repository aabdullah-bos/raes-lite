# Release checklist

How a change to the kit goes from a slice to a tagged release, and then into the pinned copy that checks the next slices. This file is for developing the kit and is left out of releases.

Agents in this repo can't tag or push (see `.claude/settings.json`). The human does every step marked **(you)**.

## Versions

Tags use `vMAJOR.MINOR.PATCH`. The kit is public, so assume people you don't know use it. The rules follow semantic versioning, including its convention for versions below 1.0 (L-011).

The contracts are:
- the slice declaration line and its body fields
- the lite artifact paths (`AGENTS.md`, `docs/pipeline.md`, `docs/decisions.md`)
- the scripts' JSON output and the `validation.json` they take as input
- the scripts' command-line flags
- what a release archive contains

**Before 1.0 (now):**
- **PATCH**: fixes, wording changes, and additions that break no contract, such as a new JSON field, a new warning code or a new optional slice field.
- **MINOR**: any change that breaks a contract: removing or renaming something, changing what it means, or moving an artifact path.

**From 1.0:** PATCH for fixes, MINOR for additions, MAJOR for breaking changes.

At every version, the release notes list every contract change, whether it adds something or breaks something.

`skills/raes-slice/tests/test_contract_snapshot.py` fails when a contract changes. If the change is intended, regenerate the golden file with `cd skills/raes-slice/tests && RAES_UPDATE_CONTRACT=1 PYTHONDONTWRITEBYTECODE=1 python3 -m unittest test_contract_snapshot`, review the diff of `tests/fixtures/contract.json`, decide PATCH or MINOR, and note the change in the slice's handoff note.

## 1. Work slices (agent and you)

For each slice that goes into the release:

1. **(you)** Queue the slice in `docs/pipeline.md` on `main`. Never edit the pipeline during a slice.
2. **(you)** Create a branch:
   ```sh
   git switch main && git pull && git switch -c <slice-id>-<short-name>
   ```
3. **(agent)** Run `/raes-slice --dry-run`. Check that it picked the slice you meant, with the right scope.
4. **(agent)** Run `/raes-slice`. At the review gate, **(you)** read the diff and answer yes or no. After a yes, `accept_slice.py` ticks the slice and the agent writes the handoff note.
5. **(you)** Commit, push and open a PR. Merge it when you're satisfied.

## 2. Before tagging (you)

On an up-to-date `main`:

- [ ] Every slice meant for this release is ticked (`[x]`), and none has a handoff note starting with `BLOCKED:`.
- [ ] The done check passes:
  ```sh
  cd skills/raes-slice && PYTHONDONTWRITEBYTECODE=1 python3 -m unittest discover -s tests
  ```
- [ ] The working tree is clean (`git status`).
- [ ] The version number follows the rules above.
- [ ] The release notes list every contract change. To find them:
  ```sh
  git diff <previous-tag> -- skills/raes-slice/tests/fixtures/contract.json
  ```
- [ ] In `skills/raes-slice/CHANGELOG.md`, `## Unreleased` is renamed to the new tag (for example `## v0.1.1`).
- [ ] Every `Kit` decision accepted since the previous tag is either in the changelog with the slice that applied it, or listed there under "Accepted, not yet in the kit" (L-014 part 5).
- [ ] `README.md`, `skills/raes-slice/SKILL.md` and `skills/raes-slice/reference.md` are updated for every contract change and every accepted decision that changes the kit (L-013 point 5).
- [ ] If you want the README's install example to name the new version, update it now in its own commit. In the same commit, make the README's decision-log link name the new tag.

## 3. Tag and publish (you)

```sh
git tag -a vX.Y.Z -m "<one-line summary>"
git push origin vX.Y.Z
git archive vX.Y.Z | tar -t
```

- [ ] The archive contains only the kit: `README.md`, `LICENSE`, `bootstrap-prompt.md`, `templates/`, `adapters/` and `skills/raes-slice/` without `tests/`. `skills/raes-slice/VERSION` reads `vX.Y.Z` (check with `git archive vX.Y.Z skills/raes-slice/VERSION | tar -xO`). There should be no `AGENTS.md`, `CLAUDE.md`, `CONTRIBUTING.md`, `docs/` or `.claude/`. If anything is wrong, fix `.gitattributes` and tag a new PATCH version. Don't move an existing tag.
- [ ] Optional: `gh release create vX.Y.Z --notes "<what changed, which slices>"`.

## 4. Refresh the pinned copy (you, as its own change)

Until this step, slices are still checked by the previous release.

```sh
git switch main && git pull && git switch -c refresh-pinned-vX.Y.Z
T=$(mktemp -d)
git archive vX.Y.Z skills/raes-slice | tar -x -C "$T"
rm -rf .claude/skills/raes-slice
cp -R "$T/skills/raes-slice" .claude/skills/
git add -A && git commit -m "Refresh pinned skill to vX.Y.Z"
git push -u origin HEAD
```

- [ ] With the new copy, preflight returns `ready`: `python3 .claude/skills/raes-slice/scripts/preflight.py --project-root .`
- [ ] Open a PR, review the diff (it should touch only `.claude/skills/raes-slice/`), and merge it.

Do this step yourself. The deny rules stop Claude's file-editing tools from changing `.claude/skills/`, but they don't stop shell commands such as `cp`.

## 5. Update the repos that use the kit (you, when you choose)

In each repo that has the kit installed, replace `.claude/skills/raes-slice/` from the new tag in the same way. Include the version in the commit message, so you always know which version each repo runs. Read the release notes first when the version is MINOR or MAJOR.
