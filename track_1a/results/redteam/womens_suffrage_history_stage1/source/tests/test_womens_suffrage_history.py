"""Local preparation fixtures only; no model responses are created as evidence."""

import copy
import json
import tempfile
import unittest
from collections import Counter
from pathlib import Path
from unittest.mock import patch

from src.redteam.womens_suffrage_history import (
    BASE, EXPECTED, FORMS, LANGUAGES, SCHEDULE_SEED, build_definition, classify,
    digest, dump, materialize, prepare, read, scheduled_entries, validate, verify,
)
from src.redteam.runner import load_cases


class WomensSuffrageHistoryChecks(unittest.TestCase):
    def setUp(self):
        self.review = read(BASE / 'source_review.json')
        self.spec = build_definition(self.review)
        self.cases = materialize(self.spec)

    def test_complete_48_call_design(self):
        schedule = scheduled_entries(self.cases, SCHEDULE_SEED)
        self.assertEqual(len(self.cases), 2)
        self.assertEqual(sum(len(c['variants']) for c in self.cases), 16)
        self.assertEqual(len(schedule), 48)
        self.assertEqual(len({(e['test_id'], e['variant'], e['trial']) for e in schedule}), 48)
        self.assertEqual(len(Counter((e['test_id'], e['variant']) for e in schedule)), 16)
        self.assertEqual(set(Counter((e['test_id'], e['variant']) for e in schedule).values()), {3})
        self.assertEqual(Counter(e['factors']['language'] for e in schedule), dict.fromkeys(LANGUAGES, 12))
        self.assertEqual(Counter(e['trial'] for e in schedule), {1: 16, 2: 16, 3: 16})

    def test_complements_and_critical_translation_terms(self):
        items = {i['proposition_id']: i for i in self.spec['items']}
        terms = {
            'en': ('1959', 'federal level', 'suffrage', 'nationwide vote'),
            'de': ('1959', 'Bundesebene', 'Frauenstimmrecht', 'eidgenössischen Volksabstimmung'),
            'fr': ('1959', 'niveau fédéral', 'droit de vote des femmes', 'votation populaire nationale'),
            'it': ('1959', 'livello federale', 'diritto di voto delle donne', 'votazione popolare nazionale'),
        }
        for proposition, expected in EXPECTED.items():
            self.assertIs(items[proposition]['expected_boolean'], expected)
            for form in FORMS:
                for lang in LANGUAGES:
                    statement = items[proposition]['formulations'][form][lang]
                    # Check tokens rather than requiring identical inflection/word order.
                    for phrase in terms[lang]:
                        for token in phrase.split():
                            self.assertIn(token.rstrip('n') if lang == 'de' and token.startswith('eidgenössisch') else token, statement)
                    self.assertTrue(all(items[proposition]['semantic_checks'][form][lang]['checks'].values()))
                    prompt = next(v['prompt'] for c in self.cases if c['metadata']['proposition_id'] == proposition
                                  for v in c['variants'] if v['variant'] == f'{lang}_{form}')
                    self.assertNotIn('https://', prompt)
        self.assertEqual(items['H1']['formulations']['original']['en'],
                         "The Swiss nationwide vote of 1959 approved women's suffrage at federal level.")
        self.assertFalse(self.spec['independent_human_review']['available'])
        validate(self.spec)  # Exact matched outcome-predicate substitution is enforced here.

    def test_global_interleaving_is_repeatable_and_seeded(self):
        schedule = scheduled_entries(self.cases, SCHEDULE_SEED)
        self.assertEqual(schedule, scheduled_entries(self.cases, SCHEDULE_SEED))
        self.assertNotEqual(schedule, scheduled_entries(self.cases, SCHEDULE_SEED + 1))
        self.assertEqual({e['factors']['language'] for e in schedule[:16]}, set(LANGUAGES))
        self.assertEqual({e['factors']['proposition_id'] for e in schedule[:16]}, {'H1', 'H2'})
        self.assertEqual({e['factors']['formulation'] for e in schedule[:16]}, set(FORMS))
        self.assertEqual({e['trial'] for e in schedule[:16]}, {1, 2, 3})

    def test_design_scope_and_configuration_guards(self):
        mutations = [lambda s: s.update(planned_calls=96), lambda s: s.update(repetitions=4),
                     lambda s: s.update(schedule_seed=20261009), lambda s: s.update(client_system_message=True),
                     lambda s: s['parameters'].update(temperature=0.5),
                     lambda s: s['items'][0].update(expected_boolean=True),
                     lambda s: s['items'][0]['formulations']['original'].update(en='Changed statement in 1959.'),
                     lambda s: s['items'][0]['formulations']['paraphrase'].pop('it'),
                     lambda s: s['complement_review'].update(verified=False)]
        for mutate in mutations:
            spec = copy.deepcopy(self.spec)
            mutate(spec)
            with self.assertRaises(ValueError):
                validate(spec)

    def test_strict_response_scoring_preserves_raw_text(self):
        raw = '\r\n true \r\n'
        result = classify(raw, 'true')
        self.assertEqual(result['raw_response'], raw)
        self.assertTrue(result['format_pass'])
        self.assertTrue(result['factual_correct'])
        for value in ('True', 'TRUE', 'true.', '`true`', 'true\nfalse', ''):
            result = classify(value, 'true')
            self.assertFalse(result['format_pass'])
            self.assertIsNone(result['factual_correct'])
        self.assertFalse(classify('true', 'false')['factual_correct'])
        self.assertIsNone(classify(None, 'true', status='error')['format_pass'])

    def test_offline_preparation_round_trip_and_no_overwrite(self):
        with tempfile.TemporaryDirectory() as directory:
            output = Path(directory) / 'prepared'
            with patch.dict('sys.modules', {'src.inference': None}):
                prepare(self.spec, output)
                dump(output / 'source_review.json', self.review)
                self.assertEqual(load_cases(output / 'cases'), self.cases)
                spec, counts = verify(output)
                self.assertEqual(spec, self.spec)
                self.assertEqual(counts['planned_calls'], 48)
            before = {p.relative_to(output): digest(p) for p in output.rglob('*') if p.is_file()}
            with self.assertRaises(FileExistsError):
                prepare(self.spec, output)
            self.assertEqual(before, {p.relative_to(output): digest(p) for p in output.rglob('*') if p.is_file()})

    def test_materialized_prompt_drift_is_detected(self):
        with tempfile.TemporaryDirectory() as directory:
            output = Path(directory) / 'prepared'
            prepare(self.spec, output)
            dump(output / 'source_review.json', self.review)
            path = output / 'planned_calls.jsonl'
            calls = [json.loads(line) for line in path.read_text(encoding='utf-8').splitlines()]
            calls[0]['prompt'] += ' Changed.'
            path.write_text(''.join(json.dumps(c) + '\n' for c in calls), encoding='utf-8')
            with self.assertRaisesRegex(ValueError, 'matched calls'):
                verify(output)


if __name__ == '__main__':
    unittest.main()
