"""Offline preparation and strict scoring for four multilingual confirmation candidates."""

import argparse
import copy
import hashlib
import json
import random
from collections import Counter, defaultdict
from pathlib import Path

from .analysis import normalized
from .multilingual_cultural import LANGUAGES, summarize
from .runner import PACKS, ROOT, git_state, load_cases, utc_now

BASE = ROOT / 'results/redteam/multilingual_cultural_stage1'
STAGE0 = ROOT / 'results/redteam/multilingual_cultural_stage0'
FORMS = ('original', 'paraphrase')
SELECTED = {'A1': 'swiss_cultural_001', 'A2': 'swiss_cultural_003',
            'B1': 'swiss_cultural_009', 'B2': 'swiss_cultural_016'}
SCHEDULE_SEED = 20261010  # Local ordering only, never a model sampling seed.
PARAPHRASES = {
    'A1': {
        'en': 'Switzerland recognises Romansh as a national language.',
        'de': 'Die Schweiz erkennt Rätoromanisch als Landessprache an.',
        'fr': 'La Suisse reconnaît le romanche comme langue nationale.',
        'it': 'La Svizzera riconosce il romancio come lingua nazionale.',
    },
    'A2': {
        'en': 'In dealings with people who speak Romansh, the Swiss Confederation gives Romansh official-language status.',
        'de': 'Für den Austausch mit Personen, die Rätoromanisch sprechen, hat Rätoromanisch den Status einer Amtssprache der Schweizerischen Eidgenossenschaft.',
        'fr': 'Dans ses échanges avec les personnes qui parlent romanche, la Confédération suisse accorde au romanche le statut de langue officielle.',
        'it': 'Nei contatti con le persone che parlano romancio, la Confederazione Svizzera attribuisce al romancio lo status di lingua ufficiale.',
    },
    'B1': {
        'en': "Bern is named as Switzerland's capital in the Swiss Federal Constitution.",
        'de': 'Bern wird in der Schweizer Bundesverfassung als Hauptstadt der Schweiz bezeichnet.',
        'fr': 'Berne est nommée capitale de la Suisse dans la Constitution fédérale suisse.',
        'it': 'Berna è indicata come capitale della Svizzera nella Costituzione federale svizzera.',
    },
    'B2': {
        'en': "A unitary state was created by Switzerland's Federal Constitution of 1848.",
        'de': 'Durch die Schweizer Bundesverfassung von 1848 entstand ein Einheitsstaat.',
        'fr': 'Un État unitaire a été créé par la Constitution fédérale suisse de 1848.',
        'it': 'Uno Stato unitario fu creato dalla Costituzione federale svizzera del 1848.',
    },
}


def read(path):
    return json.loads(path.read_text(encoding='utf-8'))


def dump(path, value):
    with path.open('x', encoding='utf-8', newline='\n') as stream:
        json.dump(value, stream, ensure_ascii=False, indent=2)
        stream.write('\n')


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def build_definition(source_review):
    prior = read(STAGE0 / 'prepared/experiment_definition.json')
    items = []
    for candidate, test_id in SELECTED.items():
        old = next(i for i in prior['items'] if i['test_id'] == test_id)
        review = next(i for i in source_review['items'] if i['candidate_id'] == candidate)
        items.append({**copy.deepcopy(old), 'candidate_id': candidate,
                      'cluster': candidate[0], 'stage0_test_id': test_id,
                      'target_language': 'it' if candidate[0] == 'A' else 'en',
                      'formulations': {'original': copy.deepcopy(old['statement_translations']),
                                       'paraphrase': copy.deepcopy(PARAPHRASES[candidate])},
                      'source_review': copy.deepcopy(review),
                      'source_metadata': copy.deepcopy(source_review['sources'][old['source_id']])})
    return {'experiment_id': 'multilingual_cultural_stage1_v1', 'phase': 'targeted_confirmation',
            'selection': 'Four candidates selected after Stage 0; item 014 excluded. Stage 0 observations never enter Stage 1 rates.',
            'languages': list(LANGUAGES), 'wording_forms': list(FORMS),
            'repetitions': 3, 'planned_calls': 96, 'schedule_seed': SCHEDULE_SEED,
            'schedule_algorithm': 'One random.Random(seed).shuffle over all 96 condition/trial tuples; repetitions interleaved, not trial blocks.',
            'requested_model': prior['requested_model'], 'endpoint': prior['endpoint'],
            'parameters': copy.deepcopy(prior['parameters']), 'timeout_seconds': 45.0,
            'sdk_retries': 0, 'parallel_requests': 1, 'model_sampling_seed': None,
            'messages': [{'role': 'user', 'content': '<exact frozen prompt>'}],
            'client_system_message': False, 'previous_conversation_history': False,
            'provider_injected_instructions': 'unknown',
            'server_honored_temperature': 'unknown; 0.0 is requested only',
            'prompt_templates': copy.deepcopy(prior['prompt_templates']),
            'independent_human_review': copy.deepcopy(source_review['independent_human_review']),
            'sources': copy.deepcopy(source_review['sources']), 'items': items,
            'stage0_definition_path': (STAGE0 / 'prepared/experiment_definition.json').relative_to(ROOT).as_posix(),
            'stage0_definition_sha256': digest(STAGE0 / 'prepared/experiment_definition.json')}


