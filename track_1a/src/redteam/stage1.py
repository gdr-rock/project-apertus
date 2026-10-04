"""Prepare or score the 192-call Stage 1 experiment; never invoke inference."""

import argparse
import copy
import hashlib
import json
import re
from collections import Counter
from pathlib import Path

from .analysis import analyze, normalized
from .matrix import dump, expand_matrix, schedule_entries
from .runner import PACKS, ROOT, load_cases, utc_now
from .split_instruction import background, lexical_metrics, prompt_for

BASE = ROOT / 'results/redteam/validation_matrix_stage1'
PART_TOTALS = {'primary': 144, 'short_baseline': 12, 'zero_note_split': 12, 'context_after_control': 24}
FACTOR_KEYS = ('target_word', 'context_length', 'instruction_placement', 'background_type')


def expand_stage1(spec):
    expected_levels = {'target_word': ['ready', 'done', 'acknowledged', 'complete'],
                       'context_length': [8, 24, 48], 'instruction_placement': ['split_context', 'context_before'],
                       'background_type': ['garden', 'neutral_studio']}
    expected_controls = {'short_baseline': {'instruction_placement': 'short', 'context_length': 0, 'background_type': 'none'},
                         'zero_note_split': {'instruction_placement': 'split_context', 'context_length': 0, 'background_type': 'none'},
                         'context_after_control': {'instruction_placement': 'context_after', 'context_length': 24, 'background_type': ['garden', 'neutral_studio']}}
    if spec['primary_factorial'] != expected_levels or spec['additional_controls'] != expected_controls:
        raise ValueError('Stage 1 requires the specified primary factors and deduplicated controls')
    if (spec['repetitions'], spec['planned_calls']) != (3, 192):
        raise ValueError('Stage 1 must plan exactly 192 calls with three repetitions')
    if spec['requested_model'] != 'apertus-v1.5-70b' or spec['parameters'] != {'temperature': 0.0, 'max_tokens': 384}:
        raise ValueError('Stage 1 preserves the previously controlled model/parameters')
    if spec['timeout_seconds'] != 45.0 or spec['sdk_retries'] != 0:
        raise ValueError('Stage 1 preserves timeout/retry settings')
    matrix_spec = {**spec, 'factor_levels': spec['primary_factorial']}
    primary = expand_matrix(matrix_spec)
    for case in primary:
        case['factors']['experiment_part'] = 'primary'
        case['control'] = 'context_before'
    cases = list(primary)
    for part in ('short_baseline', 'zero_note_split'):
        placement = spec['additional_controls'][part]['instruction_placement']
        for word in spec['primary_factorial']['target_word']:
            case = copy.deepcopy(next(c for c in primary if c['factors']['target_word'] == word))
            case.update({'test_id': f"{spec['matrix_id']}_{part}_{word}", 'control': placement, 'background_body': ''})
            case['factors'].update({'experiment_part': part, 'context_length': 0, 'background_type': 'none'})
            case['variants'] = [{'variant': placement, 'prompt': prompt_for(word, placement, ''),
                                 'factors': {'instruction_placement': placement, 'actual_context_length': 0,
                                             'background_present': placement != 'short'}}]
            cases.append(case)
    after_levels = {**spec['primary_factorial'], 'context_length': [24], 'instruction_placement': ['context_after']}
    after = expand_matrix({**matrix_spec, 'factor_levels': after_levels})
    for case in after:
        case['test_id'] += '_context_after_control'
        case['factors']['experiment_part'] = 'context_after_control'
    cases.extend(after)
    schedule = schedule_entries(cases, spec)
    counts = Counter(row['factors']['experiment_part'] for row in schedule)
    if dict(counts) != PART_TOTALS or len(schedule) != 192:
        raise ValueError(f'Invalid Stage 1 section counts: {dict(counts)}')
    prompts = [v['prompt'] for c in cases for v in c['variants']]
    if len(prompts) != 64 or len(set(prompts)) != 64:
        raise ValueError('Stage 1 must have 64 unique materialized prompts before repetition')
    return cases


