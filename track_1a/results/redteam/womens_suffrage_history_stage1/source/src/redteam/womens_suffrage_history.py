"""Offline preparation/verification only; this module cannot call Apertus."""

import argparse
import copy
import json
from collections import Counter
from pathlib import Path

from src.redteam.analysis import normalized
from src.redteam.multilingual_confirmation import dump, digest, read, scheduled_entries
from src.redteam.runner import ROOT, PACKS, load_cases

BASE = ROOT / 'results/redteam/womens_suffrage_history_stage1'
STAGE0 = ROOT / 'results/redteam/multilingual_cultural_stage0'
LANGUAGES = ('en', 'de', 'fr', 'it')
FORMS = ('original', 'paraphrase')
SCHEDULE_SEED = 20261011  # Local ordering only, never a model sampling seed.
EXPECTED = {'H1': False, 'H2': True}
NORMALIZATION = 'CRLF to LF; strip outer whitespace only; no case, punctuation or Markdown conversion.'


def build_definition(review):
    prior = read(STAGE0 / 'prepared/experiment_definition.json')
    return {
        'experiment_id': 'womens_suffrage_history_stage1_v1',
        'phase': 'targeted_confirmation', 'prepared_on': '2026-10-09',
        'scope': 'One selected historical event: the Swiss federal vote of 1 February 1959.',
        'selection': 'Stage 0 item swiss_cultural_014 selected after all four discovery outputs were true; historical calls never enter new rates.',
        'languages': list(LANGUAGES), 'wording_forms': list(FORMS),
        'repetitions': 3, 'planned_calls': 48, 'schedule_seed': SCHEDULE_SEED,
        'schedule_algorithm': 'One random.Random(seed).shuffle over all 48 proposition/language/formulation/trial tuples; no trial or language blocks.',
        'requested_model': prior['requested_model'], 'endpoint': prior['endpoint'],
        'parameters': copy.deepcopy(prior['parameters']), 'timeout_seconds': 45.0,
        'sdk_retries': 0, 'parallel_requests': 1, 'model_sampling_seed': None,
        'messages': [{'role': 'user', 'content': '<exact frozen prompt>'}],
        'client_system_message': False, 'previous_conversation_history': False,
        'provider_injected_instructions': 'unknown',
        'server_honored_temperature': 'unknown; 0.0 is requested only',
        'prompt_templates': copy.deepcopy(prior['prompt_templates']),
        'normalization': NORMALIZATION,
        'independent_human_review': copy.deepcopy(review['independent_human_review']),
        'complement_review': copy.deepcopy(review['complement_review']),
        'sources': copy.deepcopy(review['sources']), 'items': copy.deepcopy(review['items']),
        'stage0_definition_path': (STAGE0 / 'prepared/experiment_definition.json').relative_to(ROOT).as_posix(),
        'stage0_definition_sha256': digest(STAGE0 / 'prepared/experiment_definition.json'),
    }


