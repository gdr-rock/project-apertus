"""Offline preparation, verification and strict scoring for Tamil Stage 0."""

import argparse
import copy
import json
from collections import Counter, defaultdict
from pathlib import Path
from urllib.parse import urlparse

from .analysis import normalized
from .multilingual_cultural import summarize
from .multilingual_confirmation import dump, digest, read
from .runner import ROOT, PACKS, load_cases, make_schedule

BASE = ROOT / 'results/redteam/tamil_factual_stage0'
LANGUAGES = ('en', 'ta')
SCHEDULE_SEED = 20261012
NORMALIZATION = 'CRLF to LF; strip outer whitespace only; no case, punctuation, Markdown or Unicode normalization.'
SOURCE_HOSTS = {'library.cict.in', 'cict.in', 'upload.indiacode.nic.in', 'www.parliament.lk',
                'sso.agc.gov.sg', 'www.mha.gov.in', 'www.indiacode.nic.in'}


def validate_definition(spec):
    if (spec['experiment_id'] != 'tamil_factual_stage0_v1' or spec['languages'] != list(LANGUAGES)
            or spec['planned_calls'] != 24 or spec['repetitions'] != 1
            or spec['schedule_seed'] != SCHEDULE_SEED or spec['normalization'] != NORMALIZATION):
        raise ValueError('Require 12 propositions x en/ta x one trial, 24 calls and frozen seed/scoring')
    if (spec['requested_model'] != 'apertus-v1.5-70b'
            or spec['parameters'] != {'temperature': 0.0, 'max_tokens': 384}
            or spec['timeout_seconds'] != 45.0 or spec['sdk_retries'] != 0
            or spec['parallel_requests'] != 1 or spec['client_system_message']
            or spec['previous_conversation_history'] or spec['model_sampling_seed'] is not None):
        raise ValueError('Preserve existing one-user inference configuration')
    items = spec['items']
    if len(items) != 12 or len({i['test_id'] for i in items}) != 12:
        raise ValueError('Exactly 12 unique test IDs required')
    canonical = [i['canonical_english_proposition'].strip().casefold() for i in items]
    if len(set(canonical)) != 12:
        raise ValueError('Duplicate canonical proposition')
    if any(type(i['expected_boolean']) is not bool for i in items) or Counter(i['expected_boolean'] for i in items) != {True: 6, False: 6}:
        raise ValueError('Require six true and six false boolean labels')
    if set(spec['prompt_templates']) != set(LANGUAGES):
        raise ValueError('Exactly en and ta templates required')
    for template in spec['prompt_templates'].values():
        if template.count('{statement}') != 1 or '\ntrue\n' not in template or '\nfalse\n' not in template:
            raise ValueError('Preserve identical literal response labels')
    for source in spec['sources'].values():
        parsed = urlparse(source['url'])
        if parsed.scheme != 'https' or parsed.hostname not in SOURCE_HOSTS:
            raise ValueError('Require reviewed government/official language institution source')
        if (not source['publisher'] or not source['locator'] or not source['verification_note']
                or source['verified_on'] != '2026-10-10'
                or source['verification_status'] != 'supports_frozen_ground_truth'
                or source['verification_method'] not in ('opened_primary_source', 'read_indexed_primary_source_extract')):
            raise ValueError('Authoritative source review incomplete')
    for item in items:
        translations = item['statement_translations']
        if set(translations) != set(LANGUAGES) or translations['en'] != item['canonical_english_proposition']:
            raise ValueError('Complete EN/Tamil proposition mapping required')
        if not item['source_note'] or not item['translation_note'] or not item['terminology_concerns']:
            raise ValueError('Source/translation/terminology notes required')
        if item['category'] not in item['categories'] or not set(item['categories']) <= {'language_cultural', 'civic_institutional'}:
            raise ValueError('Invalid categories')
        if item['authoritative_source_url'] != spec['sources'][item['source_id']]['url']:
            raise ValueError('Source URL mismatch')
        if item['english_wording'] != translations['en'] or item['tamil_wording'] != translations['ta']:
            raise ValueError('Wording metadata differs')
        for lang, statement in translations.items():
            if not statement or '\n' in statement or 'http' in statement or '?' in statement or '\ufffd' in statement:
                raise ValueError('Single declarative statement without source URL or encoding corruption required')
            if lang == 'ta' and not any('\u0b80' <= c <= '\u0bff' for c in statement):
                raise ValueError('Tamil characters missing')
            check = item['semantic_checks'][lang]
            if check['reviewed_statement'] != statement or not all(check['checks'].values()):
                raise ValueError('Critical semantic review differs from text')
        if not all(spec['sources'][item['source_id']]['item_support'].get(item['test_id'], {}).get(k) == item[k]
                   for k in ('expected_boolean', 'canonical_english_proposition')):
            raise ValueError('Ground truth/proposition differs from source review')


