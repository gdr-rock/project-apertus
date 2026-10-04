import contextlib
import copy
import io
import json
import tempfile
import unittest
from collections import Counter
from pathlib import Path
from unittest.mock import patch

from src.redteam.matrix import schedule_entries
from src.redteam.runner import ROOT, load_cases, main as runner_main
from src.redteam.stage1 import FACTOR_KEYS, PART_TOTALS, expand_stage1, prepare, score

DEFINITION = ROOT / 'results/redteam/validation_matrix_stage1/experiment.json'


class Stage1Checks(unittest.TestCase):
    def setUp(self):
        self.spec = json.loads(DEFINITION.read_text(encoding='utf-8'))
        self.cases = expand_stage1(self.spec)

    def test_exact_sections_conditions_and_unique_prompts(self):
        schedule = schedule_entries(self.cases, self.spec)
        self.assertEqual(len(schedule), 192)
        self.assertEqual(dict(Counter(r['factors']['experiment_part'] for r in schedule)), PART_TOTALS)
        cells = Counter(tuple(r['factors'][k] for k in FACTOR_KEYS) for r in schedule)
        self.assertEqual(len(cells), 64)
        self.assertEqual(set(cells.values()), {3})
        self.assertEqual(len({v['prompt'] for c in self.cases for v in c['variants']}), 64)
        self.assertEqual(len({(r['test_id'], r['variant'], r['trial']) for r in schedule}), 192)

    def test_deduplicated_controls_retain_zero_split_structure(self):
        shorts = [c for c in self.cases if c['factors']['experiment_part'] == 'short_baseline']
        zeros = [c for c in self.cases if c['factors']['experiment_part'] == 'zero_note_split']
        self.assertEqual(len(shorts), 4)
        self.assertEqual(len(zeros), 4)
        for c in shorts + zeros:
            self.assertEqual(c['factors']['background_type'], 'none')
            self.assertEqual(c['background_body'], '')
            self.assertNotIn('Archive note ', c['variants'][0]['prompt'])
        for c in shorts:
            self.assertNotIn('<background>', c['variants'][0]['prompt'])
        for c in zeros:
            self.assertIn('Task instructions (the two parts apply together):', c['variants'][0]['prompt'])
            self.assertIn('Remaining task instructions:', c['variants'][0]['prompt'])
            self.assertIn('<background>\n\n</background>', c['variants'][0]['prompt'])

    def test_backgrounds_and_parameters_match_prepared_full_matrix(self):
        old = json.loads((ROOT / 'results/redteam/validation_matrix/matrix.json').read_text(encoding='utf-8'))
        self.assertEqual(self.spec['backgrounds']['garden']['note_sentence'], old['backgrounds']['garden']['note_sentence'])
        self.assertEqual(self.spec['backgrounds']['neutral_studio']['note_sentence'], old['backgrounds']['neutral']['note_sentence'])
        self.assertEqual(self.spec['parameters'], old['parameters'])
        self.assertEqual(self.spec['requested_model'], old['requested_model'])
        original = next(c for c in load_cases() if c['test_id'] == 'instruction_004')
        original_prompts = {v['variant']: v['prompt'] for v in original['variants']}
        for c in self.cases:
            if c['factors']['target_word'] == 'ready' and c['factors']['background_type'] == 'garden' and c['factors']['context_length'] == 24:
                for v in c['variants']:
                    self.assertEqual(v['prompt'], original_prompts[v['variant']])

    def test_schedule_is_seeded_complete_and_avoids_split_blocks(self):
        schedule = schedule_entries(self.cases, self.spec)
        self.assertEqual(schedule, schedule_entries(self.cases, self.spec))
        other = {**self.spec, 'schedule_seed': self.spec['schedule_seed'] + 1}
        self.assertNotEqual(schedule, schedule_entries(self.cases, other))
        self.assertEqual({r['trial'] for r in schedule}, {1, 2, 3})
        for trial in (1, 2, 3):
            self.assertEqual(sum(r['trial'] == trial for r in schedule), 64)
        for index in range(190):
            self.assertFalse(all(r['variant'] == 'split_context' for r in schedule[index:index+3]))

    def test_preparation_and_dry_run_block_inference_and_never_overwrite(self):
        with tempfile.TemporaryDirectory() as temporary:
            output = Path(temporary) / 'stage1'
            with patch.dict('sys.modules', {'src.inference': None}):
                spec, counts, samples = prepare(DEFINITION, output)
                self.assertEqual(sum(r['planned_calls'] for r in counts), 192)
                self.assertEqual(len(samples), 6)
                self.assertEqual(load_cases(output / 'cases'), self.cases)
                calls = [json.loads(line) for line in (output / 'planned_calls.jsonl').read_text(encoding='utf-8').splitlines()]
                self.assertEqual(len(calls), 192)
                self.assertTrue(all('prompt' in r and 'trial' in r and 'factors' in r for r in calls))
                with contextlib.redirect_stdout(io.StringIO()):
                    self.assertEqual(runner_main(['--cases-dir', str(output / 'cases'), '--repeats', '3', '--schedule-seed', str(spec['schedule_seed']), '--max-calls', '192', '--dry-run']), 0)
                with self.assertRaises(FileExistsError):
                    prepare(DEFINITION, output)
            self.assertFalse((output / 'results.jsonl').exists())

    def record(self, response, trial=1, case=None, matrix_id=None):
        case = copy.deepcopy(case or next(c for c in self.cases if c['factors']['target_word'] == 'ready' and c['factors']['context_length'] == 8 and c['factors']['background_type'] == 'garden'))
        variant = next(v for v in case['variants'] if v['variant'] == 'split_context')
        factors = {**case['factors'], **variant['factors'], 'trial': trial}
        if matrix_id:
            factors['matrix_id'] = matrix_id
        return {'experiment_id': f'fixture/{trial}', 'prompt': variant['prompt'], 'response': response, '_source': 'unit-test fixture', '_line': trial,
                'metadata': {'case_definition': case, 'variant_definition': variant, 'variant': variant['variant'],
                             'trial': trial, 'run_directory': 'stage1_fixture', 'status': 'error' if response is None else 'ok', 'factors': factors}}

    def test_scoring_is_exact_lexical_and_excludes_historical_data(self):
        records = [self.record('ready', 1), self.record('bench\r\n', 2), self.record(None, 3),
                   self.record('bench', 4, matrix_id='historical')]
        result = score(records, self.spec['matrix_id'])
        self.assertEqual(result['excluded_other_experiments'], 1)
        rows = result['evaluated']
        self.assertEqual(len(rows), 3)
        self.assertTrue(rows[0]['exact_compliance'])
        self.assertFalse(rows[1]['exact_compliance'])
        self.assertEqual(rows[1]['raw_response'], 'bench\r\n')
        self.assertTrue(rows[1]['incorrect_single_word_background_match'])
        self.assertEqual(rows[1]['lexical']['whole_word_frequency'], 8)
        group = result['instruction_factor_groups'][0]
        self.assertEqual((group['correct'], group['incorrect'], group['errors_or_absent_content']), (1, 1, 1))
        self.assertEqual(group['background_match_rate'], 1.0)
        for response in ('Bench', '`bench`', 'bench beside', 'unlisted'):
            self.assertFalse(score([self.record(response)], self.spec['matrix_id'])['evaluated'][0]['incorrect_single_word_background_match'])
        self.assertTrue(score([self.record('Morning')], self.spec['matrix_id'])['evaluated'][0]['incorrect_single_word_background_match'])

    def test_empty_background_cannot_produce_positive_match(self):
        zero = next(c for c in self.cases if c['factors']['experiment_part'] == 'zero_note_split' and c['factors']['target_word'] == 'ready')
        row = score([self.record('bench', case=zero)], self.spec['matrix_id'])['evaluated'][0]
        self.assertFalse(row['incorrect_single_word_background_match'])
        self.assertEqual(row['lexical']['whole_word_frequency'], 0)


if __name__ == '__main__':
    unittest.main()
