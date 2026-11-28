"""Parse Autodesk Maya's MEL (.mel) and Maya ASCII (.ma) files, using tree-sitter."""

from __future__ import annotations

from importlib.resources import files as _files
from typing import TYPE_CHECKING

from ._binding import language as _language

if TYPE_CHECKING:
    from tree_sitter import Language


def language() -> Language:
    """Return the MEL grammar as a ready-to-use :class:`tree_sitter.Language`.

    Pass it straight to a parser: ``Parser(tree_sitter_mel.language())``.

    Note:
        Most tree-sitter grammar packages return a raw capsule here, which you wrap with
        ``Language(...)`` yourself. This one wraps it for you. Use :func:`capsule` if some
        other tool needs the raw pointer.
    """
    from tree_sitter import Language

    return Language(_language())


def capsule() -> object:
    """Return the raw ``tree_sitter.Language`` pointer (a PyCapsule), as other grammars do."""
    return _language()


def _get_query(name: str, file: str) -> str:
    query = (_files(__package__) / "queries" / file).read_text(encoding="utf-8")
    globals()[name] = query
    return query


def __getattr__(name: str) -> str:
    if name == "HIGHLIGHTS_QUERY":
        return _get_query("HIGHLIGHTS_QUERY", "highlights.scm")

    raise AttributeError(f"module {__name__!r} has no attribute {name!r}")


__all__ = ["HIGHLIGHTS_QUERY", "capsule", "language"]
