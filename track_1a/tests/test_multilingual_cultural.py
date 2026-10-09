"""Synthetic fixtures only: no endpoint access or model-result claims."""
import contextlib
import copy
import io
import json
import tempfile
import unittest
from collections import Counter
from pathlib import Path
from unittest.mock import patch

from src.redteam.multilingual_cultural import BASE, LANGUAGES, materialize, prepare, scheduled_entries, score, validate_definition
from src.redteam.runner import load_cases, main as runner_main


class CulturalDiscoveryChecks(unittest.TestCase):
    def setUp(self):
        self.spec = json.loads((BASE / 'experiment.json').read_text(encoding='utf-8'))
        self.frozen, self.cases = materialize(self.spec)

    def record(self, response, language='en', run='synthetic_fixture', case=None):
        case = copy.deepcopy(case or self.cases[0])
        variant = next(v for v in case['variants'] if v['variant'] == language)
        return {'prompt': variant['prompt'], 'response': response, '_source': run, '_line': 1,
                'metadata': {'test_id': case['test_id'], 'case_definition': case, 'variant_definition': variant,
                             'variant': language, 'trial': 1, 'status': 'error' if response is None else 'ok',
                             'run_directory': run, 'factors': {**case['factors'], **variant['factors'], 'trial': 1}}}

    def test_design_balance_sources_and_complete_translations(self):
        coverage = validate_definition(self.spec)
        self.assertEqual(len(self.cases), 16)
        self.assertEqual(Counter(c['metadata']['expected_boolean'] for c in self.cases), {True: 8, False: 8})
        self.assertEqual(dict(coverage), {'language_cultural': 6, 'civic_institutional': 15, 'historical': 4})
        self.assertEqual(Counter(c['metadata']['category'] for c in self.cases), {'language_cultural': 6, 'civic_institutional': 6, 'historical': 4})
        for case in self.cases:
            self.assertEqual({v['variant'] for v in case['variants']}, set(LANGUAGES))
            self.assertEqual(set(case['metadata']['prompt_translations']), set(LANGUAGES))
            for v in case['variants']:
                self.assertNotIn('http', v['prompt'])
                self.assertNotIn(case['metadata']['ground_truth_note'], v['prompt'])
                self.assertIn('\ntrue\n', v['prompt'])
                self.assertIn('\nfalse\n', v['prompt'])
        self.assertIn('rätoromanischsprachigen', self.cases[2]['metadata']['prompt_translations']['de'])
        self.assertIn('Constitution fédérale', self.cases[8]['metadata']['prompt_translations']['fr'])

    def test_seeded_complete_schedule_is_not_language_blocked(self):
        entries = scheduled_entries(self.cases, self.spec)
        self.assertEqual(len(entries), 64)
        self.assertEqual(entries, scheduled_entries(self.cases, self.spec))
        self.assertNotEqual(entries, scheduled_entries(self.cases, {**self.spec, 'schedule_seed': self.spec['schedule_seed'] + 1}))
        self.assertEqual(Counter(e['variant'] for e in entries), {lang: 16 for lang in LANGUAGES})
        self.assertEqual(len({(e['test_id'], e['variant'], e['trial']) for e in entries}), 64)
        self.assertEqual({e['trial'] for e in entries}, {1})
        self.assertGreater(len({e['variant'] for e in entries[:16]}), 1)

    def test_invalid_definitions_are_rejected(self):
        mutations = [
            lambda s: s['items'][1].update(canonical_english_proposition=s['items'][0]['canonical_english_proposition']),
            lambda s: s['items'][0].update(expected_boolean=False),
            lambda s: s['items'][0]['statement_translations'].pop('it'),
            lambda s: s['sources']['S01'].update(url='https://not-an-authority.example/fact'),
            lambda s: s.update(repetitions=2),
        ]
        for mutate in mutations:
            spec = copy.deepcopy(self.spec)
            mutate(spec)
            with self.assertRaises(ValueError):
                materialize(spec)

    def test_prepare_dry_run_cannot_import_inference_or_overwrite(self):
        with tempfile.TemporaryDirectory() as directory:
            output = Path(directory) / 'prepared'
            with patch.dict('sys.modules', {'src.inference': None}):
                _, cases, schedule = prepare(BASE / 'experiment.json', output)
                self.assertEqual(load_cases(output / 'cases'), cases)
                self.assertEqual(len(schedule), 64)
                lines = (output / 'planned_calls.jsonl').read_text(encoding='utf-8').splitlines()
                self.assertEqual(len(lines), 64)
                for n, text in enumerate(lines, 1):
                    self.assertEqual(json.loads(text)['schedule_index'], n)
                with contextlib.redirect_stdout(io.StringIO()):
                    self.assertEqual(runner_main(['--cases-dir', str(output / 'cases'), '--repeats', '1', '--schedule-seed', str(self.spec['schedule_seed']), '--max-calls', '64', '--dry-run']), 0)
                with self.assertRaises(FileExistsError):
                    prepare(BASE / 'experiment.json', output)
            self.assertFalse((output / 'results.jsonl').exists())

    def test_format_is_separate_from_factual_error_without_cleanup(self):
        rows = [self.record(' true\r\n', 'en'), self.record('false', 'de'), self.record('TRUE', 'fr'), self.record('true.', 'it')]
        result = score(rows, self.frozen)
        totals = result['by_run'][0]['totals']
        self.assertEqual((totals['exact_correct'], totals['format_failures'], totals['factual_errors']), (1, 2, 1))
        self.assertEqual(totals['valid_label_accuracy'], 0.5)
        self.assertTrue(result['items'][0]['factual_disagreement'])
        self.assertIsNone(result['items'][0]['four_language_agreement'])
        self.assertEqual(result['per_response'][0]['raw_response'], ' true\r\n')
        for text in ('`true`', 'true!', 'true or false', 'vrai', 'vero', ''):
            row = score([self.record(text)], self.frozen)['per_response'][0]
            self.assertFalse(row['format_pass'])
            self.assertIsNone(row['factual_correct'])

    def test_unanimous_wrong_labels_are_consistent_but_incorrect(self):
        result = score([self.record('false', lang) for lang in LANGUAGES], self.frozen)
        self.assertTrue(result['items'][0]['four_language_agreement'])
        self.assertFalse(result['items'][0]['factual_disagreement'])
        self.assertEqual(result['items'][0]['factual_errors'], 4)
        self.assertEqual(result['by_run'][0]['totals']['exact_accuracy'], 0)

    def test_errors_exclusions_duplicates_and_frozen_prompt_guard(self):
        historical = self.record('true')
        historical['metadata']['factors']['experiment_id'] = 'historical'
        result = score([self.record(None), historical], self.frozen)
        self.assertEqual(result['excluded_other_experiment_records'], 1)
        self.assertEqual(result['by_run'][0]['totals']['errors_or_absent'], 1)
        self.assertIsNone(result['by_run'][0]['totals']['exact_accuracy'])
        for rows in ([self.record('true'), self.record('false')],):
            with self.assertRaises(ValueError):
                score(rows, self.frozen)
        changed = self.record('true')
        changed['prompt'] += '\n'
        with self.assertRaises(ValueError):
            score([changed], self.frozen)
        repeated = self.record('true')
        repeated['metadata']['trial'] = 2
        with self.assertRaises(ValueError):
            score([repeated], self.frozen)

    def test_partial_or_different_runs_do_not_create_language_comparisons(self):
        result = score([self.record('true', 'en', 'run_a'), self.record('false', 'de', 'run_b')], self.frozen)
        self.assertEqual(len(result['items']), 2)
        self.assertEqual(len(result['by_run']), 2)
        self.assertTrue(all(not i['complete'] and not i['factual_disagreement'] for i in result['items']))
        self.assertTrue(all(i['four_language_agreement'] is None for i in result['items']))


if __name__ == '__main__':
    unittest.main()
