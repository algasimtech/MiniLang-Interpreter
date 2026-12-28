from dataclasses import dataclass

from .tokens import Token


# Base classes
class Expr:
    pass


class Stmt:
    pass


# Expression nodes

@dataclass
class Literal(Expr):
    token: Token


@dataclass
class Variable(Expr):
    name: Token


@dataclass
class Unary(Expr):
    operator: Token
    operand: Expr


@dataclass
class Binary(Expr):
    left: Expr
    operator: Token
    right: Expr


@dataclass
class Call(Expr):
    name: Token
    arguments: list[Expr]


# Statement nodes

@dataclass
class VariableDeclaration(Stmt):
    name: Token
    initializer: Expr


@dataclass
class Assignment(Stmt):
    name: Token
    value: Expr


@dataclass
class PrintStatement(Stmt):
    expression: Expr


@dataclass
class Block(Stmt):
    statements: list[Stmt]


@dataclass
class IfStatement(Stmt):
    condition: Expr
    then_branch: Block
    else_branch: Block | None


@dataclass
class WhileStatement(Stmt):
    condition: Expr
    body: Block


@dataclass
class FunctionDeclaration(Stmt):
    name: Token
    parameters: list[Token]
    body: Block


@dataclass
class ReturnStatement(Stmt):
    keyword: Token
    value: Expr


@dataclass
class CallStatement(Stmt):
    call: Call