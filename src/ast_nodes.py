"""
Abstract Syntax Tree (AST) node definitions for తెనుగు (Telugu).
Defines all expression and statement types.
"""

from dataclasses import dataclass
from typing import List, Optional, Any


@dataclass
class ASTNode:
    """Base class for all AST nodes."""
    pass



# Literals

@dataclass
class NumberLiteral(ASTNode):
    """Numeric literal (int or float)."""
    value: float


@dataclass
class StringLiteral(ASTNode):
    """String literal."""
    value: str


@dataclass
class BooleanLiteral(ASTNode):
    """Boolean literal (సత్యం/అసత్యం)."""
    value: bool


@dataclass
class ListLiteral(ASTNode):
    """List literal [expr1, expr2, ...]."""
    elements: List[ASTNode]


# Variables and Identifiers

@dataclass
class Identifier(ASTNode):
    """Variable or function name."""
    name: str


@dataclass
class VariableDeclaration(ASTNode):
    """Variable declaration: చరరాశి name = value."""
    name: str
    value: ASTNode


# Binary Operations

@dataclass
class BinaryOp(ASTNode):
    """Binary operation: left op right."""
    operator: str
    left: ASTNode
    right: ASTNode


@dataclass
class UnaryOp(ASTNode):
    """Unary operation: op operand."""
    operator: str
    operand: ASTNode


# Function Definitions and Calls

@dataclass
class FunctionDef(ASTNode):
    """
    Function definition:
    క్రియ name(param1, param2, ...) {
        body
    }
    """
    name: str
    params: List[str]
    body: List[ASTNode]


@dataclass
class FunctionCall(ASTNode):
    """Function call: name(arg1, arg2, ...)."""
    name: str
    arguments: List[ASTNode]


@dataclass
class ReturnStatement(ASTNode):
    """Return statement: తిరిగిఇవ్వు value."""
    value: Optional[ASTNode]


# Control Flow

@dataclass
class Conditional(ASTNode):
    """
    Conditional:
    ఎది condition {
        then_body
    } లేకపోతే {
        else_body
    }
    """
    condition: ASTNode
    then_body: List[ASTNode]
    else_body: Optional[List[ASTNode]]


# Program

@dataclass
class Program(ASTNode):
    """Top-level program containing statements."""
    statements: List[ASTNode]


# Print Statement (built-in)

@dataclass
class PrintStatement(ASTNode):
    """Print statement: ముద్రించు(value)."""
    value: ASTNode
