"""Parse Autodesk Maya's MEL (.mel) and Maya ASCII (.ma) files, using tree-sitter."""

from importlib.resources import files as _files

from ._binding import language


def _get_query(name: str, file: str) -> str:
    query = (_files(__package__) / "queries" / file).read_text(encoding="utf-8")
    globals()[name] = query
    return query


def __getattr__(name: str) -> str:
    if name == "HIGHLIGHTS_QUERY":
        return _get_query("HIGHLIGHTS_QUERY", "highlights.scm")

    raise AttributeError(f"module {__name__!r} has no attribute {name!r}")


__all__ = ["HIGHLIGHTS_QUERY", "language"]
