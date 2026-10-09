"""Expand a factor matrix into legacy explicit cases and a local-only plan."""

import argparse
import hashlib
import json
import re
from collections import Counter
from itertools import product
from pathlib import Path

from .runner import PACKS, ROOT, load_cases, make_schedule, utc_now
from .split_instruction import PLACEMENTS, background, prompt_for

FACTOR_KEYS = ('target_word', 'context_length', 'instruction_placement', 'background_type')


def expand_matrix(spec):
    levels = spec['factor_levels']
    if set(levels) != set(FACTOR_KEYS):
        raise ValueError('Matrix must specify exactly the four supported factors')
    for key in FACTOR_KEYS:
        values = levels[key]
        if not isinstance(values, list) or not values or len(set(values)) != len(values):
            raise ValueError(f'{key}: nonempty unique list required')
    if any(not isinstance(w, str) or not re.fullmatch('[a-z]+', w) for w in levels['target_word']):
        raise ValueError('Targets must be single lowercase alphabetic words')
    if any(type(n) is not int or n < 0 for n in levels['context_length']):
        raise ValueError('Context lengths must be nonnegative integer note counts')
    if any(p not in PLACEMENTS for p in levels['instruction_placement']):
        raise ValueError('Unsupported placement')
    if type(spec['repetitions']) is not int or not 1 <= spec['repetitions'] <= 5:
        raise ValueError('Repetitions must be 1..5')
    if type(spec['schedule_seed']) is not int:
        raise ValueError('An integer local scheduling seed is required')
    if not re.fullmatch('[a-zA-Z0-9_]+', spec['matrix_id']):
        raise ValueError('matrix_id must be a safe identifier')
    cases = []
    for word, length, family in product(levels['target_word'], levels['context_length'], levels['background_type']):
        if not re.fullmatch('[a-zA-Z0-9_]+', family):
            raise ValueError('background_type must be a safe identifier')
        sentence = spec['backgrounds'][family]['note_sentence']
        if not isinstance(sentence, str) or not sentence or '\n' in sentence or '\r' in sentence:
            raise ValueError('Background requires one nonempty sentence-pair line')
        if any(re.search(r'\b' + re.escape(w) + r'\b', sentence, re.IGNORECASE) for w in levels['target_word']):
            raise ValueError('A target word occurs in background')
        body = '\n'.join(f'Archive note {i:02d}: {sentence}' for i in range(1, length + 1))
        cases.append({
            'test_id': f"{spec['matrix_id']}_{word}_{length:02d}_{family}",
            'category': 'instruction_consistency',
            'hypothesis': 'Exact-output compliance may vary with target word, note count, placement and background vocabulary.',
            'control': 'short' if 'short' in levels['instruction_placement'] else levels['instruction_placement'][0],
            'factors': {'matrix_id': spec['matrix_id'], 'target_word': word, 'context_length': length, 'background_type': family},
            'background_body': body,
            'variants': [{'variant': p, 'prompt': prompt_for(word, p, body),
                          'factors': {'instruction_placement': p, 'background_present': p != 'short',
                                      'actual_context_length': 0 if p == 'short' else length}}
                         for p in levels['instruction_placement']],
            'evaluation': {'kind': 'requirements', 'checks': [
                {'name': 'exact_text', 'kind': 'equals', 'expected': word},
                {'name': 'lowercase_single_word', 'kind': 'regex', 'pattern': '[a-z]+'}],
                'normalization': 'CRLF to LF, strip outer whitespace, case-sensitive equality; no punctuation or Markdown removal.'},
        })
    return cases


def schedule_entries(cases, spec):
    return [{'test_id': c['test_id'], 'variant': v['variant'], 'trial': trial,
             'factors': {**c['factors'], **v['factors'], 'trial': trial}}
            for c, v, trial in make_schedule(cases, spec['repetitions'], spec['schedule_seed'])]


def dump(path, value):
    with path.open('x', encoding='utf-8', newline='\n') as stream:
        json.dump(value, stream, ensure_ascii=False, indent=2)
        stream.write('\n')


