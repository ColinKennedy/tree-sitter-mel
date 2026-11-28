"""Clean ``external_corpus/``: drop duplicates, non-UTF-8 files and known non-MEL files."""

from __future__ import annotations

import hashlib
from pathlib import Path

DEST = Path(__file__).resolve().parent.parent / "external_corpus"

# Files that are not MEL at all (prose, mangled bytes), so no parser should accept them.
NOT_MEL = {
    "mod_renamer.mel": "invalid MEL: `global proc mod_renamer.deleteWindow()`",
    "SSBE2.mel": "invalid MEL: full-width semicolon (U+FF1B)",
    "animationLibrary.res.tc.mel": "Big5 text; a trail byte 0x5C escapes the closing quote once re-encoded",
    "MGSaver.res.tc.mel": "Big5 text; a trail byte 0x5C escapes the closing quote once re-encoded",
    "poseAnimLib.res.tc.mel": "Big5 text; a trail byte 0x5C escapes the closing quote once re-encoded",
    "mel_snippets.mel": "plain-English notes, not code",
    "TraditionalChinese.Installer.Win.mel": "starts with a stray '?' left by a broken BOM",
    "tests.mel": "statement missing its ';' mid-file (Maya rejects it too)",
    "clipboard.mel": "statement missing its ';' mid-file (Maya rejects it too)",
    "mr_nextPrevFrame_byFPS.mel": "statement missing its ';' mid-file (Maya rejects it too)",
    "drawParticleCurveScripts.mel": "particle-expression language (bare `frame`), not MEL",
}


def main() -> None:
    """Keep the first file for each distinct content and remove the rest."""
    seen: dict[str, Path] = {}
    duplicates = non_utf8 = non_mel = 0
    for path in sorted(DEST.rglob("*")):
        if path.suffix.lower() not in {".mel", ".ma"} or not path.is_file():
            continue
        if path.name in NOT_MEL:
            path.unlink()
            non_mel += 1
            continue
        raw = path.read_bytes()
        try:
            raw.decode("utf-8")
        except UnicodeDecodeError:
            # tree-sitter reads UTF-8. Older scripts are Windows-1252 / Latin-1, so convert.
            # (Scripts in other code pages, e.g. Big5, become mojibake but stay parseable.)
            raw = raw.decode("cp1252", errors="replace").encode("utf-8")
            path.write_bytes(raw)
            non_utf8 += 1
        digest = hashlib.sha256(raw.replace(b"\r\n", b"\n").strip()).hexdigest()
        if digest in seen:
            path.unlink()
            duplicates += 1
        else:
            seen[digest] = path
    print(
        f"converted {non_utf8} non-UTF-8 files, removed {non_mel} non-MEL, {duplicates} duplicates; {len(seen)} files remain"
    )


if __name__ == "__main__":
    main()
