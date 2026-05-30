from __future__ import annotations

import json
from pathlib import Path
import subprocess
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from mini_triton import BinaryOp, MiniTritonError, parse_source  # noqa: E402


CASES = ROOT / "tests" / "cases"
MANIFEST = json.loads((CASES / "manifest.json").read_text(encoding="utf-8"))


class FixtureTests(unittest.TestCase):
    def test_has_required_number_of_cases(self) -> None:
        self.assertGreaterEqual(len(MANIFEST["valid"]), 8)
        self.assertGreaterEqual(len(MANIFEST["invalid"]), 8)
        self.assertGreaterEqual(len(MANIFEST["valid"]) + len(MANIFEST["invalid"]), 16)

    def test_manifest_matches_files(self) -> None:
        valid_files = {path.name for path in (CASES / "valid").glob("*.mt")}
        invalid_files = {path.name for path in (CASES / "invalid").glob("*.mt")}
        self.assertEqual(set(MANIFEST["valid"]), valid_files)
        self.assertEqual(set(MANIFEST["invalid"]), invalid_files)

    def test_valid_fixtures_parse(self) -> None:
        for filename in sorted(MANIFEST["valid"]):
            with self.subTest(filename=filename):
                source = (CASES / "valid" / filename).read_text(encoding="utf-8")
                ast = parse_source(source)
                self.assertEqual(ast.kernel.body.__class__, list)

    def test_invalid_fixtures_fail_with_expected_message(self) -> None:
        for filename, metadata in sorted(MANIFEST["invalid"].items()):
            with self.subTest(filename=filename):
                source = (CASES / "invalid" / filename).read_text(encoding="utf-8")
                with self.assertRaises(MiniTritonError) as ctx:
                    parse_source(source)
                self.assertIn(metadata["contains"], ctx.exception.message)


class ParserBehaviorTests(unittest.TestCase):
    def test_multiplication_has_higher_precedence_than_addition(self) -> None:
        source = (CASES / "valid" / "04_precedence.mt").read_text(encoding="utf-8")
        ast = parse_source(source)
        expr = ast.kernel.body[0].expr

        self.assertIsInstance(expr, BinaryOp)
        self.assertEqual(expr.operator, "+")
        self.assertIsInstance(expr.right, BinaryOp)
        self.assertEqual(expr.right.operator, "*")

    def test_subtraction_is_left_associative(self) -> None:
        source = (CASES / "valid" / "12_left_associative.mt").read_text(
            encoding="utf-8"
        )
        ast = parse_source(source)
        expr = ast.kernel.body[0].expr

        self.assertIsInstance(expr, BinaryOp)
        self.assertEqual(expr.operator, "-")
        self.assertIsInstance(expr.left, BinaryOp)
        self.assertEqual(expr.left.operator, "-")

    def test_cli_reports_valid_and_invalid(self) -> None:
        valid_case = CASES / "valid" / "01_basic_add.mt"
        invalid_case = CASES / "invalid" / "01_missing_decorator.mt"

        valid_run = subprocess.run(
            [sys.executable, str(ROOT / "mini_triton_parser.py"), str(valid_case)],
            cwd=ROOT,
            check=False,
            capture_output=True,
            text=True,
        )
        invalid_run = subprocess.run(
            [sys.executable, str(ROOT / "mini_triton_parser.py"), str(invalid_case)],
            cwd=ROOT,
            check=False,
            capture_output=True,
            text=True,
        )

        self.assertEqual(valid_run.returncode, 0)
        self.assertTrue(valid_run.stdout.startswith("VALIDO"))
        self.assertEqual(invalid_run.returncode, 1)
        self.assertTrue(invalid_run.stdout.startswith("INVALIDO"))
        self.assertIn("En: linea 1, columna 1", invalid_run.stdout)


if __name__ == "__main__":
    unittest.main()

