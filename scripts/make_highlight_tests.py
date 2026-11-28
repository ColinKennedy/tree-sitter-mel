"""Generate ``test/highlight/*`` files with correctly placed caret assertions.

Each spec line is ``(source_line, [(substring, capture), ...])``. The first occurrence of the
substring on that line gets a ``^`` assertion placed directly beneath it.
"""

from __future__ import annotations

from pathlib import Path

OUT = Path(__file__).resolve().parent.parent / "test" / "highlight"

SPECS = {
    "procedure.mel": [
        ("// a comment", [("a comment", "comment")]),
        (
            "global proc int foo(string $name, float $scale) {",
            [
                ("global", "keyword"),
                ("proc", "keyword"),
                ("int", "type"),
                ("foo", "function"),
                ("string", "type"),
                ("$name", "variable.parameter"),
                ("float", "type"),
            ],
        ),
        (
            "    int $count = 3;",
            [("int", "type"), ("$count", "variable"), ("=", "operator"), ("3", "number")],
        ),
        (
            "    return $count + size($name);",
            [("return", "keyword"), ("+", "operator"), ("size", "function.call")],
        ),
        ("}", []),
    ],
    "control.mel": [
        (
            "if ($a == true) {",
            [("if", "keyword"), ("==", "operator"), ("true", "constant.builtin")],
        ),
        ("} else {", [("else", "keyword")]),
        ("}", []),
        (
            "for ($i = 0; $i < 3; $i++) {",
            [("for", "keyword"), ("<", "operator"), ("++", "operator")],
        ),
        ("}", []),
        ("for ($item in $list) {", [("in", "keyword")]),
        ("}", []),
        ("while ($a) { break; }", [("while", "keyword"), ("break", "keyword")]),
        (
            "switch ($a) { case 1: continue; default: break; }",
            [("switch", "keyword"), ("case", "keyword"), ("default", "keyword")],
        ),
    ],
    "command.mel": [
        (
            'polyCube -w 1 -n "cube";',
            [
                ("polyCube", "function.call"),
                ("-w", "attribute"),
                ("1", "number"),
                ('"cube"', "string"),
            ],
        ),
        ("select -r pCube1.vtx[0:3];", [("pCube1", "string.special"), ("0", "number")]),
        (
            "$a = `ls -sl`;",
            [("`", "punctuation.bracket"), ("ls", "function.call"), ("-sl", "attribute")],
        ),
        ('text - l "x";', [("l", "attribute")]),
    ],
    "maya_ascii.ma": [
        ("//Maya ASCII 2016 scene", [("Maya", "comment")]),
        ('requires maya "2016";', [("requires", "function.call"), ('"2016"', "string")]),
        (
            'createNode transform -n "pCube1";',
            [("createNode", "function.call"), ("-n", "attribute"), ('"pCube1"', "string")],
        ),
        (
            'setAttr ".t" -type "double3" 0 0 0 ;',
            [('".t"', "string"), ("-type", "attribute"), ("0", "number")],
        ),
    ],
}


def main() -> None:
    """Write the highlight fixtures."""
    OUT.mkdir(parents=True, exist_ok=True)
    for name, lines in SPECS.items():
        comment = "//"
        out: list[str] = []
        for source, asserts in lines:
            out.append(source)
            for needle, capture in asserts:
                column = source.index(needle)
                out.append(
                    f"{comment}{' ' * (column - len(comment))}^ {capture}"
                    if column >= len(comment)
                    else f"{comment} <- {capture}"
                )
        (OUT / name).write_text("\n".join(out) + "\n", encoding="utf-8", newline="\n")


if __name__ == "__main__":
    main()
