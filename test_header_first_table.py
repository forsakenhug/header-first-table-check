import json
from pathlib import Path
import subprocess
import sys
import unittest

TOOL = Path(__file__).with_name("header_first_table.py")


class TableTest(unittest.TestCase):
    def cli(self, source):
        return subprocess.run([sys.executable, str(TOOL)], input=source, text=True,
                              capture_output=True, check=False)

    def test_normalizes_exported_empty_header(self):
        result = self.cli("[[]]")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(json.loads(result.stdout), [])

    def test_empty_is_idempotent(self):
        self.assertEqual(self.cli("[]").stdout.strip(), "[]")

    def test_named_empty_table_keeps_schema(self):
        self.assertEqual(json.loads(self.cli('[["x","y"]]').stdout), [["x", "y"]])

    def test_data_and_nulls_round_trip(self):
        sample = [["day", "total"], ["Monday", None], ["Tuesday", 3]]
        self.assertEqual(json.loads(self.cli(json.dumps(sample)).stdout), sample)

    def test_columnless_rows_are_not_silently_deleted(self):
        result = self.cli("[[],[]]")
        self.assertEqual(result.returncode, 1)
        self.assertEqual(result.stdout, "")

    def test_non_tabular_values_are_rejected(self):
        for source in ("[1,2,3]", "[{}]", "{}", "null"):
            with self.subTest(source=source):
                self.assertEqual(self.cli(source).returncode, 1)

    def test_ragged_row_reports_position(self):
        result = self.cli('[["x","y"],[1,2],[3]]')
        self.assertEqual(result.returncode, 1)
        self.assertIn("row 2:", result.stderr)
        self.assertEqual(result.stdout, "")

    def test_valid_nonempty_table_preserves_numeric_lexemes(self):
        source = '[ ["x","y"],[1e999,1.234567890123456789] ]'
        result = self.cli(source)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(result.stdout, source)

    def test_invalid_json_is_rejected(self):
        for source in ("[", '[["x"],[NaN]]'):
            with self.subTest(source=source):
                result = self.cli(source)
                self.assertEqual(result.returncode, 1)
                self.assertEqual(result.stdout, "")
