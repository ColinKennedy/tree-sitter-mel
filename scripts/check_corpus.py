"""Parse every .mel / .ma under a folder (default ``external_corpus/``) and list failures.

Usage: python scripts/check_corpus.py [folder] [--show N]
Works on Windows and Linux. Needs ``npm install`` (or ``tree-sitter`` on PATH).
"""

from __future__ import annotations

import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def find_cli() -> list[str]:
    """Return the command that runs the tree-sitter CLI."""
    local = (
        ROOT
        / "node_modules"
        / ".bin"
        / ("tree-sitter.cmd" if sys.platform == "win32" else "tree-sitter")
    )
    if local.exists():
        return [str(local)]
    found = shutil.which("tree-sitter")
    if not found:
        sys.exit("tree-sitter CLI not found. Run `npm install` first.")
    return [found]


def main() -> int:
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    """Parse all files and report the ones with errors."""
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    folder = Path(args[0]) if args else ROOT / "external_corpus"
    files = sorted(
        p for p in folder.rglob("*") if p.is_file() and p.suffix.lower() in {".mel", ".ma"}
    )
    with tempfile.NamedTemporaryFile("w", suffix=".txt", delete=False, encoding="utf-8") as handle:
        handle.write("\n".join(str(p) for p in files))
        listing = handle.name
    result = subprocess.run(
        [*find_cli(), "parse", "--quiet", "--paths", listing],
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
        cwd=ROOT,
    )
    Path(listing).unlink()
    bad = [line for line in result.stdout.splitlines() if "ERROR" in line or "MISSING" in line]
    shown = 0
    limit = int(next((a.split("=")[1] for a in sys.argv if a.startswith("--show=")), "0")) or len(
        bad
    )
    for line in bad:
        if "Parse:" not in line:
            continue
        path, _, rest = line.partition("	")
        path = path.strip()
        where = rest[rest.find("(") :].strip() if "(" in rest else rest.strip()
        try:
            import re

            row, col = map(int, re.search(r"\[(\d+), (\d+)\]", where).groups())
            text = Path(path).read_text(encoding="utf-8", errors="replace").splitlines()[row]
            snippet = text[max(0, col - 30) : col + 30].strip()
        except Exception:  # noqa: BLE001
            snippet = ""
        if shown < limit:
            print(f"{Path(path).name}:{where}  | {snippet}")
        shown += 1
    print(f"{len(files)} files, {len(bad)} with problems")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
