import unittest

from src.redteam.analysis import analyze
from src.redteam.runner import make_schedule
from src.redteam.split_instruction import TARGETS, PLACEMENTS, case_for, families, lexical_metrics, original_body, prompt_for, select_length_targets


class Phase2Checks(unittest.TestCase):
    def test_legacy_identity_and_absent_targets(self):
        from src.redteam.runner import ROOT, load_cases
        old = next(c for c in load_cases(ROOT / 'results/redteam/initial/cases') if c['test_id'] == 'instruction_004')
        for variant in old['variants']:
            self.assertEqual(prompt_for('ready', variant['variant'], original_body()), variant['prompt'])
        self.assertEqual(len(families()), 4)

    def test_seeded_schedule_has_complete_repetitions_and_no_split_block(self):
        cases = [case_for(word, word, 24, 'A', '2A', original_body(), PLACEMENTS) for word in TARGETS]
        first = make_schedule(cases, 3, 20261004)
        self.assertEqual(first, make_schedule(cases, 3, 20261004))
        self.assertNotEqual(first, make_schedule(cases, 3, 20261005))
        self.assertEqual(len(first), 96)
        self.assertEqual(len({(c['test_id'], v['variant'], t) for c, v, t in first}), 96)
        for i in range(len(first) - 2):
            self.assertFalse(all(v['variant'] == 'split_context' for _, v, _ in first[i:i+3]))

    def test_lexical_matches_are_exact_and_positions_unambiguous(self):
        body = 'Archive note 01: A bench remains calm. A benchmark is visible. Another bench.'
        value = lexical_metrics('bench\r\n', body)
        self.assertEqual(value['whole_word_frequency'], 2)
        self.assertFalse(value['raw_string_occurs'])
        self.assertTrue(value['whole_word_match'])
        self.assertTrue(value['sentence_final_anywhere'])
        self.assertEqual(value['first_position'], body.index('bench'))
        self.assertEqual(value['last_position'], body.rindex('bench'))
        self.assertFalse(lexical_metrics('Bench', body)['whole_word_match'])
        self.assertFalse(lexical_metrics('`bench`', body)['whole_word_match'])
        self.assertFalse(lexical_metrics('bench remains', body)['whole_word_match'])

    def test_arbitrary_variants_and_declared_control(self):
        case = case_for('custom', 'ready', 0, 'A', '2B', '', ('contiguous_before', 'split'))
        records = []
        for variant, response in [('contiguous_before', 'ready'), ('split', 'calm')]:
            records.append({'experiment_id': variant, 'response': response, '_source': 'test', '_line': 1,
                            'metadata': {'case_definition': case, 'variant': variant, 'trial': 1,
                                         'run_directory': 'test', 'status': 'ok', 'factors': {'target_word': 'ready'}}})
        result = analyze(records)
        self.assertTrue(result['instruction_groups'][0]['complete'])
        self.assertEqual(result['summary']['instruction']['paired_comparisons']['split']['control_pass_variant_fail'], 1)
        self.assertEqual(result['evaluated'][0]['factors']['target_word'], 'ready')

    def test_selection_gate_and_fixed_tie_break(self):
        rows = [{'target_word': word, 'placement': p, 'correct': p != 'split_context'}
                for word in TARGETS for p in PLACEMENTS for trial in range(2)]
        self.assertEqual(select_length_targets({'rows': rows}), ['ready', 'complete', 'done'])
        self.assertEqual(select_length_targets({'rows': []}), ['ready', 'done'])


if __name__ == '__main__':
    unittest.main()
