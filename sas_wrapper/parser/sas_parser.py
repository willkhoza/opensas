from lark import Lark

# SAS code is case-insensitive, so the grammar will parse lowercase input.
sas_grammar = r"""
    ?start: program
    program: (data_step | proc_step)+

    // --- DATA Step Rules ---
    data_step: "data" table_name ";" statements "run" ";"
    statements: statement*

    statement: set_statement ";"
             | keep_statement ";"
             | drop_statement ";"
             | rename_statement ";"
             | assignment_statement ";"
             | if_statement

    set_statement: "set" table_name
    keep_statement: "keep" CNAME+
    drop_statement: "drop" CNAME+
    rename_statement: "rename" (CNAME "=" CNAME)+
    assignment_statement: CNAME "=" expression
    if_statement: "if" condition "then" CNAME "=" expression ";" ( "else" CNAME "=" expression ";" )?

    condition: expression (COMP_OP expression)*
    expression: term (ADD_OP term)*
    term:       factor (MUL_OP factor)*
    factor:     NUMBER | STRING | CNAME | "(" expression ")"

    // --- PROC Step Rules ---
    proc_step: proc_means | proc_freq | proc_print

    proc_means: "proc" "means" proc_options? ";" "run" ";"
    proc_print: "proc" "print" proc_options? ";" "run" ";"
    proc_freq:  "proc" "freq"  proc_options? ";" tables_statement? "run" ";"

    proc_options: "data" "=" table_name
    tables_statement: "tables" CNAME+ ";"

    // --- Common Rules & Terminals ---
    table_name: CNAME ("." CNAME)?

    COMP_OP: ">" | "<" | "=" | ">=" | "<=" | "!=" | "<>"
    ADD_OP: "+" | "-"
    MUL_OP: "*" | "/"

    STRING: /'[^']*'/

    // Use C-style block comments to avoid ambiguity with multiplication operator
    COMMENT: /\/\*[\s\S]*?\*\//

    %import common.CNAME
    %import common.NUMBER
    %import common.WS
    %ignore WS
    %ignore COMMENT
"""

class SASParser:
    def __init__(self):
        self.parser = Lark(
            sas_grammar,
            start='program',
            parser='lalr',
        )

    def parse(self, code: str):
        return self.parser.parse(code.lower())
