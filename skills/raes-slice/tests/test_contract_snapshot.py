"""Fail when a script contract changes, so every contract change is a deliberate one.

The test rebuilds a snapshot of the contracts listed in `docs/release.md` from the
current scripts and compares it with the golden file `fixtures/contract.json`:

- the slice declaration format and body field names
- the lite artifact paths
- every script's subcommands and flags (from its argparse parser)
- the JSON keys each script writes (by running it against copies of the fixtures)
- the keys `inspect_result.py` reads from `validation.json`
- every warning, error and status code (from the script source)
- `SCHEMA_VERSION` and `SUPPORTED_CONTRACT_VERSION`

When a contract change is intended, regenerate the golden file and review its diff:

    RAES_UPDATE_CONTRACT=1 PYTHONDONTWRITEBYTECODE=1 python3 -m unittest test_contract_snapshot

Then list the change in the release notes (PATCH for additions, MINOR for breaking
changes before 1.0; see L-011).
"""

from __future__ import annotations

import argparse
import ast
import difflib
import json
import os
import re
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from typing import Any

from helpers import copy_fixture, initialize_git, run_git


SKILL_ROOT = Path(__file__).resolve().parents[1]
SCRIPTS = SKILL_ROOT / "scripts"
GOLDEN = Path(__file__).resolve().parent / "fixtures" / "contract.json"
UPDATE_ENV = "RAES_UPDATE_CONTRACT"
SCRIPT_NAMES = ("preflight", "inspect_result", "accept_slice")
sys.path.insert(0, str(SCRIPTS))

import accept_slice  # noqa: E402
import inspect_result  # noqa: E402
import preflight  # noqa: E402


# Maps whose keys are data (file paths, declared field names), not contract names.
# Their values are still walked, under a `*` segment.
DATA_KEYED_MAPS = {"repository.files", "repository.ignored_files", "slice.fields"}
CODE_PATTERN = re.compile(r"^[A-Z][A-Z0-9]*(?:_[A-Z0-9]+)+$")
# Result statuses are lowercase identifiers. This leaves out git porcelain values
# such as "??", which `inspect_result.py` also stores under a "status" key.
STATUS_PATTERN = re.compile(r"^[a-z][a-z_]*$")


# --- CLI flags -----------------------------------------------------------------

def parser_contract(parser: argparse.ArgumentParser) -> dict[str, Any]:
    flags: dict[str, Any] = {}
    subcommands: dict[str, Any] = {}
    for action in parser._actions:
        if isinstance(action, argparse._HelpAction):
            continue
        if isinstance(action, argparse._SubParsersAction):
            for name, subparser in action.choices.items():
                subcommands[name] = parser_contract(subparser)
            continue
        name = max(action.option_strings, key=len) if action.option_strings else action.dest
        flags[name] = {
            "action": type(action).__name__,
            "choices": list(action.choices) if action.choices is not None else None,
            "default": action.default,
            "required": action.required,
        }
    result: dict[str, Any] = {"flags": flags}
    if subcommands:
        result["subcommands"] = subcommands
    return result


# --- Codes and inputs read from source -----------------------------------------

def _tree(name: str) -> ast.Module:
    return ast.parse((SCRIPTS / f"{name}.py").read_text(encoding="utf-8"))


def _constant_str(node: ast.AST | None) -> str | None:
    return node.value if isinstance(node, ast.Constant) and isinstance(node.value, str) else None


def source_codes(name: str) -> dict[str, list[str]]:
    """Warning codes are `"code": "X"` dict literals; statuses are `"status"` values;
    every other UPPER_SNAKE string literal is an error code."""
    tree = _tree(name)
    warnings: set[str] = set()
    statuses: set[str] = set()
    candidates: set[str] = set()
    for node in ast.walk(tree):
        if isinstance(node, ast.Dict):
            for key, value in zip(node.keys, node.values):
                if _constant_str(key) == "code" and _constant_str(value):
                    warnings.add(_constant_str(value))
                if _constant_str(key) == "status" and _constant_str(value):
                    statuses.add(_constant_str(value))
        elif isinstance(node, ast.Assign):
            if any(isinstance(target, ast.Name) and target.id == "status" for target in node.targets):
                if _constant_str(node.value):
                    statuses.add(_constant_str(node.value))
        value = _constant_str(node)
        if value and CODE_PATTERN.fullmatch(value):
            candidates.add(value)
    return {
        "errors": sorted(candidates - warnings),
        "statuses": sorted(status for status in statuses if STATUS_PATTERN.fullmatch(status)),
        "warnings": sorted(warnings),
    }


