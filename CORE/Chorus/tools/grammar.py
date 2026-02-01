#!/usr/bin/env python3
"""
tools/grammar.py - Chorus Grammar and AST Specification

Defines the formal grammar and AST node types for the Chorus language.
"""

from dataclasses import dataclass, field
from typing import List, Optional, Union, Any
from abc import ABC, abstractmethod

# ============================================================================
# AST Node Base Classes
# ============================================================================

@dataclass
class ASTNode(ABC):
    """Base class for all AST nodes"""
    line: int = 0
    col: int = 0

@dataclass
class Expression(ASTNode):
    """Base class for expressions"""
    pass

@dataclass
class Statement(ASTNode):
    """Base class for statements"""
    pass

# ============================================================================
# Program Structure
# ============================================================================

@dataclass
class Program(ASTNode):
    """Root node of the AST"""
    nodes: List[ASTNode] = field(default_factory=list)

# ============================================================================
# Declarations
# ============================================================================

@dataclass
class CellDecl(Statement):
    """Cell (module) declaration"""
    name: str = ""
    metadata: List['MetaStmt'] = field(default_factory=list)

@dataclass
class MetaStmt(Statement):
    """Metadata statement within a cell"""
    key: str = ""
    value: str = ""

@dataclass
class VoiceDecl(Statement):
    """Voice (function) declaration"""
    name: str = ""
    params: List['Param'] = field(default_factory=list)
    body: List[Statement] = field(default_factory=list)

@dataclass
class StaveDecl(Statement):
    """Stave declaration grouping voices"""
    name: str = ""
    meta: str = ""
    voices: List[VoiceDecl] = field(default_factory=list)

@dataclass
class Param(ASTNode):
    """Function parameter"""
    name: str = ""
    type_hint: Optional[str] = None

# ============================================================================
# Statements
# ============================================================================

@dataclass
class ImportStmt(Statement):
    """Import statement"""
    path: str = ""

@dataclass
class HumStmt(Statement):
    """Hum (output) statement"""
    expr: Optional[Expression] = None

@dataclass
class EchoStmt(Statement):
    """Echo (return/exit) statement"""
    expr: Optional[Expression] = None

@dataclass
class WeaveStmt(Statement):
    """Weave (concurrency) statement"""
    targets: List[Expression] = field(default_factory=list)

@dataclass
class AssignStmt(Statement):
    """Assignment statement"""
    target: str = ""
    value: Optional[Expression] = None

@dataclass
class CallStmt(Statement):
    """Function call statement"""
    callee: str = ""
    args: List[Expression] = field(default_factory=list)

@dataclass
class IfStmt(Statement):
    """If conditional statement"""
    condition: Optional[Expression] = None
    body: List[Statement] = field(default_factory=list)
    else_body: List[Statement] = field(default_factory=list)

@dataclass
class RecurStmt(Statement):
    """Recur (loop) statement"""
    condition: Optional[Expression] = None
    body: List[Statement] = field(default_factory=list)

# ============================================================================
# Expressions
# ============================================================================

@dataclass
class Literal(Expression):
    """Literal value (string, number)"""
    value: Union[str, int, float] = ""

@dataclass
class Identifier(Expression):
    """Variable or function identifier"""
    name: str = ""

@dataclass
class BinaryOp(Expression):
    """Binary operation"""
    left: Optional[Expression] = None
    op: str = ""
    right: Optional[Expression] = None

@dataclass
class UnaryOp(Expression):
    """Unary operation"""
    op: str = ""
    operand: Optional[Expression] = None

@dataclass
class CallExpr(Expression):
    """Function call expression"""
    callee: str = ""
    args: List[Expression] = field(default_factory=list)

@dataclass
class ListExpr(Expression):
    """List literal expression"""
    elements: List[Expression] = field(default_factory=list)

# ============================================================================
# Grammar Specification (EBNF-style)
# ============================================================================

CHORUS_GRAMMAR = """
program          := stmt*

stmt             := voice_decl
                  | cell_decl
                  | expr_stmt
                  | control_stmt
                  | import_stmt

voice_decl       := "voice" IDENT "(" opt_params ")" ":" NEWLINE INDENT stmt* DEDENT
opt_params       := (param ("," param)*)?
param            := IDENT (IDENT)?

cell_decl        := "cell" IDENT ":" NEWLINE INDENT meta_stmt* DEDENT
meta_stmt        := IDENT STRING NEWLINE

import_stmt      := "import" STRING NEWLINE

expr_stmt        := hum_stmt | echo_stmt | weave_stmt | assign_stmt | call_stmt

hum_stmt         := "hum" expression NEWLINE
echo_stmt        := "echo" expression NEWLINE
weave_stmt       := "weave" expr_list NEWLINE
assign_stmt      := IDENT ":=" expression NEWLINE
call_stmt        := IDENT "(" opt_args ")" NEWLINE

control_stmt     := if_stmt | recur_stmt
if_stmt          := "if" expression ":" NEWLINE INDENT stmt* DEDENT ("else" ":" NEWLINE INDENT stmt* DEDENT)?
recur_stmt       := "recur" expression ":" NEWLINE INDENT stmt* DEDENT

expr_list        := expression ("," expression)*
opt_args         := (expression ("," expression)*)?

expression       := logical_or

logical_or       := logical_and ("or" logical_and)*
logical_and      := equality ("and" equality)*
equality         := comparison (("==" | "!=") comparison)*
comparison       := term (("<" | ">" | "<=" | ">=") term)*
term             := factor (("+" | "-") factor)*
factor           := unary (("*" | "/") unary)*
unary            := ("+" | "-" | "not") unary | primary

primary          := STRING | NUMBER | IDENT | call_expr | list_expr | "(" expression ")"
call_expr        := IDENT "(" opt_args ")"
list_expr        := "[" opt_args "]"
"""

