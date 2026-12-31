"""Fail unless each runtime dependency is installed in the lowest version pyproject.toml promises.

uv passes over a version that has no wheel for this Python and takes the next one, without a word.
A promise that no customer can install would then pass the tests with a newer version.
"""

import re
import sys
import tomllib
from importlib.metadata import version
from pathlib import Path

PYPROJECT = Path(__file__).resolve().parents[1] / "pyproject.toml"


def main() -> str | None:
    """Return what is wrong, or None."""
    wrong = []
    for dependency in tomllib.loads(PYPROJECT.read_text())["project"]["dependencies"]:
        match = re.match(r"([\w.-]+)>=([\w.]+)", dependency)
        if match is None:
            wrong.append(f"{dependency}: write it as name>=lowest")
        elif version(match[1]) != match[2]:
            wrong.append(f"{match[1]}: {match[2]} is promised, {version(match[1])} was installed")
    return "\n".join(wrong) or None


if __name__ == "__main__":
    sys.exit(main())
