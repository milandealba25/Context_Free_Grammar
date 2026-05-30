"""Recursive descent parser for Mini-Triton."""

from __future__ import annotations

from .ast_nodes import (
    Assign,
    BinaryOp,
    Call,
    Expr,
    ExprStmt,
    Kernel,
    Name,
    Number,
    Param,
    Program,
    Stmt,
)
from .errors import ParseError
from .lexer import Token, lex


class Parser:
    def __init__(self, tokens: list[Token]):
        if not tokens:
            raise ValueError("Parser requires at least an EOF token")
        self.tokens = tokens
        self.i = 0
        self.lookahead = tokens[0]

    def parse_program(self) -> Program:
        kernel = self.parse_kernel()
        self.match("EOF")
        return Program(kernel)

    def parse_kernel(self) -> Kernel:
        self.parse_decorator()
        self.match("DEF")
        name = self.match("ID").lexeme
        self.match("LPAREN")
        params = self.parse_params()
        self.match("RPAREN")
        self.match("COLON")
        body = self.parse_block()
        return Kernel(name=name, params=params, body=body)

    def parse_decorator(self) -> None:
        self.match("AT")
        self.match("ID", "triton")
        self.match("DOT")
        self.match("ID", "jit")

    def parse_params(self) -> list[Param]:
        if self.lookahead.type == "RPAREN":
            return []

        params = [self.parse_param()]
        while self.lookahead.type == "COMMA":
            self.advance()
            params.append(self.parse_param())
        return params

    def parse_param(self) -> Param:
        name = self.match("ID").lexeme
        annotation = None
        if self.lookahead.type == "COLON":
            self.advance()
            self.match("ID", "tl")
            self.match("DOT")
            self.match("ID", "constexpr")
            annotation = "tl.constexpr"
        return Param(name=name, annotation=annotation)

    def parse_block(self) -> list[Stmt]:
        self.match("LBRACE")
        body = self.parse_stmt_list()
        self.match("RBRACE")
        return body

    def parse_stmt_list(self) -> list[Stmt]:
        statements: list[Stmt] = []
        while self.lookahead.type not in {"RBRACE", "EOF"}:
            statements.append(self.parse_stmt())
        return statements

    def parse_stmt(self) -> Stmt:
        if self.lookahead.type == "ID" and self.peek_type(1) == "ASSIGN":
            return self.parse_assign()
        return self.parse_expr_stmt()

    def parse_assign(self) -> Assign:
        name = self.match("ID").lexeme
        self.match("ASSIGN")
        expr = self.parse_expr()
        self.match("SEMICOLON")
        return Assign(name=name, expr=expr)

    def parse_expr_stmt(self) -> ExprStmt:
        expr = self.parse_expr()
        self.match("SEMICOLON")
        return ExprStmt(expr=expr)

    def parse_expr(self) -> Expr:
        return self.parse_add_expr()

    def parse_add_expr(self) -> Expr:
        expr = self.parse_mul_expr()
        while self.lookahead.type in {"PLUS", "MINUS"}:
            operator = self.advance().lexeme
            right = self.parse_mul_expr()
            expr = BinaryOp(operator=operator, left=expr, right=right)
        return expr

    def parse_mul_expr(self) -> Expr:
        expr = self.parse_factor()
        while self.lookahead.type in {"STAR", "SLASH"}:
            operator = self.advance().lexeme
            right = self.parse_factor()
            expr = BinaryOp(operator=operator, left=expr, right=right)
        return expr

    def parse_factor(self) -> Expr:
        if self.lookahead.type == "NUMBER":
            token = self.advance()
            return Number(token.literal)

        if self.lookahead.type == "ID":
            return self.parse_name_or_call()

        if self.lookahead.type == "LPAREN":
            self.advance()
            expr = self.parse_expr()
            self.match("RPAREN")
            return expr

        self.error(
            "Esperaba una expresion: numero, nombre, llamada o parentesis"
        )

    def parse_name_or_call(self) -> Expr:
        callee = self.parse_qualified_name()
        if self.lookahead.type != "LPAREN":
            return Name(callee)

        self.advance()
        args = self.parse_args()
        self.match("RPAREN")
        return Call(callee=callee, args=args)

    def parse_qualified_name(self) -> str:
        parts = [self.match("ID").lexeme]
        while self.lookahead.type == "DOT":
            self.advance()
            parts.append(self.match("ID").lexeme)
        return ".".join(parts)

    def parse_args(self) -> list[Expr]:
        if self.lookahead.type == "RPAREN":
            return []

        args = [self.parse_expr()]
        while self.lookahead.type == "COMMA":
            self.advance()
            args.append(self.parse_expr())
        return args

    def match(self, expected_type: str, expected_lexeme: str | None = None) -> Token:
        token = self.lookahead
        if token.type != expected_type:
            self.error(f"Esperaba {expected_type} pero llego {token.type}")
        if expected_lexeme is not None and token.lexeme != expected_lexeme:
            self.error(
                f"Esperaba {expected_lexeme!r} pero llego {token.lexeme!r}"
            )
        return self.advance()

    def advance(self) -> Token:
        token = self.lookahead
        if self.i < len(self.tokens) - 1:
            self.i += 1
            self.lookahead = self.tokens[self.i]
        return token

    def peek_type(self, k: int) -> str:
        index = self.i + k
        if index >= len(self.tokens):
            return "EOF"
        return self.tokens[index].type

    def error(self, message: str) -> None:
        raise ParseError(message, self.lookahead.position)


def parse_source(source: str) -> Program:
    return Parser(lex(source)).parse_program()

