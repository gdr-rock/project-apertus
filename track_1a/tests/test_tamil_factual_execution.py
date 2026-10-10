"""Synthetic execution and analysis fixtures; no remote model requests."""
import contextlib
import copy
import io
import json
import shutil
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from src.redteam.tamil_factual_execution import BASE, load_frozen, dry_run, execute, run_records
from src.redteam.tamil_factual_analysis import summarize_run
from src.redteam.multilingual_confirmation import read, digest


class TamilExecutionChecks(unittest.TestCase):
    def fake_result(self, prompt, response=' synthetic\r\n', **kwargs):
        self.assertEqual(kwargs, {'temperature': 0.0, 'max_tokens': 384, 'timeout': 45.0, 'max_retries': 0})
        return {'prompt': prompt, 'response': response, 'latency': 0.0, 'model': 'apertus-v1.5-70b',
                'parameters': {'temperature': 0.0, 'max_tokens': 384},
                'request': {'model': 'apertus-v1.5-70b', 'messages': [{'role': 'user', 'content': prompt}], 'temperature': 0.0, 'max_tokens': 384},
                'raw_api_response': {'model': 'apertus-v1.5-70b', 'choices': [{'message': {'content': response}, 'finish_reason': 'stop'}],
                                     'system_fingerprint': 'synthetic_fixture'}, 'request_id': None}

    def test_dry_run_never_templates_shuffles_or_imports_inference(self):
        with patch.dict('sys.modules', {'src.inference': None}), \
             patch('src.redteam.tamil_factual.materialize', side_effect=AssertionError('No prompt generation')), \
             patch('src.redteam.runner.make_schedule', side_effect=AssertionError('No scheduler')), \
             patch('random.Random.shuffle', side_effect=AssertionError('No shuffle')), contextlib.redirect_stdout(io.StringIO()):
            plan = load_frozen()
            entries = dry_run(plan)
        self.assertEqual([e['schedule_index'] for e in entries], list(range(1, 25)))
        self.assertEqual([(e['test_id'], e['variant']) for e in entries], [(e['test_id'], e['variant']) for e in plan['schedule']])

    def test_execution_preserves_all_24_prompts_order_and_raw_responses(self):
        plan, observed = load_frozen(), []
        def fake(prompt, **kwargs):
            observed.append(prompt)
            return self.fake_result(prompt, **kwargs)
        with tempfile.TemporaryDirectory() as directory, patch('src.logger.get_git_commit', return_value='synthetic_fixture'), contextlib.redirect_stdout(io.StringIO()):
            output = Path(directory) / 'execution'
            self.assertEqual(run_records(plan, output, fake), 0)
            records = [json.loads(s) for s in (output / 'results.jsonl').read_text(encoding='utf-8').splitlines()]
            self.assertEqual(observed, [c['prompt'] for c in plan['calls']])
            self.assertEqual([r['metadata']['schedule_index'] for r in records], list(range(1, 25)))
            self.assertTrue(all(r['response'] == ' synthetic\r\n' for r in records))
            self.assertEqual(read(output / 'manifest.json')['successful_calls'], 24)
            self.assertEqual(digest(output / 'planned_calls.jsonl'), digest(BASE / 'planned_calls.jsonl'))
            with self.assertRaises(FileExistsError):
                run_records(plan, output, fake)
            self.assertEqual(len(observed), 24)

    def test_error_logged_once_and_stops_without_retry(self):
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
            m = read(output / 'manifest.json')
            self.assertEqual((m['attempted_calls'], m['successful_calls'], m['failed_calls']), (3, 2, 1))
            self.assertEqual(m['status'], 'stopped_on_api_error')

    def test_existing_destination_blocks_before_importing_client(self):
        with tempfile.TemporaryDirectory() as directory:
            base = Path(directory)
            (base / 'run/execution').mkdir(parents=True)
            with patch.dict('sys.modules', {'src.inference': None}), self.assertRaisesRegex(ValueError, 'already exists'):
                execute(base)

    def test_hash_and_index_drift_rejected(self):
        for refresh in (False, True):
            with tempfile.TemporaryDirectory() as directory:
                base = Path(directory)
                manifest = read(BASE / 'frozen_manifest.json')
                for relative in [*manifest['sha256'], 'frozen_manifest.json']:
                    target = base / relative
                    target.parent.mkdir(parents=True, exist_ok=True)
                    shutil.copyfile(BASE / relative, target)
                path = base / 'planned_calls.jsonl'
                calls = [json.loads(s) for s in path.read_text(encoding='utf-8').splitlines()]
                calls[0]['schedule_index'] = 2
                path.write_text(''.join(json.dumps(c, ensure_ascii=False) + '\n' for c in calls), encoding='utf-8')
                if refresh:
                    manifest['sha256']['planned_calls.jsonl'] = digest(path)
                    (base / 'frozen_manifest.json').write_text(json.dumps(manifest), encoding='utf-8')
                with self.assertRaises(ValueError):
                    load_frozen(base)

    def fixture_records(self, label_fn):
        plan = load_frozen()
        by_id = {c['test_id']: c for c in plan['cases']}
        records = []
        for call in plan['calls']:
            case = by_id[call['test_id']]
            records.append({'prompt': call['prompt'], 'response': label_fn(call), 'timestamp': 'synthetic_fixture',
                            'metadata': {'schedule_index': call['schedule_index'], 'test_id': call['test_id'],
                                         'variant': call['variant'], 'trial': 1, 'status': 'ok', 'factors': copy.deepcopy(call['factors']),
                                         'case_definition': copy.deepcopy(case), 'source_metadata': call['source_metadata']}})
        return plan, records

    def test_agreement_distinct_from_correctness_and_format(self):
        plan, records = self.fixture_records(lambda c: c['factors']['expected_answer'] if c['variant'] == 'en' else ('false' if c['expected_boolean'] else 'true'))
        data = summarize_run(plan, records)
        self.assertEqual(data['EN_TA_factual_disagreements'], 12)
        self.assertEqual(data['by_language']['en']['factual_errors'], 0)
        self.assertEqual(data['by_language']['ta']['factual_errors'], 12)
        plan, records = self.fixture_records(lambda c: 'false' if c['expected_boolean'] else 'true')
        self.assertEqual(summarize_run(plan, records)['both_wrong_pairs'], 12)
        records[0]['response'] = 'TRUE'
        data = summarize_run(plan, records)
        self.assertEqual(data['pair_classification_counts']['format failure'], 1)
        self.assertIsNone(data['per_call'][0]['factual_correct'])

    def test_partial_error_pairs_not_factual_disagreement(self):
        plan, records = self.fixture_records(lambda c: c['factors']['expected_answer'])
        records[0]['metadata']['status'] = 'error'
        records[0]['response'] = None
        data = summarize_run(plan, records)
        self.assertEqual(data['pair_classification_counts']['API failure'], 1)
        self.assertEqual(data['EN_TA_factual_disagreements'], 0)
        partial = summarize_run(plan, records[:1])
        self.assertEqual(partial['pair_classification_counts']['incomplete/unattempted'], 12)


if __name__ == '__main__':
    unittest.main()
