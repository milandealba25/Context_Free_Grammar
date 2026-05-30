"""Lexer for the Mini-Triton language."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any

from .errors import LexError, SourcePosition


KEYWORDS = {
    "def": "DEF",
}

SINGLE_CHAR_TOKENS = {
    "@": "AT",
    ".": "DOT",
    "(": "LPAREN",
    ")": "RPAREN",
    "{": "LBRACE",
    "}": "RBRACE",
    ",": "COMMA",
    ":": "COLON",
    ";": "SEMICOLON",
    "=": "ASSIGN",
    "+": "PLUS",
    "-": "MINUS",
    "*": "STAR",
    "/": "SLASH",
}


@dataclass(frozen=True)
class Token:
    type: str
    lexeme: str
    literal: Any
    position: SourcePosition

    def __repr__(self) -> str:
        return (
            f"Token(type={self.type!r}, lexeme={self.lexeme!r}, "
            f"literal={self.literal!r}, position={self.position!s})"
        )


class Lexer:
    def __init__(self, source: str):
        self.source = source
        self.tokens: list[Token] = []
        self.start = 0
        self.current = 0
        self.line = 1
        self.column = 1
        self.token_line = 1
        self.token_column = 1

    def scan_tokens(self) -> list[Token]:
        while not self._is_at_end():
            self.start = self.current
            self.token_line = self.line
            self.token_column = self.column
            self._scan_token()

        self.tokens.append(
            Token("EOF", "", None, SourcePosition(self.line, self.column, self.current))
        )
        return self.tokens

    def _scan_token(self) -> None:
        char = self._advance()

        if char in " \r\t":
            return
        if char == "\n":
            return
        if char.isalpha() or char == "_":
            self._identifier()
            return
        if char.isdigit():
            self._number()
            return
        if char in SINGLE_CHAR_TOKENS:
            self._add_token(SINGLE_CHAR_TOKENS[char])
            return

        raise LexError(
            f"Caracter no reconocido {char!r}",
            SourcePosition(self.token_line, self.token_column, self.start),
        )

    def _identifier(self) -> None:
        while self._peek().isalnum() or self._peek() == "_":
            self._advance()

        text = self.source[self.start : self.current]
        token_type = KEYWORDS.get(text, "ID")
        self._add_token(token_type)

    def _number(self) -> None:
        while self._peek().isdigit():
            self._advance()

        if self._peek() == "." and self._peek_next().isdigit():
            self._advance()
            while self._peek().isdigit():
                self._advance()

        text = self.source[self.start : self.current]
        value: int | float = float(text) if "." in text else int(text)
        self._add_token("NUMBER", value)

    def _add_token(self, token_type: str, literal: Any = None) -> None:
        text = self.source[self.start : self.current]
        if literal is None and token_type == "NUMBER":
            literal = int(text)
        self.tokens.append(
            Token(
                token_type,
                text,
                literal,
                SourcePosition(self.token_line, self.token_column, self.start),
            )
        )

    def _advance(self) -> str:
        char = self.source[self.current]
        self.current += 1
        if char == "\n":
            self.line += 1
            self.column = 1
        else:
            self.column += 1
        return char

    def _peek(self) -> str:
        if self._is_at_end():
            return "\0"
        return self.source[self.current]

    def _peek_next(self) -> str:
        if self.current + 1 >= len(self.source):
            return "\0"
        return self.source[self.current + 1]

    def _is_at_end(self) -> bool:
        return self.current >= len(self.source)


def lex(source: str) -> list[Token]:
    return Lexer(source).scan_tokens()

