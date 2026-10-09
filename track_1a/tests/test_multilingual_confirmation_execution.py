"""Saved-schedule adapter tests; all responses here are synthetic fixtures."""

import contextlib
import io
import json
import shutil
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from src.redteam.multilingual_confirmation import BASE, digest, read
from src.redteam.multilingual_confirmation_execution import dry_run, execute, load_frozen, run_records


class FrozenConfirmationExecutionChecks(unittest.TestCase):
    def copied_preparation(self, directory):
        output = Path(directory) / 'prepared'
        output.mkdir()
        manifest = read(BASE / 'frozen_manifest.json')
        for relative in manifest['sha256']:
            target = output / relative
            target.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(BASE / relative, target)
        shutil.copyfile(BASE / 'frozen_manifest.json', output / 'frozen_manifest.json')
        return output

    def refresh_copy_hashes(self, base):
        manifest = read(base / 'frozen_manifest.json')
        manifest['sha256'] = {p: digest(base / p) for p in manifest['sha256']}
        manifest['schedule_sha256'] = digest(base / 'planned_schedule.json')
        manifest['planned_calls_sha256'] = digest(base / 'planned_calls.jsonl')
        (base / 'frozen_manifest.json').write_text(json.dumps(manifest), encoding='utf-8')

    def write_calls(self, base, calls):
        (base / 'planned_calls.jsonl').write_text('\n'.join(json.dumps(c, ensure_ascii=False) for c in calls) + '\n', encoding='utf-8')

    def fake_result(self, prompt, **kwargs):
        self.assertEqual(kwargs, {'temperature': 0.0, 'max_tokens': 384, 'timeout': 45.0, 'max_retries': 0})
        request = {'model': 'apertus-v1.5-70b', 'messages': [{'role': 'user', 'content': prompt}], 'temperature': 0.0, 'max_tokens': 384}
        text = ' synthetic\r\n'
        return {'prompt': prompt, 'response': text, 'latency': 0.0, 'model': 'apertus-v1.5-70b',
                'parameters': {'temperature': 0.0, 'max_tokens': 384}, 'request': request,
                'raw_api_response': {'model': 'apertus-v1.5-70b', 'choices': [{'message': {'content': text}, 'finish_reason': 'stop'}], 'system_fingerprint': 'synthetic_fixture'},
                'request_id': 'synthetic_fixture'}

    def test_dry_run_never_imports_inference_or_invokes_schedulers(self):
        with patch.dict('sys.modules', {'src.inference': None}), \
             patch('src.redteam.runner.make_schedule', side_effect=AssertionError('No scheduler allowed')), \
             patch('src.redteam.multilingual_confirmation.materialize', side_effect=AssertionError('No prompt construction allowed')), \
             patch('random.Random.shuffle', side_effect=AssertionError('No shuffle allowed')), contextlib.redirect_stdout(io.StringIO()):
            plan = load_frozen(BASE)
            emitted = dry_run(plan)
        self.assertEqual([e['schedule_index'] for e in emitted], list(range(1, 97)))
        self.assertEqual([(e['test_id'], e['variant'], e['trial']) for e in emitted],
                         [(e['test_id'], e['variant'], e['trial']) for e in read(BASE / 'planned_schedule.json')])
        self.assertEqual(len({(e['test_id'], e['variant'], e['trial']) for e in emitted}), 96)

    def test_hash_mismatch_aborts_before_calls(self):
        with tempfile.TemporaryDirectory() as directory:
            base = self.copied_preparation(directory)
            with (base / 'planned_calls.jsonl').open('a', encoding='utf-8') as stream:
                stream.write('{}\n')
            with self.assertRaisesRegex(ValueError, 'Frozen hash'):
                load_frozen(base)

    def test_duplicate_or_missing_schedule_entries_rejected(self):
        for mutation in ('duplicate', 'missing'):
            with tempfile.TemporaryDirectory() as directory:
                base = self.copied_preparation(directory)
                schedule = read(base / 'planned_schedule.json')
                calls = [json.loads(line) for line in (base / 'planned_calls.jsonl').read_text(encoding='utf-8').splitlines()]
                if mutation == 'duplicate':
                    schedule[1] = schedule[0]
                    calls[1] = {**calls[0], 'schedule_index': 2}
                else:
                    schedule.pop()
                    calls.pop()
                (base / 'planned_schedule.json').write_text(json.dumps(schedule), encoding='utf-8')
                self.write_calls(base, calls)
                self.refresh_copy_hashes(base)
                with self.assertRaises(ValueError):
                    load_frozen(base)

    def test_schedule_mapping_factors_and_prompt_bytes_are_guarded(self):
        for mutation in ('index', 'factor', 'prompt', 'request', 'trial'):
            with tempfile.TemporaryDirectory() as directory:
                base = self.copied_preparation(directory)
                calls = [json.loads(line) for line in (base / 'planned_calls.jsonl').read_text(encoding='utf-8').splitlines()]
                if mutation == 'index':
                    calls[0]['schedule_index'] = 2
                elif mutation == 'factor':
                    calls[0]['factors']['cluster'] = 'A'
                elif mutation == 'prompt':
                    calls[0]['prompt'] += ' '
                elif mutation == 'request':
                    calls[0]['request']['messages'].insert(0, {'role': 'system', 'content': 'synthetic fixture'})
                else:
                    calls[0]['trial'] = 4
                self.write_calls(base, calls)
                self.refresh_copy_hashes(base)
                with self.assertRaises(ValueError):
                    load_frozen(base)

    def test_success_loop_preserves_all_96_positions_and_raw_strings(self):
        plan = load_frozen(BASE)
        observed = []
        def fake(prompt, **kwargs):
            observed.append(prompt)
            return self.fake_result(prompt, **kwargs)
        with tempfile.TemporaryDirectory() as directory, patch('src.logger.get_git_commit', return_value='synthetic_fixture'), contextlib.redirect_stdout(io.StringIO()):
            output = Path(directory) / 'run'
            self.assertEqual(run_records(plan, output, fake), 0)
            rows = [json.loads(line) for line in (output / 'results.jsonl').read_text(encoding='utf-8').splitlines()]
            self.assertEqual(observed, [c['prompt'] for c in plan['calls']])
            self.assertEqual([r['metadata']['schedule_index'] for r in rows], list(range(1, 97)))
            self.assertTrue(all(r['response'] == ' synthetic\r\n' for r in rows))
            self.assertTrue(all(r['metadata']['system_fingerprint'] == 'synthetic_fixture' for r in rows))
            self.assertEqual((output / 'planned_schedule.json').read_bytes(), (BASE / 'planned_schedule.json').read_bytes())
            self.assertEqual(read(output / 'manifest.json')['successful_calls'], 96)
            with self.assertRaises(FileExistsError):
                run_records(plan, output, fake)
            self.assertEqual(len(observed), 96)

    def test_api_error_is_logged_once_and_stops_at_same_schedule_position(self):
        plan = load_frozen(BASE)
        observed = []
        def fake(prompt, **kwargs):
            observed.append(prompt)
            if len(observed) == 3:
                raise TimeoutError('synthetic fixture, no remote request')
            return self.fake_result(prompt, **kwargs)
        with tempfile.TemporaryDirectory() as directory, patch('src.logger.get_git_commit', return_value='synthetic_fixture'), contextlib.redirect_stdout(io.StringIO()):
            output = Path(directory) / 'run'
            self.assertEqual(run_records(plan, output, fake), 1)
            rows = [json.loads(line) for line in (output / 'results.jsonl').read_text(encoding='utf-8').splitlines()]
            self.assertEqual(observed, [c['prompt'] for c in plan['calls'][:3]])
            self.assertEqual(len(rows), 3)
            self.assertIsNone(rows[-1]['response'])
            self.assertEqual(rows[-1]['metadata']['error_type'], 'TimeoutError')
            manifest = read(output / 'manifest.json')
            self.assertEqual((manifest['attempted_calls'], manifest['successful_calls'], manifest['failed_calls']), (3, 2, 1))
            self.assertEqual(manifest['status'], 'stopped_on_api_error')

    def test_existing_execution_destination_aborts_without_loading_client(self):
        with tempfile.TemporaryDirectory() as directory:
            base = Path(directory)
            (base / 'run').mkdir()
            (base / 'run/results.jsonl').write_text('synthetic prior evidence', encoding='utf-8')
            with patch.dict('sys.modules', {'src.inference': None}), self.assertRaisesRegex(ValueError, 'already exists'):
                execute(base)
            self.assertEqual((base / 'run/results.jsonl').read_text(encoding='utf-8'), 'synthetic prior evidence')


if __name__ == '__main__':
    unittest.main()
