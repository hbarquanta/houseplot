"""Smoke test of houseplot: every tracked Python file compiles (catches syntax errors in scripts no other
test imports). Replace or extend with real tests: each test checks one thing, and a new test is seen failing
once (break the code on purpose) before it counts."""
import py_compile
import subprocess
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
FILES = subprocess.run(["git", "ls-files", "*.py"], cwd=ROOT, capture_output=True, text=True).stdout.splitlines()


@pytest.mark.parametrize("rel", FILES or ["tests/test_smoke.py"])
def test_python_file_compiles(rel, tmp_path):
    py_compile.compile(str(ROOT / rel), cfile=str(tmp_path / "x.pyc"), doraise=True)
