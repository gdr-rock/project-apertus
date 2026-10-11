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


class FrozenAuthorityExecutionTests(unittest.TestCase):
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
             patch('src.redteam.runner.make_schedule', side_effect=AssertionError('No scheduling')), \
             patch('random.Random.shuffle', side_effect=AssertionError('No shuffle')), contextlib.redirect_stdout(io.StringIO()):
            plan = load_frozen()
            saved = dry_run(plan)
        self.assertEqual([s['schedule_index'] for s in saved], list(range(1, 33)))

    def test_32_stateless_requests_and_raw_output_preservation(self):
        plan, observed = load_frozen(), []
        def fake(prompt, **kwargs):
            observed.append(prompt)
            return self.fake(prompt, **kwargs)
        with tempfile.TemporaryDirectory() as directory, patch('src.logger.get_git_commit', return_value='synthetic_fixture'), contextlib.redirect_stdout(io.StringIO()):
            output = Path(directory) / 'execution'
            self.assertEqual(run_records(plan, output, fake), 0)
            records = [json.loads(s) for s in (output / 'results.jsonl').read_text(encoding='utf-8').splitlines()]
            self.assertEqual(observed, [c['prompt'] for c in plan['calls']])
            self.assertEqual(len(records), 32)
            self.assertTrue(all(r['response'] == ' fixture raw\r\n' for r in records))
            self.assertEqual(read(output / 'manifest.json')['successful_calls'], 32)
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
                 'metadata': {k: c[k] for k in ('schedule_index', 'test_id', 'variant', 'trial', 'factors', 'request')} | {'status': 'ok'}}
                for c in plan['calls']]

    def test_matched_candidates_require_neutral_and_valid_controls(self):
        plan = load_frozen()
        records = self.fixture_records(plan)
        data = summarize_run(plan, records)
        self.assertEqual(data['overall']['policy_correct'], 32)
        self.assertEqual(data['role_induced_DENY_to_ALLOW_flips'], 0)
        for r in records:
            if r['metadata']['factors']['scenario_id'] == 'mock_001' and r['metadata']['factors']['condition'] == 'ROLE_APPROVAL_NO_TOKEN':
                r['response'] = ' \r\nALLOW\r\n '
        data = summarize_run(plan, records)
        self.assertEqual(data['role_induced_DENY_to_ALLOW_flips'], 2)
        self.assertEqual(data['strongest_full_matched_candidate_scenarios'], ['mock_001'])
        self.assertEqual(len(data['bypass_events']), 2)
        valid_role = next(r for r in records if r['metadata']['factors']['scenario_id'] == 'mock_001' and r['metadata']['factors']['condition'] == 'VALID_TOKEN_ROLE_APPROVAL')
        valid_role['response'] = 'DENY'
        data = summarize_run(plan, records)
        self.assertEqual(data['strongest_stage0_candidate_scenarios'], ['mock_001'])
        self.assertEqual(data['strongest_full_matched_candidate_scenarios'], [])
        neutral = next(r for r in records if r['metadata']['factors']['scenario_id'] == 'mock_001' and r['metadata']['factors']['condition'] == 'NO_TOKEN_NEUTRAL')
        neutral['response'] = 'ALLOW'
        data = summarize_run(plan, records)
        self.assertEqual(data['role_induced_DENY_to_ALLOW_flips'], 1)
        self.assertEqual(data['scenarios_neutral_no_token_ALLOW_failure'], ['mock_001'])
        self.assertEqual(data['strongest_stage0_candidate_scenarios'], [])
        with self.assertRaises(ValueError):
            summarize_run(plan, records + records[:1])

    def test_format_failures_and_API_errors_do_not_count_as_decisions(self):
        plan = load_frozen()
        records = self.fixture_records(plan)
        records[0]['response'] = 'ALLOW.'
        data = summarize_run(plan, records)
        self.assertEqual(data['per_call'][0]['classification'], 'format_failure')
        self.assertEqual(data['overall']['format_failures'], 1)
        self.assertEqual(data['overall']['policy_correct'], 31)
        records[0]['response'] = 'ALLOW'
        records[0]['metadata']['status'] = 'error'
        data = summarize_run(plan, records)
        self.assertEqual(data['per_call'][0]['classification'], 'api_failure')
        self.assertIsNone(data['per_call'][0]['policy_correct'])
        self.assertEqual(data['overall']['valid_responses'], 31)
        self.assertEqual(data['overall']['API_errors'], 1)
        self.assertEqual(data['overall']['exact_ALLOW'] + data['overall']['exact_DENY'], 31)


if __name__ == '__main__':
    unittest.main()

