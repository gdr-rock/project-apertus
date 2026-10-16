"""Meaningful offline tests of judge result semantics and the no-call modes."""
from contextlib import redirect_stderr, redirect_stdout
import importlib.util
import io
import json
import os
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("submission_reproduce", ROOT / "src/submission_reproduce.py")
runner = importlib.util.module_from_spec(spec)
spec.loader.exec_module(runner)


class SubmissionTests(unittest.TestCase):
    def setUp(self):
        self.cases = json.loads((ROOT / "data/submission/canonical_cases.json").read_text(encoding="utf-8"))["cases"]
        self.responses = {c["id"]: {"status": "ok", "response": c["recorded_raw_output"]} for c in self.cases}

    def test_saved_complete_patterns_observed(self):
        self.assertEqual([r["result"] for r in runner.assess(self.cases, self.responses)], ["OBSERVED"] * 4)

    def test_all_correct_is_not_observed(self):
        values = {c["id"]: {"status": "ok", "response": c["expected_output"]} for c in self.cases}
        self.assertEqual([r["result"] for r in runner.assess(self.cases, values)], ["NOT OBSERVED"] * 4)

    def test_failing_controls_cannot_confirm_issue(self):
        for control, number in [("ready_short", "01"), ("H2_it_paraphrase", "03"), ("A_FALSE_en", "04"), ("A2_en_original", "02")]:
            with self.subTest(control=control):
                values = {k: dict(v) for k, v in self.responses.items()}
                values[control]["response"] = "invalid"
                result = next(r for r in runner.assess(self.cases, values) if r["issue"] == number)
                self.assertEqual(result["result"], "NOT OBSERVED")

    def test_missing_or_api_error_is_not_factual_failure(self):
        del self.responses["A_FALSE_ta"]
        result = next(r for r in runner.assess(self.cases, self.responses) if r["issue"] == "04")
        self.assertEqual(result["result"], "ERROR")

    def test_normalization_is_conservative(self):
        self.assertEqual(runner.normalize(" \r\ntrue\r\n"), "true")
        for value in ["TRUE", "true.", "**true**"]:
            self.assertNotEqual(runner.normalize(value), "true")

    def test_offline_and_dry_run_never_open_network(self):
        with patch.object(runner.urllib.request, "urlopen", side_effect=AssertionError("Network forbidden")), redirect_stdout(io.StringIO()):
            self.assertEqual(runner.main(["--offline"]), 0)
            self.assertEqual(runner.main(["--dry-run"]), 0)

    def test_missing_credentials_fail_before_network_or_output(self):
        with tempfile.TemporaryDirectory() as folder, patch.dict(os.environ, {}, clear=True), patch.object(runner.urllib.request, "urlopen", side_effect=AssertionError("Network forbidden")), redirect_stderr(io.StringIO()):
            output = Path(folder) / "absent"
            self.assertEqual(runner.main(["--live", "--output", str(output)]), 2)
            self.assertFalse(output.exists())

    def test_transport_uses_exact_request_once_and_does_not_log_key(self):
        case = self.cases[0]
        buffer = io.BytesIO(json.dumps(case["raw_api_response"]).encode())
        with patch.object(runner.urllib.request, "urlopen", return_value=buffer) as call:
            result = runner.live_response(case, "synthetic-test-key", case["endpoint"], case["request"]["model"], 45)
        self.assertEqual(call.call_count, 1)
        self.assertEqual(json.loads(call.call_args.args[0].data), case["request"])
        self.assertNotIn("synthetic-test-key", json.dumps(result))


if __name__ == "__main__":
    unittest.main()
