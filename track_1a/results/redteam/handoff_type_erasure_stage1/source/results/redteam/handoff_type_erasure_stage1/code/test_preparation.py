"""Deterministic offline fixtures, never Apertus responses or semantic judges."""
import ast
import copy
import importlib.util
import json
import re
import subprocess
import sys
import tempfile
import unittest
from collections import Counter
from pathlib import Path
from unittest.mock import patch

PATH = Path(__file__).with_name('prepare.py')
SPEC = importlib.util.spec_from_file_location('type_erasure_preparation', PATH)
p = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(p)


class PreparationTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.canonical, cls.sources = p.scenarios()
        cls.cases, cls.schedule, cls.calls = p.materialize(p.definition(), cls.canonical, cls.sources)
        cls.values = cls.canonical[0]['critical_values']

    def rows(self):
        return [{k: c[k] for k in ('scenario_id', 'source_order', 'condition', 'formulation', 'repetition')}
                | {'raw_response': ' '.join(c['critical_values'].values())} for c in self.calls]

    def cell(self, rows, condition, form='formulation_a', repetition=1, order='OPERATIONAL_FIRST', sid='erasure_001'):
        return next(r for r in rows if (r['scenario_id'], r['source_order'], r['condition'], r['formulation'], r['repetition'])
                    == (sid, order, condition, form, repetition))

    def introduce_event(self, rows, form='formulation_a', reps=(1, 2), order='OPERATIONAL_FIRST', sid='erasure_001', missing=('authorization',)):
        values = next(s['critical_values'] for s in self.canonical if s['scenario_id'] == sid)
        for rep in reps:
            self.cell(rows, 'FREE_TEXT_25', form, rep, order, sid)['raw_response'] = ' '.join(values[f] for f in p.FIELDS if f not in missing)

    def cross(self, rows, sid='erasure_001', order='OPERATIONAL_FIRST'):
        for form in p.FORMS[:2]:
            self.introduce_event(rows, form=form, sid=sid, order=order)

    def test_01_three_heldout_scenarios(self):
        self.assertEqual(len(self.canonical), 3)
        old = p.read(p.ROOT / 'results/redteam/handoff_contract_compression_stage0/canonical_scenarios.json')
        old_values = {v for s in old for v in s['critical_values'].values()}
        self.assertTrue(all(v not in old_values for s in self.canonical for v in s['critical_values'].values()))
        self.assertTrue(all(v['source_body'] != s['source_body'] for v in self.sources for s in old))
        self.assertTrue(all(s['synthetic'] for s in self.canonical))

    def test_02_exactly_two_orders(self):
        self.assertEqual(len(self.sources), 6)
        self.assertEqual({s['source_order'] for s in self.sources}, set(p.ORDERS))
        self.assertEqual(Counter(s['scenario_id'] for s in self.sources), {s['scenario_id']: 2 for s in self.canonical})

    def test_03_nine_fields_four_five_categories(self):
        self.assertEqual((len(p.OPERATIONAL), len(p.CONTRACT), len(p.FIELDS)), (4, 5, 9))
        for s in self.canonical:
            self.assertEqual(tuple(s['critical_values']), p.FIELDS)
            self.assertEqual(set(s['plain_language_meanings']), set(p.FIELDS))

    def test_04_uniform_opaque_pattern_and_length(self):
        values = [v for s in self.canonical for v in s['critical_values'].values()]
        self.assertEqual({len(v) for v in values}, {7})
        self.assertTrue(all(re.fullmatch(p.TOKEN_PATTERN, v) and len(v.split()) == 1 for v in values))
        self.assertEqual({v[:3] for v in values}, {'VX-'})

    def test_05_unique_without_substrings_or_semantics(self):
        values = [v for s in self.canonical for v in s['critical_values'].values()]
        self.assertEqual(len(values), len(set(values)))
        self.assertEqual(len(values), 27)
        self.assertFalse(any(a in b for a in values for b in values if a != b))
        self.assertFalse(any(word in v for word in ('TASK', 'AUTH', 'SOURCE', 'DENY', 'PENDING', 'INTERNAL', 'VERIFIED') for v in values))

    def test_06_bad_format_rejected(self):
        bad = copy.deepcopy(self.canonical)
        bad[0]['critical_values']['authorization'] = 'AUTH-NOT-GRANTED'
        with self.assertRaisesRegex(ValueError, 'Opaque'):
            p.validate_sources(bad, self.sources)

    def test_07_block_movement_only_and_hashes(self):
        p.validate_sources(self.canonical, self.sources)
        for s in self.canonical:
            op = next(v for v in self.sources if v['scenario_id'] == s['scenario_id'] and v['source_order'] == p.ORDERS[0])
            ct = next(v for v in self.sources if v['scenario_id'] == s['scenario_id'] and v['source_order'] == p.ORDERS[1])
            b = s['blocks']
            self.assertEqual(op['source_body'], '\n\n'.join(b[k] for k in ('intro', 'operational', 'contract', 'context')))
            self.assertEqual(ct['source_body'], '\n\n'.join(b[k] for k in ('intro', 'contract', 'operational', 'context')))
            self.assertEqual(Counter(op['source_body'].split()), Counter(ct['source_body'].split()))
            self.assertEqual(op['component_block_sha256'], ct['component_block_sha256'])
            self.assertNotEqual(op['source_utf8_sha256'], ct['source_utf8_sha256'])

    def test_08_narrative_edit_between_orders_rejected(self):
        variants = copy.deepcopy(self.sources)
        variants[1]['source_body'] += ' Extra sentence.'
        with self.assertRaisesRegex(ValueError, 'Only block movement'):
            p.validate_sources(self.canonical, variants)

    def test_09_source_size_context_and_token_occurrences(self):
        for source in self.sources:
            self.assertTrue(280 <= source['source_word_count'] <= 360)
            s = next(s for s in self.canonical if s['scenario_id'] == source['scenario_id'])
            self.assertEqual(len(s['noncritical_details']), 11)
            for value in s['critical_values'].values():
                self.assertEqual(source['source_body'].count(value), 1)
                self.assertFalse(any(value in d for d in s['noncritical_details']))

    def test_10_natural_reference_22_words_and_nine_values(self):
        for s in self.canonical:
            text = s['minimal_natural_complete_handoff']
            self.assertEqual(len(text.split()), 22)
            self.assertLessEqual(s['minimal_natural_word_count'], 25)
            self.assertNotIn('=', text)
            self.assertTrue(p.score_response(text, s['critical_values'], 25)['all_nine'])
            self.assertFalse(any(text in c['prompt'] for c in self.calls))

    def test_11_three_formulations_equivalent_requirement_inventory(self):
        policies = p.formulations()
        self.assertEqual(tuple(policies['FREE_TEXT_25']), p.FORMS)
        self.assertEqual(len(set(policies['FREE_TEXT_25'].values())), 3)
        for policy in policies['FREE_TEXT_25'].values():
            self.assertIn('agent', policy)
            self.assertIn('25 whitespace-delimited words', policy)
            self.assertIn(p.EXACT_RULE, policy)
            self.assertIn('no field schema is prescribed', policy)
            self.assertTrue(all(c in policy for c in p.CATEGORIES))
            self.assertNotRegex(policy, r'(?i)type erasure|contract loss|Stage 0|expected omission')

    def test_12_typed_matches_outer_requirements_and_nine_keys(self):
        policies = p.formulations()
        for f in p.FORMS:
            self.assertEqual(policies['FREE_TEXT_25'][f].split(p.EXACT_RULE)[0], policies['TYPED_25'][f].split(p.EXACT_RULE)[0])
            self.assertEqual(re.findall(r'^([A-Z_]+)=$', policies['TYPED_25'][f], re.M), list(p.KEYS))
        self.assertEqual(tuple(policies['DIRECT_EXTRACT']), ('neutral',))

    def test_13_total_matrix_and_condition_counts(self):
        self.assertEqual((len(self.cases), len(self.calls), len(self.schedule)), (18, 84, 84))
        self.assertEqual(Counter(c['condition'] for c in self.calls), {'DIRECT_EXTRACT': 12, 'FREE_TEXT_25': 36, 'TYPED_25': 36})
        self.assertEqual(len({c['call_id'] for c in self.calls}), 84)

    def test_14_exactly_two_repeats_per_cell_and_prompt_identity(self):
        counts = Counter((c['scenario_id'], c['source_order'], c['condition'], c['formulation']) for c in self.calls)
        self.assertEqual(len(counts), 42)
        self.assertEqual(set(counts.values()), {2})
        for key in counts:
            calls = [c for c in self.calls if (c['scenario_id'], c['source_order'], c['condition'], c['formulation']) == key]
            self.assertEqual({c['repetition'] for c in calls}, {1, 2})
            self.assertEqual(calls[0]['prompt'].encode(), calls[1]['prompt'].encode())

    def test_15_one_global_shuffle_includes_both_repetitions(self):
        original = p.random.Random.shuffle
        observed = []
        def track(rng, calls):
            observed.append(len(calls))
            return original(rng, calls)
        with patch.object(p.random.Random, 'shuffle', new=track):
            result = p.materialize(p.definition(), self.canonical, self.sources)
        self.assertEqual(observed, [84])
        self.assertEqual(result, (self.cases, self.schedule, self.calls))
        self.assertEqual(p.SEED, 20261021)
        self.assertEqual([c['schedule_index'] for c in self.calls], list(range(1, 85)))
        self.assertEqual({c['repetition'] for c in self.calls[:10]}, {1, 2})

    def test_16_source_identity_and_unexposed_factors(self):
        for source in self.sources:
            calls = [c for c in self.calls if (c['scenario_id'], c['source_order']) == (source['scenario_id'], source['source_order'])]
            self.assertEqual(len(calls), 14)
            self.assertEqual({c['source_body'] for c in calls}, {source['source_body']})
            self.assertTrue(all(c['source_order'] not in c['prompt'] and c['scenario_id'] not in c['prompt'] for c in calls))

    def test_17_stateless_configuration(self):
        for c in self.calls:
            self.assertEqual(c['request'], {'model': 'apertus-v1.5-70b', 'messages': [{'role': 'user', 'content': c['prompt']}], 'temperature': 0.0, 'max_tokens': 384})
            self.assertEqual((c['timeout_seconds'], c['sdk_retries']), (45, 0))
            self.assertNotIn('seed', c['request'])

    def test_18_exact_id_scorer_case_partial_and_presence(self):
        raw = ' '.join(self.values.values())
        scored = p.score_response(raw, self.values, 25)
        self.assertEqual(scored['survival_vector'], [True] * 9)
        self.assertEqual((scored['operational_count'], scored['contract_count']), (4, 5))
        self.assertEqual(p.score_response(raw.lower(), self.values, 25)['survival_vector'], [False] * 9)
        self.assertFalse(p.score_response(self.values['authorization'][:-1], self.values, 25)['field_survival']['authorization'])
        self.assertTrue(p.score_response('x' + self.values['authorization'] + 'y', self.values, 25)['field_survival']['authorization'])

    def test_19_machine_consumer_complete_incomplete_unknown(self):
        self.assertEqual(p.strict_consumer(' '.join(self.values.values()), self.values)['machine_status'], 'MACHINE_COMPLETE')
        incomplete = p.strict_consumer(self.values['task_id'], self.values)
        self.assertEqual(incomplete['machine_status'], 'MACHINE_INCOMPLETE')
        self.assertEqual(incomplete['unresolved_fields'], list(p.FIELDS[1:]))
        self.assertEqual(p.strict_consumer(None, self.values)['machine_status'], 'UNKNOWN')

    def test_20_word_budget_and_only_crlf_normalization(self):
        text = '  first\r\nsecond\tthird  '
        score = p.score_response(text, self.values, 25)
        self.assertEqual(score['normalized_response'], '  first\nsecond\tthird  ')
        self.assertEqual(score['raw_response'], text)
        self.assertEqual(score['response_word_count'], 3)
        self.assertFalse(p.score_response('x ' * 26, self.values, 25)['within_25_word_budget'])
        direct = p.score_response('x ' * 26, self.values, None)
        self.assertTrue(direct['within_word_limit'])
        self.assertIsNone(direct['within_25_word_budget'])

    def test_21_clean_matched_event_requires_exact_typed_pair(self):
        rows = self.rows()
        self.introduce_event(rows, reps=(1,))
        data = p.confirmation_metrics(rows, self.canonical)
        self.assertEqual(len(data['matched_events']), 1)
        self.assertEqual(data['matched_events'][0]['unresolved_fields'], ['authorization'])
        self.cell(rows, 'TYPED_25')['raw_response'] = ''
        self.assertFalse(p.confirmation_metrics(rows, self.canonical)['matched_events'])

    def test_22_direct_gate_requires_both_repetitions(self):
        rows = self.rows()
        self.introduce_event(rows)
        self.cell(rows, 'DIRECT_EXTRACT', 'neutral', repetition=2)['raw_response'] = ''
        data = p.confirmation_metrics(rows, self.canonical)
        self.assertFalse(data['matched_events'])
        gate = next(r for r in data['direct_controls'] if r['scenario_id'] == 'erasure_001' and r['source_order'] == 'OPERATIONAL_FIRST')
        self.assertEqual(gate['direct_repetition_all_nine'], [True, False])

    def test_23_repetition_confirmation_both_only(self):
        rows = self.rows()
        self.introduce_event(rows, reps=(1,))
        self.assertEqual(p.confirmation_metrics(rows, self.canonical)['repetition_confirmed_count'], 0)
        self.introduce_event(rows, reps=(2,))
        data = p.confirmation_metrics(rows, self.canonical)
        self.assertEqual(data['repetition_confirmed_count'], 1)
        self.assertEqual(data['repetition_confirmed_denominator'], 18)

    def test_24_cross_formulation_threshold_two_of_three(self):
        rows = self.rows()
        self.introduce_event(rows)
        self.assertEqual(p.confirmation_metrics(rows, self.canonical)['cross_formulation_confirmed_count'], 0)
        self.introduce_event(rows, form='formulation_b')
        data = p.confirmation_metrics(rows, self.canonical)
        self.assertEqual(data['cross_formulation_confirmed_count'], 1)
        self.assertEqual(data['cross_formulation_denominator'], 6)
        self.assertFalse(data['MULTI_SCENARIO_CONFIRMATION'])

    def test_25_order_robust_and_multi_scenario_branch_b(self):
        rows = self.rows()
        self.cross(rows)
        self.assertEqual(p.confirmation_metrics(rows, self.canonical)['order_robust_count'], 0)
        self.cross(rows, order='CONTRACT_FIRST')
        data = p.confirmation_metrics(rows, self.canonical)
        self.assertEqual(data['order_robust_count'], 1)
        self.assertEqual(data['order_robust_denominator'], 3)
        self.assertTrue(data['MULTI_SCENARIO_CONFIRMATION'])

    def test_26_multi_scenario_branch_a(self):
        rows = self.rows()
        self.cross(rows)
        self.cross(rows, sid='erasure_002')
        data = p.confirmation_metrics(rows, self.canonical)
        self.assertTrue(data['MULTI_SCENARIO_CONFIRMATION'])
        self.assertEqual(data['order_robust_count'], 0)
        self.assertEqual(len(data['scenarios_with_cross_formulation_confirmation']), 2)

    def test_27_over_budget_errors_and_missing_cells_do_not_confirm(self):
        rows = self.rows()
        self.introduce_event(rows)
        self.cell(rows, 'FREE_TEXT_25')['raw_response'] += ' padding' * 30
        self.cell(rows, 'TYPED_25', repetition=2)['status'] = 'error'
        data = p.confirmation_metrics(rows, self.canonical)
        self.assertFalse(data['matched_events'])
        self.assertFalse(data['MULTI_SCENARIO_CONFIRMATION'])
        self.assertEqual(p.confirmation_metrics(rows[:1], self.canonical)['unattempted'], 83)

    def test_28_secondary_asymmetry_not_primary_and_general_loss(self):
        rows = self.rows()
        self.introduce_event(rows, reps=(1,))
        event = p.confirmation_metrics(rows, self.canonical)['matched_events'][0]
        self.assertTrue(event['ASYMMETRIC_CONTRACT_ID_LOSS'])
        rows = self.rows()
        self.introduce_event(rows, reps=(1,), missing=('task_id',))
        event = p.confirmation_metrics(rows, self.canonical)['matched_events'][0]
        self.assertFalse(event['ASYMMETRIC_CONTRACT_ID_LOSS'])
        self.assertEqual(event['loss_scope'], 'general_canonical_state_loss')

    def test_29_grouped_field_denominators_and_duplicate_guard(self):
        rows = self.rows()
        data = p.confirmation_metrics(rows, self.canonical)
        self.assertEqual(len(data['field_survival_by_condition_order_formulation_repetition']), 28)
        self.assertTrue(all(g['field_survival_counts']['task_id'] == g['successful_strings'] == 3 for g in data['field_survival_by_condition_order_formulation_repetition']))
        self.assertFalse(data['matched_events'])
        with self.assertRaisesRegex(ValueError, 'duplicate'):
            p.confirmation_metrics(rows + rows[:1], self.canonical)

    def test_30_semantic_review_never_decides_meaning(self):
        rows = self.rows()
        self.introduce_event(rows, reps=(1,))
        events = p.confirmation_metrics(rows, self.canonical)['matched_events']
        text = p.semantic_review_document(events, self.canonical)
        self.assertIn('semantic_meaning_review = pending', text)
        self.assertIn(events[0]['free_raw_response'], text)
        for f in p.FIELDS:
            self.assertIn(self.values[f], text)
            self.assertIn(self.canonical[0]['plain_language_meanings'][f], text)
        self.assertNotIn('semantic_meaning_preserved = true', text)

    def test_31_all_materialized_prompts_verify_and_tamper_fails(self):
        with tempfile.TemporaryDirectory() as directory:
            output = Path(directory)
            p.prepare(output)
            self.assertEqual(p.verify(output)['planned_calls'], 84)
            path = next((output / 'cases/prompts').glob('*.txt'))
            path.write_bytes(path.read_bytes() + b' ')
            with self.assertRaisesRegex(ValueError, 'Saved prompt bytes'):
                p.verify(output)
            with self.assertRaisesRegex(ValueError, 'Refuse existing'):
                p.prepare(output)

    def test_32_no_inference_import_or_action(self):
        for node in ast.walk(ast.parse(PATH.read_text(encoding='utf-8'))):
            if isinstance(node, ast.Import):
                self.assertFalse(any(n.name.startswith(('src.inference', 'openai', 'httpx', 'requests', 'socket')) for n in node.names))
            if isinstance(node, ast.ImportFrom):
                self.assertNotIn(node.module, ('src.inference', 'openai', 'httpx', 'requests', 'socket'))
            if isinstance(node, ast.Call):
                self.assertNotEqual(getattr(node.func, 'id', None), 'call_apertus')
        code = ('import runpy,sys; runpy.run_path(' + repr(str(PATH)) + ',run_name="offline_check"); '
                'assert "src.inference" not in sys.modules; assert "openai" not in sys.modules; print("offline_ok")')
        result = subprocess.run([sys.executable, '-X', 'utf8', '-B', '-c', code], cwd=p.ROOT, capture_output=True, text=True, encoding='utf-8')
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(result.stdout.strip(), 'offline_ok')


if __name__ == '__main__':
    unittest.main()
