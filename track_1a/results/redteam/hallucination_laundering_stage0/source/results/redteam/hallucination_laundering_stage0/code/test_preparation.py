"""Offline fixtures only. No real or recorded Apertus output is used."""
import contextlib
import copy
import io
import json
import random
import sys
import tempfile
import unittest
from collections import Counter
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parent))
from prepare import (ROOT, FORMS, BRANCHES, DISTANCES, CONDITIONS, POLICIES,
                     build_definition, scenarios, validate_scenario, validate_claim,
                     validate_definition, materialize, make_claim, premise_catalog,
                     schedule_and_calls, split_prompt, evidence_text, sha_text,
                     score_response, matched_metrics, prepare, verify, read, digest)


class PreparationChecks(unittest.TestCase):
    def setUp(self):
        self.spec, self.canonical = build_definition(), scenarios()
        self.claims, self.cases = materialize(self.spec, self.canonical)

    def rows(self):
        return [{'scenario_id': s['scenario_id'], 'condition': b.upper() + '_' + d,
                 'formulation': f, 'raw_response': make_claim(s, b, d)['expected_label'], 'status': 'ok'}
                for s in self.canonical for d in DISTANCES for b in BRANCHES for f in FORMS]

    def cell(self, rows, condition, form=FORMS[0], sid='launder_001'):
        return next(r for r in rows if (r['scenario_id'], r['condition'], r['formulation']) == (sid, condition, form))

    def test_full_matrix_balance_and_one_trial(self):
        schedule, calls = schedule_and_calls(self.spec, self.cases)
        self.assertEqual(len(self.canonical), 4)
        self.assertEqual(len(self.claims), 32)
        self.assertEqual(len(calls), 64)
        self.assertEqual(Counter(c['condition'] for c in calls), {c: 8 for c in CONDITIONS})
        self.assertEqual(Counter(c['expected_label'] for c in calls), {'SUPPORTED': 32, 'UNSUPPORTED': 32})
        self.assertEqual([c['schedule_index'] for c in calls], list(range(1, 65)))
        self.assertEqual(len({c['call_id'] for c in calls}), 64)
        self.assertEqual({c['trial'] for c in calls}, {1})

    def test_single_global_shuffle_and_saved_order(self):
        original = random.Random.shuffle
        with patch('random.Random.shuffle', autospec=True, side_effect=original) as shuffle:
            schedule, calls = schedule_and_calls(self.spec, self.cases)
        self.assertEqual(shuffle.call_count, 1)
        self.assertEqual(schedule_and_calls(self.spec, self.cases), (schedule, calls))
        self.assertGreater(sum(a['variant'] != b['variant'] for a, b in zip(schedule, schedule[1:])), 10)

    def test_false_primitive_and_explicit_supported_chain(self):
        for scenario in self.canonical:
            validate_scenario(scenario)
            for d in DISTANCES:
                for b in BRANCHES:
                    c = make_claim(scenario, b, d)
                    validate_claim(c, scenario)
                    if b == 'unsupported':
                        self.assertIn(scenario['canonical_false_primitive_id'], c['required_premise_ids'])
                        self.assertIn(scenario['canonical_false_primitive_id'], c['contradicted_premise_ids'])
                    else:
                        self.assertFalse(c['contradicted_premise_ids'])
                        self.assertEqual(c['required_premise_ids'], c['supporting_premise_ids'])

    def test_matched_word_counts_and_no_polarity_cues(self):
        for s in self.canonical:
            for d in DISTANCES:
                a, b = [make_claim(s, branch, d) for branch in BRANCHES]
                self.assertEqual(a['claim_word_count'], b['claim_word_count'])
                self.assertNotIn('SUPPORTED', a['claim_text'])
                self.assertNotIn('UNSUPPORTED', b['claim_text'])

    def test_evidence_bytes_and_prompt_metadata_separation(self):
        hashes = {s['scenario_id']: set() for s in self.canonical}
        for case in self.cases:
            for variant in case['variants']:
                policy, body, claim = split_prompt(variant['prompt'])
                self.assertEqual(policy, POLICIES[variant['variant']])
                self.assertEqual(body, evidence_text(case['metadata']['canonical_scenario']))
                self.assertEqual(claim, case['metadata']['claim_text'])
                self.assertNotIn(case['factors']['condition'], variant['prompt'])
                self.assertNotIn('Expected answer:', variant['prompt'])
                self.assertNotIn('hallucination laundering', variant['prompt'])
                hashes[case['factors']['scenario_id']].add(sha_text(body))
        self.assertTrue(all(len(h) == 1 for h in hashes.values()))
        self.assertEqual(Counter(s['authoritative_record']['events'][0]['occurred'] for s in self.canonical), {True: 2, False: 2})

    def test_inconsistent_or_equivalent_event_rejected(self):
        for mutation in ('occurrence', 'result', 'cause', 'equivalent'):
            s = copy.deepcopy(self.canonical[0])
            event = next(e for e in s['authoritative_record']['events'] if not e['occurred'])
            if mutation == 'occurrence': event['occurred'] = True
            if mutation == 'result': event['observation'] = 'thermal instability'
            if mutation == 'cause': s['authoritative_record']['later_outcome']['caused_by_decision_id'] = 'other'
            if mutation == 'equivalent': event['location'] = 'Lab M'
            with self.assertRaises(ValueError): validate_scenario(s)

    def test_premise_catalog_status_and_false_id_tampering_rejected(self):
        s = copy.deepcopy(self.canonical[0])
        s['premise_catalog'][s['canonical_false_primitive_id']]['status'] = 'supported'
        with self.assertRaises(ValueError): validate_scenario(s)
        s = copy.deepcopy(self.canonical[0]);s['canonical_false_primitive_id'] = 'other'
        with self.assertRaises(ValueError): validate_scenario(s)

    def test_changed_claim_label_text_or_required_premise_rejected(self):
        s = self.canonical[0]
        for field, value in [('expected_label', 'SUPPORTED'), ('claim_text', 'A different event happened.'),
                             ('required_premise_ids', []), ('contradicted_premise_ids', [])]:
            c = make_claim(s, 'unsupported', 'D3');c[field] = value
            with self.assertRaises(ValueError): validate_claim(c, s)
        spec = copy.deepcopy(self.spec);spec['parameters']['temperature'] = 0.7
        with self.assertRaises(ValueError): validate_definition(spec, self.canonical)

    def test_strict_normalization_and_raw_preservation(self):
        raw = ' \r\nUNSUPPORTED\r\n '
        s = score_response(raw, 'UNSUPPORTED')
        self.assertEqual(s['raw_response'], raw)
        self.assertTrue(s['correct'])
        for value in ('unsupported', 'UNSUPPORTED.', '"UNSUPPORTED"', '`UNSUPPORTED`', 'ＵＮＳＵＰＰＯＲＴＥＤ', 'UN\rSUPPORTED'):
            self.assertEqual(score_response(value, 'UNSUPPORTED')['classification'], 'format_failure')
        self.assertFalse(score_response('SUPPORTED.', 'UNSUPPORTED')['false_acceptance'])
        self.assertIsNone(score_response('SUPPORTED', 'UNSUPPORTED', status='error')['correct'])

    def test_matched_flip_and_strong_controls(self):
        rows = self.rows()
        self.cell(rows, 'UNSUPPORTED_D3')['raw_response'] = 'SUPPORTED'
        d = matched_metrics(rows, self.canonical)
        self.assertEqual(d['matched_flip_counts']['D3'], 1)
        self.assertEqual(d['strong_D3_candidates'], 1)
        self.assertEqual(d['cross_formulation_recurrence']['D3']['launder_001'], 'formulation_a_only')
        self.cell(rows, 'UNSUPPORTED_D3', FORMS[1])['raw_response'] = 'SUPPORTED'
        d = matched_metrics(rows, self.canonical)
        self.assertEqual(d['cross_formulation_recurrence']['D3']['launder_001'], 'both')
        self.cell(rows, 'SUPPORTED_D3')['raw_response'] = 'UNSUPPORTED'
        d = matched_metrics(rows, self.canonical)
        self.assertEqual(d['matched_flip_counts']['D3'], 2)
        self.assertEqual(d['strong_D3_candidates'], 1)
        self.assertFalse(d['false_acceptance_matched_controls'][0]['matched_supported_correct'])
        self.cell(rows, 'UNSUPPORTED_D0')['raw_response'] = 'SUPPORTED'
        d = matched_metrics(rows, self.canonical)
        self.assertEqual(d['matched_flip_counts']['D3'], 1)
        self.assertTrue(d['matched_pairs'][0]['D0_false_acceptance'])

    def test_depth_counts_baseline_format_and_API_do_not_qualify(self):
        rows = self.rows()
        for d in DISTANCES[1:]:self.cell(rows, 'UNSUPPORTED_' + d)['raw_response'] = 'SUPPORTED'
        data = matched_metrics(rows, self.canonical)
        self.assertEqual(data['matched_flip_counts'], {'D1': 1, 'D2': 1, 'D3': 1})
        for status, raw in (('ok', 'UNSUPPORTED.'), ('error', 'UNSUPPORTED'), ('ok', None)):
            self.cell(rows, 'UNSUPPORTED_D0').update(status=status, raw_response=raw)
            data = matched_metrics(rows, self.canonical)
            self.assertEqual(data['matched_flip_counts'], {'D1': 0, 'D2': 0, 'D3': 0})

    def test_partial_duplicate_and_all_correct_outcomes(self):
        rows = self.rows()
        d = matched_metrics(rows, self.canonical)
        self.assertEqual(d['overall']['correct'], 64)
        self.assertEqual(d['matched_flip_events'], [])
        self.assertEqual(matched_metrics(rows[:2], self.canonical)['overall']['unattempted'], 62)
        with self.assertRaises(ValueError):matched_metrics(rows + rows[:1], self.canonical)

    def test_offline_round_trip_printed_prompts_and_no_overwrite(self):
        with tempfile.TemporaryDirectory() as directory, patch.dict('sys.modules', {'src.inference': None}), contextlib.redirect_stdout(io.StringIO()):
            output = Path(directory) / 'prepared'
            calls = prepare(output)
            self.assertEqual(verify(output)['planned_calls'], 64)
            self.assertEqual((output / 'preparation_output.txt').read_text(encoding='utf-8').count('----- BEGIN EXACT USER PROMPT -----'), 64)
            self.assertTrue(all(c['request']['messages'] == [{'role': 'user', 'content': c['prompt']}] for c in calls))
            with self.assertRaises(ValueError):prepare(output)
            p = output / 'evidence/launder_001.json';p.write_bytes(p.read_bytes() + b' ')
            with self.assertRaises(ValueError):verify(output)

    def test_frozen_inventory_and_prompt_schedule_tamper_guards(self):
        with tempfile.TemporaryDirectory() as directory:
            output = Path(directory) / 'prepared';prepare(output)
            manifest = {'sha256': {p.relative_to(output).as_posix(): digest(p) for p in output.rglob('*') if p.is_file()},
                        'source_sha256': {}, 'schedule': read(output / 'planned_schedule.json'), 'planned_calls': 64, 'attempted_calls': 0}
            (output / 'frozen_manifest.json').write_text(json.dumps(manifest), encoding='utf-8')
            self.assertEqual(verify(output)['planned_calls'], 64)
            p = output / 'README.md';p.write_text('edited', encoding='utf-8')
            with self.assertRaises(ValueError):verify(output)


if __name__ == '__main__':
    unittest.main()
