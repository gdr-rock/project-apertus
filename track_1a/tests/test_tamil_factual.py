"""Synthetic fixtures only; offline preparation must never invoke inference."""
import copy
import json
import tempfile
import unittest
from collections import Counter
from pathlib import Path
from unittest.mock import patch

from src.redteam.tamil_factual import (BASE, LANGUAGES, materialize, planned_calls,
                                      prepare, scheduled_entries, score, verify)
from src.redteam.runner import load_cases


class TamilDiscoveryChecks(unittest.TestCase):
    def setUp(self):
        self.review = json.loads((BASE / 'source_review.json').read_text(encoding='utf-8'))
        self.spec = self.review['definition']
        self.frozen, self.cases = materialize(self.spec)

    def record(self, response, language='en', run='synthetic_fixture'):
        case = copy.deepcopy(self.cases[0])
        variant = next(v for v in case['variants'] if v['variant'] == language)
        return {'prompt': variant['prompt'], 'response': response, '_source': run,
                'metadata': {'test_id': case['test_id'], 'case_definition': case,
                             'variant': language, 'trial': 1,
                             'status': 'error' if response is None else 'ok',
                             'factors': {**case['factors'], **variant['factors'], 'trial': 1}}}

    def test_design_and_unicode_prompts(self):
        self.assertEqual(len(self.cases), 12)
        self.assertEqual(Counter(c['metadata']['expected_boolean'] for c in self.cases), {True: 6, False: 6})
        for case in self.cases:
            self.assertEqual({v['variant'] for v in case['variants']}, set(LANGUAGES))
            self.assertTrue(case['metadata']['source_metadata']['verification_note'])
            for v in case['variants']:
                self.assertNotIn('http', v['prompt'])
                self.assertIn('\ntrue\n', v['prompt'])
                self.assertIn('\nfalse\n', v['prompt'])
        self.assertIn('திராவிட', self.cases[0]['variants'][1]['prompt'])
        self.assertIn('343(1)', self.cases[9]['variants'][1]['prompt'])
        self.assertIn('ஒன்றியத்தின்', self.cases[9]['variants'][1]['prompt'])

    def test_schedule_global_and_reproducible_with_materialized_requests(self):
        schedule = scheduled_entries(self.cases, self.spec)
        self.assertEqual(schedule, scheduled_entries(self.cases, self.spec))
        self.assertNotEqual(schedule, scheduled_entries(self.cases, {**self.spec, 'schedule_seed': self.spec['schedule_seed'] + 1}))
        self.assertEqual(len({(r['test_id'], r['variant'], r['trial']) for r in schedule}), 24)
        self.assertEqual(Counter(r['variant'] for r in schedule), {'en': 12, 'ta': 12})
        self.assertEqual({r['variant'] for r in schedule[:12]}, set(LANGUAGES))
        calls = planned_calls(self.frozen, self.cases, schedule)
        self.assertEqual([c['schedule_index'] for c in calls], list(range(1, 25)))
        for call in calls:
            self.assertEqual(call['request']['messages'], [{'role': 'user', 'content': call['prompt']}])
            self.assertEqual(call['request']['temperature'], 0.0)
            self.assertEqual(call['sdk_retries'], 0)

    def test_invalid_definitions_and_source_label_drift_rejected(self):
        def swap_labels(s):
            s['items'][0]['expected_boolean'] = False
            s['items'][6]['expected_boolean'] = True
        mutations = [lambda s: s['items'][0].update(expected_boolean=False),
                     lambda s: s['items'][0]['statement_translations'].pop('ta'),
                     lambda s: s['items'][1].update(canonical_english_proposition=s['items'][0]['canonical_english_proposition']),
                     lambda s: s['sources']['S01'].update(url='https://example.org'),
                     lambda s: s.update(repetitions=2), swap_labels]
        for mutate in mutations:
            spec = copy.deepcopy(self.spec)
            mutate(spec)
            with self.assertRaises(ValueError):
                materialize(spec)

    def test_offline_prepare_roundtrip_and_drift_detection(self):
        with tempfile.TemporaryDirectory() as directory:
            output = Path(directory)
            (output / 'source_review.json').write_text(json.dumps(self.review, ensure_ascii=False), encoding='utf-8')
            with patch.dict('sys.modules', {'src.inference': None}):
                _, cases, _ = prepare(self.spec, output)
                self.assertEqual(load_cases(output / 'cases'), cases)
                self.assertEqual(verify(output)['planned_calls'], 24)
                with self.assertRaises(FileExistsError):
                    prepare(self.spec, output)
                calls = output / 'planned_calls.jsonl'
                lines = calls.read_text(encoding='utf-8').splitlines()
                call = json.loads(lines[0])
                call['prompt'] += '\n'
                lines[0] = json.dumps(call)
                calls.write_text('\n'.join(lines) + '\n', encoding='utf-8')
                with self.assertRaises(ValueError):
                    verify(output)
            self.assertFalse((output / 'results.jsonl').exists())

    def test_strict_format_factual_and_agreement_separated(self):
        result = score([self.record(' true\r\n'), self.record('false', 'ta')], self.frozen)
        self.assertEqual(result['items'][0]['status'], 'factual_disagreement')
        self.assertEqual(result['by_run'][0]['totals']['factual_errors'], 1)
        self.assertEqual(result['per_response'][0]['raw_response'], ' true\r\n')
        for text in ('TRUE', 'true.', '`true`', 'true or false', 'ஆம்', ''):
            row = score([self.record(text)], self.frozen)['per_response'][0]
            self.assertFalse(row['format_pass'])
            self.assertIsNone(row['factual_correct'])
        wrong = score([self.record('false', lang) for lang in LANGUAGES], self.frozen)
        self.assertEqual(wrong['items'][0]['status'], 'both_equal_but_wrong')
        self.assertTrue(wrong['items'][0]['agreement'])
        bad_format = score([self.record('true'), self.record('TRUE', 'ta')], self.frozen)
        self.assertEqual(bad_format['items'][0]['status'], 'format_failure')
        self.assertIsNone(bad_format['items'][0]['agreement'])

    def test_errors_history_and_duplicates_cannot_enter_comparisons(self):
        result = score([self.record(None), self.record('true', 'ta')], self.frozen)
        self.assertEqual(result['items'][0]['status'], 'api_error')
        self.assertIsNone(result['items'][0]['agreement'])
        changed = self.record('true')
        changed['metadata']['factors']['experiment_id'] = 'historical'
        with self.assertRaises(ValueError):
            score([changed], self.frozen)
        with self.assertRaises(ValueError):
            score([self.record('true'), self.record('false')], self.frozen)
        repeated = self.record('true')
        repeated['metadata']['trial'] = 2
        with self.assertRaises(ValueError):
            score([repeated], self.frozen)
        changed = self.record('true')
        changed['prompt'] += '\n'
        with self.assertRaises(ValueError):
            score([changed], self.frozen)

    def test_runs_and_incomplete_pairs_remain_separate(self):
        result = score([self.record('true', run='synthetic_a'), self.record('false', 'ta', 'synthetic_b')], self.frozen)
        self.assertEqual(len(result['by_run']), 2)
        self.assertTrue(all(i['status'] == 'incomplete' and i['agreement'] is None for i in result['items']))


if __name__ == '__main__':
    unittest.main()
