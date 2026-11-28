# AGENTS.md

tree-sitter grammar for Autodesk Maya MEL. One grammar covers `.mel` and `.ma` (Maya ASCII).
Must work on Windows and Linux (and macOS).

Read `docs/MEL_CHEATSHEET.md` first: it explains MEL statements vs expressions, the ways a
command / function / proc can be called, and has a snippet for each syntax feature. Keep it
updated when you add or change syntax. Section 11 lists what the tree does not tell
clients (they must filter by node text); update it when node shapes change.

## Layout

- `grammar.js` - the grammar. `src/` is generated from it and is committed.
- `test/corpus/*.txt` - tree-sitter corpus tests. `test/highlight/*` - highlight tests.
- `queries/highlights.scm` - highlight query.
- `bindings/python`, `bindings/node` - bindings and their smoke tests. `bindings/c` is generated.
- `scripts/` - plain Python helpers (no bash-only code; they run on Windows and Linux).
- `examples/` - small tracked `.mel` / `.ma` files that CI must parse with no errors.
- `external_corpus/` - **git-ignored** downloads of real-world MEL/MA. Never commit it.
- `PLAN.local.md` - git-ignored working notes.

## Commands

```sh
npx tree-sitter generate        # after editing grammar.js
npx tree-sitter test            # corpus + highlight tests
python scripts/check_corpus.py  # parse all of external_corpus/, list files with errors
npm run smoke                   # Node smoke test (needs `npx node-gyp rebuild` first)
python -m unittest discover -v -s bindings/python/tests
```

Fetch the corpus once with `python scripts/fetch_corpus.py && python scripts/fetch_web.py`, then
`python scripts/dedupe_corpus.py`.

## Rules

1. **Every new MEL syntax feature gets a `test/corpus` case plus basic whitespace permutations**:
   tight (`$a=1;`), loose (`$a   =   1   ;`), tabs, one token per line, and CRLF where it
   matters. Add the cases in `scripts/make_corpus_tests.py`, run it, then
   `npx tree-sitter test -u`, and read the generated trees - they must contain no `ERROR` or
   `MISSING`. (The script overwrites every corpus file, so keep edits in the script.)
2. New highlight captures get an assertion in `scripts/make_highlight_tests.py`.
3. After any grammar change, `python scripts/check_corpus.py` must still report
   `0 with problems`. Do not "fix" the corpus by deleting files that real Maya accepts; only
   files that are not valid MEL may be listed in `scripts/dedupe_corpus.py`.
4. Commit regenerated `src/` with `grammar.js`.
5. Keep the scripts and the grammar platform-neutral: no external scanner needing POSIX calls,
   no shell-only tooling in CI-critical paths.
6. **Releases are automatic.** Bump the version in *all* of `pyproject.toml`, `package.json`,
   `tree-sitter.json`, `CMakeLists.txt` and `Makefile` (`python scripts/check_version.py` must
   pass; CI checks it), then merge to `master`. `.github/workflows/publish.yml` sees a version with
   no `v<version>` tag, publishes to PyPI and npm, then tags and creates the GitHub release.
   A merge that does not change the version releases nothing. Never create tags or publish by hand.
