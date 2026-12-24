import json
import tempfile
import unittest
from pathlib import Path

from triage.__main__ import load
from triage.core import analyze, handoff, validate_draft

ROOT = Path(__file__).resolve().parents[1]


def fixture(name):
    return json.loads((ROOT / "examples" / name).read_text(encoding="utf-8"))


class IntegrationTests(unittest.TestCase):
    def test_catalog_drift(self):
        report = analyze(fixture("catalog-drift.json"))
        self.assertEqual(report["severity"], "high")
        self.assertEqual([f["code"] for f in report["findings"]],
                         ["MISSING_SKU", "UNEXPECTED_SKU", "FIELD_MISMATCH", "FIELD_MISMATCH"])

    def test_http_classification(self):
        for status, code in [(401, "HTTP_AUTHENTICATION"), (403, "HTTP_AUTHORIZATION"),
                             (404, "HTTP_NOT_FOUND"), (429, "HTTP_RATE_LIMIT"),
                             (500, "HTTP_SERVER_ERROR"), (504, "HTTP_TIMEOUT")]:
            with self.subTest(status=status):
                self.assertEqual(analyze({"case_id": "TEST", "http": {"status": status}})["findings"][0]["code"], code)

    def test_clean_catalog_decimal_equivalence(self):
        row = {"sku":"X","title":"A","currency":"usd","price":"2.00","in_stock":True}
        report = analyze({"case_id":"TEST", "expected":[row], "observed":[{**row,"currency":"USD","price":2}]})
        self.assertEqual(report["findings"], [])
        self.assertFalse(report["requires_human_review"])

    def test_rejects_partial_catalog(self):
        with self.assertRaises(ValueError):
            analyze({"case_id":"TEST", "expected":[]})

    def test_malformed_and_duplicate(self):
        row = {"sku":"X","title":"A","currency":"USD","price":"NaN","in_stock":"yes"}
        report = analyze({"case_id":"TEST", "expected":[row, row, {}], "observed":[]})
        codes = [f["code"] for f in report["findings"]]
        self.assertIn("DUPLICATE_SKU", codes)
        self.assertIn("INVALID_RECORD", codes)
        self.assertEqual(codes.count("INVALID_FIELD"), 2)

    def test_malformed_status(self):
        for value in [True, 0, "401", 600]:
            with self.subTest(status=value), self.assertRaises(ValueError):
                analyze({"case_id":"TEST","http":{"status":value}})

    def test_handoff_excludes_arbitrary_http_payload(self):
        report = analyze({"case_id":"TEST", "http":{"status":401,"authorization":"DEMO_SECRET"}})
        self.assertNotIn("DEMO_SECRET", json.dumps(handoff(report)))

    def test_model_gate_accepts_evidence_only(self):
        report = analyze(fixture("catalog-drift.json"))
        self.assertEqual(validate_draft(report, fixture("draft-valid.json")), [])

    def test_model_gate_rejects_invented_claims(self):
        report = analyze(fixture("catalog-drift.json"))
        errors = validate_draft(report, fixture("draft-invalid.json"))
        self.assertIn("unknown evidence reference", errors)
        self.assertIn("high-severity findings omitted", errors)
        self.assertIn("human review required", errors)
        self.assertIn("draft has unexpected or missing fields", errors)

    def test_model_gate_invalid_types_and_duplicates(self):
        report = analyze(fixture("rate-limit.json"))
        self.assertIn("selected_finding_ids must be an array of strings", validate_draft(report, {"case_id":"DEMO-002", "selected_finding_ids":[{}], "requires_human_review":True}))
        self.assertIn("duplicate evidence references", validate_draft(report, {"case_id":"DEMO-002", "selected_finding_ids":["F001","F001"], "requires_human_review":True}))


class CliLoadTests(unittest.TestCase):
    """The CLI reads JSON from disk; numeric prices must reach analyze() undamaged."""

    def analyze_prices(self, expected, observed):
        row = '{"sku":"X","title":"A","currency":"USD","price":%s,"in_stock":true}'
        text = '{"case_id":"TEST","expected":[%s],"observed":[%s]}' % (row % expected, row % observed)
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "case.json"
            path.write_text(text, encoding="utf-8")
            return analyze(load(str(path)))

    def test_numeric_prices_beyond_float_precision_still_differ(self):
        for expected, observed in [("0.10000000000000001", "0.1"),
                                   ("12345678901234567.89", "12345678901234567.00")]:
            with self.subTest(expected=expected, observed=observed):
                report = self.analyze_prices(expected, observed)
                self.assertEqual([f["code"] for f in report["findings"]], ["FIELD_MISMATCH"])

    def test_numeric_prices_keep_decimal_equivalence(self):
        self.assertEqual(self.analyze_prices("24.90", "24.9")["findings"], [])
        self.assertEqual(self.analyze_prices("2", "2.00")["findings"], [])


if __name__ == "__main__":
    unittest.main()
