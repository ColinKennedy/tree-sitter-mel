(comment) @comment
(string) @string
(number) @number
(boolean) @constant.builtin

(variable) @variable
(global_keyword) @keyword
(type) @type

[
  "proc"
  "if"
  "else"
  "for"
  "in"
  "while"
  "do"
  "switch"
  "case"
  "default"
  "break"
  "continue"
  "return"
] @keyword

(procedure_declaration name: (identifier) @function)
(parameter name: (variable) @variable.parameter)
(call_expression function: (identifier) @function.call)
(command_invocation name: (identifier) @function.call)

(flag) @attribute
(spaced_flag (identifier) @attribute)

(bareword) @string.special
(bareword_tail) @string.special
(dag_path) @string.special
(namespace_name) @module
(root_namespace) @module
(index_all) @operator
(member) @property

(operator) @operator
"?" @operator

["(" ")" "[" "]" "{" "}" "<<" ">>" "`"] @punctuation.bracket
[";" "," ":"] @punctuation.delimiter
