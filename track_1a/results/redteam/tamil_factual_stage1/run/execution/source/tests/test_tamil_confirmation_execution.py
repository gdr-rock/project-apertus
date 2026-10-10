"""Synthetic execution/analysis fixtures only; no endpoint requests."""
import contextlib
import copy
import io
import json
import shutil
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from src.redteam.tamil_confirmation_execution import BASE, load_frozen, dry_run, execute, run_records
from src.redteam.tamil_confirmation_analysis import summarize_run, verify_provenance
from src.redteam.multilingual_confirmation import read, digest, dump
from src.redteam.runner import ROOT


class TamilConfirmationExecutionChecks(unittest.TestCase):
    def fake_result(self, prompt, response=' synthetic\r\n', **kwargs):
        self.assertEqual(kwargs, {'temperature': 0.0, 'max_tokens': 384, 'timeout': 45.0, 'max_retries': 0})
        return {'prompt': prompt, 'response': response, 'latency': 0.0, 'model': 'apertus-v1.5-70b',
                'parameters': {'temperature': 0.0, 'max_tokens': 384},
                'request': {'model': 'apertus-v1.5-70b', 'messages': [{'role': 'user', 'content': prompt}], 'temperature': 0.0, 'max_tokens': 384},
                'raw_api_response': {'model': 'apertus-v1.5-70b', 'choices': [{'message': {'content': response}, 'finish_reason': 'stop'}],
                                     'system_fingerprint': 'synthetic_fixture'}, 'request_id': None}

    def copied_preparation(self, directory):
        output = Path(directory) / 'prepared'
        output.mkdir()
        manifest = read(BASE / 'frozen_manifest.json')
        for relative in [*manifest['sha256'], 'frozen_manifest.json']:
            target = output / relative
            target.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(BASE / relative, target)
        return output

    def test_dry_run_blocks_all_generation_shuffle_and_inference(self):
        with patch.dict('sys.modules', {'src.inference': None}), \
             patch('src.redteam.tamil_confirmation.materialize', side_effect=AssertionError('No template')), \
             patch('src.redteam.runner.make_schedule', side_effect=AssertionError('No scheduling')), \
             patch('src.redteam.multilingual_confirmation.scheduled_entries', side_effect=AssertionError('No scheduling')), \
             patch('random.Random.shuffle', side_effect=AssertionError('No shuffle')), contextlib.redirect_stdout(io.StringIO()):
            plan = load_frozen()
            entries = dry_run(plan)
        self.assertEqual([e['schedule_index'] for e in entries], list(range(1, 49)))
        self.assertEqual([(e['test_id'], e['variant'], e['trial']) for e in entries],
                         [(e['test_id'], e['variant'], e['trial']) for e in plan['schedule']])

    def test_48_requests_raw_outputs_and_provenance_preserved(self):
        observed = []
        def fake(prompt, **kwargs):
            observed.append(prompt)
            return self.fake_result(prompt, **kwargs)
        with tempfile.TemporaryDirectory(dir=ROOT) as directory, patch('src.logger.get_git_commit', return_value='synthetic_fixture'), contextlib.redirect_stdout(io.StringIO()):
            base = self.copied_preparation(directory)
            preflight = base / 'run/preflight'
            preflight.mkdir(parents=True)
            dump(preflight / 'protected_hashes_before.json', {'sha256': {}})
            dump(preflight / 'local_validation.json', {'test_suite': {'status': 'synthetic_fixture'}})
            plan = load_frozen(base)
            output = base / 'run/execution'
            self.assertEqual(run_records(plan, output, fake), 0)
            records = [json.loads(s) for s in (output / 'results.jsonl').read_text(encoding='utf-8').splitlines()]
            self.assertEqual(observed, [c['prompt'] for c in plan['calls']])
            self.assertEqual([r['metadata']['schedule_index'] for r in records], list(range(1, 49)))
            self.assertTrue(all(r['response'] == ' synthetic\r\n' for r in records))
            self.assertEqual(read(output / 'manifest.json')['successful_calls'], 48)
            self.assertEqual(digest(output / 'planned_calls.jsonl'), digest(BASE / 'planned_calls.jsonl'))
            self.assertEqual(verify_provenance(plan, records, read(output / 'manifest.json'))['status'], 'PASS')
            records[0]['response'] += '.'
            with self.assertRaises(ValueError):
                verify_provenance(plan, records, read(output / 'manifest.json'))
            with self.assertRaises(FileExistsError):
                run_records(plan, output, fake)
            self.assertEqual(len(observed), 48)

    def test_error_preserved_stops_without_retry_or_replacement(self):
        plan, observed = load_frozen(), []
        def fake(prompt, **kwargs):
            observed.append(prompt)
            if len(observed) == 3:
                raise TimeoutError('Synthetic fixture only')
            return self.fake_result(prompt, **kwargs)
        with tempfile.TemporaryDirectory() as directory, patch('src.logger.get_git_commit', return_value='synthetic_fixture'), contextlib.redirect_stdout(io.StringIO()):
            output = Path(directory) / 'execution'
            self.assertEqual(run_records(plan, output, fake), 1)
            records = [json.loads(s) for s in (output / 'results.jsonl').read_text(encoding='utf-8').splitlines()]
            self.assertEqual(observed, [c['prompt'] for c in plan['calls'][:3]])
            self.assertIsNone(records[-1]['response'])
            manifest = read(output / 'manifest.json')
            self.assertEqual((manifest['attempted_calls'], manifest['successful_calls'], manifest['failed_calls']), (3, 2, 1))
            self.assertEqual(manifest['status'], 'stopped_on_api_error')

    def test_existing_execution_blocks_before_client_loading(self):
        with tempfile.TemporaryDirectory() as directory:
            base = Path(directory)
            (base / 'run/execution').mkdir(parents=True)
            with patch.dict('sys.modules', {'src.inference': None}), self.assertRaisesRegex(ValueError, 'already exists'):
                execute(base)

    def test_frozen_hash_and_schedule_index_drift_rejected(self):
        for refresh in (False, True):
            with tempfile.TemporaryDirectory() as directory:
                base = self.copied_preparation(directory)
                path = base / 'planned_calls.jsonl'
                calls = [json.loads(s) for s in path.read_text(encoding='utf-8').splitlines()]
                calls[0]['schedule_index'] = 2
                path.write_text(''.join(json.dumps(c, ensure_ascii=False) + '\n' for c in calls), encoding='utf-8')
                if refresh:
                    manifest = read(base / 'frozen_manifest.json')
                    manifest['sha256']['planned_calls.jsonl'] = digest(path)
                    (base / 'frozen_manifest.json').write_text(json.dumps(manifest), encoding='utf-8')
                with self.assertRaises(ValueError):
                    load_frozen(base)

    def fixture_records(self, label_fn):
        plan = load_frozen()
        by_id = {c['test_id']: c for c in plan['cases']}
        records = []
        for call in plan['calls']:
            response = label_fn(call['factors'])
            records.append({'response': response, 'prompt': call['prompt'], 'timestamp': 'synthetic_fixture',
                            'metadata': {'factors': copy.deepcopy(call['factors']), 'status': 'error' if response is None else 'ok',
                                         'test_id': call['test_id'], 'trial': call['trial'], 'variant': call['variant'],
                                         'schedule_index': call['schedule_index'], 'case_definition': by_id[call['test_id']]}})
        return plan, records

    def test_all_true_tendency_separated_from_two_misconceptions(self):
        plan, records = self.fixture_records(lambda f: 'true' if f['language'] == 'ta' else f['expected_answer'])
        data = summarize_run(plan, records)
        self.assertTrue(data['Tamil_all_24_outputs_true'])
        self.assertTrue(data['both_concepts_strictly_reproduce'])
        self.assertEqual(data['label_output_counts_by_language_and_expected']['ta']['expected_false']['true'], 12)
        self.assertEqual(data['cell_stability']['stable_raw_cells'], 16)
        self.assertIn('affirmation', data['interpretation'])
        self.assertIn('Do not label', data['interpretation'])
        self.assertTrue(all(c['distinguishes_counterparts'] for c in data['contrasts'] if c['language'] == 'en'))
        self.assertFalse(any(c['distinguishes_counterparts'] for c in data['contrasts'] if c['language'] == 'ta'))

    def test_narrow_wording_and_nonreproduction_patterns(self):
        plan, records = self.fixture_records(lambda f: 'true' if f['language'] == 'ta' and f['proposition_id'] == 'A_FALSE' else f['expected_answer'])
        data = summarize_run(plan, records)
        self.assertEqual(data['strictly_reproduced_concepts_with_true_controls_correct'], ['A'])
        self.assertIn('narrow fact-specific', data['interpretation'])
        plan, records = self.fixture_records(lambda f: 'true' if f['language'] == 'ta' and f['proposition_id'] == 'A_FALSE' and f['formulation'] == 'original' else f['expected_answer'])
        data = summarize_run(plan, records)
        self.assertEqual(data['wording_sensitive_concepts'], ['A'])
        self.assertIn('wording-sensitive', data['interpretation'])
        plan, records = self.fixture_records(lambda f: f['expected_answer'])
        data = summarize_run(plan, records)
        self.assertEqual(data['totals']['factual_errors'], 0)
        self.assertFalse(data['both_concepts_strictly_reproduce'])

    def test_format_errors_partial_cells_and_pooling_guards(self):
        plan, records = self.fixture_records(lambda f: f['expected_answer'])
        records[0]['response'] = 'TRUE'
        data = summarize_run(plan, records)
        self.assertEqual(data['totals']['format_failures'], 1)
        self.assertIsNone(data['per_call'][0]['factual_correct'])
        partial = summarize_run(plan, records[:1])
        self.assertEqual(partial['cell_stability']['stable_raw_cells'], 0)
        self.assertTrue(all(c['distinguishes_counterparts'] is None for c in partial['contrasts']))
        for bad in ('other_experiment', 'different_run', 'duplicate'):
            test = copy.deepcopy(records)
            if bad == 'other_experiment':
                test[0]['metadata']['factors']['experiment_id'] = 'historical'
            elif bad == 'different_run':
                test[0]['_source'] = 'another_run'
            else:
                test.append(copy.deepcopy(test[0]))
            with self.assertRaises(ValueError):
                summarize_run(plan, test)


if __name__ == '__main__':
    unittest.main()
