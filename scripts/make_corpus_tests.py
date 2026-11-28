"""Generate ``test/corpus/*.txt`` inputs (expected trees are filled by ``tree-sitter test -u``).

Only run this to *add* cases; afterwards run ``npx tree-sitter test -u`` and review the diff.
Existing files are overwritten, so the expected trees are regenerated too.
"""

from __future__ import annotations

from pathlib import Path

OUT = Path(__file__).resolve().parent.parent / "test" / "corpus"


def case(name: str, src: str) -> str:
    """Render one corpus test with a placeholder tree."""
    body = src.strip("\n") if src.strip() else src
    return f"{'=' * 40}\n{name}\n{'=' * 40}\n{body}\n\n{'-' * 40}\n\n(source_file)\n\n"


FILES: dict[str, list[tuple[str, str]]] = {
    "comment": [
        ("line comment", "// hello\n"),
        ("line comment no space", "//hello\n"),
        ("line comment at end of file without newline", "// hello"),
        ("block comment", "/* hello */\n"),
        ("block comment multiline", "/*\n * hello\n */\n"),
        ("block comment with stars", "/***** x ****/\n"),
        ("trailing comment", "int $a = 1; // one\n"),
        ("comment CRLF", "// hello\r\nint $a;\r\n"),
    ],
    "variable": [
        ("declaration", "int $a;\nfloat $b;\nstring $c;\nvector $d;\nmatrix $e;\n"),
        ("declaration with value", 'int $a = 1;\nfloat $b = 1.5;\nstring $c = "x";\n'),
        ("declaration whitespace tight", "int $a=1;\n"),
        ("declaration whitespace loose", "int   $a   =   1   ;\n"),
        ("declaration whitespace tabs and newlines", "int\t$a\n=\n1\n;\n"),
        ("multiple declarators", "int $a = 1, $b = 2, $c;\n"),
        ("global declaration", "global int $gA = 3;\nglobal string $gS[];\n"),
        ("array declaration", "string $a[];\nint $b[3];\nint $c[] = {1, 2, 3};\n"),
        (
            "array declaration whitespace",
            "string $a [ ];\nint $c[]={1,2,3};\nint $d[] = {\n  1,\n  2\n};\n",
        ),
        (
            "vector declaration",
            "vector $v = <<1, 2, 3>>;\nvector $w = <<1,2,3>>;\nvector $x = << 1 , 2 , 3 >>;\n",
        ),
        (
            "matrix declaration",
            "matrix $m[2][3] = <<1, 2, 3; 4, 5, 6>>;\nmatrix $n[2][2] = <<1,2;3,4>>;\n",
        ),
        ("array dimension sizes", "int $a[3];\nint $b[$n + 1];\nint $c[size($d)];\n"),
        ("array dimension empty", "string $a[];\nstring $b[], $c[2];\n"),
        ("array dimensions two", "matrix $m[2][3];\nmatrix $n[][];\n"),
        (
            "array dimension whitespace",
            "int $a[3];\nint $b [ 3 ];\nint $c\t[\n3\n]\n[\n4\n];\nint $d[ ];\n",
        ),
        (
            "array dimension in proc signature",
            "proc string[] f(float[] $x, int $y[], matrix $m[2][2], string $s [ ]) {\n}\n",
        ),
        (
            "matrix literal rows",
            "matrix $m[2][2] = <<1, 2; 3, 4>>;\nmatrix $n[3][1] = <<1;2;3>>;\n",
        ),
        (
            "matrix literal whitespace",
            "matrix $m[2][2] = <<\n  1, 2;\n  3, 4\n>>;\nmatrix $n[2][2]=<<1,2;3,4>>;\n",
        ),
        ("matrix literal argument", 'setAttr -type "matrix" ".m" <<1, 0; 0, 1>>;\n'),
        ("vector literal is not a matrix", "vector $v = <<1, 2, 3>>;\nvector $e = <<>>;\n"),
        ("empty array literal", "string $a[] = {};\n"),
    ],
    "literal": [
        ("integers", "$a = 1;\n$a = 0;\n$a = 42;\n"),
        ("hex", "$a = 0xFF;\n$a = 0x1a;\n"),
        ("floats", "$a = 1.5;\n$a = .5;\n$a = 1.;\n$a = 1e3;\n$a = 1.5e-3;\n$a = 2E+4;\n"),
        ("negative numbers", "$a = -1;\n$a = -1.5;\n$a = - 1;\n"),
        ("strings", '$a = "hello";\n$a = "";\n'),
        (
            "string escapes",
            '$a = "a\\"b";\n$a = "line\\nbreak";\n$a = "back\\\\slash";\n',
        ),
        (
            "string with comment markers",
            '$a = "// not a comment";\n$a = "/* nor this */";\n',
        ),
        ("booleans", "$a = true;\n$a = false;\n$a = on;\n$a = off;\n$a = yes;\n$a = no;\n"),
        ("vector literal", "$a = <<1, 2, 3>>;\n$a = <<$x, $y + 1, 3>>;\n"),
        ("array literal", '$a = {1, 2, 3};\n$a = {"a", "b"};\n'),
    ],
    "expression": [
        ("arithmetic", "$a = 1 + 2 * 3 - 4 / 5 % 6;\n"),
        ("arithmetic whitespace tight", "$a=1+2*3-4/5%6;\n"),
        ("arithmetic whitespace loose", "$a  =  1  +  2\n  *  3;\n"),
        ("power and cross product", "$a = 2 ^ 3;\n$a = $u ^ $v;\n"),
        (
            "comparison",
            "$a = $b == 1;\n$a = $b != 1;\n$a = $b < 1;\n$a = $b <= 1;\n$a = $b > 1;\n$a = $b >= 1;\n",
        ),
        ("logic", "$a = $b && $c || !$d;\n$a = $b&&$c||!$d;\n"),
        ("unary", "$a = -$b;\n$a = +$b;\n$a = !$b;\n$a = -(1 + 2);\n"),
        ("increment", "$a++;\n$a--;\n++$a;\n--$a;\n"),
        ("compound assignment", "$a += 1;\n$a -= 1;\n$a *= 2;\n$a /= 2;\n"),
        ("ternary", "$a = $b ? 1 : 2;\n$a=$b?1:2;\n$a = $b ? $c ? 1 : 2 : 3;\n"),
        ("parenthesised", "$a = (1 + 2) * 3;\n$a = ( 1 + 2 ) * 3;\n"),
        ("cast", "$a = (int) 1.5;\n$a = (float)$b;\n$a = (string) $b;\n"),
        (
            "subscript",
            "$a = $b[0];\n$a = $b[$i + 1];\n$a = $b[ 0 ];\n$b[0] = 1;\n$m[0][1] = 2;\n",
        ),
        ("component of vector", "$a = $v.x;\n$a = $v.y + $v.z;\n"),
        (
            "function call",
            "$a = size($b);\n$a = size ( $b );\n$a = pow(2, 3);\n$a = pow( 2 , 3 );\n$a = rand(1);\n$a = foo();\n",
        ),
        ("nested calls", "$a = abs(sin(deg_to_rad($b)));\n"),
        ("string concatenation", '$a = "x" + $b + "y";\n$a="x"+$b;\n'),
    ],
    "capture": [
        ("capture", "$a = `ls`;\n"),
        ("capture with flags", '$a = `ls -sl`;\n$a = `ls -sl -type "mesh"`;\n'),
        ("capture whitespace", "$a=`ls`;\n$a = ` ls -sl `;\n"),
        ("capture query", "$a = `getAttr pCube1.tx`;\n$a = `xform -q -ws -t $obj`;\n"),
        ("capture with subscripted variable", "$a = `nodeType $sel[0]`;\n"),
        ("capture in condition", 'if (`objExists $a`) print "y";\n'),
        ("capture as argument", 'select `ls -sl`;\nprint (`ls` + "\\n");\n'),
        ("capture function", "$a = `size($b)`;\n"),
    ],
    "command": [
        ("no arguments", "ls;\nclear;\n"),
        ("bareword arguments", "select pCube1;\nselect pCube1 pSphere1;\nselect -r pCube1;\n"),
        (
            "flags",
            'polyCube -w 1 -h 2 -d 3;\npolyCube -w 1 -h 2 -d 3 -n "cube";\n',
        ),
        (
            "flags tight and loose",
            "polyCube -w 1;\npolyCube    -w    1;\npolyCube\t-w\t1;\npolyCube\n  -w 1\n  -h 2\n  -d 3\n  ;\n",
        ),
        ("flag with space after dash", 'text - l "hello";\n'),
        (
            "negative argument",
            "move -r -1 0 0;\nmove -r -$x 0 0;\nmove -r -1.5 -2 -3;\n",
        ),
        ("variable arguments", "move $x $y $z;\nmove $v[0] $v[1] $v[2];\n"),
        ("expression argument", 'move ($x + 1) 0 0;\nprint ("a" + "b");\n'),
        ("string arguments", 'print "hello";\nfileInfo "application" "maya";\n'),
        ("type name argument", 'setAttr -type "string" ".a" "x";\n'),
        ("line continuation", "polyCube \\\n  -w 1 \\\n  -h 2;\n"),
        (
            "components",
            "select -r pCube1.vtx[0:3];\nselect -r pCube1.f[*];\nselect -r pCube1.e[2];\nselect pCube1.vtx[0] pCube1.vtx[1];\n",
        ),
        (
            "components with expression",
            'select -r pCube1.vtx[$i];\nselect -r pCube1.vtx[$i:$j];\nselect -r ("pCube1.vtx[" + $i + "]");\n',
        ),
        ("dag paths", "select -r |group1|pCube1;\nselect -r |group1|pCube1|pCubeShape1;\n"),
        ("namespaces", "select -r ns:pCube1;\nselect -r :pCube1;\nselect -r a:b:pCube1.tx;\n"),
        ("wildcards", 'select -r pCube*;\nselect -r *_grp;\nls -type "transform" "*_geo";\n'),
        (
            "attributes",
            'setAttr pCube1.tx 5;\nsetAttr "pCube1.tx" 5;\nconnectAttr a.out b.in;\ngetAttr pCube1.t;\n',
        ),
        ("vector argument", "move <<1, 2, 3>>;\n"),
        ("array argument", 'select {"a", "b"};\n'),
        ("eval and python", 'eval("print 1");\npython("import maya.cmds");\neval "print 1";\n'),
        (
            "boolean arguments",
            'setAttr pCube1.v off;\nsetAttr pCube1.v on;\nsetAttr ".v" no;\nsetAttr -k on ".v";\n',
        ),
        ("trailing space before semicolon", "ls ;\nselect -r a ;\n"),
        (
            "argument subscripts",
            "move $v[0] $v[1] $v[$i + 1];\nmove $m[0][1] $v[0].x;\nmove -$v[0] 0 0;\n",
        ),
        (
            "argument subscripts whitespace",
            "move $v[0] $v [1] $v[ 2 ];\nmove\t$v\t[0]\n  $v[1];\n",
        ),
        (
            "argument variable component range",
            "select -r $obj.e[3:4] $obj.vtx[$i:$j] $obj.f[*];\n",
        ),
        (
            "command vs call at statement start",
            'print "a";\nprint ("a" + "b");\nprint("a");\nprint( "a" );\nsetAttr("x.sx") $v;\n',
        ),
        (
            "call with several arguments is a call",
            "foo(1, 2);\nfoo (1, 2);\nfoo( 1 , 2 );\nfoo();\n",
        ),
        (
            "call inside expression keeps being a call",
            "$a = size($b);\n$a = size ($b);\n$a = size( $b ) + size ($c);\nif (size($a) > 0) print 1;\n",
        ),
    ],
    "name": [
        ("component single index", "select -r pCube1.e[2];\n"),
        ("component range", "select -r pCube1.vtx[0:3];\n"),
        ("component range with variables", "select -r pCube1.vtx[$i:$j];\n"),
        ("component range with expressions", "select -r pCube1.vtx[$i + 1:$j * 2];\n"),
        ("component range open ended", "select pCube1.vtx[:3] pCube1.vtx[3:];\n"),
        (
            "component range whitespace",
            "select pCube1.vtx[ 0 : 3 ];\nselect pCube1.vtx[0:3]\n  pCube1.vtx[4:5];\n",
        ),
        ("component all", "select -r pCube1.f[*];\n"),
        ("component empty subscript", "select -r pCube1.f[];\n"),
        ("component several", "select pCube1.vtx[0] pCube1.vtx[1] pCube1.e[2:4];\n"),
        (
            "component subscript then attribute",
            "setAttr a.i[0].x 1;\nsetAttr a.i[0].b[1] 1;\n",
        ),
        ("dag path absolute", "select -r |group1|pCube1;\n"),
        ("dag path nested", "select -r |group1|pCube1|pCubeShape1;\n"),
        ("dag path relative", "select -r group1|pCube1;\n"),
        ("dag path with attribute", "getAttr |group1|pCube1.tx;\n"),
        ("dag path with component", "select -r |group1|pCube1.vtx[0:3];\n"),
        (
            "dag path whitespace",
            "select\t-r\n  |group1|pCube1\n  |group2|pCube2  ;\n",
        ),
        ("plain name", "select pCube1 pCube2.tx;\n"),
        ("dag path with namespaces", "select -r |ns:a|ns:b.tx |a:b:c|d:e;\n"),
        (
            "dag path namespace varies per segment",
            "select -r |foo:bar|fizz:another:buzz;\nselect -r |a|b:c|d:e:f|g;\n",
        ),
        ("dag path with nested namespaces", "select -r |a:b:c|d:e:f.tx;\n"),
        ("dag path with component range", "select -r |a|b.vtx[$i:$j] a|b.f[*];\n"),
        ("dag path then logical or", "$a = $b || $c;\nselect |a|b;\n"),
        ("namespace", "select -r ns:pCube1;\n"),
        ("namespace with attribute", "getAttr ns:pCube1.tx;\n"),
        ("namespace nested", "select -r a:b:pCube1.tx;\n"),
        ("namespace nested deeply", "select -r a:b:c:d:pCube1;\n"),
        ("namespace root", "select -r :pCube1;\nselect -ne :time1;\n"),
        ("namespace root nested", "select -r :a:b:pCube1;\n"),
        ("namespace with component", "select -r ns:pCube1.vtx[0:3];\n"),
        ("namespace wildcard", "select -r *:pCube1;\nselect -r ns*:*_grp;\n"),
        (
            "namespace whitespace",
            "select -r ns:pCube1\n  a:b:pCube2\t:pCube3 ;\n",
        ),
    ],
    "procedure": [
        ("simple", "proc foo() {\n}\n"),
        ("global", "global proc foo() {\n}\n"),
        ("with parameters", "proc foo(int $a, float $b, string $c) {\n}\n"),
        (
            "with return type",
            'proc int foo() {\n  return 1;\n}\nproc string bar() {\n  return "x";\n}\n',
        ),
        (
            "array return and parameters",
            "proc string[] foo(string $a[], int $b[]) {\n  return $a;\n}\n",
        ),
        ("array parameter type syntax", "global proc foo(string[] $a, float[] $b) {\n}\n"),
        ("whitespace tight", "proc foo(int $a){return $a;}\n"),
        (
            "whitespace loose",
            "proc   int   foo  (  int  $a  ,  int  $b  )\n{\n  return  $a  ;\n}\n",
        ),
        ("brace on next line", 'global proc foo()\n{\n    print "x";\n}\n'),
        ("body statements", "proc foo() {\n  int $a = 1;\n  print $a;\n  $a++;\n}\n"),
        ("empty return", "proc foo() {\n  return;\n}\n"),
        ("call", "foo;\nfoo 1 2;\n$a = foo(1, 2);\n"),
        ("vector return", "proc vector foo() {\n  return <<1, 2, 3>>;\n}\n"),
        ("matrix parameter", "proc foo(matrix $m[][]) {\n}\n"),
        (
            "global variable in proc",
            "proc foo() {\n  global int $gCount;\n  $gCount++;\n}\n",
        ),
    ],
    "control": [
        ("if", 'if ($a) print "x";\n'),
        ("if block", 'if ($a) {\n  print "x";\n}\n'),
        ("if else", 'if ($a) {\n  print "x";\n} else {\n  print "y";\n}\n'),
        (
            "if else if",
            "if ($a == 1) {\n  print 1;\n} else if ($a == 2) {\n  print 2;\n} else {\n  print 3;\n}\n",
        ),
        (
            "if whitespace",
            'if($a)print "x";\nif ( $a ) print "x";\nif\n(\n$a\n)\nprint "x";\nelse\nprint "y";\n',
        ),
        ("else on new line", "if ($a)\n{\n  print 1;\n}\nelse\n{\n  print 2;\n}\n"),
        ("dangling else", "if ($a) if ($b) print 1; else print 2;\n"),
        ("for", "for ($i = 0; $i < 10; $i++) {\n  print $i;\n}\n"),
        (
            "for whitespace",
            "for($i=0;$i<10;$i++)print $i;\nfor ( $i = 0 ; $i < 10 ; $i++ ) print $i;\nfor\n(\n$i = 0;\n$i < 10;\n$i++\n)\n{\n}\n",
        ),
        ("for with size call", "int $i;\nfor ($i = 0; $i < size($a); ++$i) {\n}\n"),
        (
            "for with multiple expressions",
            "for ($i = 0, $j = 10; $i < $j; $i++, $j--) {\n}\n",
        ),
        ("for with empty parts", "for (;;) {\n  break;\n}\n"),
        ("for in", "for ($item in $list) {\n  print $item;\n}\n"),
        (
            "for in whitespace",
            "for($item in $list)print $item;\nfor ( $item   in   `ls` ) {\n}\n",
        ),
        ("while", "while ($a < 10) {\n  $a++;\n}\nwhile($a<10)$a++;\n"),
        ("do while", "do {\n  $a++;\n} while ($a < 10);\ndo $a++; while($a<10);\n"),
        (
            "switch",
            "switch ($a) {\n  case 1:\n    print 1;\n    break;\n  case 2:\n  case 3:\n    print 23;\n    break;\n  default:\n    print 0;\n}\n",
        ),
        (
            "switch string cases",
            'switch ($s) {\n  case "a":\n    print 1;\n    break;\n  default:\n    break;\n}\n',
        ),
        (
            "switch fall-through has no body",
            "switch ($a) {\n  case 1:\n  case 2:\n    print 12;\n    break;\n}\n",
        ),
        ("switch empty default", "switch ($a) {\n  case 1: break;\n  default:\n}\n"),
        ("switch all cases empty", "switch ($a) {\n  case 1:\n  case 2:\n  default:\n}\n"),
        ("switch empty", "switch ($a) {\n}\n"),
        (
            "switch body with several statements",
            "switch ($a) {\n  case 1:\n    int $x = 1;\n    print $x;\n    { print 2; }\n    break;\n}\n",
        ),
        (
            "switch case whitespace",
            "switch($a){case 1:case 2:print 1;default:}\nswitch ( $a )\n{\n\tcase\t1\t:\n\t\tbreak ;\n\tdefault\t:\n}\n",
        ),
        ("switch whitespace", "switch($a){case 1:print 1;break;default:print 0;}\n"),
        (
            "break and continue",
            "for ($i = 0; $i < 3; $i++) {\n  if ($i == 1) continue;\n  if ($i == 2) break;\n}\n",
        ),
        ("nested blocks", "{\n  {\n    int $a = 1;\n  }\n}\n"),
        ("empty statement", ";\n;;\n"),
        ("catch", 'if (catch(`select -r nothing`)) print "failed";\ncatch(`ls`);\n'),
    ],
    "maya_ascii": [
        (
            "header",
            '//Maya ASCII 2016 scene\n//Name: scene.ma\n//Codeset: 1252\nrequires maya "2016";\ncurrentUnit -l centimeter -a degree -t film;\n',
        ),
        (
            "requires with plugin",
            'requires "mtoa" "3.0.0";\nrequires -nodeType "aiOptions" "mtoa" "3.0.0";\n',
        ),
        (
            "file info",
            'fileInfo "application" "maya";\nfileInfo "version" "2016";\nfileInfo "osv" "Microsoft Windows 10\\n";\n',
        ),
        (
            "create node",
            'createNode transform -n "pCube1";\ncreateNode mesh -n "pCubeShape1" -p "pCube1";\ncreateNode transform -s -n "persp";\n',
        ),
        (
            "create node with uuid",
            'createNode transform -n "a" -p "b";\n\trename -uid "440B60F6-4043-BB88-2DB6-198254337F8D";\n',
        ),
        (
            "set attr",
            'setAttr ".v" no;\nsetAttr ".t" -type "double3" 1 2 3 ;\nsetAttr -k off ".v";\nsetAttr ".fl" 34.999999999999993;\n',
        ),
        (
            "set attr scientific",
            'setAttr ".x" 1e-005;\nsetAttr ".x" -1.5e+10;\nsetAttr ".x" 5.9604644775390625e-008;\n',
        ),
        (
            "set attr multi line",
            'setAttr ".vt[0:3]"  -0.5 -0.5 0.5 0.5 -0.5 0.5\n\t\t-0.5 0.5 0.5 0.5 0.5 0.5;\n',
        ),
        (
            "set attr size",
            'setAttr -s 8 ".vt[0:7]" -0.5 -0.5 0.5 0.5 -0.5 0.5 -0.5 0.5 0.5 0.5 0.5 0.5;\nsetAttr -s 6 ".fc[0:5]" -type "polyFaces"\n\t\tf 4 0 1 2 3\n\t\tmu 0 4 0 1 2 3;\n',
        ),
        (
            "set attr string",
            'setAttr ".imn" -type "string" "persp";\nsetAttr ".hc" -type "string" "viewSet -p %camera";\n',
        ),
        (
            "set attr caching flags",
            'setAttr -av -k on ".tx";\nsetAttr -l on -k off ".v";\nsetAttr -cb on ".x";\n',
        ),
        (
            "connect attr",
            'connectAttr "a.oc" "b.c";\nconnectAttr "pCubeShape1.iog" ":initialShadingGroup.dsm" -na;\nconnectAttr "a.o" "b.i[0]";\n',
        ),
        (
            "select and add attr",
            'select -ne :time1;\n\taddAttr -ci true -sn "x" -ln "x" -at "double";\n\tsetAttr ".o" 1;\nselect -ne :hardwareRenderingGlobals;\n',
        ),
        (
            "file reference",
            'file -r -ns "rig" -dr 1 -rfn "rigRN" -typ "mayaAscii" "scenes/rig.ma";\nfile -rdi 1 -ns "a" -rfn "aRN" -op "v=0;" -typ "mayaAscii" "a.ma";\n',
        ),
        ("lock node", 'lockNode -l 1 "a";\nlockNode;\n'),
        (
            "relationship",
            'relationship "link" ":lightLinker1" ":initialShadingGroup.message" ":defaultLightSet.message";\n',
        ),
        (
            "tabs and crlf",
            'createNode transform -n "a";\r\n\tsetAttr ".v" no;\r\n\tsetAttr ".t" -type "double3" 0 0 0 ;\r\n',
        ),
    ],
    "unterminated": [
        ("last statement without semicolon", "print 1"),
        ("last declaration without semicolon", "int $a = 1"),
        ("last return without semicolon in proc", "proc int f() {\n  return 1\n}\n"),
        ("last call without semicolon in proc", "proc f() {\n  print 1\n}\n"),
        ("last expression without semicolon", "$a = 1"),
    ],
    "whitespace": [
        ("blank lines and indentation", "\n\n   int $a;\n\n\t\tint $b;\n\n"),
        (
            "crlf line endings",
            "int $a;\r\nint $b;\r\n\r\nproc f() {\r\n\tprint $a;\r\n}\r\n",
        ),
        ("tabs everywhere", "proc\tf\t(\t)\t{\n\tprint\t1\t;\n}\n"),
        (
            "everything on one line",
            "proc f(){int $a=1;if($a){print $a;}else{print 0;}}f;\n",
        ),
        ("everything one token per line", "proc\nf\n(\n)\n{\nint\n$a\n=\n1\n;\n}\n"),
        ("non-ascii in strings and comments", '// caf\u00e9\nprint "\u65e5\u672c\u8a9e";\n'),
        ("no trailing newline", "int $a;"),
    ],
}


def main() -> None:
    """Write every corpus file."""
    OUT.mkdir(parents=True, exist_ok=True)
    total = 0
    for name, cases in FILES.items():
        text = "".join(case(n, s) for n, s in cases)
        (OUT / f"{name}.txt").write_bytes(text.encode("utf-8"))
        total += len(cases)
    print(f"{total} cases")


if __name__ == "__main__":
    main()
