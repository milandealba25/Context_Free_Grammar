"""Error types shared by the lexer and parser."""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class SourcePosition:
    line: int
    column: int
    offset: int

    def __str__(self) -> str:
        return f"linea {self.line}, columna {self.column}"


class MiniTritonError(Exception):
    """Base error with source position information."""

    def __init__(self, message: str, position: SourcePosition):
        super().__init__(message)
        self.message = message
        self.position = position

    def __str__(self) -> str:
        return f"{self.message} ({self.position})"


class LexError(MiniTritonError):
    """Raised when the input cannot be tokenized."""


class ParseError(MiniTritonError):
    """Raised when the token stream violates the grammar."""

