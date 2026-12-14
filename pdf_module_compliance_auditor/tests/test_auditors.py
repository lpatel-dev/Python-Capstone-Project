"""Unit tests for both auditor implementations."""
import csv
import json
import tempfile
import unittest
from pathlib import Path

from pdf_compliance_auditor.function_based import audit as function_audit
from pdf_compliance_auditor.class_based import PDFComplianceAuditor
from pdf_compliance_auditor.common import MissingManifestError, InvalidRowError

VALID = {
    "filename": "module01.pdf", "module_code": "PY-001",
    "page_count": "1", "file_size_kb": "0.1", "has_toc": "false",
    "has_images": "true", "author": "Training Team", "status": "final",
}
FIELDS = list(VALID)


class AuditorTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.root = Path(self.temp.name)
        self.csv_path = self.root / "manifest.csv"
        self.json_path = self.root / "manifest.json"

    def tearDown(self):
        self.temp.cleanup()

    def write_csv(self, rows):
        with self.csv_path.open("w", newline="", encoding="utf-8") as stream:
            writer = csv.DictWriter(stream, fieldnames=FIELDS)
            writer.writeheader()
            writer.writerows(rows)

    def test_happy_path_both_implementations(self):
        self.write_csv([VALID.copy()])
        function_report = function_audit(self.csv_path)
        class_report = PDFComplianceAuditor.default().audit(self.csv_path)
        self.assertEqual(function_report, class_report)
        self.assertEqual(function_report["compliant_count"], 1)
        self.assertEqual(function_report["compliance_rate"], 100.0)

    def test_json_single_row_and_boundary_values(self):
        row = VALID.copy()
        row["page_count"] = 1
        row["file_size_kb"] = 0.001
        self.json_path.write_text(json.dumps([row]), encoding="utf-8")
        self.assertEqual(PDFComplianceAuditor().audit(self.json_path)["compliant_count"], 1)

    def test_empty_manifest(self):
        self.write_csv([])
        report = function_audit(self.csv_path)
        self.assertEqual(report["total_files"], 0)
        self.assertEqual(report["compliance_rate"], 0.0)

    def test_missing_file(self):
        with self.assertRaises(MissingManifestError):
            function_audit(self.root / "missing.csv")

    def test_malformed_csv_row(self):
        self.csv_path.write_text(",".join(FIELDS) + "\nshort,row\n", encoding="utf-8")
        with self.assertRaises(InvalidRowError):
            function_audit(self.csv_path)

    def test_fractional_page_count_is_invalid(self):
        row = VALID.copy()
        row["page_count"] = 1.5
        self.write_csv([row])
        report = function_audit(self.csv_path)
        self.assertIn("INVALID_PAGE_COUNT", report["issues_by_file"]["module01.pdf"])

    def test_invalid_numeric_type_and_status(self):
        row = VALID.copy()
        row["page_count"] = "many"
        row["status"] = "published"
        self.write_csv([row])
        report = PDFComplianceAuditor().audit(self.csv_path)
        self.assertIn("INVALID_PAGE_COUNT", report["issues_by_file"]["module01.pdf"])
        self.assertIn("INVALID_STATUS", report["issues_by_file"]["module01.pdf"])

    def test_directory_recursion(self):
        nested = self.root / "nested"
        nested.mkdir()
        with (nested / "inside.csv").open("w", newline="", encoding="utf-8") as stream:
            writer = csv.DictWriter(stream, fieldnames=FIELDS)
            writer.writeheader()
            writer.writerow(VALID)
        self.assertEqual(function_audit(self.root)["total_files"], 1)

    def test_decorators_and_validator_dunders(self):
        auditor = PDFComplianceAuditor()
        self.assertEqual(str(auditor.validators[0]), "FilenameValidator(INVALID_FILENAME)")
        self.assertEqual(repr(auditor.validators[0]), "FilenameValidator()")
        self.assertEqual(auditor.validators[0], auditor.validators[0])


if __name__ == "__main__":
    unittest.main()
