"""Print the package version and fail if the files that carry it disagree.

The version lives in several files because each package manager reads its own. Bump all of
them together: ``pyproject.toml`` is the one the release workflow trusts, and CI runs this
script to make sure the rest match.

Usage: python scripts/check_version.py   (prints e.g. ``1.0.0``)
"""

from __future__ import annotations

import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def _regex(path: str, pattern: str) -> str:
    match = re.search(pattern, (ROOT / path).read_text(encoding="utf-8"), re.MULTILINE)
    if not match:
        sys.exit(f"Could not find a version in {path}")

    return match.group(1)


def versions() -> dict[str, str]:
    """Return the version found in each file."""
    return {
        "pyproject.toml": _regex("pyproject.toml", r'^version = "([^"]+)"'),
        "package.json": json.loads((ROOT / "package.json").read_text(encoding="utf-8"))["version"],
        "tree-sitter.json": json.loads((ROOT / "tree-sitter.json").read_text(encoding="utf-8"))[
            "metadata"
        ]["version"],
        "CMakeLists.txt": _regex("CMakeLists.txt", r'VERSION "([^"]+)"'),
        "Makefile": _regex("Makefile", r"^VERSION := (\S+)"),
    }


def main() -> int:
    """Print the version, or explain which files disagree."""
    found = versions()
    if len(set(found.values())) != 1:
        for name, version in found.items():
            print(f"{name}: {version}", file=sys.stderr)
        print("The version differs between files. Make them all the same.", file=sys.stderr)
        return 1

    print(found["pyproject.toml"])
    return 0


if __name__ == "__main__":
    sys.exit(main())
