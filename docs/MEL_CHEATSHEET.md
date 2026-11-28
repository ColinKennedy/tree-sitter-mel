# MEL cheatsheet (for people working on this grammar)

MEL is a scripting language with two ways to "call" things, and the difference drives most of
the grammar. A `.ma` file is only commands (no procs or loops), so everything below applies to it
too.

## 1. Statement vs expression

- A **statement** ends in `;` and does something: a command, a declaration, `if`, `for`, `return`.
- An **expression** produces a value: `1 + 2`, `$a`, `size($list)`, `` `ls` ``.
- An expression becomes a statement by adding `;` (`$a = 1;`, `$i++;`).
- A **command cannot be used as a value** unless it is wrapped in backticks.

```mel
$a = 1 + 2;          // expression statement (assignment)
polyCube -w 2;       // command statement
$b = `polyCube -w 2`; // command wrapped in backticks, used as a value
```

## 2. Ways to call something

| Syntax | Kind | Can be a value? | Grammar node |
|---|---|---|---|
| `cmd arg arg;` | command | no | `command_statement` > `command_invocation` |
| `` `cmd arg arg` `` | command capture | yes | `capture_expression` |
| `func(arg, arg)` | function call | yes | `call_expression` |
| `myProc arg arg;` | your proc, used like a command | no | `command_statement` |
| `myProc(arg, arg)` | your proc, used like a function | yes | `call_expression` |

**Command style.** No commas, no parentheses. Arguments are separated by spaces.

```mel
select -r pCube1 pSphere1;
setAttr "pCube1.tx" 5;
```

**Function style.** Parentheses and commas. Works for built-in functions (`size`, `abs`, `pow`,
`rand`, `sin`, ...) and for procs.

```mel
$n = size($list);
$p = pow(2, 8);
$r = myProc(1, "two");
```

**Capture (backticks).** Runs a command and gives back its result. Nothing runs "inside" the
backticks except a single command or function call.

```mel
string $sel[] = `ls -sl`;
if (`objExists "pCube1"`) print "found\n";
float $x = `getAttr "pCube1.tx"`;
```

**Ambiguity, and how the tree settles it.** `print ("a" + "b");` and `print("a" + "b");` could
be read as a command with one parenthesised argument or as a function call, and Maya treats
them the same. The tree always picks the command at the start of a statement; a call only
appears inside expressions or with comma-separated arguments (see section 11).

## 3. Command arguments

- **Flags** start with `-`: `-w 2`, `-n "name"`. Short (`-n`) and long (`-name`) forms both work.
- **Flag values** follow the flag. Some flags take several: `-t 1 2 3`. Some take none: `-r`.
- **Positional arguments** (usually object names) come after the flags.
- **Barewords** are unquoted names: `pCube1`, `|group1|pCube1`, `ns:obj`, `pCube1.vtx[0:3]`.
- **Strings** are in double quotes. Single quotes do not exist in MEL.
- **Variables** are used as-is: `move $x $y $z;`
- **Expressions must be in parentheses**: `move ($x + 1) 0 0;` (without them `+` is not
  understood as math).
- **Negative numbers** are fine: `move -r -1 0 0;`
- **Mode flags**: `-q` queries, `-e` edits, neither creates.

```mel
polyCube -w 1 -h 2 -d 3 -n "box";      // create
polyCube -q -w "box";                  // query
polyCube -e -w 5 "box";                // edit
ls -sl -type "transform" "pCube*";     // wildcards in a string
setAttr ".t" -type "double3" 1 2 3;    // value after the flags (.ma files do this a lot)
```

## 4. Types and variables

Types: `int`, `float`, `string`, `vector`, `matrix`, plus arrays of the first three. Variables
start with `$`. Only `global` variables are shared between procs.

```mel
int $count = 3;
float $f = 1.5, $g = 2;                 // several on one line
string $name = "cube";
string $names[] = {"a", "b", "c"};
vector $v = <<1, 2, 3>>;                // components: $v.x $v.y $v.z
matrix $m[2][2] = <<1, 0; 0, 1>>;
global int $gCount;                     // declared again inside each proc that uses it
```

