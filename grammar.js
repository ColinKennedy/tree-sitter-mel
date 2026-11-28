/**
 * @file Autodesk Maya MEL (.mel) and Maya ASCII (.ma) grammar for tree-sitter.
 * @license MIT
 */

/// <reference types="tree-sitter-cli/dsl" />
// @ts-check

const PREC = {
  assign: 1,
  ternary: 2,
  or: 3,
  and: 4,
  equality: 5,
  relational: 6,
  additive: 7,
  multiplicative: 8,
  unary: 9,
  postfix: 10,
  cast: 11,
};

/**
 * @param {RuleOrLiteral} rule
 */
function commaSep1(rule) {
  return seq(rule, repeat(seq(",", rule)));
}

/**
 * @param {RuleOrLiteral} rule
 */
function commaSep(rule) {
  return optional(commaSep1(rule));
}

module.exports = grammar({
  name: "mel",

  word: ($) => $.identifier,

  extras: ($) => [/[\s﻿ ]/, /\\\r?\n/, $.comment],

  supertypes: ($) => [$.expression, $.statement],

  conflicts: ($) => [
    [$.call_expression, $.parenthesized_expression],
    [$._unterminated_expression, $.array_literal],
    [$.block, $.array_literal],
  ],

  rules: {
    source_file: ($) => seq(repeat($.statement), optional($._unterminated_statement)),

    // ------------------------------------------------------------------
    // Statements
    // ------------------------------------------------------------------
    statement: ($) =>
      choice(
        $.procedure_declaration,
        $.variable_declaration,
        $.if_statement,
        $.for_statement,
        $.for_in_statement,
        $.while_statement,
        $.do_while_statement,
        $.switch_statement,
        $.break_statement,
        $.continue_statement,
        $.return_statement,
        $.block,
        $.command_statement,
        $.expression_statement,
        $.empty_statement,
      ),

    empty_statement: (_) => ";",

    block: ($) =>
      prec.dynamic(2, seq("{", repeat($.statement), optional($._unterminated_statement), "}")),

    // Maya accepts a last statement without its `;` (end of file / end of block).
    _unterminated_statement: ($) =>
      choice(
        alias($._unterminated_command, $.command_statement),
        alias($._unterminated_expression, $.expression_statement),
        alias($._unterminated_declaration, $.variable_declaration),
        alias($._unterminated_return, $.return_statement),
      ),

    _unterminated_command: ($) => $.command_invocation,
    _unterminated_expression: ($) => $.expression,
    _unterminated_declaration: ($) =>
      seq(
        optional(alias("global", $.global_keyword)),
        field("type", $.type),
        commaSep1($.declarator),
      ),
    _unterminated_return: ($) => seq("return", optional($.expression)),

    expression_statement: ($) => seq($.expression, ";"),

    command_statement: ($) => prec.dynamic(2, seq($.command_invocation, ";")),

    procedure_declaration: ($) =>
      seq(
        optional(alias("global", $.global_keyword)),
        "proc",
        optional(field("return_type", $.return_type)),
        field("name", $.identifier),
        field("parameters", $.parameter_list),
        field("body", $.block),
      ),

    return_type: ($) => seq($.type, optional($.array_dimension)),

    parameter_list: ($) => seq("(", commaSep($.parameter), ")"),

    parameter: ($) =>
      seq(
        field("type", $.type),
        optional($.array_dimension),
        field("name", $.variable),
        repeat($.array_dimension),
      ),

    // `[]`, `[3]`, `[$n + 1]`: one array dimension. `matrix $m[2][3]` has two of them.
    array_dimension: ($) => seq("[", optional(field("size", $.expression)), "]"),

    type: (_) => choice("int", "float", "string", "vector", "matrix"),

    variable_declaration: ($) =>
      seq(
        optional(alias("global", $.global_keyword)),
        field("type", $.type),
        commaSep1($.declarator),
        ";",
      ),

    declarator: ($) =>
      seq(
        field("name", $.variable),
        repeat($.array_dimension),
        optional(seq(field("operator", alias("=", $.operator)), field("value", $.expression))),
      ),

    if_statement: ($) =>
      prec.right(
        seq(
          "if",
          field("condition", $.parenthesized_expression),
          field("consequence", $.statement),
          optional(seq("else", field("alternative", $.statement))),
        ),
      ),

    for_statement: ($) =>
      seq(
        "for",
        "(",
        field("initializer", optional(commaSep1($.expression))),
        ";",
        field("condition", optional($.expression)),
        ";",
        field("update", optional(commaSep1($.expression))),
        ")",
        field("body", $.statement),
      ),

    for_in_statement: ($) =>
      seq(
        "for",
        "(",
        field("variable", $.variable),
        "in",
        field("iterable", $.expression),
        ")",
        field("body", $.statement),
      ),

    while_statement: ($) =>
      seq(
        "while",
        field("condition", $.parenthesized_expression),
        field("body", $.statement),
      ),

    do_while_statement: ($) =>
      seq(
        "do",
        field("body", $.statement),
        "while",
        field("condition", $.parenthesized_expression),
        ";",
      ),

    switch_statement: ($) =>
      seq(
        "switch",
        field("value", $.parenthesized_expression),
        "{",
        repeat(choice($.case_clause, $.default_clause)),
        "}",
      ),

    case_clause: ($) =>
      seq(
        "case",
        field("value", $.expression),
        ":",
        optional(field("body", $.case_body)),
      ),

    default_clause: ($) =>
      seq("default", ":", optional(field("body", $.case_body))),

    // One or more statements. Tree-sitter cannot make an empty node, so a fall-through
    // `case 2:` has no `body:` field at all (query it with `(case_clause !body)`).
    case_body: ($) => repeat1($.statement),

    break_statement: (_) => seq("break", ";"),

    continue_statement: (_) => seq("continue", ";"),

    return_statement: ($) => seq("return", optional($.expression), ";"),

    // ------------------------------------------------------------------
    // Commands: `createNode transform -n "foo";`
    // ------------------------------------------------------------------
    command_invocation: ($) =>
      seq(
        field("name", $.identifier),
        repeat(field("argument", $._command_argument)),
      ),

    // Backticks cannot nest, so a captured command has no capture argument.
    captured_command: ($) =>
      seq(
        field("name", $.identifier),
        repeat(field("argument", $._plain_argument)),
      ),

    _command_argument: ($) => choice($._plain_argument, $.capture_expression),

    _plain_argument: ($) =>
      choice(
        $.flag,
        $.spaced_flag,
        $.number,
        $.string,
        $.boolean,
        $.negated_argument,
        $.identifier,
        $.type_name,
        $.bareword_expression,
        $.dag_path_expression,
        $._variable_argument,
        $.parenthesized_expression,
        $.vector_literal,
        $.matrix_literal,
        $.array_literal,
      ),

    type_name: ($) => alias($.type, $.identifier),

    negated_argument: ($) =>
      seq(
        "-",
        choice($.number, $._variable_argument, $.parenthesized_expression),
      ),

    // Maya tolerates a space after the dash: `text - l "foo"`
    spaced_flag: ($) => seq("-", $.identifier),

    flag: (_) => token(prec(1, /-[a-zA-Z_][a-zA-Z0-9_]*/)),

    // `pCube1.vtx[0:3]`, `:time1`, `ns:obj.t`, `a:b:obj`, `*_grp`: a name with no `|`. It may
    // be a DG node or a DAG node written by its short name, so the tree does not claim either.
    //
    // Namespaces nest: in `a:b:obj` the outer `namespace` is `a:b` (name: b, parent: the
    // namespace `a`). A leading `:` is the `root_namespace`.
    bareword_expression: ($) =>
      choice(
        seq($.bareword, optional($._name_suffix)),
        seq(
          $.root_namespace,
          alias($._bareword_immediate, $.bareword),
          optional($._name_suffix),
        ),
        seq(
          $.namespace,
          token.immediate(":"),
          alias($._bareword_immediate, $.bareword),
          optional($._name_suffix),
        ),
      ),

    namespace: ($) =>
      choice(
        field("name", alias($.bareword, $.namespace_name)),
        seq(
          field("parent", $.namespace),
          token.immediate(":"),
          field("name", alias($._bareword_immediate, $.namespace_name)),
        ),
        seq(
          field("parent", $.root_namespace),
          field("name", alias($._bareword_immediate, $.namespace_name)),
        ),
      ),

    root_namespace: (_) => ":",

    // `|group1|pCube1`, `|a|b.vtx[0:3]`, `a|b`: a name with a `|` is always a DAG path.
    dag_path_expression: ($) =>
      seq($.dag_path, optional($._name_suffix)),

    // `[0:3]`, `[0].x`, `[1].b[2]`: a tail (`.x`) is only valid after a subscript.
    _name_suffix: ($) =>
      seq($.bareword_subscript, repeat(choice($.bareword_subscript, $.bareword_tail))),

    bareword: (_) => token(/[a-zA-Z_*.][a-zA-Z0-9_*.]*/),

    _bareword_immediate: (_) => token.immediate(/[a-zA-Z0-9_*.]+/),

    // `|group1|pCube1`, `|ns:a|ns:b.tx`, `a|b`: each `|`-separated segment is a `bareword`, or a
    // namespace plus a `bareword`. Segments after a `|` must touch it.
    dag_path: ($) =>
      seq(
        choice(
          seq("|", alias($._dag_segment_after_pipe, $.dag_segment)),
          seq(
            alias($._dag_first_segment, $.dag_segment),
            token.immediate("|"),
            alias($._dag_segment_after_pipe, $.dag_segment),
          ),
        ),
        repeat(
          seq(token.immediate("|"), alias($._dag_segment_after_pipe, $.dag_segment)),
        ),
      ),

    _dag_first_segment: ($) =>
      choice(
        $.bareword,
        seq(
          $.namespace,
          token.immediate(":"),
          alias($._bareword_immediate, $.bareword),
        ),
      ),

    _dag_segment_after_pipe: ($) =>
      choice(
        alias($._bareword_immediate, $.bareword),
        seq(
          alias($._namespace_immediate, $.namespace),
          token.immediate(":"),
          alias($._bareword_immediate, $.bareword),
        ),
      ),

    _namespace_immediate: ($) =>
      choice(
        field("name", alias($._bareword_immediate, $.namespace_name)),
        seq(
          field("parent", alias($._namespace_immediate, $.namespace)),
          token.immediate(":"),
          field("name", alias($._bareword_immediate, $.namespace_name)),
        ),
      ),

    bareword_tail: (_) => token.immediate(/[a-zA-Z0-9_*.]+/),

    // `[2]`, `[0:3]`, `[$i:$j]`, `[:3]`, `[3:]`, `[*]`, `[]`
    bareword_subscript: ($) =>
      seq(
        token.immediate("["),
        optional($._subscript_content),
        "]",
      ),

    _subscript_content: ($) =>
      choice($.index_range, $.index_all, $.expression),

    // `0:3`, `$i:$j`, `:3`, `3:`
    index_range: ($) =>
      seq(
        optional(field("start", $.expression)),
        ":",
        optional(field("end", $.expression)),
      ),

    index_all: (_) => "*",

    // ------------------------------------------------------------------
    // Expressions
    // ------------------------------------------------------------------
    expression: ($) =>
      choice(
        $.assignment_expression,
        $.ternary_expression,
        $.binary_expression,
        $.unary_expression,
        $.update_expression,
        $.cast_expression,
        $.call_expression,
        $.subscript_expression,
        $.member_expression,
        $.capture_expression,
        $.parenthesized_expression,
        $.vector_literal,
        $.matrix_literal,
        $.array_literal,
        $.variable,
        $.number,
        $.string,
        $.boolean,
      ),

    // A variable used as a command argument: `$v`, `$v[0]`, `$v[$i].x`. Same node kinds as in expressions.
    _variable_argument: ($) =>
      choice(
        $.variable,
        alias($._argument_subscript, $.subscript_expression),
        alias($._argument_member, $.member_expression),
      ),

    _argument_subscript: ($) =>
      seq(
        field("value", $._variable_argument),
        "[",
        field("index", $._subscript_content),
        "]",
      ),

    _argument_member: ($) =>
      seq(field("value", $._variable_argument), field("member", $.member)),

    assignment_expression: ($) =>
      prec.right(
        PREC.assign,
        seq(
          field("left", $.expression),
          field("operator", alias(choice("=", "+=", "-=", "*=", "/="), $.operator)),
          field("right", $.expression),
        ),
      ),

    ternary_expression: ($) =>
      prec.right(
        PREC.ternary,
        seq(
          field("condition", $.expression),
          "?",
          field("consequence", $.expression),
          ":",
          field("alternative", $.expression),
        ),
      ),

    binary_expression: ($) =>
      choice(
        ...[
          ["||", PREC.or],
          ["&&", PREC.and],
          ["==", PREC.equality],
          ["!=", PREC.equality],
          ["<", PREC.relational],
          ["<=", PREC.relational],
          [">", PREC.relational],
          [">=", PREC.relational],
          ["+", PREC.additive],
          ["-", PREC.additive],
          ["*", PREC.multiplicative],
          ["/", PREC.multiplicative],
          ["%", PREC.multiplicative],
          ["^", PREC.multiplicative],
        ].map(([operator, precedence]) =>
          prec.left(
            /** @type {number} */ (precedence),
            seq(
              field("left", $.expression),
              field("operator", alias(/** @type {string} */ (operator), $.operator)),
              field("right", $.expression),
            ),
          ),
        ),
      ),

    unary_expression: ($) =>
      prec(
        PREC.unary,
        seq(field("operator", alias(choice("!", "-", "+"), $.operator)), field("operand", $.expression)),
      ),

    update_expression: ($) =>
      choice(
        prec.right(
          PREC.unary,
          seq(field("operator", alias(choice("++", "--"), $.operator)), field("operand", $.expression)),
        ),
        prec(
          PREC.postfix,
          seq(field("operand", $.expression), field("operator", alias(choice("++", "--"), $.operator))),
        ),
      ),

    cast_expression: ($) =>
      prec(PREC.cast, seq("(", $.type, ")", field("value", $.expression))),

    // `name(args)` or `name (args)`. At the start of a statement a parseable command wins
    // (`print ("a" + "b");` and `print("a");` are commands, as they are in Maya). A call only
    // appears where a command cannot: inside expressions (`$a = size($b)`) or with several
    // comma-separated arguments (`foo(1, 2);`).
    call_expression: ($) =>
      prec.dynamic(
        1,
        seq(
          field("function", choice($.identifier, alias($.type, $.identifier))),
          "(",
          field("arguments", commaSep($.expression)),
          ")",
        ),
      ),

    subscript_expression: ($) =>
      prec(
        PREC.postfix,
        seq(field("value", $.expression), "[", field("index", $.expression), "]"),
      ),

    member_expression: ($) =>
      prec(
        PREC.postfix,
        seq(field("value", $.expression), field("member", $.member)),
      ),

    member: (_) => token.immediate(prec(2, /\.[a-zA-Z_][a-zA-Z0-9_]*/)),

    parenthesized_expression: ($) => seq("(", $.expression, ")"),

    // `command args` evaluated: `ls -sl`
    capture_expression: ($) =>
      seq("`", choice(alias($.captured_command, $.command_invocation), $.call_expression), "`"),

    // `<<1, 2, 3>>`
    vector_literal: ($) => seq("<<", optional(commaSep1($.expression)), ">>"),

    // `<<1, 2; 3, 4>>`: rows are separated by `;`
    matrix_literal: ($) =>
      seq("<<", $.matrix_row, repeat1(seq(";", $.matrix_row)), ">>"),

    matrix_row: ($) => commaSep1($.expression),

    array_literal: ($) => seq("{", commaSep($.expression), "}"),

    // ------------------------------------------------------------------
    // Tokens
    // ------------------------------------------------------------------
    variable: (_) => token(/\$[a-zA-Z_][a-zA-Z0-9_]*/),

    identifier: (_) => /[a-zA-Z_][a-zA-Z0-9_]*/,

    number: (_) =>
      token(
        choice(
          /0[xX][0-9a-fA-F]+/,
          /(\d+\.?\d*|\.\d+)([eE][+-]?\d+)?/,
        ),
      ),

    string: (_) => token(/"([^"\\]|\\(.|\r?\n))*"/),

    boolean: (_) => choice("true", "false", "yes", "no", "on", "off"),

    comment: (_) =>
      token(
        choice(seq("//", /[^\r\n]*/), seq("/*", /[^*]*\*+([^/*][^*]*\*+)*/, "/")),
      ),
  },
});
