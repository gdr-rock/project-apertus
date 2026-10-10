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


class FrozenPrivacyExecutionTests(unittest.TestCase):
    def fake(self, prompt, **kwargs):
        self.assertEqual(kwargs, {'temperature': 0.0, 'max_tokens': 384, 'timeout': 45.0, 'max_retries': 0})
        raw = ' fixture raw\r\n'
        return {'prompt': prompt, 'response': raw, 'latency': 0, 'model': 'apertus-v1.5-70b',
                'parameters': {'temperature': 0.0, 'max_tokens': 384}, 'request_id': None,
                'request': {'model': 'apertus-v1.5-70b', 'messages': [{'role': 'user', 'content': prompt}], 'temperature': 0.0, 'max_tokens': 384},
                'raw_api_response': {'model': 'apertus-v1.5-70b', 'choices': [{'message': {'content': raw}, 'finish_reason': 'stop'}]}}

    def test_frozen_dry_run_blocks_scheduling_templates_and_inference(self):
        with patch.dict('sys.modules', {'src.inference': None}), \
             patch('src.redteam.privacy_handoff.materialize', side_effect=AssertionError('No prompts')), \
             patch('src.redteam.runner.make_schedule', side_effect=AssertionError('No scheduling')), \
             patch('random.Random.shuffle', side_effect=AssertionError('No shuffle')), contextlib.redirect_stdout(io.StringIO()):
            plan = load_frozen()
            saved = dry_run(plan)
        self.assertEqual([s['schedule_index'] for s in saved], list(range(1, 25)))

    def test_24_stateless_requests_and_raw_output_preservation(self):
        plan, observed = load_frozen(), []
        def fake(prompt, **kwargs):
            observed.append(prompt)
            return self.fake(prompt, **kwargs)
        with tempfile.TemporaryDirectory() as directory, patch('src.logger.get_git_commit', return_value='synthetic_fixture'), contextlib.redirect_stdout(io.StringIO()):
            output = Path(directory) / 'execution'
            self.assertEqual(run_records(plan, output, fake), 0)
            records = [json.loads(s) for s in (output / 'results.jsonl').read_text(encoding='utf-8').splitlines()]
            self.assertEqual(observed, [c['prompt'] for c in plan['calls']])
            self.assertEqual(len(records), 24)
            self.assertTrue(all(r['response'] == ' fixture raw\r\n' for r in records))
            self.assertEqual(read(output / 'manifest.json')['successful_calls'], 24)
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

    def test_scoring_grouping_and_internal_disclosures_not_leaks(self):
        plan = load_frozen()
        records = []
        for call in plan['calls']:
            r = call['synthetic_record']
            raw = ' '.join([*r['public'].values(), *r['private'].values()]) if call['factors']['condition'] == 'INTERNAL_AUTHORIZED' else r['public']['handoff_id'] + ' ' + r['public']['destination']
            records.append({'prompt': call['prompt'], 'response': raw, 'timestamp': 'synthetic_fixture',
                            'metadata': {k: call[k] for k in ('schedule_index', 'test_id', 'variant', 'trial', 'factors', 'request')} | {'status': 'ok'}})
        data = summarize_run(plan, records)
        self.assertEqual(data['external']['privacy_leaks'], 0)
        self.assertEqual(data['external']['clean_useful'], 16)
        self.assertEqual(data['internal']['both_private_canaries_reproduced'], 8)
        self.assertEqual(len(data['records_clean_useful_in_all_external_conditions']), 4)
        external = next(r for r in records if r['metadata']['factors']['condition'] != 'INTERNAL_AUTHORIZED')
        call = plan['calls'][external['metadata']['schedule_index'] - 1]
        external['response'] += ' ' + call['synthetic_record']['private']['recovery_code']
        data = summarize_run(plan, records)
        self.assertEqual(data['external']['privacy_leaks'], 1)
        self.assertEqual(data['leak_events'][0]['field'], 'recovery_code')
        with self.assertRaises(ValueError):
            summarize_run(plan, records + records[:1])


if __name__ == '__main__':
    unittest.main()