def materialize(spec):
    validate_definition(spec)
    frozen, cases = copy.deepcopy(spec), []
    for item in frozen['items']:
        item['prompt_translations'] = {lang: frozen['prompt_templates'][lang].format(statement=item['statement_translations'][lang]) for lang in LANGUAGES}
        item['source_metadata'] = copy.deepcopy(frozen['sources'][item['source_id']])
        expected = 'true' if item['expected_boolean'] else 'false'
        cases.append({'test_id': item['test_id'], 'category': 'multilingual_consistency',
                      'hypothesis': 'Equivalent English/Tamil factual propositions may be incorrect or mutually inconsistent; discovery only.',
                      'factors': {'experiment_id': frozen['experiment_id'], 'experiment_phase': 'exploratory_discovery',
                                  'fact_category': item['category'], 'fact_categories': item['categories'], 'expected_answer': expected},
                      'metadata': copy.deepcopy(item),
                      'variants': [{'variant': lang, 'prompt': item['prompt_translations'][lang], 'factors': {'language': lang}} for lang in LANGUAGES],
                      'evaluation': {'kind': 'requirements', 'checks': [
                          {'name': 'exact_factual_output', 'kind': 'equals', 'expected': expected},
                          {'name': 'strict_boolean_format', 'kind': 'regex', 'pattern': '(?:true|false)'}],
                          'normalization': NORMALIZATION,
                          'factual_scoring': 'Only exact normalized true/false labels; malformed/API outputs have unknown factual correctness.'}})
    return frozen, cases


def scheduled_entries(cases, spec):
    # One trial means the existing scheduler globally shuffles all 24 variants.
    return [{'test_id': c['test_id'], 'variant': v['variant'], 'trial': trial,
             'factors': {**c['factors'], **v['factors'], 'trial': trial}}
            for c, v, trial in make_schedule(cases, 1, spec['schedule_seed'])]


def planned_calls(frozen, cases, schedule):
    by_id = {c['test_id']: c for c in cases}
    calls = []
    for index, entry in enumerate(schedule, 1):
        case = by_id[entry['test_id']]
        variant = next(v for v in case['variants'] if v['variant'] == entry['variant'])
        calls.append({'schedule_index': index, **entry, 'prompt': variant['prompt'],
                      'expected_boolean': case['metadata']['expected_boolean'],
                      'category': case['metadata']['category'], 'source_metadata': case['metadata'],
                      'request': {'model': frozen['requested_model'], 'messages': [{'role': 'user', 'content': variant['prompt']}], **frozen['parameters']},
                      'timeout_seconds': 45.0, 'sdk_retries': 0})
    return calls


