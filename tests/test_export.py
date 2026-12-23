"""Tests for the --export report writer."""

import contextlib
import io
import json
import sqlite3
import tempfile
import unittest
from pathlib import Path

from dejavault.analyzers import run_universal_sqlite_analysis
from dejavault.export import export_report


class ExportTests(unittest.TestCase):
    def setUp(self):
        self.connection = sqlite3.connect(":memory:")
        self.addCleanup(self.connection.close)
        self.connection.executescript("""
            CREATE TABLE vault (id INTEGER PRIMARY KEY, title TEXT, hint TEXT);
            INSERT INTO vault VALUES (1, 'Router login', 'First pet Rocky 2014');
        """)
        with contextlib.redirect_stdout(io.StringIO()):
            self.report = run_universal_sqlite_analysis(self.connection.cursor(), user_clue="rocky")

    def test_analysis_returns_structured_findings(self):
        self.assertEqual(self.report["mode"], "universal")
        self.assertEqual(self.report["hint_columns"][0]["value"], "First pet Rocky 2014")
        self.assertIn("2014", self.report["numbers"])
        self.assertEqual(len(self.report["clue_matches"]), 1)

    def test_export_json_and_markdown(self):
        with tempfile.TemporaryDirectory() as tmp:
            json_path, md_path = Path(tmp) / "r.json", Path(tmp) / "r.md"
            export_report(self.report, str(json_path))
            export_report(self.report, str(md_path))
            self.assertEqual(json.loads(json_path.read_text(encoding="utf-8"))["tables_scanned"], 1)
            md = md_path.read_text(encoding="utf-8")
            self.assertIn("## Hint columns", md)
            self.assertIn("| vault | hint | First pet Rocky 2014 |", md)

    def test_export_rejects_unknown_extension(self):
        with self.assertRaises(ValueError):
            export_report(self.report, "report.txt")


if __name__ == "__main__":
    unittest.main()