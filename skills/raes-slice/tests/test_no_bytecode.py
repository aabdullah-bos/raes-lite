from __future__ import annotations

import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path


SKILL_ROOT = Path(__file__).resolve().parents[1]
SCRIPTS = SKILL_ROOT / "scripts"
SCRIPT_NAMES = ("preflight.py", "inspect_result.py", "accept_slice.py")


def environment_that_allows_bytecode() -> dict[str, str]:
    env = dict(os.environ)
    env.pop("PYTHONDONTWRITEBYTECODE", None)
    env.pop("PYTHONPYCACHEPREFIX", None)
    return env


class ScriptsWriteNoBytecodeTests(unittest.TestCase):
    def test_running_each_script_creates_no_pycache_next_to_it(self) -> None:
        for name in SCRIPT_NAMES:
            with self.subTest(script=name), tempfile.TemporaryDirectory() as temporary:
                scripts = Path(temporary) / "scripts"
                shutil.copytree(SCRIPTS, scripts, ignore=shutil.ignore_patterns("__pycache__"))
                completed = subprocess.run(
                    [sys.executable, str(scripts / name), "--help"],
                    cwd=temporary,
                    env=environment_that_allows_bytecode(),
                    text=True,
                    stdout=subprocess.PIPE,
                    stderr=subprocess.PIPE,
                )
                self.assertEqual(completed.returncode, 0, completed.stderr)
                pycache = scripts / "__pycache__"
                if pycache.exists():
                    self.fail(f"{name} wrote {sorted(p.name for p in pycache.iterdir())}")


if __name__ == "__main__":
    unittest.main()