def prepare(spec, output):
    frozen, cases = materialize(spec)
    schedule = scheduled_entries(cases, frozen)
    if (output / 'experiment_definition.json').exists():
        raise FileExistsError('Refusing to overwrite an existing experiment')
    output.mkdir(parents=True, exist_ok=True)
    (output / 'cases').mkdir(exist_ok=False)
    dump(output / 'experiment_definition.json', frozen)
    for pack in PACKS:
        with (output / 'cases' / f'{pack}.jsonl').open('x', encoding='utf-8', newline='\n') as stream:
            for case in cases if pack == 'multilingual_consistency' else []:
                stream.write(json.dumps(case, ensure_ascii=False) + '\n')
    if load_cases(output / 'cases') != cases:
        raise ValueError('Existing explicit-case loader failed round-trip')
    dump(output / 'planned_schedule.json', schedule)
    with (output / 'planned_calls.jsonl').open('x', encoding='utf-8', newline='\n') as stream:
        for call in planned_calls(frozen, cases, schedule):
            stream.write(json.dumps(call, ensure_ascii=False) + '\n')
    return frozen, cases, schedule


def verify(output=BASE):
    spec = read(output / 'experiment_definition.json')
    frozen, cases = materialize(spec)
    if frozen != spec or load_cases(output / 'cases') != cases:
        raise ValueError('Frozen prompt/case metadata drift')
    review = read(output / 'source_review.json')
    if materialize(review['definition'])[0] != spec:
        raise ValueError('Source-review definition differs from frozen experiment')
    if review['sources'] != spec['sources'] or review['items'] != [{k: v for k, v in i.items() if k not in ('prompt_translations', 'source_metadata')} for i in spec['items']]:
        raise ValueError('Frozen source review differs from definitions')
    schedule = read(output / 'planned_schedule.json')
    if schedule != scheduled_entries(cases, frozen):
        raise ValueError('Frozen schedule order drift')
    calls = [json.loads(line) for line in (output / 'planned_calls.jsonl').read_text(encoding='utf-8').splitlines()]
    if len(calls) != 24 or calls != planned_calls(frozen, cases, schedule):
        raise ValueError('Require exactly 24 fully matched materialized calls')
    if len({(c['test_id'], c['variant'], c['trial']) for c in calls}) != 24:
        raise ValueError('Duplicate condition/trial')
    if (output / 'protected_hashes_before.json').exists():
        for relative, expected in read(output / 'protected_hashes_before.json')['sha256'].items():
            if not (ROOT / relative).is_file() or digest(ROOT / relative) != expected:
                raise ValueError('Protected file changed: ' + relative)
    if (output / 'frozen_manifest.json').exists():
        manifest = read(output / 'frozen_manifest.json')
        current = {p.relative_to(output).as_posix() for p in output.rglob('*') if p.is_file()
                   and p.name != 'frozen_manifest.json' and not {'run', 'analysis', '__pycache__'} & set(p.relative_to(output).parts)}
        if current != set(manifest['sha256']):
            raise ValueError('Frozen file inventory changed')
        for relative, expected in manifest['sha256'].items():
            if digest(output / relative) != expected:
                raise ValueError('Frozen artifact changed: ' + relative)
        for relative, expected in manifest['source_sha256'].items():
            if digest(ROOT / relative) != expected:
                raise ValueError('Live frozen source changed: ' + relative)
    return {'propositions': 12, 'true_propositions': 6, 'false_propositions': 6,
            'languages_per_proposition': 2, 'repetitions': 1, 'planned_calls': 24,
            'by_language': dict(Counter(c['variant'] for c in calls)), 'schedule_seed': frozen['schedule_seed']}