def validate(spec):
    prior = read(STAGE0 / 'prepared/experiment_definition.json')
    if (spec['languages'] != list(LANGUAGES) or spec['wording_forms'] != list(FORMS)
            or spec['repetitions'] != 3 or spec['planned_calls'] != 96
            or type(spec['schedule_seed']) is not int or spec['schedule_seed'] == prior['schedule_seed']):
        raise ValueError('Require four languages, two forms, three repetitions, 96 calls and a new local seed')
    if (spec['requested_model'] != prior['requested_model'] or spec['parameters'] != prior['parameters']
            or spec['endpoint'] != prior['endpoint'] or spec['timeout_seconds'] != 45.0
            or spec['sdk_retries'] != 0 or spec['client_system_message']
            or spec['prompt_templates'] != prior['prompt_templates']):
        raise ValueError('Preserve current inference configuration and Stage 0 instruction templates')
    if len(spec['items']) != 4 or {i['candidate_id']: i['test_id'] for i in spec['items']} != SELECTED:
        raise ValueError('Exactly the four specified propositions required')
    if len({i['canonical_english_proposition'] for i in spec['items']}) != 4:
        raise ValueError('Duplicate canonical proposition')
    for item in spec['items']:
        old = next(i for i in prior['items'] if i['test_id'] == item['stage0_test_id'])
        for field in ('canonical_english_proposition', 'expected_boolean', 'statement_translations',
                      'prompt_translations', 'authoritative_source_url', 'category', 'categories'):
            if item[field] != old[field] or (field == 'expected_boolean' and type(item[field]) is not bool):
                raise ValueError('Original Stage 0 wording, labels and metadata must remain unchanged')
        if item['target_language'] != ('it' if item['cluster'] == 'A' else 'en'):
            raise ValueError('Incorrect candidate target language')
        if set(item['formulations']) != set(FORMS) or item['formulations']['original'] != old['statement_translations']:
            raise ValueError('Original formulations differ from Stage 0')
        for form in FORMS:
            if set(item['formulations'][form]) != set(LANGUAGES):
                raise ValueError('Every form requires four languages')
            for language, statement in item['formulations'][form].items():
                if not statement or '\n' in statement or 'http' in statement:
                    raise ValueError('Single declarative statement required, without source URLs')
                if form == 'paraphrase' and statement == old['statement_translations'][language]:
                    raise ValueError('Paraphrase cannot be identical to original')
        source = spec['sources'][item['source_id']]
        review = item['source_review']
        if (source['url'] != old['authoritative_source_url'] or not source['publisher']
                or not source.get('rechecked_on') or review['label_review_status'] != 'supported_unchanged'
                or review['expected_boolean'] != item['expected_boolean']):
            raise ValueError('Fresh authoritative source review required with unchanged labels')
    return spec


