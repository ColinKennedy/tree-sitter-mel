// Smoke test: the Node binding loads and parses .mel / .ma text.
const assert = require("node:assert");
const { test } = require("node:test");

const Parser = require("tree-sitter");
const language = require("../index.js");

const MEL = `global proc int addOne(int $value) {
    return $value + 1;
}
polyCube -w 1 -n "cube";
`;

const MAYA_ASCII = `//Maya ASCII 2016 scene
requires maya "2016";
createNode transform -n "pCube1";
\tsetAttr ".t" -type "double3" 0 0 0 ;
connectAttr "a.oc" "b.c";
`;

function parse(source) {
  const parser = new Parser();
  parser.setLanguage(language);
  return parser.parse(source);
}

test("loads the language", () => {
  assert.ok(language.language);
  assert.ok(Array.isArray(language.nodeTypeInfo));
});

test("parses .mel", () => {
  const tree = parse(MEL);
  assert.strictEqual(tree.rootNode.hasError, false);
  assert.strictEqual(tree.rootNode.type, "source_file");
  assert.strictEqual(tree.rootNode.firstChild.type, "procedure_declaration");
});

test("parses .ma", () => {
  assert.strictEqual(parse(MAYA_ASCII).rootNode.hasError, false);
});

test("parses CRLF line endings", () => {
  assert.strictEqual(parse(MAYA_ASCII.replace(/\n/g, "\r\n")).rootNode.hasError, false);
});

test("reports a syntax error", () => {
  assert.strictEqual(parse("proc ( {{{ ;").rootNode.hasError, true);
});
