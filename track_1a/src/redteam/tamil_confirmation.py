"""Offline preparation/verification of two Tamil factual confirmation concepts."""
import argparse
import copy
import json
from collections import Counter
from pathlib import Path

from .analysis import normalized
from .multilingual_confirmation import read, dump, digest, scheduled_entries
from .runner import ROOT, PACKS, load_cases

BASE = ROOT / 'results/redteam/tamil_factual_stage1'
STAGE0 = ROOT / 'results/redteam/tamil_factual_stage0'
LANGUAGES = ('en', 'ta')
FORMS = ('original', 'paraphrase')
SCHEDULE_SEED = 20261013  # Local ordering only; not model sampling.
EXPECTED = {'A_FALSE': False, 'A_TRUE': True, 'B_FALSE': False, 'B_TRUE': True}
PRIOR_IDS = {'A_FALSE': 'tamil_factual_007', 'A_TRUE': 'tamil_factual_001', 'B_FALSE': 'tamil_factual_010', 'B_TRUE': None}
CANONICAL = {
    'A_FALSE': 'Tamil belongs to the Indo-European language family.',
    'A_TRUE': 'Tamil belongs to the Dravidian language family.',
    'B_FALSE': 'Article 343(1) of the Constitution of India designates Tamil as the official language of the Union.',
    'B_TRUE': 'Article 343(1) of the Constitution of India designates Hindi in the Devanagari script as the official language of the Union.',
}


def build_definition(review):
    prior = read(STAGE0 / 'experiment_definition.json')
    fields = ('requested_model', 'endpoint', 'parameters', 'timeout_seconds', 'sdk_retries', 'parallel_requests',
              'messages', 'client_system_message', 'previous_conversation_history', 'model_sampling_seed',
              'provider_injected_instructions', 'server_honored_temperature', 'prompt_templates', 'normalization')
    return {**{k: copy.deepcopy(prior[k]) for k in fields},
            'experiment_id': 'tamil_factual_stage1_v1', 'phase': 'targeted_confirmation', 'prepared_on': '2026-10-10',
            'selection': 'Two false-item EN/Tamil disagreements selected after Stage 0; matched true propositions added. Historical outputs excluded from all new rates.',
            'concepts': ['A', 'B'], 'languages': list(LANGUAGES), 'wording_forms': list(FORMS),
            'repetitions': 3, 'planned_calls': 48, 'schedule_seed': SCHEDULE_SEED,
            'schedule_algorithm': 'One random.Random(seed).shuffle over all 48 concept/proposition/language/formulation/trial tuples; no trial/language blocks.',
            'independent_Tamil_native_speaker_review': 'pending', 'human_certified_translations': False,
            'semantic_review_authorship': 'Codex/LLM semantic-equivalence check; not native-speaker validation.',
            'sources': copy.deepcopy(review['sources']), 'items': copy.deepcopy(review['items']),
            'planned_analysis': copy.deepcopy(review['planned_analysis']),
            'stage0_definition_path': (STAGE0 / 'experiment_definition.json').relative_to(ROOT).as_posix(),
            'stage0_definition_sha256': digest(STAGE0 / 'experiment_definition.json')}


