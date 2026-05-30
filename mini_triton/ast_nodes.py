"""AST node definitions for Mini-Triton."""

from __future__ import annotations

from dataclasses import dataclass
import json
from typing import Any


class AstNode:
    """Base class that provides a readable AST representation."""

    def to_dict(self) -> dict[str, Any]:
        raise NotImplementedError

    def pretty(self) -> str:
        return json.dumps(self.to_dict(), ensure_ascii=False, indent=2)


Expr = AstNode
Stmt = AstNode


@dataclass(frozen=True)
class Program(AstNode):
    kernel: "Kernel"

    def to_dict(self) -> dict[str, Any]:
        return {"Program": self.kernel.to_dict()}


@dataclass(frozen=True)
class Kernel(AstNode):
    name: str
    params: list["Param"]
    body: list[Stmt]

    def to_dict(self) -> dict[str, Any]:
        return {
            "Kernel": {
                "name": self.name,
                "params": [param.to_dict() for param in self.params],
                "body": [stmt.to_dict() for stmt in self.body],
            }
        }


@dataclass(frozen=True)
class Param(AstNode):
    name: str
    annotation: str | None = None

    def to_dict(self) -> dict[str, Any]:
        data: dict[str, Any] = {"name": self.name}
        if self.annotation is not None:
            data["annotation"] = self.annotation
        return {"Param": data}


@dataclass(frozen=True)
class Assign(AstNode):
    name: str
    expr: Expr

    def to_dict(self) -> dict[str, Any]:
        return {"Assign": {"name": self.name, "expr": self.expr.to_dict()}}


@dataclass(frozen=True)
class ExprStmt(AstNode):
    expr: Expr

    def to_dict(self) -> dict[str, Any]:
        return {"ExprStmt": self.expr.to_dict()}


@dataclass(frozen=True)
class BinaryOp(AstNode):
    operator: str
    left: Expr
    right: Expr

    def to_dict(self) -> dict[str, Any]:
        return {
            "BinaryOp": {
                "operator": self.operator,
                "left": self.left.to_dict(),
                "right": self.right.to_dict(),
            }
        }


@dataclass(frozen=True)
class Call(AstNode):
    callee: str
    args: list[Expr]

    def to_dict(self) -> dict[str, Any]:
        return {
            "Call": {
                "callee": self.callee,
                "args": [arg.to_dict() for arg in self.args],
            }
        }


@dataclass(frozen=True)
class Name(AstNode):
    identifier: str

    def to_dict(self) -> dict[str, Any]:
        return {"Name": self.identifier}


@dataclass(frozen=True)
class Number(AstNode):
    value: int | float

    def to_dict(self) -> dict[str, Any]:
        return {"Number": self.value}

