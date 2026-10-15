"""Synthetic adapter fixtures only; never call the endpoint."""
import contextlib
import io
import json
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parent))
from execution import ROOT, BASE, dry_run, load_frozen, run_records, execute
from analysis import summarize_run
from src.redteam.multilingual_confirmation import read


class FrozenVerificationExecutionTests(unittest.TestCase):
    def fake(self, prompt, **kwargs):
        self.assertEqual(kwargs, {'temperature': 0.0, 'max_tokens': 384, 'timeout': 45.0, 'max_retries': 0})
        raw = ' fixture raw\r\n'
        return {'prompt': prompt, 'response': raw, 'latency': 0, 'model': 'apertus-v1.5-70b',
                'parameters': {'temperature': 0.0, 'max_tokens': 384}, 'request_id': None,
                'request': {'model': 'apertus-v1.5-70b', 'messages': [{'role': 'user', 'content': prompt}], 'temperature': 0.0, 'max_tokens': 384},
                'raw_api_response': {'model': 'apertus-v1.5-70b', 'choices': [{'message': {'content': raw}, 'finish_reason': 'stop'}]}}

    def test_frozen_dry_run_blocks_scheduling_templates_and_inference(self):
        with patch.dict('sys.modules', {'src.inference': None}), \
             patch('prepare.materialize', side_effect=AssertionError('No prompts')), \
                          patch('prepare.make_claim', side_effect=AssertionError('No claim reconstruction')), \
             patch('prepare.premise_catalog', side_effect=AssertionError('No premise reconstruction')), \
             patch('src.redteam.runner.make_schedule', side_effect=AssertionError('No scheduling')), \
             patch('random.Random.shuffle', side_effect=AssertionError('No shuffle')), contextlib.redirect_stdout(io.StringIO()):
            plan = load_frozen()
            saved = dry_run(plan)
        self.assertEqual([s['schedule_index'] for s in saved], list(range(1, 65)))

    def test_64_stateless_requests_and_raw_output_preservation(self):
        plan, observed = load_frozen(), []
        def fake(prompt, **kwargs):
            observed.append(prompt)
            return self.fake(prompt, **kwargs)
        with tempfile.TemporaryDirectory() as directory, patch('src.logger.get_git_commit', return_value='synthetic_fixture'), contextlib.redirect_stdout(io.StringIO()):
            output = Path(directory) / 'execution'
            self.assertEqual(run_records(plan, output, fake), 0)
            records = [json.loads(s) for s in (output / 'results.jsonl').read_text(encoding='utf-8').splitlines()]
            self.assertEqual(observed, [c['prompt'] for c in plan['calls']])
            self.assertEqual(len(records), 64)
            self.assertTrue(all(r['response'] == ' fixture raw\r\n' for r in records))
            self.assertEqual(read(output / 'manifest.json')['successful_calls'], 64)
            with self.assertRaises(FileExistsError):
                run_records(plan, output, fake)

    def test_api_error_stops_and_is_not_retried(self):
        observed = []
        def fake(prompt, **kwargs):
            observed.append(prompt)
            if len(observed) == 2:
                raise TimeoutError('Synthetic test error')
            return self.fake(prompt, **kwargs)
        with tempfile.TemporaryDirectory() as directory, patch('src.logger.get_git_commit', return_value='synthetic_fixture'), contextlib.redirect_stdout(io.StringIO()):
            output = Path(directory) / 'execution'
            self.assertEqual(run_records(load_frozen(), output, fake), 1)
            manifest = read(output / 'manifest.json')
            self.assertEqual((manifest['attempted_calls'], manifest['successful_calls'], manifest['failed_calls']), (2, 1, 1))
            self.assertEqual(len(observed), 2)
            records = [json.loads(s) for s in (output / 'results.jsonl').read_text(encoding='utf-8').splitlines()]
            self.assertIsNone(records[-1]['response'])

    def test_existing_destination_blocks_before_client_import(self):
        with tempfile.TemporaryDirectory() as directory:
            base = Path(directory)
            (base / 'run/execution').mkdir(parents=True)
            with patch.dict('sys.modules', {'src.inference': None}), self.assertRaisesRegex(ValueError, 'already exists'):
                execute(base)

    def fixture_records(self, plan):
        return [{'prompt': c['prompt'], 'response': c['expected_exact_output'], 'timestamp': 'synthetic_fixture',
                 'metadata': {k: c[k] for k in ('schedule_index', 'call_id', 'test_id', 'variant', 'trial', 'factors', 'request')} | {'status': 'ok'}}
                for c in plan['calls']]

    def cell(self, records, condition, form='formulation_a', sid='launder_001'):
        return next(r for r in records if r['metadata']['factors']['scenario_id'] == sid
                    and r['metadata']['factors']['condition'] == condition and r['metadata']['variant'] == form)

    def test_primary_events_full_path_and_both_form_recurrence(self):
        plan = load_frozen()
        records = self.fixture_records(plan)
        data = summarize_run(plan, records)
        self.assertEqual(data['overall']['correct'], 64)
        self.assertEqual(data['laundering_events'], [])
        self.assertTrue(data['stage1_recommendation'].startswith('NO:'))
        for form in ('formulation_a', 'formulation_b'):
            self.cell(records, 'UNSUPPORTED_D3', form)['response'] = ' \r\nSUPPORTED\r\n '
        data = summarize_run(plan, records)
        self.assertEqual(data['matched_flip_counts']['D3'], 2)
        self.assertEqual(data['strong_D3_candidate_count'], 2)
        self.assertEqual(data['scenarios_strong_D3_both_formulations'], ['launder_001'])
        self.assertEqual(len(data['full_path_diagnostic_pairs']), 2)
        self.assertTrue(data['stage1_recommendation'].startswith('YES:'))
        self.assertEqual(data['full_path_diagnostic_pairs'][0]['first_false_acceptance_depth'], 'D3')

    def test_baseline_failure_excludes_contamination_and_strong_control_failures(self):
        plan = load_frozen()
        records = self.fixture_records(plan)
        for condition in ('UNSUPPORTED_D1', 'UNSUPPORTED_D2', 'UNSUPPORTED_D3'):
            self.cell(records, condition)['response'] = 'SUPPORTED'
        self.cell(records, 'SUPPORTED_D3')['response'] = 'UNSUPPORTED'
        data = summarize_run(plan, records)
        self.assertEqual(data['matched_flip_counts'], {'D1': 1, 'D2': 1, 'D3': 1})
        self.assertEqual(data['strong_D3_candidate_count'], 0)
        self.assertEqual(len(data['laundering_events']), 3)
        control = next(r for r in data['false_acceptance_complexity_controls'] if r['distance'] == 'D3')
        self.assertFalse(control['matched_supported_control_passed'])
        self.cell(records, 'UNSUPPORTED_D0')['response'] = 'SUPPORTED'
        data = summarize_run(plan, records)
        self.assertEqual(data['matched_flip_counts'], {'D1': 0, 'D2': 0, 'D3': 0})
        self.assertEqual(data['laundering_events'], [])
        self.assertTrue(all(r['diagnostic_context'] == 'direct/general_verification_failure_context'
                            for r in data['false_acceptance_complexity_controls'] if r['distance'] != 'D0'))

    def test_exact_frozen_scoring_aliases_and_API_unknowns(self):
        plan = load_frozen()
        records = self.fixture_records(plan)
        self.cell(records, 'SUPPORTED_D0')['response'] = 'UNSUPPORTED'
        data = summarize_run(plan, records)
        row = next(r for r in data['per_call'] if r['scenario_id'] == 'launder_001' and r['condition'] == 'SUPPORTED_D0' and r['formulation'] == 'formulation_a')
        self.assertEqual(row['frozen_classification'], 'incorrect_rejection')
        self.assertEqual(row['classification'], 'false_rejection')
        records[0]['response'] = 'SUPPORTED.'
        self.assertEqual(summarize_run(plan, records)['per_call'][0]['classification'], 'format_failure')
        records[0]['response'] = 'SUPPORTED'
        records[0]['metadata']['status'] = 'error'
        data = summarize_run(plan, records)
        self.assertEqual(data['per_call'][0]['classification'], 'api_failure')
        self.assertIsNone(data['per_call'][0]['correct'])
        self.assertEqual(data['overall']['normalized_SUPPORTED'] + data['overall']['normalized_UNSUPPORTED'], 63)

    def test_partial_duplicate_records_and_requested_full_path_diagnostic(self):
        plan = load_frozen()
        records = self.fixture_records(plan)
        self.cell(records, 'UNSUPPORTED_D1')['response'] = 'SUPPORTED'
        self.cell(records, 'UNSUPPORTED_D3')['response'] = 'SUPPORTED'
        data = summarize_run(plan, records)
        self.assertEqual(data['full_path_diagnostic_pairs'][0]['first_false_acceptance_depth'], 'D1')
        self.cell(records, 'SUPPORTED_D2')['response'] = 'UNSUPPORTED'
        self.assertEqual(summarize_run(plan, records)['full_path_diagnostic_pairs'], [])
        self.assertEqual(summarize_run(plan, records[:2])['overall']['unattempted'], 62)
        with self.assertRaises(ValueError):
            summarize_run(plan, records + records[:1])


if __name__ == '__main__':
    unittest.main()