def validation_input_keys() -> list[str]:
    """Keys `_normalize_validation` reads from each `validation.json` entry (`raw.get(...)`)."""
    tree = _tree("inspect_result")
    function = next(
        node for node in ast.walk(tree)
        if isinstance(node, ast.FunctionDef) and node.name == "_normalize_validation"
    )
    keys = set()
    for node in ast.walk(function):
        if (
            isinstance(node, ast.Call)
            and isinstance(node.func, ast.Attribute)
            and node.func.attr == "get"
            and isinstance(node.func.value, ast.Name)
            and node.func.value.id == "raw"
            and node.args
            and _constant_str(node.args[0])
        ):
            keys.add(_constant_str(node.args[0]))
    return sorted(keys)


def slice_format() -> dict[str, Any]:
    tree = _tree("preflight")
    headings = set()
    slice_types: set[str] = set()
    for node in ast.walk(tree):
        if isinstance(node, ast.Compare):
            for comparator in node.comparators:
                text = _constant_str(comparator)
                if text and text.startswith("## "):
                    headings.add(text)
            if isinstance(node.left, ast.Name) and node.left.id == "slice_type":
                for comparator in node.comparators:
                    if isinstance(comparator, ast.Set):
                        slice_types.update(_constant_str(item) for item in comparator.elts)
    return {
        "body_field_pattern": preflight.SLICE_FIELD_PATTERN.pattern,
        "body_fields": list(preflight.SLICE_FIELDS),
        "declaration_pattern": preflight.SLICE_DECLARATION_PATTERN.pattern,
        "headings": sorted(headings),
        "slice_id_pattern": preflight.SLICE_ID_PATTERN.pattern,
        "slice_types": sorted(slice_types),
    }


# --- JSON output keys, from running the scripts --------------------------------

def key_paths(value: Any, prefix: str = "") -> set[str]:
    paths: set[str] = set()
    if isinstance(value, dict):
        for key, child in value.items():
            path = f"{prefix}.*" if prefix in DATA_KEYED_MAPS else (f"{prefix}.{key}" if prefix else key)
            paths.add(path)
            paths |= key_paths(child, path)
    elif isinstance(value, list):
        for item in value:
            paths |= key_paths(item, f"{prefix}[]")
    return paths


def run_script(name: str, *args: str) -> dict[str, Any]:
    environment = {**os.environ, "PYTHONDONTWRITEBYTECODE": "1"}
    completed = subprocess.run(
        [sys.executable, str(SCRIPTS / f"{name}.py"), *args],
        check=False,
        text=True,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        env=environment,
    )
    try:
        return json.loads(completed.stdout)
    except json.JSONDecodeError as error:
        raise AssertionError(
            f"{name}.py {' '.join(args)} did not print JSON (exit {completed.returncode}):\n{completed.stderr}"
        ) from error


def make_lite(project: Path) -> Path:
    (project / "raes.config.yaml").unlink()
    (project / "AGENTS.md").write_text("# Agents\n", encoding="utf-8")
    return project


