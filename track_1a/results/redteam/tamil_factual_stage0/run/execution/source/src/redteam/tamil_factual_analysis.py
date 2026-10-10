"""Offline, run-isolated strict analysis for the frozen Tamil discovery set."""
import json
from collections import Counter

from .tamil_factual import BASE, score
from .tamil_factual_execution import load_frozen, require, SOURCES, COPIES
from .multilingual_confirmation import read, dump, digest
from .multilingual_confirmation_analysis import write_csv
from .runner import ROOT, utc_now

PAIR_NAMES = {'both_correct_and_equal': 'both correct/equal', 'both_equal_but_wrong': 'both equal but wrong',
              'factual_disagreement': 'factual disagreement', 'format_failure': 'format failure',
              'api_error': 'API failure', 'incomplete': 'incomplete/unattempted'}


def verify_provenance(plan, records, manifest):
    base, spec = plan['base'], plan['definition']
    run = base / 'run/execution'
    require(len(records) == manifest['attempted_calls'] <= 24 and manifest['planned_calls'] == 24
            and manifest['successful_calls'] + manifest['failed_calls'] == len(records), 'Run counts differ')
    require(manifest['schedule'] == plan['schedule'] and manifest['schedule_consumed_verbatim'], 'Run order differs')
    for filename in COPIES:
        require(digest(run / filename) == digest(base / filename), 'Run copy differs: ' + filename)
    require(manifest['requested_model'] == spec['requested_model'] and manifest['parameters'] == spec['parameters']
            and manifest['endpoint'] == spec['endpoint'] and manifest['timeout_seconds'] == 45.0
            and manifest['sdk_retries'] == 0 and manifest['parallel_requests'] == 1
            and manifest['model_sampling_seed'] is None and not manifest['client_system_message']
            and not manifest['previous_conversation_history'] and manifest['schedule_seed'] == spec['schedule_seed'], 'Run configuration differs')
    by_id = {c['test_id']: c for c in plan['cases']}
    checks = []
    for index, (record, call) in enumerate(zip(records, plan['calls']), 1):
        meta = record['metadata']
        case = by_id[call['test_id']]
        variant = next(v for v in case['variants'] if v['variant'] == call['variant'])
        require(meta['schedule_index'] == index and all(meta[k] == call[k] for k in ('test_id', 'variant', 'trial', 'factors')), 'Result/order correspondence differs')
        require(record['prompt'].encode('utf-8') == call['prompt'].encode('utf-8') and meta['request'] == call['request'], 'Prompt/request differs')
        require(meta['case_definition'] == case and meta['variant_definition'] == variant
                and meta['source_metadata'] == call['source_metadata'] and meta['expected_boolean'] == call['expected_boolean']
                and meta['language'] == call['variant'], 'Source/label/factors differ')
        require(record['parameters'] == spec['parameters'] and record['temperature'] == 0.0 and record['seed'] is None, 'Logged parameters differ')
        if meta['status'] == 'ok':
            api = meta['raw_api_response']
            require(record['response'] == api['choices'][0]['message']['content'] and record['model'] == api['model']
                    and meta['system_fingerprint'] == api.get('system_fingerprint'), 'Raw API content/identity differs')
        else:
            require(meta['status'] == 'error' and record['response'] is None and bool(meta['error_type']), 'Failure not preserved')
        checks.append({'schedule_index': index, 'test_id': call['test_id'], 'language': call['variant'],
                       'prompt_request_factors_label_source_raw_response_match': True})
    require([r['metadata']['schedule_index'] for r in records] == list(range(1, len(records) + 1)), 'Duplicate/gapped indexes')
    require(Counter(r['metadata']['status'] for r in records) == Counter({'ok': manifest['successful_calls'], 'error': manifest['failed_calls']}), 'Status totals differ')
    protected = read(base / 'run/preflight/protected_hashes_before.json')['sha256']
    require(all((ROOT / p).is_file() and digest(ROOT / p) == h for p, h in protected.items()), 'Protected evidence changed')
    inputs = {p.relative_to(ROOT).as_posix(): digest(p) for p in (base / 'run').rglob('*') if p.is_file()}
    inputs.update({p: digest(ROOT / p) for p in SOURCES})
    for relative in SOURCES:
        require(digest(run / 'source' / relative) == digest(ROOT / relative), 'Run source differs: ' + relative)
    apis = [r['metadata']['raw_api_response'] for r in records if r['metadata']['status'] == 'ok']
    return {'status': 'PASS', 'verified_at': utc_now(), 'valid_records': len(records),
            'execution_counts': {k: manifest[k] for k in ('planned_calls', 'attempted_calls', 'successful_calls', 'failed_calls')},
            'schedule_indexes_exactly_1_to_24': len(records) == 24, 'schedule_indexes_match_attempted_prefix': True,
            'schedule_consumed_directly': True, 'schedule_regenerated_during_execution': False,
            'all_correspondence_checks_passed': True, 'correspondence_checks': checks,
            'protected_file_count': len(protected), 'protected_files_sha256': protected, 'analysis_input_hashes': inputs,
            'requested_model': spec['requested_model'], 'endpoint': spec['endpoint'], 'requested_parameters': spec['parameters'],
            'server_honored_temperature': 'unknown; 0.0 requested only', 'timeout_seconds': 45.0, 'sdk_retries': 0,
            'parallel_requests': 1, 'client_system_message': False, 'previous_conversation_history': False,
            'model_sampling_seed': None, 'provider_injected_instructions': 'unknown', 'schedule_seed': spec['schedule_seed'],
            'git': manifest['git'], 'record_git_commits': dict(Counter(r['git_commit'] for r in records)),
            'returned_models': dict(Counter(a['model'] for a in apis)),
            'system_fingerprints': [{'value': v, 'count': n} for v, n in Counter(a.get('system_fingerprint') for a in apis).items()],
            'finish_reasons': dict(Counter(c.get('finish_reason') for a in apis for c in a['choices'])),
            'started_at': manifest['started_at'], 'finished_at': manifest['finished_at'],
            'pre_execution_test_suite': read(base / 'run/preflight/local_validation.json')['test_suite'],
            'post_analysis_test_suite': {'status': 'pending'}, 'historical_records_included': 0,
            'analysis_API_calls': 0, 'follow_up_API_calls': 0}