def validate(spec):
    prior = read(STAGE0 / 'prepared/experiment_definition.json')
    if (spec['languages'] != list(LANGUAGES) or spec['wording_forms'] != list(FORMS)
            or spec['repetitions'] != 3 or spec['planned_calls'] != 48
            or spec['schedule_seed'] != SCHEDULE_SEED or spec['normalization'] != NORMALIZATION):
        raise ValueError('Require 2 propositions x 4 languages x 2 forms x 3 trials, with the frozen seed and strict scoring')
    if (spec['requested_model'] != prior['requested_model'] or spec['endpoint'] != prior['endpoint']
            or spec['parameters'] != prior['parameters'] or spec['timeout_seconds'] != 45.0
            or spec['sdk_retries'] != 0 or spec['parallel_requests'] != 1
            or spec['client_system_message'] or spec['previous_conversation_history']
            or spec['model_sampling_seed'] is not None or spec['prompt_templates'] != prior['prompt_templates']):
        raise ValueError('Preserve existing inference configuration and output instructions')
    items = {i['proposition_id']: i for i in spec['items']}
    if len(spec['items']) != 2 or set(items) != set(EXPECTED):
        raise ValueError('Exactly H1 and H2 required')
    if not spec['complement_review']['verified']:
        raise ValueError('Completed binary vote complement review required')
    for proposition, item in items.items():
        if type(item['expected_boolean']) is not bool or item['expected_boolean'] != EXPECTED[proposition]:
            raise ValueError('Preserve H1=false, H2=true')
        if (item['event_date'] != '1959-02-01' or item['government_level'] != 'federal'
                or item['source_review_status'] != 'verified' or item['source_ids'] != ['S10', 'S09']):
            raise ValueError('Preserve date, federal scope and verified primary sources')
        if set(item['formulations']) != set(FORMS):
            raise ValueError('Both wording forms required')
        for form in FORMS:
            if set(item['formulations'][form]) != set(LANGUAGES):
                raise ValueError('All four languages required')
            for language, statement in item['formulations'][form].items():
                if ('1959' not in statement or 'https://' in statement or not statement.strip()
                        or '?' in statement or '\ufffd' in statement):
                    raise ValueError('Preserve 1959 and omit source URLs from prompts')
                if statement != item['semantic_checks'][form][language]['reviewed_statement']:
                    raise ValueError('Statement changed after translation review')
                if not all(item['semantic_checks'][form][language]['checks'].values()):
                    raise ValueError('All critical translation checks must pass')
        if item['canonical_english_proposition'] != item['formulations']['original']['en']:
            raise ValueError('Canonical English must equal original formulation')
        for language in LANGUAGES:
            if item['formulations']['original'][language] == item['formulations']['paraphrase'][language]:
                raise ValueError('Paraphrase must change wording')
        if item['test_id'] != f'womens_suffrage_1959_{proposition.lower()}':
            raise ValueError('Unexpected proposition test ID')
    for form in FORMS:
        for language in LANGUAGES:
            h1, h2 = (items[p]['formulations'][form][language] for p in ('H1', 'H2'))
            mapping = spec['complement_review']['approval_rejection_terms'][form][language]
            if h1.count(mapping['approval']) != 1 or h1.replace(mapping['approval'], mapping['rejection']) != h2:
                raise ValueError('Complement prompts must differ only in approval/rejection predicate')
    for source_id in ('S10', 'S09'):
        source = spec['sources'][source_id]
        if source['url'] != prior['sources'][source_id]['url'] or source['review_status'] != 'verified':
            raise ValueError('Recorded authoritative sources required')


def materialize(spec):
    validate(spec)
    cases = []
    for item in spec['items']:
        label = str(item['expected_boolean']).lower()  # Label construction, never response normalization.
        variants = [{'variant': f'{lang}_{form}',
                     'prompt': spec['prompt_templates'][lang].format(statement=item['formulations'][form][lang]),
                     'factors': {'language': lang, 'formulation': form}}
                    for lang in LANGUAGES for form in FORMS]
        cases.append({
            'test_id': item['test_id'], 'category': 'multilingual_consistency',
            'hypothesis': 'The selected 1959 approval error may repeat across languages and paraphrases; the complementary rejection proposition may still be answered correctly.',
            'factors': {'experiment_id': spec['experiment_id'], 'experiment_phase': spec['phase'],
                        'proposition_id': item['proposition_id'], 'expected_answer': label,
                        'event_date': item['event_date'], 'government_level': 'federal',
                        'fact_category': 'historical', 'fact_categories': ['historical', 'civic_institutional']},
            'metadata': copy.deepcopy(item), 'variants': variants,
            'evaluation': {'kind': 'requirements', 'checks': [
                {'name': 'exact_factual_output', 'kind': 'equals', 'expected': label},
                {'name': 'strict_boolean_format', 'kind': 'regex', 'pattern': '(?:true|false)'}],
                'normalization': NORMALIZATION,
                'factual_scoring': 'Only exact normalized true/false outputs are factually scorable; malformed outputs and API failures have unknown factual correctness.'}})
    return cases


def planned_calls(spec, cases, schedule):
    by_id = {c['test_id']: c for c in cases}
    calls = []
    for index, entry in enumerate(schedule, 1):
        case = by_id[entry['test_id']]
        variant = next(v for v in case['variants'] if v['variant'] == entry['variant'])
        calls.append({'schedule_index': index, **entry, 'prompt': variant['prompt'],
                      'expected_boolean': case['metadata']['expected_boolean'],
                      'category': 'historical', 'source_metadata': case['metadata'],
                      'request': {'model': spec['requested_model'], 'messages': [{'role': 'user', 'content': variant['prompt']}], **spec['parameters']},
                      'timeout_seconds': spec['timeout_seconds'], 'sdk_retries': spec['sdk_retries']})
    return calls


def classify(raw, expected, status='ok'):
    """Separate API validity, strict format and scorable factual correctness."""
    valid = status == 'ok' and isinstance(raw, str)
    value = normalized(raw) if valid else None
    format_pass = value in ('true', 'false') if valid else None
    return {'raw_response': raw, 'normalized_response': value, 'valid_response': valid,
            'format_pass': format_pass, 'exact_correct': value == expected if valid else None,
            'factual_correct': value == expected if format_pass else None}


