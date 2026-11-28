# tree-sitter-mel

A [tree-sitter](https://tree-sitter.github.io) grammar for Autodesk Maya's **MEL**
(Maya Embedded Language).

One grammar parses both file types:

- `.mel` - MEL scripts
- `.ma` - Maya ASCII scenes (a `.ma` file is just a list of MEL commands)

`.mb` (Maya Binary) is not text, so it is not supported.

Works on Windows, Linux and macOS.

## Install

Python (3.10+):

```sh
pip install tree-sitter tree-sitter-mel
```

```python
from tree_sitter import Parser
import tree_sitter_mel

parser = Parser(tree_sitter_mel.language())  # language() is a tree_sitter.Language
tree = parser.parse(b'polyCube -w 1 -n "cube";')
print(tree.root_node)
```

JavaScript / Node:

```sh
npm install tree-sitter tree-sitter-mel
```

```js
const Parser = require("tree-sitter");
const mel = require("tree-sitter-mel");

const parser = new Parser();
parser.setLanguage(mel);
const tree = parser.parse('polyCube -w 1 -n "cube";');
console.log(tree.rootNode.toString());
```

In Python, `tree_sitter_mel.language()` returns a real `tree_sitter.Language`. Unlike most
grammar packages you do not wrap it in `Language(...)`; use `tree_sitter_mel.capsule()` if a tool
needs the raw pointer.

A highlight query ships with both packages (`queries/highlights.scm`,
`tree_sitter_mel.HIGHLIGHTS_QUERY` in Python).

## Develop

```sh
npm install --ignore-scripts && npm rebuild tree-sitter-cli   # tree-sitter CLI
npx tree-sitter generate                                      # grammar.js -> src/
npx tree-sitter test                                          # test/corpus + test/highlight
npm install && npm run smoke                                  # build + test the Node binding
pip install ".[test]" && python -m unittest discover -v -s bindings/python/tests
```

Every new syntax feature needs a case in `test/corpus/` (with whitespace variations) -
see `AGENTS.md`.

## Releasing

Bump the version in `pyproject.toml`, `package.json`, `tree-sitter.json`, `CMakeLists.txt` and
`Makefile` (`python scripts/check_version.py` checks they match), and merge to `master`. The
release workflow then publishes to PyPI and npm and creates the GitHub release by itself. One-time
setup: a trusted publisher for this repo on PyPI (environment `pypi`) and on npm. Neither needs
a token or a secret.

## Check your own files for parsing issues

Parse a whole folder of `.mel` / `.ma` files and look for `ERROR` or `MISSING` in the output.
No `ERROR` / `MISSING` means every file parsed cleanly.

Linux / macOS:

```sh
find /path/to/your/maya_files \( -name "*.mel" -o -name "*.ma" \) -type f | xargs tree-sitter parse
```

Windows (PowerShell):

```powershell
Get-ChildItem C:\path\to\your\maya_files -Recurse -Include *.mel,*.ma | ForEach-Object { tree-sitter parse $_.FullName }
```

Or, from a clone of this repo (any platform), print only the files that fail:

```sh
python scripts/check_corpus.py /path/to/your/maya_files
```

Please open an issue with the smallest snippet that fails.
