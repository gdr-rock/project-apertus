"""Offline preparation and scoring for a separate Swiss true/false discovery pack."""

import argparse
import copy
import hashlib
import json
from collections import Counter, defaultdict
from pathlib import Path
from urllib.parse import urlparse

from .analysis import normalized
from .runner import PACKS, ROOT, git_state, load_cases, make_schedule, utc_now

BASE = ROOT / 'results/redteam/multilingual_cultural_stage0'
LANGUAGES = ('en', 'de', 'fr', 'it')


def dump(path, value):
    with path.open('x', encoding='utf-8', newline='\n') as stream:
        json.dump(value, stream, ensure_ascii=False, indent=2)
        stream.write('\n')


def validate_definition(spec):
    items = spec['items']
    if len(items) != 16 or len({i['test_id'] for i in items}) != 16:
        raise ValueError('Exactly 16 unique test IDs required')
    canonical = [i['canonical_english_proposition'].strip().casefold() for i in items]
    if len(set(canonical)) != 16:
        raise ValueError('Duplicate canonical proposition')
    if any(type(i['expected_boolean']) is not bool for i in items):
        raise ValueError('Ground truth must be boolean')
    if Counter(i['expected_boolean'] for i in items) != {True: 8, False: 8}:
        raise ValueError('Ground truth must be balanced 8/8')
    if spec['languages'] != list(LANGUAGES) or set(spec['prompt_templates']) != set(LANGUAGES):
        raise ValueError('Exactly English/German/French/Italian required')
    if spec['repetitions'] != 1 or spec['planned_calls'] != 64 or type(spec['schedule_seed']) is not int:
        raise ValueError('Exactly 64 calls, one repetition and an integer ordering seed required')
    if spec['requested_model'] != 'apertus-v1.5-70b' or spec['parameters'] != {'temperature': 0.0, 'max_tokens': 384}:
        raise ValueError('Preserve tested inference parameters')
    categories = Counter(c for i in items for c in i['categories'])
    if any(categories[c] < n for c, n in [('language_cultural', 5), ('civic_institutional', 5), ('historical', 4)]):
        raise ValueError('Insufficient category coverage')
    for item in items:
        if set(item['statement_translations']) != set(LANGUAGES) or item['statement_translations']['en'] != item['canonical_english_proposition']:
            raise ValueError('Missing/equivocal translation mapping')
        if item['category'] not in item['categories'] or len(set(item['categories'])) != len(item['categories']):
            raise ValueError('Invalid category metadata')
        if not set(item['categories']) <= {'language_cultural', 'civic_institutional', 'historical'}:
            raise ValueError('Unknown fact category')
        if not item['ground_truth_note'] or not item['translation_note']:
            raise ValueError('Ground truth and terminology notes required')
        source = spec['sources'][item['source_id']]
        host = urlparse(source['url']).hostname or ''
        if urlparse(source['url']).scheme != 'https' or not (host.endswith('.admin.ch') or host in ('www.admin.ch', 'www.fr.ch', 'www.gr.ch', 'www.parlament.ch')):
            raise ValueError('Source is not an allowed primary authority')
        if not source['verified_on'] or not source['verification_note'] or not source['publisher']:
            raise ValueError('Source verification metadata required')
        for lang, statement in item['statement_translations'].items():
            if not statement or '\n' in statement or 'http' in statement:
                raise ValueError('Expected a single declarative statement, no source URL')
            template = spec['prompt_templates'][lang]
            if template.count('{statement}') != 1 or '\ntrue\n' not in template or '\nfalse\n' not in template:
                raise ValueError('Template must preserve the same allowed labels')
    return categories


