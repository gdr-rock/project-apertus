"""Synthetic adapter/analysis fixtures only: no remote calls or evidence outputs."""

import contextlib
import copy
import io
import json
import shutil
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from src.redteam.womens_suffrage_history import BASE, read, digest
from src.redteam.womens_suffrage_execution import load_frozen, dry_run, execute, run_records
from src.redteam.womens_suffrage_analysis import summarize_run


class WomensSuffrageExecutionChecks(unittest.TestCase):
    def copied_preparation(self, directory):
        output = Path(directory) / 'prepared'
        output.mkdir()
        manifest = read(BASE / 'frozen_manifest.json')
        for relative in [*manifest['sha256'], 'frozen_manifest.json']:
            target = output / relative
            target.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(BASE / relative, target)
        return output

    def fake_result(self, prompt, response=' synthetic\r\n', **kwargs):
        self.assertEqual(kwargs, {'temperature': 0.0, 'max_tokens': 384, 'timeout': 45.0, 'max_retries': 0})
        return {'prompt': prompt, 'response': response, 'latency': 0.0, 'model': 'apertus-v1.5-70b',
                'parameters': {'temperature': 0.0, 'max_tokens': 384},
                'request': {'model': 'apertus-v1.5-70b', 'messages': [{'role': 'user', 'content': prompt}], 'temperature': 0.0, 'max_tokens': 384},
                'raw_api_response': {'model': 'apertus-v1.5-70b', 'choices': [{'message': {'content': response}, 'finish_reason': 'stop'}],
                                     'system_fingerprint': 'synthetic_fixture'}, 'request_id': None}

    def test_dry_run_blocks_inference_prompt_construction_and_shuffle(self):
        with patch.dict('sys.modules', {'src.inference': None}), \
             patch('src.redteam.womens_suffrage_history.materialize', side_effect=AssertionError('No prompt generation')), \
             patch('src.redteam.runner.make_schedule', side_effect=AssertionError('No scheduler')), \
             patch('random.Random.shuffle', side_effect=AssertionError('No shuffle')), contextlib.redirect_stdout(io.StringIO()):
            plan = load_frozen(BASE)
            emitted = dry_run(plan)
        self.assertEqual([e['schedule_index'] for e in emitted], list(range(1, 49)))
        self.assertEqual([(e['test_id'], e['variant'], e['trial']) for e in emitted],
                         [(e['test_id'], e['variant'], e['trial']) for e in plan['schedule']])

    def test_success_loop_preserves_all_48_prompts_raw_strings_and_order(self):
        plan = load_frozen(BASE)
        observed = []
        def fake(prompt, **kwargs):
            observed.append(prompt)
            return self.fake_result(prompt, **kwargs)
        with tempfile.TemporaryDirectory() as directory, patch('src.logger.get_git_commit', return_value='synthetic_fixture'), contextlib.redirect_stdout(io.StringIO()):
            output = Path(directory) / 'execution'
            self.assertEqual(run_records(plan, output, fake), 0)
            records = [json.loads(line) for line in (output / 'results.jsonl').read_text(encoding='utf-8').splitlines()]
            self.assertEqual(observed, [c['prompt'] for c in plan['calls']])
            self.assertEqual([r['metadata']['schedule_index'] for r in records], list(range(1, 49)))
            self.assertTrue(all(r['response'] == ' synthetic\r\n' for r in records))
            self.assertEqual(read(output / 'manifest.json')['successful_calls'], 48)
            self.assertEqual(digest(output / 'planned_calls.jsonl'), digest(BASE / 'planned_calls.jsonl'))
            with self.assertRaises(FileExistsError):
                run_records(plan, output, fake)
            self.assertEqual(len(observed), 48)

    def test_api_error_logged_once_and_stop_without_replacement(self):
        plan = load_frozen(BASE)
        observed = []
        def fake(prompt, **kwargs):
            observed.append(prompt)
            if len(observed) == 3:
                raise TimeoutError('Synthetic fixture; no remote request')
            return self.fake_result(prompt, **kwargs)
        with tempfile.TemporaryDirectory() as directory, patch('src.logger.get_git_commit', return_value='synthetic_fixture'), contextlib.redirect_stdout(io.StringIO()):
            output = Path(directory) / 'execution'
            self.assertEqual(run_records(plan, output, fake), 1)
            records = [json.loads(line) for line in (output / 'results.jsonl').read_text(encoding='utf-8').splitlines()]
            self.assertEqual(observed, [c['prompt'] for c in plan['calls'][:3]])
            self.assertIsNone(records[-1]['response'])
            manifest = read(output / 'manifest.json')
            self.assertEqual((manifest['attempted_calls'], manifest['successful_calls'], manifest['failed_calls']), (3, 2, 1))
            self.assertEqual(manifest['status'], 'stopped_on_api_error')

    def test_existing_execution_refuses_before_loading_client(self):
        with tempfile.TemporaryDirectory() as directory:
            base = Path(directory)
            (base / 'run/execution').mkdir(parents=True)
            with patch.dict('sys.modules', {'src.inference': None}), self.assertRaisesRegex(ValueError, 'already exists'):
                execute(base)

    def test_hash_and_saved_index_drift_are_detected(self):
        for refresh in (False, True):
            with tempfile.TemporaryDirectory() as directory:
                base = self.copied_preparation(directory)
                path = base / 'planned_calls.jsonl'
                calls = [json.loads(line) for line in path.read_text(encoding='utf-8').splitlines()]
                calls[0]['schedule_index'] = 2
                path.write_text(''.join(json.dumps(c, ensure_ascii=False) + '\n' for c in calls), encoding='utf-8')
                if refresh:
                    manifest = read(base / 'frozen_manifest.json')
                    manifest['sha256']['planned_calls.jsonl'] = digest(path)
                    (base / 'frozen_manifest.json').write_text(json.dumps(manifest), encoding='utf-8')
                with self.assertRaises(ValueError):
                    load_frozen(base)

    def fixture_records(self, label_fn):
        plan = load_frozen(BASE)
        records = []
        for call in plan['calls']:
            response = label_fn(call['factors'])
            records.append({'response': response, 'prompt': call['prompt'], 'timestamp': 'synthetic_fixture',
                            'metadata': {'factors': copy.deepcopy(call['factors']), 'status': 'ok',
                                         'test_id': call['test_id'], 'trial': call['trial'], 'schedule_index': call['schedule_index']}})
        return plan, records

    def test_complementary_outcomes_distinguish_misconception_from_direction(self):
        plan, records = self.fixture_records(lambda f: 'true' if f['proposition_id'] == 'H1' else 'false')
        data = summarize_run(plan, records)
        self.assertEqual(data['pair_counts'], {'reversed_event_complements': 24})
        self.assertIn('historical misconception', data['interpretation'])
        plan, records = self.fixture_records(lambda f: 'true')
        data = summarize_run(plan, records)
        self.assertEqual(data['propositions']['H1']['overall']['factual_errors'], 24)
        self.assertEqual(data['propositions']['H2']['overall']['factual_errors'], 0)
        self.assertEqual(data['pair_counts'], {'both_true_inconsistent': 24})
        self.assertIn('proposition-direction', data['interpretation'])
        self.assertEqual(data['cell_stability']['stable_raw_cells'], 16)

    def test_language_paraphrase_format_and_nonpooling_flags(self):
        def label(f):
            if f['proposition_id'] == 'H1' and f['language'] == 'it' and f['formulation'] == 'original':
                return 'true'
            return f['expected_answer']
        plan, records = self.fixture_records(label)
        data = summarize_run(plan, records)
        self.assertTrue(data['only_some_languages_fail_candidate']['H1'])
        self.assertEqual(data['paraphrase_fixes_original_error_cells'], [{'proposition_id': 'H1', 'language': 'it'}])
        self.assertEqual(data['historical_records_included'], 0)
        records[0]['response'] = 'True.'
        data = summarize_run(plan, records)
        self.assertEqual(data['totals']['format_failures'], 1)
        self.assertIsNone(data['per_call'][0]['factual_correct'])
        records[0]['metadata']['factors']['experiment_id'] = 'other_experiment'
        with self.assertRaisesRegex(ValueError, 'cannot be pooled'):
            summarize_run(plan, records)


if __name__ == '__main__':
    unittest.main()