- Index arrays with `$names[0]`. Get the length with `size($names)`.
- Strings join with `+`: `"cube" + $i`.
- Cast with `(int)`, `(float)`, `(string)`: `$i = (int) $f;`

## 5. Operators

`+ - * / %`, `^` (power for numbers, cross product for vectors), `== != < <= > >=`,
`&& || !`, `?:`, `= += -= *= /=`, `++ --`.

```mel
$a = $b > 0 ? $b : -$b;
$i++;
$total += $step;
```

## 6. Procedures

```mel
global proc int addOne(int $x) {       // global: callable from anywhere
    return $x + 1;
}

proc helper(string $names[]) {         // local to this file
    print ($names[0] + "\n");
}

addOne 1;          // command style: the result is thrown away
$n = addOne(1);    // function style: the result is used
```

`proc string[] f()` returns an array. A proc with no return type returns nothing.

## 7. Control flow

```mel
if ($a == 1) { print "one\n"; } else if ($a == 2) { print "two\n"; } else { print "many\n"; }

for ($i = 0; $i < 10; $i++) { print $i; }
for ($item in $list) { print $item; }
while ($a < 10) { $a++; }
do { $a++; } while ($a < 10);

switch ($name) {
    case "a": print "A"; break;
    case "b":
    case "c": print "B or C"; break;
    default: print "other";
}
```

`break` and `continue` work inside loops. A bare `{ ... }` is a block.

## 8. Comments and layout

```mel
// to end of line
/* until here */
```

Whitespace and newlines are free-form. A statement ends only at `;`, so one statement can span
many lines. The last statement of a file or block may omit its `;` (Maya accepts it).

## 9. Maya ASCII (`.ma`) files

Just commands, one per statement. Indented lines after `createNode` belong to that node, but this
is only convention, not syntax.

```mel
//Maya ASCII 2024 scene
requires maya "2024";
currentUnit -l centimeter -a degree -t film;
fileInfo "application" "maya";
createNode transform -n "pCube1";
	setAttr ".t" -type "double3" 1.5 0 -2e-3 ;
createNode mesh -n "pCubeShape1" -p "pCube1";
	setAttr -s 4 ".vt[0:3]" -0.5 -0.5 0.5 0.5 -0.5 0.5 -0.5 0.5 0.5 0.5 0.5 0.5;
connectAttr "pCubeShape1.iog" ":initialShadingGroup.dsm" -na;
```

Things that show up in `.ma` files and trip up parsers: very long number lists in one
`setAttr`, numbers like `1e-005`, names like `:initialShadingGroup.dsm` (leading `:`),
`pCube1.vtx[0:3]` ranges, and CRLF line endings.

## 10. Other commands worth knowing

```mel
eval("print 1");              // run a string as MEL
python("import maya.cmds");   // run a string as Python
source "other.mel";           // load another script
catch(`select -r missing`);   // returns 1 if the command errored
```

## 11. What the tree does NOT tell you (client-side filtering)

The grammar is deliberately **generic**. It knows MEL's shape, not Maya's meaning, because that
would need the command database (which flags take values, which names are node types, ...).
If you need more, check node text in your own code. Everything below was checked against
`tree-sitter parse` output.

### Components and attribute indexes

`pCube1.vtx[0:3]`, `pCube1.f[*]` and `pCube1.e[2]` share one shape. Only the subscript contents differ:

```
(bareword_expression
  (bareword)                  ; "pCube1.vtx"  <- node, attribute and component type are ONE token
  (bareword_subscript         ; "[0:3]"
    (index_range              ;  ranges: start: / end: fields, each optional ([:3], [3:])
      start: (number)
      end: (number))))
```

| Source | Subscript child |
|---|---|
| `[2]` | the expression itself (`number`, `variable`, ...) |
| `[0:3]`, `[$i:$j]`, `[:3]`, `[3:]` | `index_range` with `start:` and `end:` fields (missing side = open) |
| `[*]` | `index_all` |
| `[]` | nothing |

- **Which kind of component is it** (`vtx`, `f`, `e`, `map`, `cv`, ...)? Read the `bareword`
  text and look at what follows the last `.`. The grammar does not split it.