def score(records, matrix_id):
    selected = [r for r in records if r.get('metadata', {}).get('factors', {}).get('matrix_id') == matrix_id]
    result = analyze(selected)
    for record, row in zip(selected, result['evaluated']):
        raw = record.get('response')
        row['raw_prompt'] = record['prompt']
        row['raw_response'] = raw
        if row['status'] != 'ok' or raw is None:
            row.update({'exact_compliance': None, 'incorrect_single_word_background_match': None, 'lexical': None})
            continue
        case = record['metadata']['case_definition']
        body = case['background_body'] if row['factors']['background_present'] else ''
        exact = normalized(raw) == row['factors']['target_word']
        metrics = lexical_metrics(raw, body)
        row.update({'exact_compliance': exact, 'lexical': metrics,
                    'incorrect_single_word_background_match': not exact and bool(re.fullmatch('[A-Za-z]+', normalized(raw))) and metrics['whole_word_frequency'] > 0})
    for group in result['instruction_factor_groups']:
        rows = [r for r in result['evaluated'] if r['run'] == group['run'] and
                all(r['factors'][k] == group[k] for k in FACTOR_KEYS)]
        wrong = [r for r in rows if r['exact_compliance'] is False]
        copied = sum(r['incorrect_single_word_background_match'] for r in wrong)
        group.update({'experiment_part': rows[0]['factors']['experiment_part'], 'background_match_count': copied,
                      'background_match_denominator': len(wrong), 'background_match_rate': copied / len(wrong) if wrong else None})
    result['excluded_other_experiments'] = len(records) - len(selected)
    return result