def output_keys(workspace: Path) -> dict[str, list[str]]:
    """Run each script through every result shape it can print and record the key paths."""
    outputs: dict[str, dict[str, Any]] = {}

    def write(path: Path, value: Any) -> str:
        path.write_text(json.dumps(value), encoding="utf-8")
        return str(path)

    # preflight: config layout, lite layout, blocked.
    config_project = copy_fixture(workspace / "config")
    outputs["preflight.ready_config"] = run_script("preflight", "--project-root", str(config_project))
    blocked_project = copy_fixture(workspace / "blocked", "malformed-pipeline")
    outputs["preflight.blocked"] = run_script("preflight", "--project-root", str(blocked_project))

    # A lite git project with pre-existing changes (a staged rename and an untracked file)
    # and an ignored file, so that every nested repository key appears.
    project = make_lite(copy_fixture(workspace / "lite"))
    (project / ".gitignore").write_text(".env\n", encoding="utf-8")
    (project / ".env").write_text("TOKEN=before\n", encoding="utf-8")
    (project / "src" / "notes.txt").write_text("tracked\n", encoding="utf-8")
    initialize_git(project)
    run_git(project, "mv", "src/notes.txt", "src/notes-renamed.txt")
    (project / "scratch.txt").write_text("pre-existing\n", encoding="utf-8")

    preflight_result = run_script("preflight", "--project-root", str(project))
    outputs["preflight.ready_lite"] = preflight_result
    baseline = run_script("inspect_result", "baseline", "--project-root", str(project))
    outputs["inspect_result.baseline"] = baseline

    # Changes of every kind: modified (a RAES artifact), added, deleted, renamed,
    # untracked, and an ignored path.
    with (project / "docs" / "decisions.md").open("a", encoding="utf-8") as handle:
        handle.write("\nA change.\n")
    (project / "src" / "added.py").write_text("ADDED = True\n", encoding="utf-8")
    run_git(project, "add", "src/added.py")
    (project / "src" / "calculator.py").rename(project / "src" / "calc.py")
    (project / "scratch.txt").unlink()
    (project / "new-untracked.txt").write_text("new\n", encoding="utf-8")
    (project / ".env").write_text("TOKEN=after\n", encoding="utf-8")

    validation = [{"command": "true", "source": "test", "exit_code": 0, "result": "passed", "output": ""}]
    paths = {
        "baseline": write(workspace / "baseline.json", baseline),
        "preflight": write(workspace / "preflight.json", preflight_result),
        "validation": write(workspace / "validation.json", validation),
    }
    inspection = run_script(
        "inspect_result", "inspect", "--project-root", str(project),
        "--baseline-json", paths["baseline"], "--preflight-json", paths["preflight"],
        "--validation-json", paths["validation"], "--scope-decision", "in_scope",
    )
    outputs["inspect_result.inspect"] = inspection
    outputs["inspect_result.inspect_invalid_baseline"] = run_script(
        "inspect_result", "inspect", "--project-root", str(project),
        "--baseline-json", paths["preflight"], "--preflight-json", paths["preflight"],
        "--validation-json", paths["validation"],
    )
    outputs["inspect_result.inspect_unreadable_input"] = run_script(
        "inspect_result", "inspect", "--project-root", str(project),
        "--baseline-json", str(workspace / "missing.json"), "--preflight-json", paths["preflight"],
        "--validation-json", paths["validation"],
    )

    evidence = write(workspace / "inspection.json", inspection)
    slice_id = preflight_result["slice"]["id"]
    outputs["accept_slice.accepted"] = run_script(
        "accept_slice", "--project-root", str(project), "--evidence-json", evidence, "--slice-id", slice_id,
    )
    outputs["accept_slice.blocked"] = run_script(
        "accept_slice", "--project-root", str(project), "--evidence-json", evidence, "--slice-id", slice_id,
    )
    outputs["accept_slice.unreadable_evidence"] = run_script(
        "accept_slice", "--project-root", str(project),
        "--evidence-json", str(workspace / "missing.json"), "--slice-id", slice_id,
    )

    expected_status = {
        "preflight.ready_config": "ready",
        "preflight.ready_lite": "ready",
        "preflight.blocked": "blocked",
        "inspect_result.baseline": "baseline",
        "inspect_result.inspect": "validated",
        "accept_slice.accepted": "accepted",
    }
    for run, status in expected_status.items():
        if outputs[run].get("status") != status:
            raise AssertionError(f"Scenario {run} printed status {outputs[run].get('status')!r}, expected {status!r}")
    return {run: sorted(key_paths(result)) for run, result in sorted(outputs.items())}


# --- Snapshot --------------------------------------------------------------------

def build_snapshot() -> dict[str, Any]:
    modules = {"preflight": preflight, "inspect_result": inspect_result, "accept_slice": accept_slice}
    with tempfile.TemporaryDirectory() as directory:
        keys = output_keys(Path(directory))
    return {
        "cli": {f"{name}.py": parser_contract(modules[name].build_parser()) for name in SCRIPT_NAMES},
        "codes": {f"{name}.py": source_codes(name) for name in SCRIPT_NAMES},
        "lite_artifact_paths": dict(preflight.LITE_SOURCES),
        "json_output_keys": keys,
        "slice_format": slice_format(),
        "validation_json_input_keys": validation_input_keys(),
        "versions": {
            "SCHEMA_VERSION": inspect_result.SCHEMA_VERSION,
            "SUPPORTED_CONTRACT_VERSION": preflight.SUPPORTED_CONTRACT_VERSION,
        },
    }


def render(snapshot: dict[str, Any]) -> str:
    return json.dumps(snapshot, indent=2, sort_keys=True) + "\n"


class ContractSnapshotTests(unittest.TestCase):
    def test_script_contracts_match_golden_file(self) -> None:
        current = render(build_snapshot())
        if os.environ.get(UPDATE_ENV) == "1":
            GOLDEN.write_text(current, encoding="utf-8")
        self.assertTrue(GOLDEN.exists(), f"Missing {GOLDEN.name}. Create it with {UPDATE_ENV}=1.")
        golden = GOLDEN.read_text(encoding="utf-8")
        if current != golden:
            diff = "".join(
                difflib.unified_diff(
                    golden.splitlines(keepends=True),
                    current.splitlines(keepends=True),
                    fromfile=f"{GOLDEN.name} (golden)",
                    tofile="current scripts",
                )
            )
            self.fail(
                "A script contract changed (see docs/release.md, Versions).\n"
                f"{diff}\n"
                f"If the change is intended, rerun with {UPDATE_ENV}=1 to update {GOLDEN.name}, "
                "and list the change in the release notes."
            )


if __name__ == "__main__":
    unittest.main()