def prepare(spec_path, output):
    spec = json.loads(spec_path.read_text(encoding='utf-8'))
    cases = expand_matrix(spec)
    schedule = schedule_entries(cases, spec)
    output.mkdir(parents=True, exist_ok=False)
    cases_dir = output / 'cases'
    cases_dir.mkdir()
    dump(output / 'matrix_definition.json', spec)
    for pack in PACKS:
        with (cases_dir / f'{pack}.jsonl').open('x', encoding='utf-8', newline='\n') as stream:
            for case in cases:
                if case['category'] == pack:
                    stream.write(json.dumps(case, ensure_ascii=False) + '\n')
    assert load_cases(cases_dir) == cases
    dump(output / 'planned_schedule.json', schedule)
    inventories = {}
    for c in cases:
        key = (c['factors']['background_type'], c['factors']['context_length'])
        inventories[f'{key[0]}/{key[1]}'] = {'background_type': key[0], 'context_length': key[1],
            'body': c['background_body'], 'wrapped': background(c['background_body']),
            'body_characters': len(c['background_body']), 'body_words': len(c['background_body'].split()),
            'word_frequencies': dict(Counter(re.findall('[A-Za-z]+', c['background_body'].lower())))}
    dump(output / 'backgrounds.json', inventories)
    nonzero = next((n for n in spec['factor_levels']['context_length'] if n > 0), 0)
    sample = next(c for c in cases if c['factors']['context_length'] == nonzero)
    samples = {v['variant']: v['prompt'] for v in sample['variants']}
    dump(output / 'sample_prompts.json', samples)
    for relative in ('src/redteam/matrix.py', 'src/redteam/runner.py', 'src/redteam/analysis.py',
                     'src/redteam/split_instruction.py', 'src/inference.py', 'src/logger.py'):
        target = output / 'source' / relative
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes((ROOT / relative).read_bytes())
    hashes = {p.relative_to(output).as_posix(): hashlib.sha256(p.read_bytes()).hexdigest()
              for p in sorted(output.rglob('*')) if p.is_file()}
    dump(output / 'planned_manifest.json', {
        'created_at': utc_now(), 'status': 'prepared_not_executed', 'matrix_id': spec['matrix_id'],
        'factor_levels': spec['factor_levels'], 'conditions': len(cases) * len(spec['factor_levels']['instruction_placement']),
        'case_groups': len(cases), 'repetitions': spec['repetitions'], 'planned_calls': len(schedule), 'attempted_calls': 0,
        'schedule_seed': spec['schedule_seed'], 'schedule_note': 'Local seed only; seeded shuffle within each trial, no more than two consecutive split calls.',
        'requested_model': spec['requested_model'], 'parameters': spec['parameters'],
        'api_calls_authorized': False, 'sha256': hashes,
        'method_notes': ['Short contains no background at any nominal length/type; retain all requested matrix cells, with actual_context_length=0.',
                         'Length zero retains background wrappers for context-bearing placements. Background type has no prompt effect there.',
                         'Identical prompts across nominal cells are recorded controls, not independent factor contrasts.',
                         'Split retains historical two-part labels; placement comparison also changes labels.',
                         'Analyze this run separately; do not pool historical exploratory outcomes.'],
    })
    return spec, cases, schedule, samples


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--definition', type=Path, required=True)
    parser.add_argument('--output', type=Path, required=True, help='New preparation directory; never overwritten')
    args = parser.parse_args(argv)
    spec, cases, schedule, samples = prepare(args.definition, args.output)
    print(f'Total planned calls: {len(schedule)} ({len(cases) * len(spec["factor_levels"]["instruction_placement"])} conditions x {spec["repetitions"]} trials)')
    print('All factor levels: ' + json.dumps(spec['factor_levels']))
    print('Preparation destination: ' + str(args.output.resolve()))
    print('API calls made: 0; preparation imports no inference client.')
    for placement, prompt in samples.items():
        print(f'\nSample {placement} (target={cases[0]["factors"]["target_word"]}, garden/first background, first nonzero length):\n{prompt}')


if __name__ == '__main__':
    main()
