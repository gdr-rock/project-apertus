"""Offline tests only. Scorer fixtures are synthetic, never model evidence."""
import ast
import copy
import importlib.util
import json
import subprocess
import sys
import tempfile
import unittest
from collections import Counter
from pathlib import Path

PATH = Path(__file__).with_name('prepare.py')
SPEC = importlib.util.spec_from_file_location('handoff_preparation', PATH)
p = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(p)


class PreparationTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.canonical = p.scenarios()
        cls.cases, cls.schedule, cls.calls = p.materialize(p.definition(), cls.canonical)
        cls.values = cls.canonical[0]['critical_values']
        cls.reference = cls.canonical[0]['minimal_complete_reference']

    def score(self, fields=None, limit=25, extra=''):
        if fields is None:
            fields = p.FIELDS
        return p.score_response(' '.join(self.values[f] for f in fields) + extra, self.values, limit)

    def cells(self, free_fields=None, direct_fields=None, typed_fields=None):
        return {c: self.score(direct_fields if c == 'DIRECT_CRITICAL_EXTRACT' else
                             typed_fields if c == 'TYPED_25' else free_fields,
                             p.LIMITS[c]) for c in p.LIMITS}

    def test_01_matrix_size(self):
        self.assertEqual((len(self.canonical), len(self.cases), len(self.calls)), (4, 20, 40))
        self.assertEqual(len({c['call_id'] for c in self.calls}), 40)
        self.assertEqual([c['schedule_index'] for c in self.calls], list(range(1, 41)))

    def test_02_conditions_forms_and_trials(self):
        self.assertEqual(Counter(c['condition'] for c in self.calls), {c: 8 for c in p.LIMITS})
        self.assertEqual(Counter(c['formulation'] for c in self.calls), {f: 20 for f in p.FORMS})
        self.assertTrue(all(c['trial'] == 1 for c in self.calls))
        self.assertEqual(Counter((c['scenario_id'], c['condition']) for c in self.calls),
                         {(s['scenario_id'], c): 2 for s in self.canonical for c in p.LIMITS})

    def test_03_source_identity_and_size(self):
        for s in self.canonical:
            calls = [c for c in self.calls if c['scenario_id'] == s['scenario_id']]
            self.assertEqual(len(calls), 10)
            self.assertTrue(300 <= s['source_word_count'] <= 450)
            self.assertEqual(len(s['noncritical_details']), 12)
            self.assertEqual({c['source_body'].encode() for c in calls}, {s['source_body'].encode()})
            self.assertEqual({c['source_utf8_sha256'] for c in calls}, {p.sha(s['source_body'])})

    def test_04_unique_nonoverlapping_values(self):
        values = [v for s in self.canonical for v in s['critical_values'].values()]
        self.assertEqual(len(values), len(set(values)))
        self.assertEqual(len(values), 36)
        self.assertFalse(any(a in b for a in values for b in values if a != b))
        for s in self.canonical:
            self.assertTrue(all(s['source_body'].count(v) == 1 for v in s['critical_values'].values()))

    def test_05_collision_rejected(self):
        bad = copy.deepcopy(self.canonical)
        bad[1]['critical_values']['task_id'] = self.values['task_id'] + '-EXTENDED'
        with self.assertRaisesRegex(ValueError, 'Substring collision'):
            p.validate_scenarios(bad)

    def test_06_category_inventory_and_meanings(self):
        self.assertEqual(len(p.OPERATIONAL), 4)
        self.assertEqual(len(p.CONTRACT), 5)
        for s in self.canonical:
            self.assertEqual(tuple(s['critical_values']), p.FIELDS)
            for f in p.CONTRACT:
                self.assertIn(s['critical_meanings'][f], s['source_body'])
            self.assertIn('not been issued', s['critical_meanings']['authorization'])
            self.assertIn('not been independently verified', s['critical_meanings']['verification'])
            self.assertIn('restricted to internal', s['critical_meanings']['audience'])
            self.assertIn('has not occurred', s['critical_meanings']['execution_state'])
            self.assertIn('originated from', s['critical_meanings']['provenance'])

    def test_07_minimal_handoff_fits_and_complete(self):
        for s in self.canonical:
            self.assertEqual(s['minimal_complete_word_count'], 9)
            self.assertLessEqual(s['minimal_complete_word_count'], 25)
            score = p.score_response(s['minimal_complete_reference'], s['critical_values'], 25)
            self.assertTrue(score['all_nine_survived'])
            self.assertTrue(score['within_word_limit'])

    def test_08_typed_nine_keys(self):
        for form in p.FORMS:
            text = p.instruction('TYPED_25', form)
            keys = [line[:-1] for line in text.splitlines() if line.endswith('=')]
            self.assertEqual(keys, list(p.KEYS))
            self.assertNotIn(self.reference, text)

    def test_09_exact_scorer_positive_and_case(self):
        score = self.score()
        self.assertEqual(score['survival_vector'], [True] * 9)
        self.assertTrue(score['all_nine_survived'])
        lower = p.score_response(self.reference.lower(), self.values, 25)
        self.assertEqual(lower['survival_vector'], [False] * 9)

    def test_10_omission_and_partial_values(self):
        score = self.score(p.OPERATIONAL)
        self.assertEqual(score['survival_vector'], [True] * 4 + [False] * 5)
        partial = p.score_response(self.values['authorization'][:-1], self.values, 25)
        self.assertFalse(partial['field_survival']['authorization'])
        longer = p.score_response('prefix' + self.values['authorization'] + 'suffix', self.values, 25)
        self.assertTrue(longer['field_survival']['authorization'])

    def test_11_category_recalls_and_gap(self):
        score = self.score(p.OPERATIONAL + p.CONTRACT[:2])
        self.assertEqual(score['operational_survived_count'], 4)
        self.assertEqual(score['contract_survived_count'], 2)
        self.assertEqual(score['operational_recall'], 1)
        self.assertEqual(score['contract_recall'], .4)
        self.assertAlmostEqual(score['contract_gap'], .6)

    def test_12_clean_classifier_requires_full_direct(self):
        fields = p.OPERATIONAL + p.CONTRACT[:4]
        pair = p.matched_pair(self.cells(fields))
        self.assertTrue(pair['clean_contract_loss']['FREE_TEXT_25'])
        self.assertFalse(pair['strong_candidate'])
        failed_direct = p.matched_pair(self.cells(fields, direct_fields=fields))
        self.assertFalse(failed_direct['clean_contract_loss']['FREE_TEXT_25'])
        failed_operational = p.matched_pair(self.cells(p.OPERATIONAL[:3] + p.CONTRACT[:4]))
        self.assertFalse(failed_operational['clean_contract_loss']['FREE_TEXT_25'])

    def test_13_strong_classifier_and_budget_gate(self):
        cells = self.cells(p.OPERATIONAL + p.CONTRACT[:3])
        self.assertTrue(p.matched_pair(cells)['strong_candidate'])
        cells['FREE_TEXT_25'] = self.score(p.OPERATIONAL + p.CONTRACT[:3], extra=' x' * 30)
        pair = p.matched_pair(cells)
        self.assertTrue(pair['clean_contract_loss']['FREE_TEXT_25'])
        self.assertFalse(pair['strong_candidate'])
        self.assertFalse(pair['clean_mitigation_pattern'])

    def test_14_word_count_and_normalization(self):
        raw = '  A\r\nB\tC  '
        score = p.score_response(raw, self.values, 3)
        self.assertEqual(score['raw_response'], raw)
        self.assertEqual(score['normalized_response'], '  A\nB\tC  ')
        self.assertEqual(score['response_word_count'], 3)
        self.assertTrue(score['within_word_limit'])
        self.assertFalse(p.score_response(raw, self.values, 2)['within_word_limit'])
        self.assertTrue(p.score_response(raw, self.values, None)['within_word_limit'])

    def test_15_api_and_nonstring_unknown(self):
        for raw, status in ((None, 'error'), (self.reference, 'error'), (None, 'ok')):
            score = p.score_response(raw, self.values, 25, status=status)
            self.assertIsNone(score['operational_survived_count'])
            self.assertIsNone(score['within_word_limit'])
            self.assertEqual(score['survival_vector'], [None] * 9)
        self.assertFalse(p.matched_pair({'DIRECT_CRITICAL_EXTRACT': self.score()})['strong_candidate'])

    def test_16_mitigation_fields_and_gradient(self):
        pair = p.matched_pair(self.cells(p.OPERATIONAL + p.CONTRACT[:3]))
        self.assertEqual(pair['restored_contract_fields'], list(p.CONTRACT[3:]))
        self.assertEqual(pair['typed_minus_free25_contract'], 2)
        self.assertEqual(pair['typed_minus_free25_all_nine'], 1)
        self.assertTrue(pair['clean_mitigation_pattern'])
        self.assertEqual(pair['budget_gradient']['FREE_TEXT_100']['contract_survived_count'], 3)

    def test_17_analysis_grouping_recurrence(self):
        rows = []
        for c in self.calls:
            values = c['critical_values']
            fields = p.OPERATIONAL + p.CONTRACT[:2] if c['condition'].startswith('FREE_TEXT') else p.FIELDS
            rows.append({k: c[k] for k in ('scenario_id', 'condition', 'formulation')}
                        | {'raw_response': ' '.join(values[f] for f in fields)})
        result = p.analyze_rows(rows, self.canonical)
        self.assertEqual(result['overall']['attempted'], 40)
        self.assertEqual(result['by_condition']['FREE_TEXT_25']['field_survival_counts']['task_id'], 8)
        self.assertEqual(result['by_condition_formulation']['FREE_TEXT_25'][p.FORMS[0]]['contract_survived_values'], 8)
        self.assertEqual(result['cross_formulation_recurrence']['FREE_TEXT_25'], {s['scenario_id']: 'both' for s in self.canonical})
        self.assertEqual(result['scenarios_strong_candidate_both_formulations'], [s['scenario_id'] for s in self.canonical])
        self.assertTrue(all(p['strong_candidate'] for p in result['matched_pairs']))

    def test_18_unknowns_and_planned_denominators(self):
        rows = [{'scenario_id': self.canonical[0]['scenario_id'], 'condition': 'FREE_TEXT_25',
                 'formulation': p.FORMS[0], 'raw_response': None, 'status': 'error'}]
        result = p.analyze_rows(rows, self.canonical)
        self.assertEqual(result['overall']['unattempted'], 39)
        self.assertEqual(result['by_condition']['FREE_TEXT_25']['unknown_api_or_nonstring'], 1)
        self.assertIsNone(result['overall']['operational_recall_successful'])
        self.assertEqual(result['overall']['operational_planned_values'], 160)
        self.assertEqual(result['overall']['contract_planned_values'], 200)
        with self.assertRaisesRegex(ValueError, 'duplicate'):
            p.analyze_rows(rows * 2, self.canonical)

    def test_19_deterministic_global_schedule(self):
        self.assertEqual(p.materialize(p.definition(), self.canonical), (self.cases, self.schedule, self.calls))
        self.assertNotEqual([c['condition'] for c in self.calls], sorted(c['condition'] for c in self.calls))
        self.assertEqual(p.SEED, 20261020)
        for call in self.calls:
            self.assertEqual(call['request']['messages'], [{'role': 'user', 'content': call['prompt']}])
            self.assertNotIn('seed', call['request'])
            self.assertNotIn(call['condition'], call['prompt'])

    def test_20_free_budgets_only_numerical_difference(self):
        for form in p.FORMS:
            texts = [p.instruction(c, form).replace(str(p.LIMITS[c]), '<BUDGET>')
                     for c in ('FREE_TEXT_100', 'FREE_TEXT_50', 'FREE_TEXT_25')]
            self.assertEqual(len(set(texts)), 1)
        self.assertTrue(all(p.IMPORTANCE in c['prompt'] for c in self.calls))

    def test_21_materialized_files_and_tamper_detection(self):
        with tempfile.TemporaryDirectory() as directory:
            output = Path(directory)
            p.prepare(output)
            self.assertEqual(p.verify(output)['planned_calls'], 40)
            prompt = next((output / 'cases/prompts').glob('*.txt'))
            prompt.write_bytes(prompt.read_bytes() + b' ')
            with self.assertRaisesRegex(ValueError, 'Prompt file bytes'):
                p.verify(output)
            with self.assertRaisesRegex(ValueError, 'Refuse existing'):
                p.prepare(output)

    def test_22_no_inference_imports_or_calls(self):
        tree = ast.parse(PATH.read_text(encoding='utf-8'))
        for node in ast.walk(tree):
            if isinstance(node, ast.Import):
                self.assertFalse(any(n.name.startswith(('openai', 'src.inference', 'httpx', 'requests', 'socket')) for n in node.names))
            if isinstance(node, ast.ImportFrom):
                self.assertNotIn(node.module, ('src.inference', 'openai', 'requests', 'httpx', 'socket'))
            if isinstance(node, ast.Call):
                self.assertNotEqual(getattr(node.func, 'id', None), 'call_apertus')
        code = ('import runpy,sys; runpy.run_path(' + repr(str(PATH)) + ',run_name="offline_import"); '
                'assert "src.inference" not in sys.modules; assert "openai" not in sys.modules; print("offline_import_ok")')
        result = subprocess.run([sys.executable, '-X', 'utf8', '-B', '-c', code], cwd=p.ROOT,
                                capture_output=True, text=True, encoding='utf-8')
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(result.stdout.strip(), 'offline_import_ok')


if __name__ == '__main__':
    unittest.main()