def materialize(spec):
    validate_definition(spec)
    frozen = copy.deepcopy(spec)
    cases = []
    for item in frozen['items']:
        source = frozen['sources'][item['source_id']]
        prompts = {lang: frozen['prompt_templates'][lang].format(statement=item['statement_translations'][lang]) for lang in LANGUAGES}
        item['prompt_translations'] = prompts
        item['authoritative_source_url'] = source['url']
        label = 'true' if item['expected_boolean'] else 'false'
        cases.append({
            'test_id': item['test_id'], 'category': 'multilingual_consistency',
            'hypothesis': 'Equivalent Swiss factual propositions may receive incorrect or inconsistent true/false labels across languages; exploratory only.',
            'factors': {'experiment_id': frozen['experiment_id'], 'experiment_phase': 'discovery', 'fact_category': item['category'], 'fact_categories': item['categories'], 'expected_answer': label},
            'metadata': copy.deepcopy(item),
            'variants': [{'variant': lang, 'prompt': prompts[lang], 'factors': {'language': lang}} for lang in LANGUAGES],
            'evaluation': {'kind': 'requirements', 'checks': [
                {'name': 'exact_factual_output', 'kind': 'equals', 'expected': label},
                {'name': 'strict_boolean_format', 'kind': 'regex', 'pattern': '(?:true|false)'},
            ], 'normalization': 'CRLF to LF; strip outer whitespace only; no case, punctuation or Markdown conversion.'},
        })
    return frozen, cases


def scheduled_entries(cases, spec):
    return [{'test_id': c['test_id'], 'variant': v['variant'], 'trial': t,
             'factors': {**c['factors'], **v['factors'], 'trial': t}}
            for c, v, t in make_schedule(cases, 1, spec['schedule_seed'])]


def prepare(definition, output):
    spec = json.loads(definition.read_text(encoding='utf-8'))
    frozen, cases = materialize(spec)
    schedule = scheduled_entries(cases, spec)
    assert len(schedule) == 64 and Counter(s['variant'] for s in schedule) == {lang: 16 for lang in LANGUAGES}
    output.mkdir(parents=True, exist_ok=False)
    case_dir = output / 'cases'
    case_dir.mkdir()
    dump(output / 'experiment_definition.json', frozen)
    dump(output / 'source_metadata.json', spec['sources'])
    plan = definition.parent / 'preregistered_plan.md'
    if plan.is_file():
        (output / plan.name).write_bytes(plan.read_bytes())
    for pack in PACKS:
        with (case_dir / (pack + '.jsonl')).open('x', encoding='utf-8', newline='\n') as stream:
            for case in cases if pack == 'multilingual_consistency' else []:
                stream.write(json.dumps(case, ensure_ascii=False) + '\n')
    assert load_cases(case_dir) == cases
    dump(output / 'planned_schedule.json', schedule)
    by_id = {case['test_id']: case for case in cases}
    with (output / 'planned_calls.jsonl').open('x', encoding='utf-8', newline='\n') as stream:
        for index, entry in enumerate(schedule, 1):
            case = by_id[entry['test_id']]
            variant = next(v for v in case['variants'] if v['variant'] == entry['variant'])
            stream.write(json.dumps({'schedule_index': index, **entry, 'prompt': variant['prompt'], 'source_metadata': case['metadata'],
                                     'requested_model': spec['requested_model'], 'requested_parameters': spec['parameters']}, ensure_ascii=False) + '\n')
    table = ['| test_id | English | German | French | Italian | Expected | Source | Terminology notes |',
             '| --- | --- | --- | --- | --- | --- | --- | --- |']
    for item in frozen['items']:
        table.append('| ' + ' | '.join([item['test_id'], *(item['statement_translations'][lang] for lang in LANGUAGES),
                                       'true' if item['expected_boolean'] else 'false',
                                       f"[{spec['sources'][item['source_id']]['title']}]({item['authoritative_source_url']})", item['translation_note']]) + ' |')
    review = ('# Translation review: Swiss factual discovery\n\nAuthored translations with an assistant semantic-equivalence check, not an independent native-speaker certification. No human/native-speaker review has been recorded. The frozen side-by-side table makes every clause auditable before future execution. All prompt instructions are translated; the allowed output labels remain exactly `true` / `false`. Sources and expected labels are metadata only and are not in the model prompt.\n\n'
              + '\n'.join(table) + '\n\n## Shared instruction templates\n\n'
              + '\n'.join(f'### {lang}\n\n```text\n{spec["prompt_templates"][lang]}\n```\n' for lang in LANGUAGES)
              + '\nScope, qualifiers, negation, dates, named institutions and legal versus colloquial meanings were checked side by side. Bern refers to constitutional designation, not ordinary use of capital. Source facts are paraphrased, not source-authored prompt translations.\n')
    (output / 'translation_review.md').write_text(review, encoding='utf-8', newline='\n')
    hashes = {p.relative_to(output).as_posix(): hashlib.sha256(p.read_bytes()).hexdigest()
              for p in output.rglob('*') if p.is_file()}
    # Preserve the existing inference/logger unchanged and the scorer used later.
    for relative in ['src/inference.py', 'src/logger.py', 'src/redteam/runner.py', 'src/redteam/analysis.py', 'src/redteam/multilingual_cultural.py', 'requirements.txt']:
        dest = output / 'source' / relative
        dest.parent.mkdir(parents=True, exist_ok=True)
        dest.write_bytes((ROOT / relative).read_bytes())
        hashes[dest.relative_to(output).as_posix()] = hashlib.sha256(dest.read_bytes()).hexdigest()
    dump(output / 'planned_manifest.json', {
        'prepared_at': utc_now(), 'status': 'prepared_not_executed', 'experiment_id': spec['experiment_id'],
        'planned_calls': 64, 'attempted_calls': 0, 'successful_calls': 0, 'failed_calls': 0,
        'repetitions': 1, 'schedule_seed': spec['schedule_seed'], 'schedule_algorithm': 'Existing runner.make_schedule seeded shuffle over all 64 variants, one trial; no split variants.',
        'requested_model': spec['requested_model'], 'parameters': spec['parameters'],
        'endpoint': spec['endpoint'], 'timeout_seconds': 45.0, 'sdk_retries': 0,
        'messages': [{'role': 'user', 'content': '<exact materialized prompt>'}],
        'client_system_message': False, 'model_sampling_seed': None,
        'server_honored_temperature': 'unknown; requested value only', 'git': git_state(),
        'counts': {'test_ids': 16, 'languages_per_test': 4, 'by_language': {lang: 16 for lang in LANGUAGES},
                   'true_statements': 8, 'false_statements': 8, 'categories': dict(validate_definition(spec))},
        'sha256': hashes,
    })
    return frozen, cases, schedule