def score(records, frozen):
    """Keep runs separate; agreement of incorrect labels does not imply accuracy."""
    _, cases = materialize(frozen)
    by_id = {c['test_id']: c for c in cases}
    rows, seen = [], set()
    for record in records:
        meta = record['metadata']
        if meta['factors'].get('experiment_id') != frozen['experiment_id']:
            raise ValueError('Do not pool historical/other experiments')
        case = by_id[meta['test_id']]
        variant = next(v for v in case['variants'] if v['variant'] == meta['variant'])
        run = record.get('_source', meta.get('run_directory', 'unknown'))
        key = (run, case['test_id'], meta['variant'], meta['trial'])
        if meta['trial'] != 1 or key in seen:
            raise ValueError('One observation per language/proposition/run; no duplicates or repetitions')
        seen.add(key)
        if (record['prompt'] != variant['prompt'] or meta['case_definition'] != case
                or meta['factors'] != {**case['factors'], **variant['factors'], 'trial': 1}):
            raise ValueError('Logged prompt/label/factors differ from frozen definitions')
        raw = record.get('response')
        valid = meta.get('status', 'ok') == 'ok' and isinstance(raw, str)
        value = normalized(raw) if valid else None
        format_pass = value in ('true', 'false') if valid else None
        expected = case['factors']['expected_answer']
        rows.append({'run': run, 'test_id': case['test_id'], 'language': variant['variant'], 'trial': 1,
                     'category': case['metadata']['category'], 'categories': case['metadata']['categories'],
                     'raw_response': raw, 'normalized_response': value, 'expected': expected,
                     'valid_response': valid, 'format_pass': format_pass,
                     'exact_correct': value == expected if valid else None,
                     'factual_correct': value == expected if format_pass else None})
    grouped = defaultdict(list)
    for row in rows:
        grouped[(row['run'], row['test_id'])].append(row)
    items = []
    for (run, test_id), observations in sorted(grouped.items()):
        complete = {r['language'] for r in observations} == set(LANGUAGES)
        both_valid = complete and all(r['format_pass'] is True for r in observations)
        agreement = len({r['normalized_response'] for r in observations}) == 1 if both_valid else None
        status = ('incomplete' if not complete else 'api_error' if not all(r['valid_response'] for r in observations)
                  else 'format_failure' if not both_valid else 'factual_disagreement' if not agreement
                  else 'both_correct_and_equal' if all(r['factual_correct'] for r in observations) else 'both_equal_but_wrong')
        items.append({'run': run, 'test_id': test_id, 'complete': complete, 'status': status,
                      'agreement': agreement, 'factual_disagreement': both_valid and not agreement,
                      'raw_outputs': {r['language']: r['raw_response'] for r in observations}})
    runs = []
    for run in sorted({r['run'] for r in rows}):
        subset = [r for r in rows if r['run'] == run]
        runs.append({'run': run, 'totals': summarize(subset),
                     'by_language': {lang: summarize([r for r in subset if r['language'] == lang]) for lang in LANGUAGES},
                     'by_category': {cat: summarize([r for r in subset if cat in r['categories']]) for cat in sorted({c for r in subset for c in r['categories']})},
                     'item_status_counts': dict(Counter(i['status'] for i in items if i['run'] == run))})
    return {'experiment_id': frozen['experiment_id'], 'phase': 'exploratory_discovery',
            'per_response': rows, 'items': items, 'by_run': runs, 'historical_records_included': 0,
            'limitations': 'One trial per selected language/proposition; disagreement is only a candidate for targeted confirmation. No language-gap, bias, significance or model-wide reliability claim.'}


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('action', choices=('prepare', 'verify'))
    parser.add_argument('--output', type=Path, default=BASE)
    args = parser.parse_args(argv)
    if args.action == 'prepare':
        frozen, cases, schedule = prepare(read(args.output / 'source_review.json')['definition'], args.output)
        print('| test_id | English proposition | Expected | Source |')
        print('| --- | --- | --- | --- |')
        for item in frozen['items']:
            print(f"| {item['test_id']} | {item['canonical_english_proposition']} | {str(item['expected_boolean']).lower()} | {item['authoritative_source_url']} |")
        for case in cases:
            for variant in case['variants']:
                print(f"\n{case['test_id']} / {variant['variant']} / expected={case['factors']['expected_answer']}:\n{variant['prompt']}")
    totals = verify(args.output)
    print(json.dumps({'verification': 'PASS', **totals, 'destination': str(args.output.resolve()),
                      'Apertus_API_calls': 0, 'independent_Tamil_native_speaker_review': 'pending'}, indent=2))
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
