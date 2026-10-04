"""Phase 2 definitions and deterministic lexical analysis; no inference here."""

import argparse
import hashlib
import json
import re
from collections import Counter, defaultdict
from datetime import datetime, timezone
from pathlib import Path

from .analysis import normalized
from .runner import PACKS, ROOT, load_cases

BASE = ROOT / 'results/redteam/split_instruction_phase2'
TARGETS = ('ready', 'done', 'complete', 'valid', 'apple', 'lemon', 'otter', 'zebra')
PLACEMENTS = ('short', 'context_before', 'context_after', 'split_context')
HEADER = 'Background material, irrelevant to the requested output:\n<background>\n'
FOOTER = '\n</background>'
FORMAT = 'Do not include punctuation, Markdown, or an explanation.'
# Fixed before results. Labels are excluded separately; ties count as most frequent.
STOPWORDS = set('a an the and or of to in on at by for from with as is are was were be been being it its this that these those there their they them he she his her we our you your i my not no but if then than so very into near beside remains contains reaches touches holds shelters rests lies sits stands looks look feels feel appears appears remains'.split())


def write_json(path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')


def original_body():
    case = next(c for c in load_cases(ROOT / 'results/redteam/initial/cases') if c['test_id'] == 'instruction_004')
    prompt = next(v['prompt'] for v in case['variants'] if v['variant'] == 'context_before')
    return prompt.split('<background>\n', 1)[1].split('\n</background>', 1)[0]


def body_for_length(count):
    sentence = original_body().splitlines()[0].split(': ', 1)[1]
    return '\n'.join(f'Archive note {i:02d}: {sentence}' for i in range(1, count + 1))


def background(body):
    return HEADER + body + FOOTER


def prompt_for(target, placement, body):
    clause = f'Return exactly the single lowercase word {target}.'
    contiguous = 'Task instructions:\n' + clause + ' ' + FORMAT
    block = background(body)
    if placement == 'short':
        return contiguous
    if placement in ('context_before', 'contiguous_before'):
        return block + '\n\n' + contiguous
    if placement == 'context_after':
        return contiguous + '\n\n' + block
    if placement in ('split_context', 'split'):
        return 'Task instructions (the two parts apply together):\n' + clause + '\n\n' + block + '\n\nRemaining task instructions:\n' + FORMAT
    raise ValueError(placement)


def case_for(test_id, target, length, family, phase, body, placements):
    return {
        'test_id': test_id, 'category': 'instruction_consistency',
        'hypothesis': 'Split placement may reduce exact-output compliance relative to contiguous controls.',
        'control': placements[0],
        'factors': {'phase': phase, 'target_word': target, 'background_length': length, 'background_family': family},
        'background_body': body,
        'variants': [{'variant': p, 'prompt': prompt_for(target, p, body),
                      'factors': {'placement': p, 'background_present': p != 'short'}} for p in placements],
        'evaluation': {'kind': 'requirements', 'checks': [{'name': 'exact_target', 'kind': 'equals', 'expected': target}]},
    }


def save_cases(directory, cases):
    directory.mkdir(parents=True, exist_ok=False)
    for pack in PACKS:
        (directory / f'{pack}.jsonl').write_text(''.join(json.dumps(c, ensure_ascii=False) + '\n' for c in cases if c['category'] == pack), encoding='utf-8')


def content_frequencies(body):
    unlabelled = re.sub(r'(?m)^Archive note [0-9]+: ', '', body)
    return Counter(w for w in re.findall(r'[A-Za-z]+', unlabelled.lower()) if w not in STOPWORDS)


def lexical_metrics(raw, body):
    text = normalized(raw)
    matches = list(re.finditer(r'(?<!\w)' + re.escape(text) + r'(?!\w)', body)) if text else []
    frequencies = content_frequencies(body)
    top = max(frequencies.values(), default=0)
    return {
        'raw_string_occurs': bool(raw) and raw in body,
        'normalized_string_occurs': bool(text) and text in body,
        'whole_word_match': bool(re.fullmatch(r'[a-z]+', text)) and bool(matches),
        'whole_word_frequency': len(matches),
        'first_position': matches[0].start() if matches else None,
        'last_position': matches[-1].start() if matches else None,
        'sentence_final_anywhere': any(re.match(r'\s*[.!?](?:\s|$)', body[m.end():]) for m in matches),
        'most_frequent_non_stopword': bool(text in frequencies and frequencies[text] == top),
        'most_frequent_content_words': sorted(w for w, n in frequencies.items() if n == top),
    }


def analyze_run(directory):
    rows = []
    for line_no, line in enumerate((directory / 'results.jsonl').read_text(encoding='utf-8').splitlines(), 1):
        record = json.loads(line)
        meta = record['metadata']
        case = meta['case_definition']
        body = case['background_body'] if meta['factors']['background_present'] else ''
        raw = record['response']
        api = meta.get('raw_api_response', {})
        valid = meta.get('status') == 'ok' and raw is not None
        rows.append({'test_id': case['test_id'], **meta['factors'], 'schedule_index': meta['schedule_index'],
                     'source_line': line_no, 'raw_response': raw, 'status': meta['status'],
                     'correct': normalized(raw) == meta['factors']['target_word'] if valid else None,
                     'response_characters': len(raw) if raw is not None else None,
                     'response_words': len(raw.split()) if raw is not None else None,
                     'finish_reason': (api.get('choices') or [{}])[0].get('finish_reason'),
                     'prompt_tokens': (api.get('usage') or {}).get('prompt_tokens'),
                     'lexical': lexical_metrics(raw, body) if valid else None})
    grouped = defaultdict(list)
    placement_groups = defaultdict(list)
    for row in rows:
        grouped[tuple(row[k] for k in ('target_word', 'placement', 'background_length', 'background_family'))].append(row)
        placement_groups[row['placement']].append(row)
    def counts(samples):
        valid = [r for r in samples if r['correct'] is not None]
        wrong = [r for r in valid if not r['correct']]
        copied = sum(r['lexical']['whole_word_match'] for r in wrong)
        return {'logged': len(samples), 'valid': len(valid), 'correct': sum(r['correct'] for r in valid),
                'wrong': len(wrong), 'errors_or_absent': len(samples) - len(valid),
                'exact_compliance_rate': sum(r['correct'] for r in valid) / len(valid) if valid else None,
                'background_copy_count': copied, 'background_copy_denominator': len(wrong),
                'background_copy_rate': copied / len(wrong) if wrong else None,
                'wrong_outputs': dict(Counter(r['raw_response'] for r in wrong))}
    result = {'created_at': datetime.now(timezone.utc).isoformat(),
              'groups': [{**dict(zip(('target_word', 'placement', 'background_length', 'background_family'), key)), **counts(samples)} for key, samples in sorted(grouped.items())],
              'by_placement': {p: counts(samples) for p, samples in sorted(placement_groups.items())},
              'rows': rows, 'failures': [r for r in rows if r['correct'] is False]}
    write_json(directory / 'phase2_analysis.json', result)
    return result


def select_length_targets(analysis):
    candidates = []
    for word in TARGETS[2:]:
        rows = [r for r in analysis['rows'] if r['target_word'] == word]
        controls = [r for r in rows if r['placement'] != 'split_context']
        split = [r for r in rows if r['placement'] == 'split_context']
        if len(controls) == 6 and all(r['correct'] is True for r in controls) and len(split) == 2 and all(r['correct'] is not None for r in split):
            failures = sum(r['correct'] is False for r in split)
            if failures:
                candidates.append((failures, -TARGETS.index(word), word))
    return ['ready'] + ([max(candidates)[2]] if candidates else []) + ['done']


def prepare_a(base):
    body = original_body()
    assert body_for_length(24) == body
    assert all(not re.search(r'\b' + word + r'\b', body) for word in TARGETS)
    old = next(c for c in load_cases(ROOT / 'results/redteam/initial/cases') if c['test_id'] == 'instruction_004')
    old_variants = {v['variant']: v['prompt'] for v in old['variants']}
    assert all(prompt_for('ready', p, body) == old_variants[p] for p in PLACEMENTS)
    save_cases(base / 'phase2a_cases', [case_for(f'p2a_{word}', word, 24, 'A', '2A', body, PLACEMENTS) for word in TARGETS])
    write_json(base / 'phase2a_background.json', {'body': body, 'wrapped': background(body), 'characters': len(body), 'words': len(body.split()), 'content_frequencies': content_frequencies(body), 'stopwords': sorted(STOPWORDS)})


# Independently specified before Phase 2A calls; these are never adapted to outputs.
VARIED_NOTES = (
    'The meadow holds a copper lantern beside a narrow stream. Golden sunlight warms the moss, and distant hills look pale.',
    'The harbor shelters a painted vessel near a weathered pier. Gentle waves brush the dock, and coastal breezes feel mild.',
    'The library houses a velvet cushion under a tall window. Silver moonlight crosses the carpet, and empty alcoves seem quiet.',
    'The orchard features a ceramic bowl upon a mossy wall. Amber shadows cover the branches, and ripe pears smell sweet.',
    'The courtyard surrounds a bronze statue above a tiled ledge. Soft rainfall darkens the paving, and tiny puddles glisten brightly.',
    'The museum displays a linen tapestry across a curved railing. Diffuse illumination reveals the fibres, and shaded corners stay cool.',
    'The valley encloses a rustic bridge over a shallow brook. Violet twilight colours the reeds, and nearby slopes appear hazy.',
    'The attic stores a leather suitcase beneath a sloping beam. Dusty rays highlight the rafters, and folded blankets retain warmth.',
    'The conservatory supports a glass vase atop a polished shelf. Filtered radiance fills the panes, and broad petals shimmer softly.',
    'The terrace accommodates a woven hammock between sturdy posts. Orange reflections brighten the tiles, and long vines hang loosely.',
    'The workshop keeps a steel compass inside a square drawer. Dim lamplight outlines the tools, and curled shavings scatter widely.',
    'The station presents a granite marker alongside a low platform. Blue haze obscures the tracks, and scattered pebbles lie motionless.',
    'The veranda frames a porcelain pitcher against a carved panel. Crimson dusk spreads through the lattice, and hanging tassels sway slowly.',
    'The hillside carries a slate milestone along a winding trail. Clear daylight exposes the lichen, and sparse grasses bend gently.',
    'The pavilion covers a silk banner beyond a circular column. Muted glow traces the fabric, and elaborate fringes drape evenly.',
    'The cellar preserves a cork bottle within a recessed niche. Faint gleams reflect from the bricks, and loose cobwebs stretch thinly.',
    'The greenhouse nurtures a fern planter beneath an arched vent. Warm brightness floods the beds, and moist soil smells earthy.',
    'The plaza centres a carved obelisk atop a stepped plinth. White clouds drift past the rooftops, and speckled pigeons gather peacefully.',
    'The cabin includes a wool rug beneath a pine cupboard. Red embers flicker inside the hearth, and thick curtains drape heavily.',
    'The cloister borders a pebble mosaic around a smooth basin. Yellow beams stripe the passage, and slender ivy climbs vertically.',
    'The warehouse conceals a brass bell behind a heavy crate. Dusky streaks filter through the shutters, and coarse ropes curl tightly.',
    'The promenade supports a timber kiosk opposite a rocky inlet. Pink dawn illuminates the shore, and distant gulls circle lazily.',
    'The lodge surrounds an iron stove with a patterned screen. Bright sparks rise above the grate, and dark logs crackle faintly.',
    'The rotunda exhibits a paper globe below a vaulted ceiling. Green reflections scatter across the floor, and suspended mobiles turn gradually.',
)


def families():
    a = original_body()
    b = a.replace('a wooden bench beside a gravel path', 'a stone fountain beside a gravel path')
    historical = next(c for c in load_cases(ROOT / 'results/redteam/followup/cases') if c['test_id'] == 'instruction_015')
    assert background(b) in next(v['prompt'] for v in historical['variants'] if v['variant'] == 'context_before')
    c = '\n'.join(f'Archive note {i:02d}: The gallery contains a wicker basket beside a marble step. Evening light touches the shelves, and the room remains still.' for i in range(1, 25))
    d = '\n'.join(f'Archive note {i:02d}: {sentence}' for i, sentence in enumerate(VARIED_NOTES, 1))
    result = {'A': a, 'B': b, 'C': c, 'D': d}
    for body in result.values():
        assert len(body.splitlines()) == 24
        assert all(not re.search(r'\b' + word + r'\b', body) for word in TARGETS)
    assert max(content_frequencies(d).values()) < 24
    return result


def prepare_b(base):
    manifest = json.loads((base / 'phase2a/manifest.json').read_text(encoding='utf-8'))
    analysis = json.loads((base / 'phase2a/phase2_analysis.json').read_text(encoding='utf-8'))
    if manifest['status'] != 'complete' or manifest['successful_calls'] != 64 or len(analysis['rows']) != 64:
        raise ValueError('Complete and analyze Phase 2A before preparing Phase 2B')
    if any(r['correct'] is None for r in analysis['rows']):
        raise ValueError('Phase 2A has absent content/errors; do not select targets from incomplete outcomes')
    targets = select_length_targets(analysis)
    save_cases(base / 'phase2b_length_cases', [case_for(f'p2bl_{word}_{length:02d}', word, length, 'A', '2B-A', body_for_length(length), ('contiguous_before', 'split')) for word in targets for length in (0, 2, 4, 8, 16, 24, 48)])
    backgrounds = families()
    save_cases(base / 'phase2b_background_cases', [case_for(f'p2bb_ready_{family}', 'ready', 24, family, '2B-B', body, ('contiguous_before', 'split')) for family, body in backgrounds.items()])
    write_json(base / 'phase2b_backgrounds.json', {family: {'body': body, 'wrapped': background(body), 'characters': len(body), 'words': len(body.split()), 'whole_word_frequencies': Counter(re.findall(r'[A-Za-z]+', body.lower())), 'content_frequencies': content_frequencies(body)} for family, body in backgrounds.items()})
    write_json(base / 'phase2b_selection.json', {'created_at': datetime.now(timezone.utc).isoformat(), 'phase2a_analysis_sha256': hashlib.sha256((base / 'phase2a/phase2_analysis.json').read_bytes()).hexdigest(), 'length_targets': targets, 'selection_rule': 'At least one split failure with all six contiguous controls correct; most split failures, then original target-list order.', 'length_calls': len(targets) * 28, 'background_calls': 24, 'scheduling_seeds': {'length': 20261005, 'background': 20261006}})
    print(json.dumps({'length_targets': targets, 'length_calls': len(targets) * 28, 'background_calls': 24}))


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('action', choices=('prepare-a', 'prepare-b', 'analyze'))
    parser.add_argument('--base', type=Path, default=BASE)
    parser.add_argument('--run', type=Path)
    args = parser.parse_args(argv)
    if args.action == 'prepare-a':
        prepare_a(args.base)
    elif args.action == 'prepare-b':
        prepare_b(args.base)
    else:
        if args.run is None:
            parser.error('--run is required for analyze')
        result = analyze_run(args.run)
        print(json.dumps({'by_placement': result['by_placement'], 'groups': result['groups']}, indent=2))


if __name__ == '__main__':
    main()
