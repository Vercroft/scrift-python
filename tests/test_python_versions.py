"""The supported Python versions, stated in every place that names one.

``requires-python`` promises the oldest Python to customers. mypy must check against it, the
package is developed on it, and CI must test from it upwards. Nothing else makes them agree.
"""

import re
import tomllib
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PYPROJECT = tomllib.loads((ROOT / "pyproject.toml").read_text())
CI = (ROOT / ".github" / "workflows" / "ci.yml").read_text()


def _oldest() -> str:
    match = re.fullmatch(r">=(\d+\.\d+\.\d+)", PYPROJECT["project"]["requires-python"])
    assert match is not None, "requires-python is one lower limit, with its patch version"
    return match[1]


def test_development_runs_on_the_oldest_supported_python() -> None:
    assert (ROOT / ".python-version").read_text().strip() == _oldest()


def test_mypy_checks_against_the_oldest_supported_python() -> None:
    assert _oldest().startswith(PYPROJECT["tool"]["mypy"]["python_version"] + ".")


def test_ci_tests_from_the_oldest_supported_python_upwards() -> None:
    match = re.search(r"^ +python: \[(.+)\]$", CI, re.MULTILINE)
    assert match is not None, "ci.yml has no python: [...] matrix on one line"
    assert match[1].replace('"', "").split(", ")[0] == _oldest()


def test_the_lowest_versions_run_on_the_oldest_supported_python() -> None:
    assert re.findall(r"uv venv --python (\S+)", CI) == [_oldest()]
