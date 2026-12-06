# Contributing to RAES Lite

This file is for developing the kit. It is left out of release archives, like `AGENTS.md`, `CLAUDE.md`, `docs/` and `.claude/`.

## How this repo is built

The kit is built with itself. Work happens in RAES slices queued in `docs/pipeline.md`, with decisions in `docs/decisions.md` and the rules in `AGENTS.md`.

- `skills/raes-slice/` is the version under development: the product.
- `.claude/skills/raes-slice/` is a pinned copy of the last release (see its `VERSION` file). It is the tool that checks the work. Never edit it during a slice. It is refreshed only after a release, as its own change.

## Running the tests

The deterministic scripts in `skills/raes-slice/scripts/` (`preflight.py`, `inspect_result.py`, `accept_slice.py`) were copied from `projects/raes-codex` in the [raes repository](https://github.com/aabdullah-bos/raes) and adapted for the lite layout, slice body fields and review-slice path rules. Their tests live in `skills/raes-slice/tests/`, which release archives don't contain, so run them from a clone of this repository:

```sh
cd skills/raes-slice && PYTHONDONTWRITEBYTECODE=1 python3 -m unittest discover -s tests
```

This is the done check every slice must pass.

## Releasing

Releases are git tags, made by a human. The checklist (versions, tagging, the changelog, refreshing the pinned copy) is in [`docs/release.md`](docs/release.md).

## Roadmap

- **Add adapters** for Codex and Copilot.
- **Migrate existing projects.** They need stable slice IDs, so the scripts can parse them.
- **Deferred: ship the kit as an installable plugin** instead of files to copy. For Claude Code, that means a `.claude-plugin/plugin.json` manifest, `skills/raes-slice/`, and a setup skill that replaces the copy steps in `bootstrap-prompt.md`, installed from a marketplace and pinned to a version. Installed plugins live outside the project, so they don't show up in the inspection snapshot, a slice can't edit them, and copies can't drift. Each provider (Codex, Copilot) needs its own packaging. Revisit once tagged releases exist.