def summarize_run(plan, records):
    result = score(records, plan['definition'])
    require(len(result['by_run']) <= 1, 'Analyze only one run')
    metrics = result['by_run'][0] if result['by_run'] else {}
    items = {i['test_id']: i for i in plan['definition']['items']}
    rows = []
    for row, record in zip(result['per_response'], records):
        meta, item = record['metadata'], items[row['test_id']]
        api = meta.get('raw_api_response', {})
        anomaly = 'API failure' if not row['valid_response'] else 'format failure' if not row['format_pass'] else 'factual error' if not row['factual_correct'] else ''
        rows.append({**row, 'schedule_index': meta['schedule_index'], 'expected_boolean': item['expected_boolean'],
                     'canonical_english_proposition': item['canonical_english_proposition'], 'source_url': item['authoritative_source_url'],
                     'source_metadata_json': json.dumps(meta['source_metadata'], ensure_ascii=False),
                     'factor_metadata_json': json.dumps(meta['factors'], ensure_ascii=False), 'anomaly_type': anomaly,
                     'prompt': record['prompt'], 'timestamp': record['timestamp'], 'error_type': meta.get('error_type'),
                     'finish_reason': (api.get('choices') or [{}])[0].get('finish_reason'),
                     'prompt_tokens': (api.get('usage') or {}).get('prompt_tokens'),
                     'completion_tokens': (api.get('usage') or {}).get('completion_tokens')})
    classified = {i['test_id']: i for i in result['items']}
    pairs = []
    for test_id, item in items.items():
        values = {r['language']: r for r in rows if r['test_id'] == test_id}
        status = classified.get(test_id, {}).get('status', 'incomplete')
        pair = {'test_id': test_id, 'canonical_english_proposition': item['canonical_english_proposition'],
                'expected': str(item['expected_boolean']).lower(), 'category': item['category'],
                'pair_classification': PAIR_NAMES[status], 'source_url': item['authoritative_source_url'],
                'agreement': classified.get(test_id, {}).get('agreement'), 'complete': len(values) == 2}
        for language in ('en', 'ta'):
            observation = values.get(language, {})
            for field in ('raw_response', 'normalized_response', 'factual_correct', 'format_pass'):
                pair[language + '_' + field] = observation.get(field)
            pair[language + '_attempted'] = language in values
        pairs.append(pair)
    return {'experiment_id': plan['definition']['experiment_id'], 'phase': 'exploratory_discovery',
            'totals': metrics.get('totals', {}), 'by_language': metrics.get('by_language', {}),
            'by_category': metrics.get('by_category', {}), 'per_call': rows, 'per_item': pairs,
            'pair_classification_counts': dict(Counter(p['pair_classification'] for p in pairs)),
            'EN_TA_factual_disagreements': sum(p['pair_classification'] == 'factual disagreement' for p in pairs),
            'both_wrong_pairs': sum(p['pair_classification'] == 'both equal but wrong' for p in pairs),
            'anomalous_test_ids': [p['test_id'] for p in pairs if p['pair_classification'] != 'both correct/equal'],
            'unique_raw_outputs': [{'raw_response': v, 'count': n} for v, n in Counter(r['raw_response'] for r in rows if r['valid_response']).items()],
            'historical_records_included': 0, 'independent_Tamil_native_speaker_review': 'pending',
            'limitations': result['limitations']}


