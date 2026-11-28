"""Smoke tests: the compiled Python binding loads and parses .mel / .ma text."""

from __future__ import annotations

import unittest

from tree_sitter import Language, Parser, Query, QueryCursor, Tree

import tree_sitter_mel

MEL = b"""\
global proc int addOne(int $value) {
    return $value + 1;
}
polyCube -w 1 -n "cube";
"""

MAYA_ASCII = b"""\
//Maya ASCII 2016 scene
requires maya "2016";
createNode transform -n "pCube1";
\tsetAttr ".t" -type "double3" 0 0 0 ;
connectAttr "a.oc" "b.c";
"""


def _parse(source: bytes) -> Tree:
    return Parser(tree_sitter_mel.language()).parse(source)


class Smoke(unittest.TestCase):
    """Make sure the binding works on every supported platform."""

    def test_language_loads(self) -> None:
        """language() is a tree_sitter.Language, and capsule() still wraps into one."""
        self.assertIsInstance(tree_sitter_mel.language(), Language)
        Language(tree_sitter_mel.capsule())

    def test_parse_mel(self) -> None:
        """A .mel snippet parses with no errors."""
        tree = _parse(MEL)
        self.assertFalse(tree.root_node.has_error)
        self.assertEqual(tree.root_node.type, "source_file")
        self.assertEqual(tree.root_node.children[0].type, "procedure_declaration")

    def test_parse_maya_ascii(self) -> None:
        """A .ma snippet parses with no errors."""
        tree = _parse(MAYA_ASCII)
        self.assertFalse(tree.root_node.has_error)

    def test_parse_crlf(self) -> None:
        """Windows line endings parse cleanly."""
        tree = _parse(MAYA_ASCII.replace(b"\n", b"\r\n"))
        self.assertFalse(tree.root_node.has_error)

    def test_syntax_error_is_reported(self) -> None:
        """Broken code is flagged, so the checks above mean something."""
        self.assertTrue(_parse(b"proc ( {{{ ;").root_node.has_error)

    def _captures(self, source: bytes, query_text: str) -> dict[str, list[bytes]]:
        language = tree_sitter_mel.language()
        captures = QueryCursor(Query(language, query_text)).captures(_parse(source).root_node)
        return {name: [node.text or b"" for node in nodes] for name, nodes in captures.items()}

    def test_namespace_whole_and_leaf_queries(self) -> None:
        """Whole namespace chain and the leaf-most namespace are two separate queries."""
        source = b"select -r a:b:pCube1.tx;"
        whole = self._captures(source, "(bareword_expression (namespace) @whole)")
        leaf = self._captures(
            source, "(bareword_expression (namespace name: (namespace_name) @leaf))"
        )
        self.assertEqual(whole["whole"], [b"a:b"])
        self.assertEqual(leaf["leaf"], [b"b"])

    def test_root_namespace(self) -> None:
        """A leading colon is the root namespace."""
        found = self._captures(b"select -ne :time1;", "(root_namespace) @root")
        self.assertEqual(found["root"], [b":"])

    def test_dag_path_node(self) -> None:
        """A name containing a pipe is a dag_path."""
        found = self._captures(b"select -r |group1|pCube1;", "(dag_path) @dag")
        self.assertEqual(found["dag"], [b"|group1|pCube1"])

    def test_component_range_node(self) -> None:
        """A range subscript is an index_range with start / end fields."""
        found = self._captures(
            b"select -r pCube1.vtx[$i:$j];",
            "(index_range start: (_) @start end: (_) @end)",
        )
        self.assertEqual(found["start"], [b"$i"])
        self.assertEqual(found["end"], [b"$j"])

    def test_dag_path_namespace_varies_per_segment(self) -> None:
        """Each DAG segment has its own (possibly nested) namespace."""
        source = b"select -r |foo:bar|fizz:another:buzz;"
        segments = self._captures(source, "(dag_segment) @segment")
        self.assertEqual(segments["segment"], [b"foo:bar", b"fizz:another:buzz"])
        whole = self._captures(source, "(dag_segment (namespace) @whole)")
        self.assertEqual(whole["whole"], [b"foo", b"fizz:another"])
        leaf = self._captures(source, "(dag_segment (namespace name: (namespace_name) @leaf))")
        self.assertEqual(leaf["leaf"], [b"foo", b"another"])

    def test_array_dimensions(self) -> None:
        """Every [..] in a declaration is an array_dimension, with its size as a field."""
        source = b"matrix $m[2][3]; string $s[];"
        sized = self._captures(source, "(array_dimension size: (_) @size)")
        self.assertEqual(sized["size"], [b"2", b"3"])
        total = self._captures(source, "(array_dimension) @dimension")
        self.assertEqual(len(total["dimension"]), 3)

    def test_case_body(self) -> None:
        """A case with statements has a case_body; a fall-through case has none."""
        source = b"switch ($a) { case 1: case 2: print 1; break; default: }"
        with_body = self._captures(source, "(case_clause body: (case_body) @body)")
        self.assertEqual(len(with_body["body"]), 1)
        empty = self._captures(source, "[(case_clause !body) (default_clause !body)] @empty")
        self.assertEqual(len(empty["empty"]), 2)

    def test_highlights_query(self) -> None:
        """The bundled highlight query compiles and captures something."""
        language = tree_sitter_mel.language()
        query = Query(language, tree_sitter_mel.HIGHLIGHTS_QUERY)
        captures = QueryCursor(query).captures(_parse(MEL).root_node)
        self.assertIn("keyword", captures)
        self.assertIn("function", captures)


if __name__ == "__main__":
    unittest.main()
