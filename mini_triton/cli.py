"""Command-line interface for the Mini-Triton parser."""

from __future__ import annotations

from pathlib import Path
import sys

from .errors import MiniTritonError, SourcePosition
from .parser import parse_source


def main(argv: list[str] | None = None) -> int:
    args = list(sys.argv[1:] if argv is None else argv)
    if len(args) != 1:
        print("Uso: mini_triton_parser <archivo>")
        return 2

    path = Path(args[0])
    try:
        source = path.read_text(encoding="utf-8")
        ast = parse_source(source)
    except OSError as exc:
        print("INVALIDO")
        print(f"No se pudo leer el archivo: {exc}")
        print("En: archivo de entrada")
        return 1
    except MiniTritonError as exc:
        print("INVALIDO")
        print(exc.message)
        print(f"En: {exc.position}")
        return 1

    print("VALIDO")
    print(ast.pretty())
    return 0


def format_position(position: SourcePosition) -> str:
    return str(position)


if __name__ == "__main__":
    raise SystemExit(main())