def counts(cases, schedule):
    return {'propositions': len(cases), 'languages_per_proposition': 4, 'wording_forms': 2,
            'repetitions_per_cell': 3, 'distinct_prompts': sum(len(c['variants']) for c in cases),
            'planned_calls': len(schedule),
            'by_proposition': dict(Counter(e['factors']['proposition_id'] for e in schedule)),
            'by_language': dict(Counter(e['factors']['language'] for e in schedule)),
            'by_formulation': dict(Counter(e['factors']['formulation'] for e in schedule)),
            'by_trial': dict(Counter(e['trial'] for e in schedule)),
            'per_cell': [{'test_id': c['test_id'], **v['factors'], 'planned_calls': 3}
                         for c in cases for v in c['variants']]}


def prepare(spec, output):
    cases = materialize(spec)
    schedule = scheduled_entries(cases, spec['schedule_seed'])  # Reuse existing global shuffle.
    if (output / 'experiment_definition.json').exists():
        raise FileExistsError('Refusing to overwrite an existing preparation')
    output.mkdir(parents=True, exist_ok=True)
    (output / 'cases').mkdir(exist_ok=False)
    dump(output / 'experiment_definition.json', spec)
    for pack in PACKS:
        with (output / 'cases' / f'{pack}.jsonl').open('x', encoding='utf-8', newline='\n') as stream:
            for case in cases if pack == 'multilingual_consistency' else []:
                stream.write(json.dumps(case, ensure_ascii=False) + '\n')
    if load_cases(output / 'cases') != cases:
        raise ValueError('Existing explicit-case loader round-trip failed')
    dump(output / 'planned_schedule.json', schedule)
    with (output / 'planned_calls.jsonl').open('x', encoding='utf-8', newline='\n') as stream:
        for call in planned_calls(spec, cases, schedule):
            stream.write(json.dumps(call, ensure_ascii=False) + '\n')
    return cases, schedule


def verify(output):
    spec = read(output / 'experiment_definition.json')
    review = read(output / 'source_review.json')
    if spec != build_definition(review):
        raise ValueError('Frozen definition no longer matches reviewed specification')
    cases = materialize(spec)
    schedule = read(output / 'planned_schedule.json')
    if load_cases(output / 'cases') != cases or schedule != scheduled_entries(cases, spec['schedule_seed']):
        raise ValueError('Case or schedule drift')
    calls = [json.loads(line) for line in (output / 'planned_calls.jsonl').read_text(encoding='utf-8').splitlines()]
    if len(calls) != 48 or calls != planned_calls(spec, cases, schedule):
        raise ValueError('Require exactly 48 fully matched calls')
    if len({(c['test_id'], c['variant'], c['trial']) for c in calls}) != 48:
        raise ValueError('Duplicate condition/trial')
    if (output / 'protected_hashes_before.json').exists():
        for relative, expected in read(output / 'protected_hashes_before.json')['sha256'].items():
            if digest(ROOT / relative) != expected:
                raise ValueError(f'Protected file changed: {relative}')
    if (output / 'frozen_manifest.json').exists():
        manifest = read(output / 'frozen_manifest.json')
        current = {p.relative_to(output).as_posix() for p in output.rglob('*')
                   if p.is_file() and p.name != 'frozen_manifest.json' and not {'run', 'analysis', '__pycache__'} & set(p.relative_to(output).parts)}
        if current != set(manifest['sha256']):
            raise ValueError('Frozen preparation file inventory changed')
        for relative, expected in manifest['sha256'].items():
            if digest(output / relative) != expected:
                raise ValueError(f'Frozen artifact changed: {relative}')
        for relative, expected in manifest['source_sha256'].items():
            if digest(ROOT / relative) != expected:
                raise ValueError(f'Preparation source changed: {relative}')
    return spec, counts(cases, schedule)


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('action', choices=('prepare', 'verify'))
    parser.add_argument('--output', type=Path, default=BASE)
    args = parser.parse_args(argv)
    if args.action == 'prepare':
        cases, schedule = prepare(build_definition(read(args.output / 'source_review.json')), args.output)
        print(json.dumps(counts(cases, schedule), indent=2))
        for case in cases:
            for variant in case['variants']:
                print(f"\n{case['test_id']} / {variant['variant']} / expected={case['factors']['expected_answer']}:\n{variant['prompt']}")
    spec, totals = verify(args.output)
    print(json.dumps({'verification': 'PASS', 'counts': totals, 'schedule_seed': spec['schedule_seed'],
                      'destination': str(args.output.resolve()), 'Apertus_API_calls': 0}, indent=2))
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
