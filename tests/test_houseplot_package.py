"""houseplot as a public package: a plain install needs only the light dependencies, heavy ones stay optional."""
import subprocess
import sys
import tomllib
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PROJECT = tomllib.loads((ROOT / "pyproject.toml").read_text())["project"]
LIGHT = {"matplotlib", "cycler", "numpy"}
HEAVY = ("ovito", "ase")         # Pillow is not listed: matplotlib itself requires and imports it


def test_plain_install_needs_only_light_packages():
    assert set(PROJECT["dependencies"]) == LIGHT


def test_structure_renders_are_an_optional_extra():
    assert {"ovito", "ase", "pillow"} <= set(PROJECT["optional-dependencies"]["render"])


def test_import_loads_no_heavy_package():
    # importing houseplot (and its TikZ writer) must not pull in OVITO or ASE
    code = ("import sys; sys.path.insert(0, %r); import houseplot, houseplot.tikz; "
            "print(','.join(m for m in %r if m in sys.modules))") % (str(ROOT / "src"), HEAVY)
    out = subprocess.run([sys.executable, "-c", code], capture_output=True, text=True, check=True).stdout.strip()
    assert out == ""


def test_licence_is_mit():
    assert PROJECT["license"] == "MIT"
    assert (ROOT / "LICENSE").read_text().startswith("MIT License")