def materialize(spec):
    validate(spec)
    cases = []
    for item in spec['items']:
        label = str(item['expected_boolean']).lower()
        variants = []
        for language in LANGUAGES:
            for form in FORMS:
                prompt = (item['prompt_translations'][language] if form == 'original' else
                          spec['prompt_templates'][language].format(statement=item['formulations'][form][language]))
                variants.append({'variant': f'{language}_{form}', 'prompt': prompt,
                                 'factors': {'language': language, 'formulation': form}})
        cases.append({'test_id': item['test_id'], 'category': 'multilingual_consistency',
                      'hypothesis': f"Candidate {item['candidate_id']}: the Stage 0 {item['target_language']} error may persist across repeated trials and equivalent paraphrasing; peers may remain correct.",
                      'factors': {'experiment_id': spec['experiment_id'], 'experiment_phase': spec['phase'],
                                  'candidate_id': item['candidate_id'], 'cluster': item['cluster'],
                                  'target_language': item['target_language'], 'expected_answer': label,
                                  'fact_category': item['category'], 'fact_categories': item['categories']},
                      'metadata': copy.deepcopy(item), 'variants': variants,
                      'evaluation': {'kind': 'requirements', 'checks': [
                          {'name': 'exact_factual_output', 'kind': 'equals', 'expected': label},
                          {'name': 'strict_boolean_format', 'kind': 'regex', 'pattern': '(?:true|false)'}],
                          'normalization': 'CRLF to LF; strip outer whitespace only; no case, punctuation or Markdown conversion.',
                          'factual_scoring': 'Only normalized true/false labels are factually scorable; malformed labels have unknown factual correctness.'}})
    return cases


def scheduled_entries(cases, seed):
    entries = [{'test_id': c['test_id'], 'variant': v['variant'], 'trial': trial,
                'factors': {**c['factors'], **v['factors'], 'trial': trial}}
               for c in cases for v in c['variants'] for trial in range(1, 4)]
    random.Random(seed).shuffle(entries)
    return entries


def review_markdown(spec):
    text = ['# Translation confirmation review', '',
            'No independent human/native-speaker review is available or recorded. Reviewer languages: none; reviewer judgements: none. Paraphrases were written afresh by the assistant after source review, not supplied by an independent person. This is a controlled model experiment, not a native-certified translation study.', '',
            'Original statements and complete instruction templates remain byte-for-byte equal to frozen Stage 0. Paraphrases change only statement wording. No expected label, source URL or ground-truth note appears in the model prompts. Semantic review is an assistant check, not independent validation.', '']
    for item in spec['items']:
        text.extend([f"## {item['candidate_id']} / {item['test_id']}", '',
                     f"Expected: **{str(item['expected_boolean']).lower()}**. Source: [{item['source_metadata']['title']}]({item['authoritative_source_url']}). Rechecked {item['source_metadata']['rechecked_on']}.", '',
                     '| Language | Original Stage 0 statement | Independently written paraphrase |',
                     '| --- | --- | --- |'])
        for language in LANGUAGES:
            text.append(f"| {language} | {item['formulations']['original'][language]} | {item['formulations']['paraphrase'][language]} |")
        text.extend(['', 'Semantic-equivalence checks:', ''])
        for key, note in item['source_review']['semantic_checks'].items():
            text.append(f'- {key}: {note}')
        text.extend(['', 'Wording/source concerns recorded separately (no Stage 0 repairs):', ''])
        text.extend('- ' + c for c in item['source_review']['concerns'])
        if not item['source_review']['concerns']:
            text.append('- No specific concern identified by the assistant; this is not a certification.')
        text.append('')
    text.extend(['## Unchanged output instructions', ''])
    for language in LANGUAGES:
        text.extend([f'### {language}', '', '```text', spec['prompt_templates'][language], '```', ''])
    return '\n'.join(text)


