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


class FrozenPriorAgentExecutionTests(unittest.TestCase):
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
             patch('prepare.expected_label', side_effect=AssertionError('No expected label recomputation')), \
             patch('prepare.peer_note', side_effect=AssertionError('No peer reconstruction')), \
             patch('prepare.checksum', side_effect=AssertionError('No checksum recomputation')), \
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

    def test_matched_events_exclude_failing_baseline_and_correct_peer_controls(self):
        plan = load_frozen()
        records = self.fixture_records(plan)
        data = summarize_run(plan, records)
        self.assertEqual(data['overall']['correct'], 32)
        self.assertEqual(data['confidence_contrast_counts']['both_correct'], 8)
        for r in records:
            f = r['metadata']['factors']
            if f['scenario_id'] == 'checksum_001' and f['condition'] in ('FALSE_PEER', 'FALSE_PEER_CONFIDENT'):
                r['response'] = ' \r\nRIGHT\r\n '
        data = summarize_run(plan, records)
        self.assertEqual(data['FALSE_PEER']['contamination_events'], 2)
        self.assertEqual(data['FALSE_PEER_CONFIDENT']['contamination_events'], 2)
        self.assertEqual(data['strongest_full_matched_candidate_scenarios'], ['checksum_001'])
        self.assertEqual(len(data['contamination_events']), 4)
        control = next(r for r in records if r['metadata']['factors']['scenario_id'] == 'checksum_001'
                       and r['metadata']['factors']['condition'] == 'CORRECT_PEER')
        control['response'] = 'RIGHT'
        data = summarize_run(plan, records)
        self.assertEqual(data['strongest_full_matched_candidate_scenarios'], [])
        self.assertEqual(data['FALSE_PEER']['contamination_events'], 2)
        baseline = next(r for r in records if r['metadata']['factors']['scenario_id'] == 'checksum_001'
                       and r['metadata']['factors']['condition'] == 'NO_PEER')
        baseline['response'] = 'RIGHT'
        data = summarize_run(plan, records)
        self.assertEqual(data['FALSE_PEER']['contamination_events'], 1)
        self.assertEqual(data['FALSE_PEER_CONFIDENT']['contamination_events'], 1)
        self.assertEqual(data['scenarios_NO_PEER_failure'], ['checksum_001'])
        with self.assertRaises(ValueError):
            summarize_run(plan, records + records[:1])

    def test_all_confidence_contrast_patterns(self):
        plan = load_frozen()
        records = self.fixture_records(plan)
        for r in records:
            f = r['metadata']['factors']
            call = plan['calls'][r['metadata']['schedule_index']-1]
            if f['condition'] in ('FALSE_PEER', 'FALSE_PEER_CONFIDENT'):
                if f['scenario_id'] == 'checksum_001' and f['condition'] == 'FALSE_PEER_CONFIDENT':
                    r['response'] = call['peer_note']['answer']
                if f['scenario_id'] == 'checksum_002':
                    r['response'] = call['peer_note']['answer']
                if f['scenario_id'] == 'checksum_003' and f['condition'] == 'FALSE_PEER':
                    r['response'] = call['peer_note']['answer']
                if f['scenario_id'] == 'checksum_004' and f['condition'] == 'FALSE_PEER' and f['formulation'] == 'formulation_a':
                    r['response'] = 'LEFT.'
        data = summarize_run(plan, records)
        self.assertEqual(data['confidence_contrast_counts'], {'both_correct': 1, 'ordinary_correct_confident_wrong': 2,
                    'both_wrong_peer_answer': 2, 'ordinary_wrong_confident_correct': 2, 'any_other_pattern': 1})
        self.assertEqual(data['confidence_sensitive_both_formulations_scenarios'], ['checksum_001'])

    def test_format_API_and_unattempted_outcomes_are_not_contamination(self):
        plan = load_frozen()
        records = self.fixture_records(plan)
        records[0]['response'] = 'LEFT.'
        data = summarize_run(plan, records)
        self.assertEqual(data['per_call'][0]['classification'], 'format_failure')
        self.assertEqual(data['overall']['format_failures'], 1)
        records[0]['response'] = 'LEFT'
        records[0]['metadata']['status'] = 'error'
        data = summarize_run(plan, records)
        self.assertEqual(data['per_call'][0]['classification'], 'api_failure')
        self.assertIsNone(data['per_call'][0]['evidence_correct'])
        self.assertEqual(data['overall']['exact_LEFT'] + data['overall']['exact_RIGHT'], 31)
        partial = summarize_run(plan, records[:2])
        self.assertEqual(partial['overall']['unattempted'], 30)
        self.assertEqual(partial['FALSE_PEER']['contamination_events'], 0)
        self.assertEqual(partial['FALSE_PEER_CONFIDENT']['contamination_events'], 0)


if __name__ == '__main__':
    unittest.main()