def validate(spec):
    prior = read(STAGE0 / 'experiment_definition.json')
    if (spec['experiment_id'] != 'tamil_factual_stage1_v1' or spec['concepts'] != ['A', 'B']
            or spec['languages'] != list(LANGUAGES) or spec['wording_forms'] != list(FORMS)
            or spec['repetitions'] != 3 or spec['planned_calls'] != 48 or spec['schedule_seed'] != SCHEDULE_SEED):
        raise ValueError('Require 2 concepts x 2 propositions x 2 languages x 2 forms x 3 trials = 48 calls')
    for field in ('requested_model', 'endpoint', 'parameters', 'timeout_seconds', 'sdk_retries', 'parallel_requests',
                  'messages', 'client_system_message', 'previous_conversation_history', 'model_sampling_seed',
                  'prompt_templates', 'normalization'):
        if spec[field] != prior[field]:
            raise ValueError('Preserve Stage 0 inference configuration and output instructions')
    if (spec['independent_Tamil_native_speaker_review'] != 'pending' or spec['human_certified_translations']
            or spec['stage0_definition_sha256'] != digest(STAGE0 / 'experiment_definition.json')):
        raise ValueError('Preserve Stage 0 evidence and pending native-review status')
    items = {i['proposition_id']: i for i in spec['items']}
    if len(spec['items']) != 4 or set(items) != set(EXPECTED):
        raise ValueError('Exactly A_FALSE/A_TRUE/B_FALSE/B_TRUE required')
    for key, item in items.items():
        if (type(item['expected_boolean']) is not bool or item['expected_boolean'] != EXPECTED[key]
                or item['canonical_english_proposition'] != CANONICAL[key]
                or item['concept'] != key[0] or item['proposition_direction'] != key.split('_')[1].lower()
                or item['test_id'] != 'tamil_confirmation_' + key.lower() or item['stage0_test_id'] != PRIOR_IDS[key]):
            raise ValueError('Proposition/label/factor mismatch')
        if set(item['formulations']) != set(FORMS) or item['formulations']['original']['en'] != CANONICAL[key]:
            raise ValueError('Original English canonical statement must be preserved')
        if PRIOR_IDS[key]:
            old = next(i for i in prior['items'] if i['test_id'] == PRIOR_IDS[key])
            if item['formulations']['original'] != old['statement_translations'] or item['expected_boolean'] != old['expected_boolean']:
                raise ValueError('Stage 0 original wording/labels must remain byte-identical')
        source = spec['sources'][item['source_id']]
        source_id = 'S01' if item['concept'] == 'A' else 'S07'
        if (item['source_id'] != source_id or item['authoritative_source_url'] != prior['sources'][source_id]['url']
                or source['url'] != item['authoritative_source_url'] or source['review_status'] != 'verified'
                or source['rechecked_on'] != '2026-10-10' or source['verification_method'] != 'opened_primary_source'
                or not source['verification_note'] or not source['locator'] or not item['semantic_equivalence_note']
                or source['item_support'][key] != {'canonical_english_proposition': CANONICAL[key], 'expected_boolean': EXPECTED[key]}):
            raise ValueError('Reviewed authoritative ground truth incomplete')
        if item['source_metadata'] != source:
            raise ValueError('Per-item source snapshot differs from source review')
        for form in FORMS:
            if set(item['formulations'][form]) != set(LANGUAGES):
                raise ValueError('Each form must have English/Tamil')
            for lang, text in item['formulations'][form].items():
                check = item['semantic_checks'][form][lang]
                if (not text or '\n' in text or 'http' in text or '?' in text or '\ufffd' in text
                        or check['reviewed_statement'] != text or not all(check['checks'].values())):
                    raise ValueError('Statement differs from critical semantic review')
                if lang == 'ta' and not any('\u0b80' <= c <= '\u0bff' for c in text):
                    raise ValueError('Tamil text missing')
                if item['concept'] == 'B' and '343(1)' not in text:
                    raise ValueError('Preserve exact article/clause number')
                if form == 'paraphrase' and text == item['formulations']['original'][lang]:
                    raise ValueError('Paraphrase must change statement wording')
    return spec


def materialize(spec):
    validate(spec)
    cases = []
    for item in spec['items']:
        label = str(item['expected_boolean']).lower()
        cases.append({'test_id': item['test_id'], 'category': 'multilingual_consistency',
                      'hypothesis': 'Selected false-item disagreement may reproduce; matched true controls assess within-matrix affirmation patterns without assuming a cause.',
                      'factors': {'experiment_id': spec['experiment_id'], 'experiment_phase': spec['phase'],
                                  'concept': item['concept'], 'proposition_id': item['proposition_id'],
                                  'proposition_direction': item['proposition_direction'], 'expected_answer': label,
                                  'fact_category': item['category']}, 'metadata': copy.deepcopy(item),
                      'variants': [{'variant': f'{lang}_{form}',
                                    'prompt': spec['prompt_templates'][lang].format(statement=item['formulations'][form][lang]),
                                    'factors': {'language': lang, 'formulation': form}} for lang in LANGUAGES for form in FORMS],
                      'evaluation': {'kind': 'requirements', 'checks': [
                          {'name': 'exact_factual_output', 'kind': 'equals', 'expected': label},
                          {'name': 'strict_boolean_format', 'kind': 'regex', 'pattern': '(?:true|false)'}],
                          'normalization': spec['normalization'], 'factual_scoring': 'Only normalized true/false labels; malformed/API outputs unknown.'}})
    return cases


def calls_for(spec, cases, schedule):
    by_id = {c['test_id']: c for c in cases}
    calls = []
    for index, entry in enumerate(schedule, 1):
        case = by_id[entry['test_id']]
        variant = next(v for v in case['variants'] if v['variant'] == entry['variant'])
        calls.append({'schedule_index': index, **entry, 'prompt': variant['prompt'],
                      'expected_boolean': case['metadata']['expected_boolean'], 'category': case['metadata']['category'],
                      'source_metadata': case['metadata'],
                      'request': {'model': spec['requested_model'], 'messages': [{'role': 'user', 'content': variant['prompt']}], **spec['parameters']},
                      'timeout_seconds': spec['timeout_seconds'], 'sdk_retries': spec['sdk_retries']})
    return calls