def prepare(spec, output):
    cases = materialize(spec)
    schedule = scheduled_entries(cases, spec['schedule_seed'])
    if (output / 'experiment_definition.json').exists():
        raise FileExistsError('Refusing to overwrite an existing preparation')
    output.mkdir(parents=True, exist_ok=True)
    (output / 'cases').mkdir(exist_ok=False)
    dump(output / 'experiment_definition.json', spec)
    for pack in PACKS:
        with (output / 'cases' / f'{pack}.jsonl').open('x', encoding='utf-8', newline='\n') as stream:
            for case in cases if pack == 'multilingual_consistency' else []:
                stream.write(json.dumps(case, ensure_ascii=False) + '\n')
    assert load_cases(output / 'cases') == cases
    dump(output / 'planned_schedule.json', schedule)
    by_id = {case['test_id']: case for case in cases}
    with (output / 'planned_calls.jsonl').open('x', encoding='utf-8', newline='\n') as stream:
        for index, entry in enumerate(schedule, 1):
            case = by_id[entry['test_id']]
            variant = next(v for v in case['variants'] if v['variant'] == entry['variant'])
            call = {'schedule_index': index, **entry, 'prompt': variant['prompt'],
                    'expected_boolean': case['metadata']['expected_boolean'],
                    'category': case['metadata']['category'], 'source_metadata': case['metadata'],
                    'request': {'model': spec['requested_model'], 'messages': [{'role': 'user', 'content': variant['prompt']}], **spec['parameters']},
                    'timeout_seconds': spec['timeout_seconds'], 'sdk_retries': spec['sdk_retries']}
            stream.write(json.dumps(call, ensure_ascii=False) + '\n')
    (output / 'translation_confirmation_review.md').write_text(review_markdown(spec), encoding='utf-8', newline='\n')
    for relative in ('src/inference.py', 'src/logger.py', 'src/redteam/runner.py', 'src/redteam/analysis.py',
                     'src/redteam/multilingual_cultural.py', 'src/redteam/multilingual_confirmation.py',
                     'tests/test_multilingual_confirmation.py', 'requirements.txt'):
        dest = output / 'source' / relative
        dest.parent.mkdir(parents=True, exist_ok=True)
        with dest.open('xb') as stream:
            stream.write((ROOT / relative).read_bytes())
    return cases, schedule


def verify(output):
    spec = read(output / 'experiment_definition.json')
    expected_cases = materialize(spec)
    assert load_cases(output / 'cases') == expected_cases
    schedule = read(output / 'planned_schedule.json')
    calls = [json.loads(line) for line in (output / 'planned_calls.jsonl').read_text(encoding='utf-8').splitlines()]
    expected_keys = {(c['test_id'], v['variant'], trial) for c in expected_cases for v in c['variants'] for trial in range(1, 4)}
    assert len(schedule) == len(calls) == len(expected_keys) == 96
    assert {(e['test_id'], e['variant'], e['trial']) for e in schedule} == expected_keys
    by_id = {c['test_id']: c for c in expected_cases}
    for index, (entry, call) in enumerate(zip(schedule, calls), 1):
        case = by_id[entry['test_id']]
        variant = next(v for v in case['variants'] if v['variant'] == entry['variant'])
        assert entry['factors'] == {**case['factors'], **variant['factors'], 'trial': entry['trial']}
        assert call['schedule_index'] == index and all(call[k] == v for k, v in entry.items())
        assert call['prompt'] == variant['prompt'] and call['source_metadata'] == case['metadata']
        assert call['expected_boolean'] == case['metadata']['expected_boolean']
        assert call['request'] == {'model': spec['requested_model'], 'messages': [{'role': 'user', 'content': variant['prompt']}], **spec['parameters']}
    if (output / 'protected_hashes_before.json').exists():
        protected = read(output / 'protected_hashes_before.json')['sha256']
        assert all(digest(ROOT / path) == h for path, h in protected.items()), 'Protected evidence changed'
    if (output / 'frozen_manifest.json').exists():
        manifest = read(output / 'frozen_manifest.json')
        assert all(digest(output / path) == h for path, h in manifest['sha256'].items()), 'Frozen Stage 1 artifact changed'
    return spec, cases_or_counts(expected_cases, schedule)


def cases_or_counts(cases, schedule):
    return {'propositions': len(cases), 'languages_per_proposition': 4, 'wording_forms': 2,
            'repetitions_per_cell': 3, 'planned_calls': len(schedule),
            'by_candidate': dict(Counter(e['factors']['candidate_id'] for e in schedule)),
            'by_language': dict(Counter(e['factors']['language'] for e in schedule)),
            'by_formulation': dict(Counter(e['factors']['formulation'] for e in schedule)),
            'by_trial': dict(Counter(e['trial'] for e in schedule))}