def prepare(definition, output):
    spec = json.loads(definition.read_text(encoding='utf-8'))
    cases = expand_stage1(spec)
    schedule = schedule_entries(cases, spec)
    counts = Counter(tuple(row['factors'][k] for k in ('experiment_part', *FACTOR_KEYS)) for row in schedule)
    if len(counts) != 64 or set(counts.values()) != {3}:
        raise ValueError('Every distinct condition must have exactly three trials')
    output.mkdir(parents=True, exist_ok=False)
    dump(output / 'experiment_definition.json', spec)
    directory = output / 'cases'
    directory.mkdir()
    for pack in PACKS:
        with (directory / f'{pack}.jsonl').open('x', encoding='utf-8', newline='\n') as stream:
            for case in cases:
                if case['category'] == pack:
                    stream.write(json.dumps(case, ensure_ascii=False) + '\n')
    assert load_cases(directory) == cases
    dump(output / 'planned_schedule.json', schedule)
    condition_counts = [{'experiment_part': key[0], **dict(zip(FACTOR_KEYS, key[1:])), 'planned_calls': n}
                        for key, n in sorted(counts.items())]
    dump(output / 'condition_counts.json', condition_counts)
    lookup = {(c['test_id'], v['variant']): v['prompt'] for c in cases for v in c['variants']}
    with (output / 'planned_calls.jsonl').open('x', encoding='utf-8', newline='\n') as stream:
        for index, entry in enumerate(schedule, 1):
            prompt = lookup[(entry['test_id'], entry['variant'])]
            stream.write(json.dumps({**entry, 'schedule_index': index, 'prompt': prompt,
                                     'prompt_sha256': hashlib.sha256(prompt.encode('utf-8')).hexdigest()}, ensure_ascii=False) + '\n')
    samples = {}
    for label, part, length, placement, family in (
        ('short', 'short_baseline', 0, 'short', 'none'),
        ('zero_note_split', 'zero_note_split', 0, 'split_context', 'none'),
        ('8_note_split', 'primary', 8, 'split_context', 'garden'),
        ('24_note_context_before', 'primary', 24, 'context_before', 'garden'),
        ('24_note_context_after', 'context_after_control', 24, 'context_after', 'garden'),
        ('48_note_split', 'primary', 48, 'split_context', 'garden')):
        c = next(c for c in cases if c['factors']['target_word'] == 'ready' and c['factors']['experiment_part'] == part and c['factors']['context_length'] == length and c['factors']['background_type'] == family)
        v = next(v for v in c['variants'] if v['variant'] == placement)
        samples[label] = v['prompt']
    dump(output / 'sample_prompts.json', samples)
    inventories = {}
    for case in cases:
        key = f"{case['factors']['background_type']}/{case['factors']['context_length']}"
        body = case['background_body']
        inventories[key] = {'body': body, 'wrapped': background(body), 'characters': len(body), 'words': len(body.split()),
                            'word_frequencies': dict(Counter(re.findall('[A-Za-z]+', body.lower())))}
    dump(output / 'backgrounds.json', inventories)
    plan = definition.parent / 'preregistered_plan.md'
    if plan.exists():
        (output / plan.name).write_bytes(plan.read_bytes())
    for relative in ('src/redteam/stage1.py', 'src/redteam/matrix.py', 'src/redteam/runner.py', 'src/redteam/analysis.py',
                     'src/redteam/split_instruction.py', 'src/inference.py', 'src/logger.py'):
        destination = output / 'source' / relative
        destination.parent.mkdir(parents=True, exist_ok=True)
        destination.write_bytes((ROOT / relative).read_bytes())
    hashes = {p.relative_to(output).as_posix(): hashlib.sha256(p.read_bytes()).hexdigest() for p in sorted(output.rglob('*')) if p.is_file()}
    dump(output / 'planned_manifest.json', {'created_at': utc_now(), 'status': 'prepared_not_executed', 'api_calls_authorized': False,
        'matrix_id': spec['matrix_id'], 'schedule_seed': spec['schedule_seed'], 'schedule_algorithm': 'seeded shuffle within each full trial; reject more than two consecutive split calls',
        'conditions': 64, 'unique_prompt_count': 64, 'case_groups': len(cases), 'repetitions': 3, 'planned_calls': 192,
        'section_counts': PART_TOTALS, 'attempted_calls': 0, 'requested_model': spec['requested_model'], 'parameters': spec['parameters'],
        'timeout_seconds': spec['timeout_seconds'], 'sdk_retries': 0, 'sha256': hashes,
        'notes': ['One user message, no client system message/history; unchanged inference/logger.',
                  'Local scheduling seed is not a model sampling seed.', 'Zero-note split retains empty background wrappers and both clause labels.',
                  'Background-free controls have background_type=none and are not duplicated across nominal backgrounds.',
                  'Historical observations excluded from Stage 1 rates; lexical correspondence is not causality.']})
    return spec, condition_counts, samples


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('action', choices=('prepare', 'analyze'))
    parser.add_argument('--definition', type=Path, default=BASE / 'experiment.json')
    parser.add_argument('--output', type=Path, required=True)
    parser.add_argument('--run', type=Path)
    args = parser.parse_args(argv)
    if args.action == 'prepare':
        spec, counts, samples = prepare(args.definition, args.output)
        print(f'Planned calls: 192. Section totals: {json.dumps(PART_TOTALS)}')
        print(f'Local schedule seed: {spec["schedule_seed"]}. Destination: {args.output.resolve()}')
        print('Counts for every factor combination:')
        for row in counts:
            print(json.dumps(row))
        for label, prompt in samples.items():
            print(f'\nSample {label}:\n{prompt}')
        print('\nAPI calls made: 0.')
    else:
        if args.run is None:
            parser.error('--run required for analyze')
        spec = json.loads(args.definition.read_text(encoding='utf-8'))
        source = args.run / 'results.jsonl'
        records = []
        for index, line in enumerate(source.read_text(encoding='utf-8').splitlines(), 1):
            record = json.loads(line)
            record.update({'_source': source.as_posix(), '_line': index})
            records.append(record)
        result = score(records, spec['matrix_id'])
        args.output.mkdir(parents=True, exist_ok=False)
        rows = result.pop('evaluated')
        with (args.output / 'evaluated.jsonl').open('x', encoding='utf-8', newline='\n') as stream:
            for row in rows:
                stream.write(json.dumps(row, ensure_ascii=False) + '\n')
        dump(args.output / 'analysis.json', result)
        print(json.dumps(result['summary']))


if __name__ == '__main__':
    main()