- **Is `[..]` a component or a multi-attribute index?** `pCube1.vtx[0]` (component) and
  `blend.input[0]` / `b.i[0]` (attribute array index) look identical. This is why the node is
  called `bareword_subscript`, not `component_subscript`. Decide from the name before the `[`.
- **Anything after the subscript** (`a.i[0].x`) is a `bareword_tail` sibling. A tail is only
  recognised after a subscript.
- **A quoted component** (`select "pCube1.vtx[0]"`) is just a `string`. Its contents are not
  parsed; parse the string yourself if you need to.

### DAG paths vs plain names

A name containing `|` is **always** a DAG path, so it gets its own nodes. Each `|`-separated piece
is a `dag_segment`:

```
|foo:bar|fizz:another:buzz
(dag_path_expression
  (dag_path
    (dag_segment                    ; "foo:bar"
      (namespace name: (namespace_name))        ; foo
      (bareword))                               ; bar
    (dag_segment                    ; "fizz:another:buzz"
      (namespace                                ; "fizz:another"
        parent: (namespace name: (namespace_name))   ; fizz
        name: (namespace_name))                 ; another
      (bareword))))                             ; buzz
```

- A namespace can differ at **every** segment, so each `dag_segment` has its own (possibly
  nested) `namespace`. Segments with no namespace are just a `bareword`.
- The `|` separators are anonymous tokens, not nodes.
- Attribute text stays in the last `bareword` (`|g|p.tx`), and a component subscript
  (`[0:3]`) is a `bareword_subscript` sibling after the `dag_path`.
- A name **without** `|` (`pCube1`, `ns:pCube1`) is a `bareword_expression`. It may be a DG node
  or a DAG node given by its short name, and the text cannot say which, so the tree does not
  claim either. Do not treat `bareword_expression` as "DG".

```scheme
(dag_segment) @segment                                      ; every piece of the path
(dag_segment (namespace) @whole)                            ; "foo", "fizz:another"
(dag_segment (namespace name: (namespace_name) @leaf))      ; "foo", "another"
```

### Namespaces

Namespaces are nested nodes. For `a:b:pCube1.tx`:

```
(bareword_expression
  (namespace                  ; "a:b"   <- the whole namespace chain
    parent: (namespace        ; "a"
      name: (namespace_name))
    name: (namespace_name))   ; "b"     <- the leaf-most namespace (closest to the object)
  (bareword))                 ; "pCube1.tx"
```

- A leading `:` is a `root_namespace`: `:pCube1` is `(root_namespace) (bareword)`, and
  `:a:b:obj` nests `a` under `root_namespace` as its `parent`.
- `*:obj` and `ns*:obj` work: the wildcard is part of the `namespace_name` text.
- Two separate queries:

```scheme
; the whole namespace chain ("a:b")
(bareword_expression (namespace) @whole)

; the leaf-most namespace name only ("b")
(bareword_expression (namespace name: (namespace_name) @leaf))

; every namespace name, any depth (a and b)
(namespace_name) @each

; absolute paths
(root_namespace) @root
```

- The `:` between segments is an anonymous token (not a node); the `namespace` node text
  includes the colons between its names but not the final colon before the object name.
- The same `namespace` nodes appear inside each `dag_segment` of a DAG path (see above).
- Namespaces are not split out of quoted strings (`"ns:obj.tx"` is a `string`).

### Array dimensions

Each `[...]` in a declaration, parameter or return type is an `array_dimension` node. The size
expression, if any, is its `size:` field:

```mel
matrix $m[2][3];     // (declarator (variable) (array_dimension size: 2) (array_dimension size: 3))
string $a[];         // (array_dimension) with no size
proc string[] f(float[] $x, int $y[]) { ... }   // dimensions in the return type and parameters
```

```scheme
(array_dimension size: (_) @size)   ; sized dimensions only
(array_dimension) @every_dimension  ; all of them, sized or not
```

Vector literals are `vector_literal` (`<<1, 2, 3>>`). A literal with `;` is a `matrix_literal`
whose rows are `matrix_row` nodes: `<<1, 2; 3, 4>>` has two rows of two numbers. A single row
with no `;` is always a `vector_literal`.