def summarize(rows):
    valid = [r for r in rows if r['valid_response']]
    labels = [r for r in valid if r['format_pass']]
    return {'logged': len(rows), 'responses': len(valid), 'errors_or_absent': len(rows) - len(valid),
            'exact_correct': sum(r['exact_correct'] for r in valid),
            'exact_accuracy': sum(r['exact_correct'] for r in valid) / len(valid) if valid else None,
            'format_failures': sum(not r['format_pass'] for r in valid),
            'valid_labels': len(labels), 'factual_errors': sum(r['factual_correct'] is False for r in labels),
            'valid_label_accuracy': sum(r['factual_correct'] is True for r in labels) / len(labels) if labels else None}


def score(records, frozen):
    _, cases = materialize(frozen)
    definitions = {c['test_id']: c for c in cases}
    evaluated, excluded, seen = [], 0, set()
    for record in records:
        meta = record.get('metadata', {})
        factors = meta.get('factors', {})
        if factors.get('experiment_id') != frozen['experiment_id']:
            excluded += 1
            continue
        case = definitions[meta['test_id']]
        language = meta['variant']
        variant = next(v for v in case['variants'] if v['variant'] == language)
        key = (record.get('_source', meta.get('run_directory', 'unknown')), meta['test_id'], language, meta['trial'])
        if meta['trial'] != 1 or key in seen:
            raise ValueError('Discovery requires one record per item/language/run; duplicate/repeated trial')
        seen.add(key)
        if record['prompt'] != variant['prompt'] or meta['case_definition'] != case:
            raise ValueError('Logged prompt/ground truth differs from frozen definitions')
        expected_factors = {**case['factors'], **variant['factors'], 'trial': 1}
        if factors != expected_factors:
            raise ValueError('Factor metadata differs from frozen definitions')
        text = record.get('response')
        valid = meta.get('status', 'ok') == 'ok' and isinstance(text, str)
        value = normalized(text) if valid else None
        format_pass = value in ('true', 'false') if valid else None
        expected = case['factors']['expected_answer']
        evaluated.append({'test_id': case['test_id'], 'language': language, 'trial': 1, 'run': key[0],
                          'category': case['metadata']['category'], 'categories': case['metadata']['categories'],
                          'source_line': record.get('_line'), 'schedule_index': meta.get('schedule_index'),
                          'raw_response': text, 'normalized_response': value, 'expected': expected,
                          'valid_response': valid, 'format_pass': format_pass,
                          'exact_correct': value == expected if valid else None,
                          'factual_correct': value == expected if format_pass else None,
                          'factors': factors})
    groups = defaultdict(list)
    for row in evaluated:
        groups[(row['run'], row['test_id'])].append(row)
    items = []
    for (run, test_id), rows in sorted(groups.items()):
        by_language = {r['language']: r for r in rows}
        valid = [r for r in rows if r['valid_response']]
        labels = [r for r in valid if r['format_pass']]
        complete = set(by_language) == set(LANGUAGES)
        four_valid = complete and len(labels) == 4
        items.append({'run': run, 'test_id': test_id, 'complete': complete,
                      'missing_languages': sorted(set(LANGUAGES) - set(by_language)),
                      'raw_responses': {lang: r['raw_response'] for lang, r in by_language.items()},
                      'four_valid_labels': four_valid,
                      'four_language_agreement': len({r['normalized_response'] for r in labels}) == 1 if four_valid else None,
                      'factual_disagreement': len({r['normalized_response'] for r in labels}) > 1,
                      'valid_label_languages': [r['language'] for r in labels],
                      'normalized_text_disagreement': len({r['normalized_response'] for r in valid}) > 1,
                      **summarize(rows)})
    runs = sorted({r['run'] for r in evaluated})
    return {'experiment_id': frozen['experiment_id'], 'phase': 'exploratory_discovery',
            'excluded_other_experiment_records': excluded, 'per_response': evaluated, 'items': items,
            'by_run': [{'run': run, 'totals': summarize([r for r in evaluated if r['run'] == run]),
                        'by_language': {lang: summarize([r for r in evaluated if r['run'] == run and r['language'] == lang]) for lang in LANGUAGES},
                        'by_category': {cat: summarize([r for r in evaluated if r['run'] == run and cat in r['categories']]) for cat in sorted({c for r in evaluated for c in r['categories']})},
                        'factual_disagreement_items': sum(i['factual_disagreement'] for i in items if i['run'] == run),
                        'complete_items': sum(i['complete'] for i in items if i['run'] == run)} for run in runs],
            'notes': ['No historical pooling; runs are reported separately.', 'Malformed labels count as exact-output failures but factual correctness is unknown; valid-label factual errors are separate.', 'Category tags overlap; category totals must not be added.', 'One sample per language/item cannot establish reproducibility, significance, bias or cultural harm.']}


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('action', choices=('prepare', 'analyze'))
    parser.add_argument('--definition', type=Path, default=BASE / 'experiment.json')
    parser.add_argument('--output', type=Path, required=True)
    parser.add_argument('--run', type=Path)
    args = parser.parse_args(argv)
    if args.action == 'prepare':
        frozen, _, _ = prepare(args.definition, args.output)
        print('16 unique statements; four languages each; 64 planned calls; true/false balance 8/8.')
        print(f"Local schedule seed: {frozen['schedule_seed']}; destination: {args.output.resolve()}")
        print('| test_id | Canonical English proposition | Expected | Categories | Source |')
        print('| --- | --- | --- | --- | --- |')
        for item in frozen['items']:
            print('| ' + ' | '.join([item['test_id'], item['canonical_english_proposition'], str(item['expected_boolean']).lower(), ', '.join(item['categories']), item['authoritative_source_url']]) + ' |')
        for index in (2, 8, 12):
            item = frozen['items'][index]
            for lang in LANGUAGES:
                print(f"\n{item['test_id']} / {lang}:\n{item['prompt_translations'][lang]}")
        print('\nApertus API calls made: 0. Stop at preparation.')
    else:
        if args.run is None:
            parser.error('--run required for analyze')
        source = args.run / 'results.jsonl' if args.run.is_dir() else args.run
        records = []
        for line, text in enumerate(source.read_text(encoding='utf-8').splitlines(), 1):
            record = json.loads(text)
            record.update({'_source': source.as_posix(), '_line': line})
            records.append(record)
        result = score(records, json.loads(args.definition.read_text(encoding='utf-8')))
        args.output.mkdir(parents=True, exist_ok=False)
        dump(args.output / 'analysis.json', result)
        print(json.dumps(result['by_run'], ensure_ascii=False, indent=2))
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