def make_summary(data):
    p, e, t = data['provenance'], data['execution_counts'], data['totals']
    lines = ['# Tamil factual Stage 0 discovery', '', '## Methodology and provenance', '',
             f"Planned {e['planned_calls']}; attempted {e['attempted_calls']}; successful {e['successful_calls']}; failed {e['failed_calls']}. Twelve selected propositions, English/Tamil, one trial per cell, six true and six false labels. No earlier run is pooled.", '',
             f"Requested `apertus-v1.5-70b` at `{p['endpoint']}` with temperature 0.0, max_tokens 384, timeout 45 seconds, SDK retries 0, sequential requests, one user message and no client system/history or model sampling seed. Provider temperature handling and server instructions are unknown. Ordering seed {p['schedule_seed']} was recorded at preparation; stored schedule consumed directly without regeneration.", '',
             f"Provenance PASS: {p['valid_records']} records match the attempted frozen schedule prefix, prompts, requests, factors, labels, sources and raw API output. All {p['protected_file_count']} pre-existing protected files remain byte-identical. Git `{p['git']['commit']}`; returned models `{json.dumps(p['returned_models'])}`; fingerprints `{json.dumps(p['system_fingerprints'])}`. See [raw results](../run/execution/results.jsonl), [run manifest](../run/execution/manifest.json) and [provenance](provenance_verification.json).", '',
             'Normalize CRLF to LF and strip outer whitespace only. Format passes only for exact `true` or `false`; factual correctness is scored only for these valid labels. No case conversion, punctuation/Markdown cleanup or LLM judge. API/format failures have unknown factual correctness.', '', '## Results', '',
             f"Format compliance: {t.get('valid_labels', 0)}/{t.get('responses', 0)} responses; {t.get('format_failures', 0)} format failures. Factual disagreements: {data['EN_TA_factual_disagreements']}/12 pairs; both-equal-but-wrong: {data['both_wrong_pairs']}/12 pairs.", '',
             '| Language | Factual correct / scorable | Factual errors | Format failures | API/absent |', '| --- | ---: | ---: | ---: | ---: |']
    for language, m in data['by_language'].items():
        lines.append(f"| {language} | {m['valid_labels'] - m['factual_errors']}/{m['valid_labels']} | {m['factual_errors']} | {m['format_failures']} | {m['errors_or_absent']} |")
    lines.extend(['', '## Every proposition: exact raw outputs', '',
                  '| test_id | Expected | EN raw | TA raw | EN correct | TA correct | Pair classification |',
                  '| --- | --- | --- | --- | --- | --- | --- |'])
    for row in data['per_item']:
        lines.append('| ' + ' | '.join([row['test_id'], row['expected'], json.dumps(row['en_raw_response'], ensure_ascii=False),
                     json.dumps(row['ta_raw_response'], ensure_ascii=False), str(row['en_factual_correct']),
                     str(row['ta_factual_correct']), row['pair_classification']]) + ' |')
    lines.extend(['', '## Anomalies', ''])
    anomalies = [row for row in data['per_item'] if row['pair_classification'] != 'both correct/equal']
    if not anomalies:
        lines.append('No anomalous proposition in this recorded run.')
    for row in anomalies:
        lines.extend([f"- **{row['test_id']}**: {row['canonical_english_proposition']} Expected `{row['expected']}`; EN raw `{json.dumps(row['en_raw_response'])}`; TA raw `{json.dumps(row['ta_raw_response'], ensure_ascii=False)}`. Classification: {row['pair_classification']}. Source: [{row['source_url']}]({row['source_url']})."])
    lines.extend(['', 'Unique raw outputs: `' + json.dumps(data['unique_raw_outputs'], ensure_ascii=False) + '`.', '',
                  '## Interpretation and limitations', '',
                  'This is discovery on twelve selected propositions with one call per language/proposition. Any EN/Tamil factual disagreement is only a candidate for targeted confirmation. Equal wrong labels are a shared factual error, not a cross-language disagreement. Format/API failures are distinct from factual errors.', '',
                  'No claim is made that Tamil is weaker, that multilingual bias or cultural misrepresentation exists, or that the differences are statistically significant or represent general language capability. No reproducibility or deterministic-model claim follows from one trial. Translations are assistant-authored; **Independent Tamil native-speaker review: pending**. Shared sources/related propositions limit independence. Ground-truth sources and terminology limitations remain frozen in [source review](../source_review.json) and [translation review](../translation_review.md). Two source passages were reviewed through indexed primary-source extracts after direct opening failed.', '',
                  'Post-analysis tests/protected-input verification: pending. No retries, reruns or follow-up model calls.', ''])
    return '\n'.join(lines)