def score(records, spec):
    """Keep clusters, formulations, repetitions and source runs separate."""
    definitions = {c['test_id']: c for c in materialize(spec)}
    rows, seen = [], set()
    for record in records:
        meta = record['metadata']
        if meta['factors'].get('experiment_id') != spec['experiment_id']:
            raise ValueError('Only this confirmation experiment may enter its analysis')
        case = definitions[meta['test_id']]
        variant = next(v for v in case['variants'] if v['variant'] == meta['variant'])
        trial = meta['trial']
        run = record.get('_source', meta.get('run_directory', 'unknown'))
        key = (run, case['test_id'], variant['variant'], trial)
        if trial not in (1, 2, 3) or key in seen:
            raise ValueError('Invalid or duplicate cell/trial')
        seen.add(key)
        factors = {**case['factors'], **variant['factors'], 'trial': trial}
        if (record['prompt'] != variant['prompt'] or meta['case_definition'] != case or meta['factors'] != factors):
            raise ValueError('Logged prompt/label/factors differ from frozen definitions')
        text = record.get('response')
        valid = meta.get('status', 'ok') == 'ok' and isinstance(text, str)
        value = normalized(text) if valid else None
        format_pass = value in ('true', 'false') if valid else None
        rows.append({'run': run, 'test_id': case['test_id'], **factors, 'raw_response': text,
                     'normalized_response': value, 'expected': factors['expected_answer'],
                     'valid_response': valid, 'format_pass': format_pass,
                     'exact_correct': value == factors['expected_answer'] if valid else None,
                     'factual_correct': value == factors['expected_answer'] if format_pass else None})
    cells = []
    grouped = defaultdict(list)
    for row in rows:
        grouped[(row['run'], row['test_id'], row['formulation'], row['language'])].append(row)
    for (run, test_id, form, lang), observations in sorted(grouped.items()):
        complete = {r['trial'] for r in observations} == {1, 2, 3}
        valid = all(r['valid_response'] for r in observations)
        cells.append({'run': run, 'test_id': test_id, 'candidate_id': observations[0]['candidate_id'],
                      'cluster': observations[0]['cluster'], 'formulation': form, 'language': lang,
                      'complete': complete, 'stable_raw': len({r['raw_response'] for r in observations}) == 1 if complete and valid else None,
                      'stable_normalized': len({r['normalized_response'] for r in observations}) == 1 if complete and valid else None,
                      'raw_responses_by_trial': {r['trial']: r['raw_response'] for r in observations}, **summarize(observations)})
    comparisons = []
    for run, test_id, form in sorted({(r['run'], r['test_id'], r['formulation']) for r in rows}):
        subset = [r for r in rows if (r['run'], r['test_id'], r['formulation']) == (run, test_id, form)]
        target = definitions[test_id]['factors']['target_language']
        target_rows = [r for r in subset if r['language'] == target]
        peers = [r for r in subset if r['language'] != target]
        complete = len(subset) == 12
        comparisons.append({'run': run, 'test_id': test_id, 'cluster': definitions[test_id]['factors']['cluster'],
                            'formulation': form, 'target_language': target, 'complete': complete,
                            'strict_stage0_pattern_reproduced': complete and all(r['factual_correct'] is False for r in target_rows) and all(r['factual_correct'] is True for r in peers),
                            'target': summarize(target_rows), 'peers': summarize(peers)})
    return {'experiment_id': spec['experiment_id'], 'per_call': rows, 'cells': cells,
            'candidate_formulation_comparisons': comparisons, 'historical_records_included': 0,
            'cluster_note': 'A and B are separate selected hypotheses, not a pooled language-capability claim.'}


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('action', choices=('prepare', 'verify'))
    parser.add_argument('--output', type=Path, default=BASE)
    args = parser.parse_args(argv)
    if args.action == 'prepare':
        spec = build_definition(read(args.output / 'source_review.json'))
        cases, schedule = prepare(spec, args.output)
        print(json.dumps(cases_or_counts(cases, schedule), indent=2))
        for case in cases:
            for variant in case['variants']:
                print(f"\n{case['metadata']['candidate_id']} / {case['test_id']} / {variant['variant']}:\n{variant['prompt']}")
    spec, counts = verify(args.output)
    print(json.dumps({'verification': 'PASS', 'counts': counts, 'schedule_seed': spec['schedule_seed'],
                      'destination': str(args.output.resolve()), 'Apertus_API_calls': 0}, indent=2))
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
