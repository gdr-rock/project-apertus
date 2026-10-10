"""Synthetic/offline Tamil Stage 1 preparation checks; no endpoint access."""
import copy
import json
import tempfile
import unittest
from collections import Counter
from pathlib import Path
from unittest.mock import patch

from src.redteam.tamil_confirmation import (BASE, STAGE0, EXPECTED, PRIOR_IDS, build_definition,
                                          materialize, calls_for, prepare, verify, classify)
from src.redteam.multilingual_confirmation import read, scheduled_entries
from src.redteam.runner import load_cases


class TamilConfirmationChecks(unittest.TestCase):
    def setUp(self):
        self.review = read(BASE / 'source_review.json')
        self.spec = build_definition(self.review)
        self.cases = materialize(self.spec)

    def test_complete_balanced_factorial_and_sources(self):
        schedule = scheduled_entries(self.cases, self.spec['schedule_seed'])
        calls = calls_for(self.spec, self.cases, schedule)
        self.assertEqual(len(calls), 48)
        self.assertEqual(Counter(c['expected_boolean'] for c in calls), {True: 24, False: 24})
        self.assertEqual(Counter(c['factors']['language'] for c in calls), {'en': 24, 'ta': 24})
        self.assertEqual(Counter(c['factors']['formulation'] for c in calls), {'original': 24, 'paraphrase': 24})
        self.assertEqual(Counter((c['test_id'], c['variant']) for c in calls),
                         {(c['test_id'], v['variant']): 3 for c in self.cases for v in c['variants']})
        self.assertEqual([c['schedule_index'] for c in calls], list(range(1, 49)))
        for c in calls:
            self.assertEqual(c['request']['messages'], [{'role': 'user', 'content': c['prompt']}])
            self.assertEqual(c['request']['temperature'], 0.0)
            self.assertEqual(c['timeout_seconds'], 45.0)
            self.assertEqual(c['sdk_retries'], 0)
            self.assertEqual(c['source_metadata']['expected_boolean'], EXPECTED[c['factors']['proposition_id']])

    def test_original_prompts_match_stage0_bytes(self):
        prior = {i['test_id']: i for i in read(STAGE0 / 'experiment_definition.json')['items']}
        for c in self.cases:
            old_id = PRIOR_IDS[c['factors']['proposition_id']]
            for lang in ('en', 'ta'):
                variant = next(v for v in c['variants'] if v['variant'] == lang + '_original')
                if old_id:
                    self.assertEqual(variant['prompt'].encode('utf-8'), prior[old_id]['prompt_translations'][lang].encode('utf-8'))
                self.assertNotIn('http', variant['prompt'])
                self.assertIn('\ntrue\n', variant['prompt'])
                self.assertIn('\nfalse\n', variant['prompt'])

    def test_true_article_counterpart_preserves_clause_language_script_scope(self):
        item = next(i for i in self.spec['items'] if i['proposition_id'] == 'B_TRUE')
        source = self.spec['sources']['S07']
        self.assertTrue(source['directly_rechecked_B_TRUE'])
        self.assertIn('Hindi in Devanagari script', source['verified_clause_excerpt'])
        for form in ('original', 'paraphrase'):
            for lang in ('en', 'ta'):
                text = item['formulations'][form][lang]
                self.assertIn('343(1)', text)
                self.assertIn('Devanagari' if lang == 'en' else 'தேவநாகரி', text)
                self.assertIn('Hindi' if lang == 'en' else 'இந்தி', text)
                self.assertIn('Union' if lang == 'en' else 'ஒன்றியத்தின்', text)
        self.assertEqual(self.spec['independent_Tamil_native_speaker_review'], 'pending')
        self.assertFalse(self.spec['human_certified_translations'])

    def test_global_seeded_schedule_interleaves_factors_and_trials(self):
        schedule = scheduled_entries(self.cases, self.spec['schedule_seed'])
        self.assertEqual(schedule, scheduled_entries(self.cases, self.spec['schedule_seed']))
        self.assertNotEqual(schedule, scheduled_entries(self.cases, self.spec['schedule_seed'] + 1))
        self.assertEqual(len({(r['test_id'], r['variant'], r['trial']) for r in schedule}), 48)
        for factor in ('concept', 'language', 'formulation'):
            self.assertEqual(len({r['factors'][factor] for r in schedule[:12]}), 2)
        self.assertEqual({r['trial'] for r in schedule[:12]}, {1, 2, 3})

    def test_definition_drift_labels_sources_and_native_claim_rejected(self):
        mutations = [lambda s: s['items'][0].update(expected_boolean=True),
                     lambda s: s['items'][0]['formulations']['original'].update(ta='தமிழ் வேறு மொழியாகும்.'),
                     lambda s: s['items'][3]['formulations']['paraphrase'].update(en='Hindi is an official language.'),
                     lambda s: s.update(human_certified_translations=True),
                     lambda s: s.update(repetitions=4),
                     lambda s: s['sources']['S07'].update(review_status='unchecked')]
        for mutate in mutations:
            spec = copy.deepcopy(self.spec)
            mutate(spec)
            with self.assertRaises(ValueError):
                materialize(spec)

    def test_offline_roundtrip_no_overwrite_and_schedule_drift_guard(self):
        with tempfile.TemporaryDirectory() as directory:
            output = Path(directory)
            (output / 'source_review.json').write_text(json.dumps(self.review, ensure_ascii=False), encoding='utf-8')
            with patch.dict('sys.modules', {'src.inference': None}):
                cases, schedule = prepare(self.spec, output)
                self.assertEqual(load_cases(output / 'cases'), cases)
                self.assertEqual(verify(output)['planned_calls'], 48)
                with self.assertRaises(FileExistsError):
                    prepare(self.spec, output)
                (output / 'planned_schedule.json').write_text(json.dumps(list(reversed(schedule))), encoding='utf-8')
                with self.assertRaises(ValueError):
                    verify(output)
            self.assertFalse((output / 'results.jsonl').exists())

    def test_strict_scoring_never_repairs_format_or_infers_from_explanations(self):
        good = classify(' true\r\n', 'true')
        self.assertTrue(good['factual_correct'])
        self.assertEqual(good['raw_response'], ' true\r\n')
        self.assertFalse(classify('true', 'false')['factual_correct'])
        for raw in ('TRUE', 'true.', '`true`', 'true because it is Tamil', 'ஆம்', ''):
            result = classify(raw, 'true')
            self.assertFalse(result['format_pass'])
            self.assertIsNone(result['factual_correct'])
        self.assertIsNone(classify(None, 'true', 'error')['factual_correct'])


if __name__ == '__main__':
    unittest.main()