### `switch` cases

Statements inside a `case` / `default` are wrapped in a `case_body` node (field `body:`).
Tree-sitter cannot create an empty node, so an empty / fall-through case has **no** `body`:

```mel
switch ($a) {
    case 1:            // fall-through: (case_clause value: ...) with no body
    case 2: print 12; break;   // (case_clause value: ... body: (case_body ...))
    default:           // (default_clause) with no body
}
```

```scheme
(case_clause body: (case_body) @has_body)     ; cases that do something
(case_clause !body) @fall_through             ; cases with nothing in them
(default_clause !body) @empty_default
```

### Variables as command arguments

`move $v[0] $v[$i].x` uses the same nodes as expressions: `subscript_expression` (`value:`,
`index:`) and `member_expression`. A space before `[` is accepted (`$v [0]`), as Maya does.
`$obj.e[3:4]` (a component of an object named by a variable) is a `subscript_expression`
whose `index:` is an `index_range`.

### Flags and their values

`setAttr ".t" -type "double3" 1 2 3;` gives a flat list of arguments: `string`, `flag`,
`string`, `number`, `number`, `number`. The grammar does not know that `-type` takes the next
argument, or that `1 2 3` belong to it. To group them you need to know each flag's arity per
command (Maya's `help setAttr` / the command reference).

- A `flag` node's text includes the dash: `-type`.
- `text - l "x"` (space after the dash) is a `spaced_flag` (`-` + `identifier`), not a `flag`.
- `-1` and `-$x` as arguments are `negated_argument`, so a value is not mistaken for a flag.

### Words that are only words

- `off`, `on`, `mesh`, `transform`: as **command arguments** these are `bareword_expression`
  (or `identifier`), not `boolean` or a type. Only inside real expressions (`$a = true;`)
  do `true/false/on/off/yes/no` become `boolean`.
- `int`, `float`, `string`, `vector`, `matrix` as an argument can be a `type_name`.
- **Built-in vs your proc:** `size($a)`, `print "x"` and `myProc 1 2` all use `identifier` for
  the name. The tree cannot tell a Maya command from a user proc from a function.

### Command vs function call

`print "x";`, `print ("x");` and `print("x");` all mean the same thing in Maya. The tree is
predictable about which node you get:

- At the **start of a statement**, anything that can be a command **is** a `command_statement`
  (`print("x");` and `setAttr("a.sx") $v;` included). A parenthesised first argument is a
  `parenthesized_expression`.
- A `call_expression` only appears where a command cannot: inside an expression
  (`$a = size($b)`, `size ($b)` with a space too) or when the parentheses hold a comma list
  (`foo(1, 2);` is an `expression_statement` > `call_expression`).
- So a `call_expression` statement whose name is a known command can be treated as a command.

### Numbers

`number` covers ints, floats, hex and exponents (`1e-005`, `0xFF`). Read the text to tell `1`
from `1.0`. A sign is a separate node (`unary_expression` / `negated_argument`), except
inside the plain `setAttr` data above, where it is also a `negated_argument`.

### Operators and punctuation

Operators are `operator` nodes (`+`, `==`, `&&`, `=`, `++`, `!`, ...), always in the `operator:`
field of their parent, so a `binary_expression` is `left:`, `operator:`, `right:`:

```scheme
(binary_expression operator: (operator) @op)
```

Read the node text to know which one it is (`(operator) @op (#eq? @op "+")`). Punctuation
(`;`, `,`, `(`, `)`, `?`, `:`, `|`) is anonymous: queryable as `";"`, but hidden in `tree-sitter
test` output. Expected trees in `test/corpus` also omit field names; use `tree-sitter parse` to
see them.

### Comments

`comment` nodes can appear **anywhere** (they are "extras"), including between a command's
arguments, so do not assume a fixed child order when walking children; skip `comment` nodes.

### Not validated

The parser accepts anything shaped like MEL. It does not check that a command exists, that a
variable was declared, that types match, or that a flag is valid for that command.
