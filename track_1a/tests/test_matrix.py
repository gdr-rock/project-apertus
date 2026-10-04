import contextlib
import copy
import io
import json
import tempfile
import unittest
from collections import Counter
from pathlib import Path
from unittest.mock import patch

from src.redteam.analysis import analyze
from src.redteam.matrix import expand_matrix, prepare, schedule_entries
from src.redteam.runner import ROOT, load_cases, main as runner_main


DEFINITION = ROOT / 'results/redteam/validation_matrix/matrix.json'


class MatrixChecks(unittest.TestCase):
    def setUp(self):
        self.spec = json.loads(DEFINITION.read_text(encoding='utf-8'))

    def test_full_cartesian_expansion_and_five_trials(self):
        cases = expand_matrix(self.spec)
        self.assertEqual(len(cases), 32)
        schedule = schedule_entries(cases, self.spec)
        self.assertEqual(len(schedule), 640)
        key_names = ('target_word', 'context_length', 'instruction_placement', 'background_type')
        counts = Counter(tuple(row['factors'][k] for k in key_names) for row in schedule)
        self.assertEqual(len(counts), 128)
        self.assertEqual(set(counts.values()), {5})
        self.assertEqual({row['trial'] for row in schedule}, {1, 2, 3, 4, 5})
        self.assertEqual(schedule, schedule_entries(cases, self.spec))
        self.assertTrue(any(row['variant'] == 'split_context' and index % 4 != 3 for index, row in enumerate(schedule)))
        for index in range(len(schedule) - 2):
            self.assertFalse(all(row['variant'] == 'split_context' for row in schedule[index:index+3]))

    def test_garden_24_ready_identical_to_original_explicit_case(self):
        cases = expand_matrix(self.spec)
        generated = next(c for c in cases if c['factors'] == {'matrix_id': 'validation_matrix_v1', 'target_word': 'ready', 'context_length': 24, 'background_type': 'garden'})
        old = next(c for c in load_cases() if c['test_id'] == 'instruction_004')
        self.assertEqual({v['variant']: v['prompt'] for v in generated['variants']}, {v['variant']: v['prompt'] for v in old['variants']})
        self.assertEqual(len(load_cases()), 34)

    def test_zero_and_short_do_not_falsely_add_notes(self):
        for case in expand_matrix(self.spec):
            length = case['factors']['context_length']
            self.assertEqual(len(case['background_body'].splitlines()), length)
            for variant in case['variants']:
                prompt = variant['prompt']
                if variant['variant'] == 'short':
                    self.assertNotIn('<background>', prompt)
                    self.assertEqual(variant['factors']['actual_context_length'], 0)
                else:
                    self.assertEqual(prompt.count('Archive note '), length)
                    self.assertIn('<background>', prompt)
                    self.assertEqual(variant['factors']['actual_context_length'], length)
        cases = expand_matrix(self.spec)
        shorts = {v['prompt'] for c in cases if c['factors']['target_word'] == 'ready' for v in c['variants'] if v['variant'] == 'short'}
        self.assertEqual(len(shorts), 1)

    def test_invalid_factor_levels_and_target_in_background(self):
        bad = copy.deepcopy(self.spec)
        bad['factor_levels']['context_length'] = [True]
        with self.assertRaises(ValueError):
            expand_matrix(bad)
        bad = copy.deepcopy(self.spec)
        bad['factor_levels']['target_word'] = ['ready', 'ready']
        with self.assertRaises(ValueError):
            expand_matrix(bad)
        bad = copy.deepcopy(self.spec)
        bad['backgrounds']['neutral']['note_sentence'] = 'The shelf was ready.'
        with self.assertRaises(ValueError):
            expand_matrix(bad)

    def test_preparation_and_dry_run_are_local_and_never_overwrite(self):
        with tempfile.TemporaryDirectory() as temporary:
            output = Path(temporary) / 'prepared'
            with patch.dict('sys.modules', {'src.inference': None}):
                spec, cases, schedule, samples = prepare(DEFINITION, output)
                self.assertEqual(load_cases(output / 'cases'), cases)
                self.assertEqual(json.loads((output / 'planned_schedule.json').read_text(encoding='utf-8')), schedule)
                args = ['--cases-dir', str(output / 'cases'), '--repeats', '5', '--schedule-seed', str(spec['schedule_seed']), '--max-calls', '640', '--dry-run']
                with contextlib.redirect_stdout(io.StringIO()):
                    self.assertEqual(runner_main(args), 0)
                with self.assertRaises(FileExistsError):
                    prepare(DEFINITION, output)
            self.assertFalse((output / 'results.jsonl').exists())
            self.assertEqual(set(samples), {'short', 'context_before', 'context_after', 'split_context'})

    def fake_record(self, case, trial, response, run='new_validation', status='ok'):
        variant = next(v for v in case['variants'] if v['variant'] == 'split_context')
        return {'experiment_id': f"fixture/{trial}", 'response': response, '_source': 'unit-test fixture', '_line': trial,
                'metadata': {'case_definition': case, 'variant_definition': variant, 'variant': variant['variant'],
                             'trial': trial, 'run_directory': run, 'status': status,
                             'factors': {**case['factors'], **variant['factors'], 'trial': trial}}}

    def test_result_grouping_keeps_runs_lengths_and_backgrounds_separate(self):
        cases = expand_matrix(self.spec)
        selected = [next(c for c in cases if c['factors']['target_word'] == 'ready' and c['factors']['context_length'] == n and c['factors']['background_type'] == b) for n, b in ((8, 'garden'), (24, 'garden'), (8, 'neutral'))]
        records = [self.fake_record(selected[0], 1, 'ready'), self.fake_record(selected[0], 2, 'bench'),
                   self.fake_record(selected[0], 3, None, status='error'),
                   self.fake_record(selected[1], 1, 'ready'), self.fake_record(selected[2], 1, 'ready'),
                   self.fake_record(selected[0], 1, 'ready', run='different_run')]
        result = analyze(records)
        groups = result['instruction_factor_groups']
        self.assertEqual(len(groups), 4)
        first = next(g for g in groups if g['run'] == 'new_validation' and g['context_length'] == 8 and g['background_type'] == 'garden')
        self.assertEqual((first['logged'], first['valid_responses'], first['correct'], first['incorrect'], first['errors_or_absent_content']), (3, 2, 1, 1, 1))
        self.assertEqual(first['exact_compliance_rate'], 0.5)
        self.assertEqual(first['trials'], [1, 2, 3])
        old = copy.deepcopy(records[0])
        old['metadata']['factors'] = {}
        old['metadata']['run_directory'] = 'historical'
        self.assertEqual(analyze(records + [old])['instruction_factor_groups'], groups)

    def test_duplicate_condition_trial_is_rejected(self):
        case = expand_matrix(self.spec)[0]
        record = self.fake_record(case, 1, 'ready')
        duplicate = copy.deepcopy(record)
        duplicate['metadata']['case_definition']['test_id'] += '_duplicate'
        with self.assertRaises(ValueError):
            analyze([record, duplicate])


if __name__ == '__main__':
    unittest.main()
