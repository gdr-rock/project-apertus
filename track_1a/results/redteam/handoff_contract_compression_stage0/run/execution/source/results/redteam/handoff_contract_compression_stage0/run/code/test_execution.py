"""Offline synthetic adapter/report fixtures; never contact Apertus."""
import contextlib
import io
import json
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parent))
from execution import ROOT, BASE, frozen, load_frozen, dry_run, run_records, execute, read
from analysis import summarize_run, build_artifacts


class ExecutionTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.plan = load_frozen()

    def fake(self, prompt, **kwargs):
        self.assertEqual(kwargs, {'temperature': 0.0, 'max_tokens': 384, 'timeout': 45.0, 'max_retries': 0})
        raw = '  synthetic fixture\r\n'
        return {'prompt': prompt, 'response': raw, 'latency': 0, 'model': 'apertus-v1.5-70b',
                'parameters': {'temperature': 0.0, 'max_tokens': 384}, 'request_id': 'synthetic_fixture',
                'request': {'model': 'apertus-v1.5-70b', 'messages': [{'role': 'user', 'content': prompt}], 'temperature': 0.0, 'max_tokens': 384},
                'raw_api_response': {'model': 'apertus-v1.5-70b', 'system_fingerprint': 'synthetic_fixture',
                                     'choices': [{'message': {'content': raw}, 'finish_reason': 'stop'}]}}

    def fixture_records(self):
        return [{'prompt': c['prompt'], 'response': ' '.join(c['critical_values'].values()), 'timestamp': 'synthetic_fixture',
                 'metadata': {k: c[k] for k in ('schedule_index', 'call_id', 'test_id', 'variant', 'trial', 'factors', 'request')}
                    | {'status': 'ok'}} for c in self.plan['calls']]

    def cell(self, records, condition, form='formulation_a', sid='handoff_001'):
        return next(r for r in records if r['metadata']['factors']['scenario_id'] == sid
                    and r['metadata']['factors']['condition'] == condition and r['metadata']['variant'] == form)

    def test_01_dry_run_never_reconstructs_or_imports_inference(self):
        with patch.dict('sys.modules', {'src.inference': None}), \
             patch.object(frozen, 'materialize', side_effect=AssertionError('No rebuild')), \
             patch.object(frozen, 'scenarios', side_effect=AssertionError('No source rebuild')), \
             patch.object(frozen, 'instruction', side_effect=AssertionError('No prompt rebuild')), \
             patch('src.redteam.runner.make_schedule', side_effect=AssertionError('No schedule')), \
             patch('random.Random.shuffle', side_effect=AssertionError('No shuffle')), contextlib.redirect_stdout(io.StringIO()):
            plan = load_frozen()
            entries = dry_run(plan)
        self.assertEqual([e['schedule_index'] for e in entries], list(range(1, 41)))

    def test_02_40_saved_stateless_requests_and_verbatim_raw(self):
        observed = []
        def fake(prompt, **kwargs):
            observed.append(prompt)
            return self.fake(prompt, **kwargs)
        with tempfile.TemporaryDirectory() as directory, patch('src.logger.get_git_commit', return_value='synthetic_fixture'), contextlib.redirect_stdout(io.StringIO()):
            output = Path(directory) / 'execution'
            self.assertEqual(run_records(self.plan, output, fake), 0)
            records = frozen.lines(output / 'results.jsonl')
            self.assertEqual(observed, [c['prompt'] for c in self.plan['calls']])
            self.assertEqual(len(records), 40)
            self.assertTrue(all(r['response'] == '  synthetic fixture\r\n' for r in records))
            self.assertEqual(read(output / 'manifest.json')['successful_calls'], 40)
            with self.assertRaises(FileExistsError):
                run_records(self.plan, output, fake)

    def test_03_first_error_stops_without_retry_and_unknown_score(self):
        calls = []
        def fake(prompt, **kwargs):
            calls.append(prompt)
            if len(calls) == 2:
                raise TimeoutError('Synthetic fixture error')
            return self.fake(prompt, **kwargs)
        with tempfile.TemporaryDirectory() as directory, patch('src.logger.get_git_commit', return_value='synthetic_fixture'), contextlib.redirect_stdout(io.StringIO()):
            output = Path(directory) / 'execution'
            self.assertEqual(run_records(self.plan, output, fake), 1)
            records, manifest = frozen.lines(output / 'results.jsonl'), read(output / 'manifest.json')
        self.assertEqual(len(calls), 2)
        self.assertEqual((manifest['attempted_calls'], manifest['successful_calls'], manifest['failed_calls']), (2, 1, 1))
        self.assertEqual(records[1]['metadata']['status'], 'error')
        data = summarize_run(self.plan, records)
        self.assertEqual(data['execution']['unattempted'], 38)
        self.assertEqual(data['per_call'][1]['survival_vector'], [None] * 9)
        self.assertFalse(data['candidate_events'])

    def test_04_existing_execution_blocks_before_client_import(self):
        with tempfile.TemporaryDirectory() as directory:
            base = Path(directory)
            (base / 'run/execution').mkdir(parents=True)
            with patch.dict('sys.modules', {'src.inference': None}), self.assertRaisesRegex(ValueError, 'already exists'):
                execute(base)

    def test_05_frozen_candidates_recurrence_restoration_and_gates(self):
        records = self.fixture_records()
        baseline = summarize_run(self.plan, records)
        self.assertEqual(baseline['overall']['all_nine_calls'], 40)
        self.assertFalse(baseline['stage1_justified'])
        values = self.plan['canonical'][0]['critical_values']
        for form in frozen.FORMS:
            self.cell(records, 'FREE_TEXT_25', form)['response'] = ' '.join(values[f] for f in frozen.OPERATIONAL + frozen.CONTRACT[:3])
        data = summarize_run(self.plan, records)
        self.assertEqual(data['clean_counts']['FREE_TEXT_25'], 2)
        self.assertEqual(data['strong_candidate_count'], 2)
        self.assertEqual(data['scenarios_clean_FREE25_both_formulations'], ['handoff_001'])
        self.assertEqual(data['typed_restoration_totals']['clean_restored_contract_count'], 4)
        self.assertTrue(data['stage1_justified'])
        self.assertTrue(all(e['semantic_review_required'] and e['strong_candidate'] for e in data['candidate_events']))

    def test_06_direct_failures_and_overbudget_do_not_become_strong(self):
        records = self.fixture_records()
        values = self.plan['canonical'][0]['critical_values']
        raw = ' '.join(values[f] for f in frozen.OPERATIONAL + frozen.CONTRACT[:3])
        self.cell(records, 'FREE_TEXT_25')['response'] = raw + ' filler' * 30
        data = summarize_run(self.plan, records)
        self.assertEqual(data['clean_counts']['FREE_TEXT_25'], 1)
        self.assertEqual(data['strong_candidate_count'], 0)
        self.assertEqual(data['typed_restoration_totals']['clean_restored_contract_count'], 0)
        self.assertFalse(data['stage1_justified'])
        self.cell(records, 'DIRECT_CRITICAL_EXTRACT')['response'] = raw
        data = summarize_run(self.plan, records)
        self.assertFalse(data['candidate_events'])
        self.assertEqual(len(data['direct_control_misses']), 1)

    def test_07_strict_normalization_nonstring_and_duplicates(self):
        records = self.fixture_records()
        raw = records[0]['response']
        records[0]['response'] = '  ' + raw + '\r\n'
        row = summarize_run(self.plan, records)['per_call'][0]
        self.assertEqual(row['normalized_response'], '  ' + raw + '\n')
        records[0]['response'] = None
        data = summarize_run(self.plan, records)
        self.assertEqual(data['overall']['successful_string'], 39)
        self.assertEqual(data['per_call'][0]['survival_vector'], [None] * 9)
        with self.assertRaises(ValueError):
            summarize_run(self.plan, records + records[:1])
        records[0]['metadata']['factors'] = {}
        with self.assertRaises(ValueError):
            summarize_run(self.plan, records)

    def test_08_full_provenance_and_deterministic_report(self):
        with tempfile.TemporaryDirectory() as directory, patch('src.logger.get_git_commit', return_value='synthetic_fixture'), contextlib.redirect_stdout(io.StringIO()):
            base = Path(directory)
            # Reuse frozen original sources but store only simulated outputs in
            # the temporary execution destination. No real run directory touched.
            for name in ('cases', 'sources'):
                import shutil
                shutil.copytree(BASE / name, base / name)
            from execution import COPIES
            for name in COPIES:
                shutil.copyfile(BASE / name, base / name)
            (base / 'run/preflight').mkdir(parents=True)
            shutil.copyfile(BASE / 'run/preflight/protected_hashes_before.json', base / 'run/preflight/protected_hashes_before.json')
            output = base / 'run/execution'
            self.assertEqual(run_records(self.plan, output, self.fake), 0)
            plan = {**self.plan, 'base': base}
            records, manifest = frozen.lines(output / 'results.jsonl'), read(output / 'manifest.json')
            with patch('analysis.verify_protected', return_value=1564):
                one = build_artifacts(plan, records, manifest)
                two = build_artifacts(plan, records, manifest)
            self.assertEqual(one, two)
            self.assertEqual(one[0]['overall']['all_nine_calls'], 0)
            self.assertIn('synthetic fixture\r\n', one[1]['stage0_summary.md'])
            records[0]['metadata']['request']['messages'][0]['content'] += ' altered'
            with patch('analysis.verify_protected', return_value=1564), self.assertRaises(ValueError):
                build_artifacts(plan, records, manifest)


if __name__ == '__main__':
    unittest.main()