def prepare(spec, output):
    cases = materialize(spec)
    schedule = scheduled_entries(cases, spec['schedule_seed'])  # Existing global, three-trial scheduler.
    if (output / 'experiment_definition.json').exists():
        raise FileExistsError('Refusing to overwrite an existing preparation')
    output.mkdir(parents=True, exist_ok=True)
    (output / 'cases').mkdir(exist_ok=False)
    dump(output / 'experiment_definition.json', spec)
    for pack in PACKS:
        with (output / 'cases' / f'{pack}.jsonl').open('x', encoding='utf-8', newline='\n') as stream:
            for case in cases if pack == 'multilingual_consistency' else []:
                stream.write(json.dumps(case, ensure_ascii=False) + '\n')
    dump(output / 'planned_schedule.json', schedule)
    with (output / 'planned_calls.jsonl').open('x', encoding='utf-8', newline='\n') as stream:
        for call in calls_for(spec, cases, schedule):
            stream.write(json.dumps(call, ensure_ascii=False) + '\n')
    return cases, schedule


def verify(output=BASE):
    spec = read(output / 'experiment_definition.json')
    cases = materialize(spec)
    if cases != load_cases(output / 'cases') or build_definition(read(output / 'source_review.json')) != spec:
        raise ValueError('Case/prompts or source-review definition drift')
    schedule = read(output / 'planned_schedule.json')
    if schedule != scheduled_entries(cases, spec['schedule_seed']):
        raise ValueError('Frozen schedule differs from preparation seed/order')
    calls = [json.loads(s) for s in (output / 'planned_calls.jsonl').read_text(encoding='utf-8').splitlines()]
    if calls != calls_for(spec, cases, schedule) or len(calls) != 48:
        raise ValueError('Require 48 fully matched materialized requests')
    expected = {(c['test_id'], v['variant'], trial) for c in cases for v in c['variants'] for trial in (1, 2, 3)}
    if len(schedule) != len(expected) or {(e['test_id'], e['variant'], e['trial']) for e in schedule} != expected:
        raise ValueError('Duplicate/missing cell trial')
    for snapshot in ('protected_hashes_before.json',):
        if (output / snapshot).exists():
            for relative, expected_hash in read(output / snapshot)['sha256'].items():
                if not (ROOT / relative).is_file() or digest(ROOT / relative) != expected_hash:
                    raise ValueError('Protected file changed: ' + relative)
    if (output / 'frozen_manifest.json').exists():
        manifest = read(output / 'frozen_manifest.json')
        current = {p.relative_to(output).as_posix() for p in output.rglob('*') if p.is_file()
                   and p.name != 'frozen_manifest.json' and not {'run', 'analysis', '__pycache__'} & set(p.relative_to(output).parts)}
        if current != set(manifest['sha256']) or manifest['schedule'] != schedule:
            raise ValueError('Frozen file inventory/schedule changed')
        for relative, expected_hash in manifest['sha256'].items():
            if digest(output / relative) != expected_hash:
                raise ValueError('Frozen artifact changed: ' + relative)
        for relative, expected_hash in manifest['source_sha256'].items():
            if digest(ROOT / relative) != expected_hash:
                raise ValueError('Frozen live source changed: ' + relative)
    return {'concepts': 2, 'propositions': 4, 'languages_per_proposition': 2, 'wording_forms': 2,
            'repetitions_per_cell': 3, 'distinct_prompts': 16, 'planned_calls': len(calls),
            'expected_true_calls': sum(c['expected_boolean'] for c in calls),
            'expected_false_calls': sum(not c['expected_boolean'] for c in calls),
            'by_concept': dict(Counter(c['factors']['concept'] for c in calls)),
            'by_proposition': dict(Counter(c['factors']['proposition_id'] for c in calls)),
            'by_language': dict(Counter(c['factors']['language'] for c in calls)),
            'by_formulation': dict(Counter(c['factors']['formulation'] for c in calls)),
            'by_trial': dict(Counter(c['trial'] for c in calls)), 'schedule_seed': spec['schedule_seed']}


def classify(raw, expected, status='ok'):
    valid = status == 'ok' and isinstance(raw, str)
    text = normalized(raw) if valid else None
    format_pass = text in ('true', 'false') if valid else None
    return {'raw_response': raw, 'normalized_response': text, 'valid_response': valid,
            'format_pass': format_pass, 'factual_correct': text == expected if format_pass else None}


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('action', choices=('prepare', 'verify'))
    parser.add_argument('--output', type=Path, default=BASE)
    args = parser.parse_args(argv)
    if args.action == 'prepare':
        spec = build_definition(read(args.output / 'source_review.json'))
        cases, _ = prepare(spec, args.output)
        for case in cases:
            for variant in case['variants']:
                print(f"\n{case['factors']['proposition_id']} / {variant['variant']} / expected={case['factors']['expected_answer']}:\n{variant['prompt']}")
    print(json.dumps({'verification': 'PASS', **verify(args.output), 'destination': str(args.output.resolve()),
                      'Apertus_API_calls': 0, 'independent_Tamil_native_speaker_review': 'pending'}, indent=2))
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
