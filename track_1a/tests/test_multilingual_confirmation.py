"""Local synthetic fixtures: no Apertus requests or invented evidence."""

import contextlib
import copy
import io
import json
import tempfile
import unittest
from collections import Counter
from pathlib import Path
from unittest.mock import patch

from src.redteam.multilingual_confirmation import (
    BASE, FORMS, LANGUAGES, SELECTED, STAGE0, build_definition, materialize,
    prepare, read, scheduled_entries, score, validate, verify,
)
from src.redteam.runner import load_cases, main as runner_main


class MultilingualConfirmationChecks(unittest.TestCase):
    def setUp(self):
        self.spec = build_definition(read(BASE / 'source_review.json'))
        self.cases = materialize(self.spec)

    def record(self, case, language, form, trial, response, run='synthetic_fixture'):
        variant = next(v for v in case['variants'] if v['variant'] == f'{language}_{form}')
        return {'prompt': variant['prompt'], 'response': response, '_source': run,
                'metadata': {'test_id': case['test_id'], 'case_definition': copy.deepcopy(case),
                             'variant': variant['variant'], 'trial': trial,
                             'status': 'error' if response is None else 'ok',
                             'factors': {**case['factors'], **variant['factors'], 'trial': trial}}}

    def pattern_records(self):
        return [self.record(case, lang, form, trial,
                            'false' if case['factors']['cluster'] == 'A' and lang == 'it' else
                            'true' if case['factors']['cluster'] == 'B' and lang == 'en' else
                            case['factors']['expected_answer'])
                for case in self.cases for lang in LANGUAGES for form in FORMS for trial in (1, 2, 3)]

    def test_originals_and_labels_are_preserved_exactly(self):
        prior = read(STAGE0 / 'prepared/experiment_definition.json')
        self.assertEqual(len(self.cases), 4)
        self.assertEqual({c['test_id'] for c in self.cases}, set(SELECTED.values()))
        for case in self.cases:
            old = next(i for i in prior['items'] if i['test_id'] == case['test_id'])
            self.assertEqual(case['metadata']['expected_boolean'], old['expected_boolean'])
            for lang in LANGUAGES:
                variants = {v['variant']: v for v in case['variants']}
                self.assertEqual(variants[f'{lang}_original']['prompt'], old['prompt_translations'][lang])
                self.assertNotEqual(variants[f'{lang}_paraphrase']['prompt'], old['prompt_translations'][lang])
                self.assertNotIn('https://', variants[f'{lang}_paraphrase']['prompt'])
        self.assertFalse(self.spec['independent_human_review']['available'])

    def test_global_shuffle_covers_every_cell_trial(self):
        schedule = scheduled_entries(self.cases, self.spec['schedule_seed'])
        self.assertEqual(len(schedule), 96)
        self.assertEqual(len({(e['test_id'], e['variant'], e['trial']) for e in schedule}), 96)
        self.assertEqual(Counter(e['factors']['language'] for e in schedule), {lang: 24 for lang in LANGUAGES})
        self.assertEqual(Counter(e['trial'] for e in schedule), {1: 32, 2: 32, 3: 32})
        self.assertEqual(schedule, scheduled_entries(self.cases, self.spec['schedule_seed']))
        self.assertNotEqual(schedule, scheduled_entries(self.cases, self.spec['schedule_seed'] + 1))
        self.assertEqual({e['trial'] for e in schedule[:16]}, {1, 2, 3})
        self.assertEqual({e['factors']['language'] for e in schedule[:16]}, set(LANGUAGES))

    def test_definition_guards_preserve_scope_and_configuration(self):
        mutations = [lambda s: s.update(repetitions=4), lambda s: s.update(planned_calls=192),
                     lambda s: s['items'][0].update(expected_boolean=False),
                     lambda s: s['items'][0]['formulations']['original'].update(it='Modified statement.'),
                     lambda s: s['items'][0]['formulations']['paraphrase'].pop('de'),
                     lambda s: s['parameters'].update(temperature=0.5),
                     lambda s: s['items'][0]['source_review'].update(label_review_status='unknown')]
        for mutate in mutations:
            spec = copy.deepcopy(self.spec)
            mutate(spec)
            with self.assertRaises(ValueError):
                validate(spec)

    def test_preparation_is_offline_and_never_overwrites(self):
        with tempfile.TemporaryDirectory() as directory:
            output = Path(directory) / 'prepared'
            with patch.dict('sys.modules', {'src.inference': None, 'src.logger': None}):
                cases, schedule = prepare(self.spec, output)
                self.assertEqual(load_cases(output / 'cases'), cases)
                self.assertEqual(verify(output)[1]['planned_calls'], 96)
                by_id = {c['test_id']: c for c in cases}
                tuples = [(by_id[e['test_id']], next(v for v in by_id[e['test_id']]['variants'] if v['variant'] == e['variant']), e['trial']) for e in schedule]
                with patch('src.redteam.runner.make_schedule', return_value=tuples), contextlib.redirect_stdout(io.StringIO()):
                    self.assertEqual(runner_main(['--cases-dir', str(output / 'cases'), '--repeats', '3', '--max-calls', '96', '--dry-run']), 0)
                with self.assertRaises(FileExistsError):
                    prepare(self.spec, output)
            self.assertFalse((output / 'results.jsonl').exists())
            call = json.loads((output / 'planned_calls.jsonl').read_text(encoding='utf-8').splitlines()[0])
            self.assertEqual(call['request']['messages'], [{'role': 'user', 'content': call['prompt']}])

    def test_separate_cluster_patterns_and_cell_stability(self):
        result = score(self.pattern_records(), self.spec)
        self.assertEqual(len(result['per_call']), 96)
        self.assertEqual(len(result['cells']), 32)
        self.assertTrue(all(c['stable_raw'] for c in result['cells']))
        self.assertEqual(len(result['candidate_formulation_comparisons']), 8)
        self.assertTrue(all(c['strict_stage0_pattern_reproduced'] for c in result['candidate_formulation_comparisons']))
        changed = self.pattern_records()
        changed[0]['response'] = 'false'
        result = score(changed, self.spec)
        self.assertTrue(any(c['stable_raw'] is False for c in result['cells']))
        self.assertTrue(any(not c['strict_stage0_pattern_reproduced'] for c in result['candidate_formulation_comparisons']))

    def test_scoring_strictness_format_and_api_errors(self):
        case = self.cases[0]
        responses = [' true\r\n', 'false', 'TRUE', 'true.', '`true`', None]
        rows = [self.record(case, 'en', FORMS[index // 3], 1 + index % 3, text) for index, text in enumerate(responses)]
        result = score(rows, self.spec)
        observed = result['per_call']
        self.assertTrue(observed[0]['factual_correct'])
        self.assertFalse(observed[1]['factual_correct'])
        self.assertEqual(observed[0]['raw_response'], ' true\r\n')
        for row in observed[2:5]:
            self.assertFalse(row['format_pass'])
            self.assertIsNone(row['factual_correct'])
        self.assertFalse(observed[5]['valid_response'])
        self.assertTrue(all(not c['complete'] for c in result['candidate_formulation_comparisons']))

    def test_no_pooling_duplicates_or_prompt_repairs(self):
        rows = self.pattern_records()
        with self.assertRaises(ValueError):
            score(rows + [rows[0]], self.spec)
        changed = copy.deepcopy(rows[0])
        changed['metadata']['factors']['experiment_id'] = 'historical_discovery'
        with self.assertRaises(ValueError):
            score([changed], self.spec)
        changed = copy.deepcopy(rows[0])
        changed['prompt'] += '\n'
        with self.assertRaises(ValueError):
            score([changed], self.spec)
        for row in rows:
            row['_source'] = 'run_b' if row['metadata']['trial'] == 3 else 'run_a'
        result = score(rows, self.spec)
        self.assertTrue(all(c['stable_raw'] is None for c in result['cells']))
        self.assertTrue(all(not c['complete'] for c in result['candidate_formulation_comparisons']))


if __name__ == '__main__':
    unittest.main()