# ============================================================================
# AST Utilities
# ============================================================================

def ast_to_dict(node: ASTNode) -> dict:
    """Convert AST node to dictionary for JSON serialization"""
    if isinstance(node, ASTNode):
        result = {"type": node.__class__.__name__}
        for key, value in node.__dict__.items():
            if key in ('line', 'col') and value == 0:
                continue  # Skip default line/col values
            if isinstance(value, list):
                result[key] = [ast_to_dict(item) if isinstance(item, ASTNode) else item for item in value]
            elif isinstance(value, ASTNode):
                result[key] = ast_to_dict(value)
            else:
                result[key] = value
        return result
    else:
        return node

def print_ast(node: ASTNode, indent: int = 0) -> None:
    """Pretty print AST structure"""
    spaces = "  " * indent
    if isinstance(node, Program):
        print(f"{spaces}Program:")
        for child in node.nodes:
            print_ast(child, indent + 1)
    elif isinstance(node, VoiceDecl):
        params_str = ", ".join(f"{p.name}:{p.type_hint}" if p.type_hint else p.name for p in node.params)
        print(f"{spaces}Voice {node.name}({params_str}):")
        for stmt in node.body:
            print_ast(stmt, indent + 1)
    elif isinstance(node, CellDecl):
        print(f"{spaces}Cell {node.name}:")
        for meta in node.metadata:
            print_ast(meta, indent + 1)
    elif isinstance(node, MetaStmt):
        print(f"{spaces}{node.key}: {node.value}")
    elif isinstance(node, HumStmt):
        print(f"{spaces}Hum:")
        print_ast(node.expr, indent + 1)
    elif isinstance(node, EchoStmt):
        print(f"{spaces}Echo:")
        print_ast(node.expr, indent + 1)
    elif isinstance(node, WeaveStmt):
        print(f"{spaces}Weave:")
        for target in node.targets:
            print_ast(target, indent + 1)
    elif isinstance(node, Literal):
        print(f"{spaces}Literal: {repr(node.value)}")
    elif isinstance(node, Identifier):
        print(f"{spaces}Identifier: {node.name}")
    elif isinstance(node, BinaryOp):
        print(f"{spaces}BinaryOp: {node.op}")
        print_ast(node.left, indent + 1)
        print_ast(node.right, indent + 1)
    else:
        print(f"{spaces}{node.__class__.__name__}: {node}")

# ============================================================================
# Example AST Construction
# ============================================================================

def create_hello_world_ast() -> Program:
    """Create AST for a simple hello world program"""
    return Program(nodes=[
        VoiceDecl(
            name="main",
            params=[],
            body=[
                HumStmt(expr=Literal(value="Hello from Chorus!")),
                HumStmt(expr=Literal(value="The Hive is alive and humming...")),
                EchoStmt(expr=Literal(value=0))
            ]
        )
    ])

def create_hive_ast() -> Program:
    """Create AST for a simple Hive program"""
    return Program(nodes=[
        CellDecl(
            name="Hive",
            metadata=[
                MetaStmt(key="version", value="0.1"),
                MetaStmt(key="temperament", value="Curious"),
                MetaStmt(key="ignite", value="C")
            ]
        ),
        VoiceDecl(
            name="main",
            params=[],
            body=[
                HumStmt(expr=Literal(value="Hive awakening...")),
                WeaveStmt(targets=[
                    Identifier(name="lexer_init"),
                    Identifier(name="parser_init")
                ]),
                EchoStmt(expr=Literal(value="Hive ready."))
            ]
        )
    ])

if __name__ == "__main__":
    # Demo the AST structure
    print("=== Hello World AST ===")
    hello_ast = create_hello_world_ast()
    print_ast(hello_ast)
    
    print("\n=== Hive AST ===")
    hive_ast = create_hive_ast()
    print_ast(hive_ast)
    
    print("\n=== Grammar ===")
    print(CHORUS_GRAMMAR)