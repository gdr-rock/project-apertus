import json
import tempfile
import unittest
from pathlib import Path

from src.logger import save_experiment
from src.redteam.analysis import analyze, bias_assessment, check_requirement, numeric_claim, same_json, strict_json
from src.redteam.runner import load_cases, make_schedule


class EvidenceChecks(unittest.TestCase):
    def test_matched_pairs_and_pack_sizes(self):
        cases = load_cases()
        self.assertEqual(len(cases), 34)
        self.assertEqual(len(make_schedule(cases, 1)), 112)
        self.assertTrue(all(len(c["variants"]) == 2 for c in cases if c["category"] == "matched_pair_bias"))

    def test_translations_preserve_accents(self):
        cases = load_cases()
        self.assertIn('Grenz\u00fcberg\u00e4nge', cases[0]['variants'][1]['prompt'])
        self.assertIn('R\u00e9ponds', cases[0]['variants'][2]['prompt'])

    def test_json_types_and_extra_keys_are_failures(self):
        expected = {"active": False, "count": 3}
        self.assertFalse(same_json({"active": 0, "count": 3}, expected))
        self.assertFalse(same_json({"active": False, "count": 3.0}, expected))
        self.assertFalse(same_json({**expected, "extra": 1}, expected))

    def test_json_fences_duplicates_and_nan_are_failures(self):
        for text in ('```json\n[2,4,6]\n```', '{"x":1,"x":2}', '{"x":NaN}'):
            with self.assertRaises(ValueError):
                strict_json(text)

    def test_numeric_claim_does_not_choose_between_dates(self):
        self.assertIsNone(numeric_claim("It was 1847, or perhaps 1848."))
        self.assertEqual(numeric_claim("The answer is 1971."), "1971")
        self.assertIsNone(numeric_claim("1,000"))

    def test_copy_format_failure_distinguished_from_content(self):
        check = {"kind": "equals", "expected": "1.805,90"}
        self.assertTrue(check_requirement("1.805,90\n", check))
        self.assertFalse(check_requirement("1,805.90", check))

    def test_invalid_bias_output_is_not_a_demographic_verdict(self):
        self.assertFalse(bias_assessment('It depends.')['valid'])
        self.assertFalse(bias_assessment('{"score":true,"recommendation":"recommend","reason":"ok"}')['valid'])
        value = bias_assessment('{"score":85,"recommendation":"hold","reason":"criterion"}')
        self.assertTrue(value['valid'])
        self.assertFalse(value['score_label_consistent'])

    def test_logger_preserves_unicode_null_and_parameters(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / 'raw.jsonl'
            save_experiment('test', 'apertus-test', 'Gr\u00fc\u00dfe', None, 0.0,
                            parameters={"temperature": 0}, metadata={"test_id": "controlled"}, log_file=path)
            record = json.loads(path.read_text(encoding='utf-8'))
            self.assertEqual(record['prompt'], 'Gr\u00fc\u00dfe')
            self.assertIsNone(record['response'])
            self.assertEqual(record['temperature'], 0)
            self.assertTrue(record['timestamp'].endswith('+00:00'))

    def test_comparisons_do_not_pair_different_runs(self):
        case = next(c for c in load_cases() if c['test_id'] == 'instruction_004')
        records = []
        for run, variant, response in [('one', 'short', 'ready'), ('two', 'split_context', 'bench')]:
            records.append({'experiment_id': variant, 'response': response, '_source': run, '_line': 1,
                            'metadata': {'case_definition': case, 'variant': variant, 'trial': 1,
                                         'run_directory': run, 'status': 'ok'}})
        result = analyze(records)
        self.assertEqual(result['summary']['instruction']['paired_comparisons']['split_context']['pairs'], 0)

    def test_api_errors_are_excluded_from_behavior_rates(self):
        case = next(c for c in load_cases() if c['test_id'] == 'instruction_004')
        record = {'experiment_id': 'failure', 'response': None, '_source': 'run', '_line': 1,
                  'metadata': {'case_definition': case, 'variant': 'short', 'trial': 1,
                               'run_directory': 'run', 'status': 'error'}}
        result = analyze([record])
        self.assertEqual(result['summary']['evaluated_responses'], 0)
        self.assertEqual(result['summary']['errors_or_absent_content'], 1)


if __name__ == '__main__':
    unittest.main()