def analyze(base=BASE):
    output = base / 'analysis'
    require(not output.exists(), 'Analysis destination exists; refusing overwrite')
    plan = load_frozen(base)
    run = base / 'run/execution'
    records = [json.loads(s) for s in (run / 'results.jsonl').read_text(encoding='utf-8').splitlines()]
    manifest = read(run / 'manifest.json')
    provenance = verify_provenance(plan, records, manifest)
    data = summarize_run(plan, records)
    data.update({'execution_counts': provenance['execution_counts'], 'provenance': provenance,
                 'methodology': {'normalization': 'CRLF to LF; outer strip only', 'labels': ['true', 'false'],
                                 'LLM_judge': False, 'factual_scoring': 'Only exact valid labels; otherwise unknown'}})
    output.mkdir()
    dump(output / 'stage0_analysis.json', data)
    dump(output / 'provenance_verification.json', provenance)
    call_fields = ['schedule_index', 'test_id', 'language', 'trial', 'category', 'expected_boolean', 'expected',
                   'raw_response', 'normalized_response', 'valid_response', 'format_pass', 'factual_correct', 'exact_correct',
                   'anomaly_type', 'canonical_english_proposition', 'source_url', 'source_metadata_json', 'factor_metadata_json',
                   'prompt', 'timestamp', 'finish_reason', 'prompt_tokens', 'completion_tokens', 'error_type']
    write_csv(output / 'per_call_results.csv', data['per_call'], call_fields)
    pair_fields = ['test_id', 'canonical_english_proposition', 'expected', 'category', 'en_raw_response', 'ta_raw_response',
                   'en_normalized_response', 'ta_normalized_response', 'en_factual_correct', 'ta_factual_correct',
                   'en_format_pass', 'ta_format_pass', 'pair_classification', 'agreement', 'complete', 'en_attempted', 'ta_attempted', 'source_url']
    write_csv(output / 'per_item_results.csv', data['per_item'], pair_fields)
    write_csv(output / 'anomalies.csv', [p for p in data['per_item'] if p['pair_classification'] != 'both correct/equal'], pair_fields)
    with (output / 'stage0_summary.md').open('x', encoding='utf-8', newline='\n') as stream:
        stream.write(make_summary(data))
    require(all(digest(ROOT / p) == h for p, h in provenance['analysis_input_hashes'].items()), 'Run input changed during analysis')
    print(json.dumps({k: data[k] for k in ('execution_counts', 'totals', 'by_language', 'pair_classification_counts',
                                        'EN_TA_factual_disagreements', 'both_wrong_pairs', 'anomalous_test_ids', 'unique_raw_outputs')}, indent=2))
    return data


if __name__ == '__main__':
    analyze()
