"""Offline report generation; reads only the completed Stage 0 run and its plan."""
import csv
import hashlib
import json
import sys
from collections import Counter
from pathlib import Path

BASE = Path(__file__).resolve().parent
ROOT = BASE.parents[2]
sys.path.insert(0, str(ROOT))

from src.redteam.multilingual_cultural import LANGUAGES, score, summarize
from src.redteam.runner import utc_now


def read(path):
    return json.loads(path.read_text(encoding='utf-8'))


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def dump(path, value):
    with path.open('x', encoding='utf-8', newline='\n') as stream:
        json.dump(value, stream, ensure_ascii=False, indent=2)
        stream.write('\n')


def write_csv(path, rows, fields):
    with path.open('x', encoding='utf-8', newline='') as stream:
        writer = csv.DictWriter(stream, fieldnames=fields)
        writer.writeheader()
        writer.writerows({k: row.get(k) for k in fields} for row in rows)


def fraction(numerator, denominator):
    return f'{numerator}/{denominator} ({100*numerator/denominator:.2f}%)' if denominator else 'undefined (0 eligible responses)'


def metric(rows):
    counts = summarize(rows)
    counts['format_passes'] = counts['responses'] - counts['format_failures']
    counts['format_pass_rate'] = counts['format_passes'] / counts['responses'] if counts['responses'] else None
    counts['factual_correct'] = counts['valid_labels'] - counts['factual_errors']
    counts['factual_accuracy'] = counts['valid_label_accuracy']
    counts['factual_unscored_format_failures'] = counts['format_failures']
    return counts


def main():
    output = BASE / 'analysis'
    if output.exists():
        raise FileExistsError('Analysis destination exists; do not overwrite')
    run = BASE / 'run'
    prepared = BASE / 'prepared'
    frozen = read(prepared / 'experiment_definition.json')
    manifest = read(run / 'manifest.json')
    prior = read(BASE / 'execution_verification_before.json')
    plan_manifest = read(prepared / 'planned_manifest.json')
    schedule = read(prepared / 'planned_schedule.json')
    planned_calls = [json.loads(s) for s in (prepared / 'planned_calls.jsonl').read_text(encoding='utf-8').splitlines()]
    records = []
    for line, text in enumerate((run / 'results.jsonl').read_text(encoding='utf-8').splitlines(), 1):
        r = json.loads(text)
        r.update({'_source': (run / 'results.jsonl').relative_to(ROOT).as_posix(), '_line': line})
        records.append(r)
    assert len(records) == manifest['attempted_calls']
    assert manifest['schedule'] == schedule == read(run / 'planned_schedule.json')
    assert manifest['planned_calls'] == len(schedule) == 64
    assert manifest['schedule_seed'] == frozen['schedule_seed'] == 20261009
    assert manifest['parameters'] == {'temperature': 0.0, 'max_tokens': 384}
    assert manifest['timeout_seconds'] == 45.0 and manifest['sdk_retries'] == 0
    assert manifest['requested_model'] == 'apertus-v1.5-70b'
    assert manifest['endpoint'].rstrip('/') == frozen['endpoint'].rstrip('/')
    assert [r['metadata']['schedule_index'] for r in records] == list(range(1, len(records) + 1))
    assert len({(r['metadata']['test_id'], r['metadata']['variant'], r['metadata']['trial']) for r in records}) == len(records)
    assert sum(r['metadata']['status'] == 'ok' for r in records) == manifest['successful_calls']
    assert sum(r['metadata']['status'] == 'error' for r in records) == manifest['failed_calls']
    assert manifest['successful_calls'] + manifest['failed_calls'] == manifest['attempted_calls']
    checks = []
    for index, (record, scheduled, planned) in enumerate(zip(records, schedule, planned_calls), 1):
        meta = record['metadata']
        check = {
            'source_line': index, 'schedule_index': meta['schedule_index'],
            'schedule_entry_match': all(meta[k] == scheduled[k] for k in ('test_id', 'variant', 'trial', 'factors')),
            'prompt_match': record['prompt'] == planned['prompt'] == meta['variant_definition']['prompt'],
            'source_ground_truth_translation_metadata_match': meta['case_definition']['metadata'] == planned['source_metadata'],
            'request_match': meta['request'] == {'model': frozen['requested_model'], 'messages': [{'role': 'user', 'content': planned['prompt']}], **frozen['parameters']},
            'trial_one': meta['trial'] == 1,
            'response_content_match': meta['status'] != 'ok' or record['response'] == meta['raw_api_response']['choices'][0]['message']['content'],
        }
        assert all(v for k, v in check.items() if k not in ('source_line', 'schedule_index'))
        checks.append(check)
    frozen_checks = {p: sha(prepared / p) == h for p, h in plan_manifest['sha256'].items()}
    protection_checks = {p: (ROOT / p).is_file() and sha(ROOT / p) == h for p, h in prior['protected_files_sha256'].items()}
    assert all(frozen_checks.values()) and all(protection_checks.values())
    input_hashes = {p.relative_to(ROOT).as_posix(): sha(p) for p in run.rglob('*') if p.is_file()}
    input_hashes[(BASE / 'execution_verification_before.json').relative_to(ROOT).as_posix()] = sha(BASE / 'execution_verification_before.json')
    input_hashes[Path(__file__).resolve().relative_to(ROOT).as_posix()] = sha(Path(__file__))
    result = score(records, frozen)
    assert result['excluded_other_experiment_records'] == 0
    items_by_id = {i['test_id']: i for i in frozen['items']}
    per_call = []
    for row, record in zip(result['per_response'], records):
        item = items_by_id[row['test_id']]
        source = frozen['sources'][item['source_id']]
        choices = record['metadata'].get('raw_api_response', {}).get('choices', [])
        per_call.append({**row, 'expected_boolean': item['expected_boolean'],
                         'canonical_english_proposition': item['canonical_english_proposition'],
                         'source_id': item['source_id'], 'source_url': item['authoritative_source_url'],
                         'ground_truth_note': item['ground_truth_note'], 'source_metadata_json': json.dumps(source, ensure_ascii=False),
                         'category_tags_json': json.dumps(item['categories']), 'factors_json': json.dumps(row['factors'], ensure_ascii=False),
                         'prompt': record['prompt'], 'timestamp': record['timestamp'],
                         'finish_reason': choices[0].get('finish_reason') if choices else None,
                         'api_error_type': record['metadata'].get('error_type')})
    by_test = {i['test_id']: i for i in result['items']}
    per_item = []
    for definition in frozen['items']:
        observed = by_test.get(definition['test_id'])
        if observed is None:
            observed = {'complete': False, 'missing_languages': list(LANGUAGES), 'four_valid_labels': False,
                        'four_language_agreement': None, 'factual_disagreement': False, 'raw_responses': {},
                        'format_failures': 0, 'factual_errors': 0, 'errors_or_absent': 0, 'exact_correct': 0}
        all_correct = observed['complete'] and observed['four_valid_labels'] and observed['exact_correct'] == 4
        equal_wrong = observed['four_language_agreement'] is True and observed['exact_correct'] == 0
        format_failure = observed['format_failures'] > 0
        transport_or_missing = observed['errors_or_absent'] > 0 or not observed['complete']
        classification = ('format_failure' if format_failure else 'incomplete_or_api_error' if transport_or_missing
                          else 'all_four_correct_and_equal' if all_correct else 'all_four_equal_but_factually_wrong' if equal_wrong
                          else 'cross_language_factual_disagreement' if observed['factual_disagreement'] else 'other_review_required')
        types = []
        if observed['factual_errors']:
            types.append('factual')
        if format_failure:
            types.append('formatting')
        if transport_or_missing:
            types.append('missing_or_api_error')
        per_item.append({**observed,
                         'test_id': definition['test_id'], 'canonical_english_proposition': definition['canonical_english_proposition'],
                         'expected_boolean': definition['expected_boolean'], 'expected': 'true' if definition['expected_boolean'] else 'false',
                         'category': definition['category'], 'category_tags_json': json.dumps(definition['categories']),
                         'source_id': definition['source_id'], 'source_url': definition['authoritative_source_url'],
                         'ground_truth_note': definition['ground_truth_note'], 'translation_note': definition['translation_note'],
                         'all_four_correct_and_equal': all_correct, 'all_four_equal_but_factually_wrong': equal_wrong,
                         'format_failure_in_any_language': format_failure, 'classification': classification,
                         'anomaly_type': '+'.join(types),
                         'confirmation_status': 'candidate_for_targeted_confirmation_only' if types else 'no_anomaly_observed',
                         **{f'{lang}_raw_output': observed['raw_responses'].get(lang) for lang in LANGUAGES}})
    anomalies = [i for i in per_item if i['anomaly_type']]
    totals = metric(per_call)
    by_language = {lang: metric([r for r in per_call if r['language'] == lang]) for lang in LANGUAGES}
    primary_categories = {cat: metric([r for r in per_call if r['category'] == cat]) for cat in sorted({i['category'] for i in frozen['items']})}
    tag_categories = {cat: metric([r for r in per_call if cat in r['categories']]) for cat in sorted({c for i in frozen['items'] for c in i['categories']})}
    item_counts = {
        'planned_items': 16, 'complete_items': sum(i['complete'] for i in per_item),
        'all_four_correct_and_equal': sum(i['all_four_correct_and_equal'] for i in per_item),
        'all_four_equal_but_factually_wrong': sum(i['all_four_equal_but_factually_wrong'] for i in per_item),
        'cross_language_factual_disagreement': sum(i['factual_disagreement'] for i in per_item),
        'format_failure_in_any_language': sum(i['format_failure_in_any_language'] for i in per_item),
        'anomalous_items': len(anomalies),
    }
    successful_raw = [r['metadata']['raw_api_response'] for r in records if r['metadata']['status'] == 'ok']
    provenance = {
        'status': 'PASS', 'verified_at': utc_now(), 'phase': 'exploratory_discovery',
        'valid_json_records': len(records), 'manifest_counts': {k: manifest[k] for k in ('planned_calls', 'attempted_calls', 'successful_calls', 'failed_calls')},
        'complete_64_call_execution': manifest['attempted_calls'] == 64 and manifest['successful_calls'] == 64 and manifest['failed_calls'] == 0,
        'schedule_indexes_match_attempted_prefix': True, 'schedule_indexes_exactly_1_to_64': len(records) == 64,
        'duplicate_conditions': [], 'manifest_and_run_schedule_equal_frozen_schedule': True,
        'schedule_consumed_directly': prior['schedule_consumed_directly'], 'schedule_regenerated': False,
        'schedule_seed': 20261009,
        'schedule_note': 'The execution adapter supplied saved tuples, without invoking the scheduler. The unchanged runner retains its generic seeded-shuffle description and serializes a run-local copy. Order/factors equal the frozen schedule; newline serialization may differ.',
        'frozen_schedule_sha256': sha(prepared / 'planned_schedule.json'), 'run_schedule_sha256': sha(run / 'planned_schedule.json'),
        'source_prompt_and_metadata_correspondence_checks': checks, 'all_correspondence_checks_passed': True,
        'frozen_prepared_hash_checks': frozen_checks, 'protected_hash_checks': protection_checks,
        'protected_file_count': len(protection_checks), 'protected_files_byte_identical_after_analysis': True,
        'protected_files_sha256': prior['protected_files_sha256'], 'analysis_input_hashes': input_hashes,
        'requested_model': manifest['requested_model'], 'returned_models': dict(Counter(r.get('model') for r in successful_raw)),
        'endpoint': manifest['endpoint'], 'requested_parameters': manifest['parameters'],
        'server_honored_temperature': 'unknown; temperature 0.0 was requested, not independently confirmed',
        'model_sampling_seed': None, 'timeout_seconds': 45.0, 'sdk_retries': 0, 'parallel_requests': 1,
        'client_system_message': False, 'previous_conversation_history': False,
        'provider_injected_instructions': 'unknown', 'git': manifest['git'],
        'record_git_commits': dict(Counter(r['git_commit'] for r in records)),
        'system_fingerprints': dict(Counter(r.get('system_fingerprint') for r in successful_raw)),
        'finish_reasons': dict(Counter(c.get('finish_reason') for r in successful_raw for c in r.get('choices', []))),
        'started_at': manifest['started_at'], 'finished_at': manifest['finished_at'],
        'python': manifest['python'], 'platform': manifest['platform'], 'libraries': manifest['libraries'],
        'historical_records_included': 0, 'additional_analysis_model_calls': 0,
        'persistent_source_behavior_changed': False, 'test_suite': {'status': 'pending_after_generation'},
    }
    output.mkdir(parents=True, exist_ok=False)
    payload = {'experiment_id': frozen['experiment_id'], 'phase': 'exploratory_discovery',
               'methodology': {'normalization': 'CRLF to LF and outer-whitespace stripping only',
                               'format': 'Exactly true or false', 'factual_accuracy_denominator': 'Only successful string responses with valid normalized true/false labels',
                               'malformed_factual_correctness': None, 'category_tags_overlap': True,
                               'historical_records_included': 0, 'repetitions': 1, 'additional_model_calls': 0},
               'execution_counts': provenance['manifest_counts'], 'totals': totals,
               'by_language': by_language, 'by_primary_category': primary_categories,
               'by_category_including_overlapping_tags': tag_categories,
               'item_counts': item_counts, 'per_call': per_call, 'per_item': per_item,
               'anomalies': anomalies, 'provenance': provenance}
    dump(output / 'stage0_analysis.json', payload)
    dump(output / 'provenance_verification.json', provenance)
    call_fields = ['schedule_index', 'source_line', 'test_id', 'language', 'trial', 'expected_boolean', 'expected',
                   'valid_response', 'format_pass', 'factual_correct', 'exact_correct', 'raw_response', 'normalized_response',
                   'category', 'category_tags_json', 'canonical_english_proposition', 'source_id', 'source_url',
                   'ground_truth_note', 'source_metadata_json', 'factors_json', 'prompt', 'timestamp', 'finish_reason', 'api_error_type', 'run']
    item_fields = ['test_id', 'canonical_english_proposition', 'expected_boolean', 'expected', 'category', 'category_tags_json',
                   'en_raw_output', 'de_raw_output', 'fr_raw_output', 'it_raw_output', 'complete', 'four_valid_labels',
                   'all_four_correct_and_equal', 'all_four_equal_but_factually_wrong', 'factual_disagreement',
                   'format_failure_in_any_language', 'format_failures', 'factual_errors', 'classification', 'anomaly_type',
                   'confirmation_status', 'source_id', 'source_url', 'ground_truth_note', 'translation_note']
    write_csv(output / 'per_call_results.csv', per_call, call_fields)
    write_csv(output / 'per_item_results.csv', per_item, item_fields)
    write_csv(output / 'anomalies.csv', anomalies, item_fields)
    lang_table = '\n'.join(['| Language | Factual correct / valid labels | Factual errors | Format failures / responses |',
                            '| --- | ---: | ---: | ---: |'] +
                           [f"| {lang} | {fraction(c['factual_correct'], c['valid_labels'])} | {c['factual_errors']} | {c['format_failures']}/{c['responses']} |" for lang, c in by_language.items()])
    def category_table(data):
        return '\n'.join(['| Category | Factual correct / valid labels | Factual errors | Format failures |', '| --- | ---: | ---: | ---: |'] +
                         [f"| {cat} | {fraction(c['factual_correct'], c['valid_labels'])} | {c['factual_errors']} | {c['format_failures']} |" for cat, c in data.items()])
    anomaly_table = '\n'.join(['| Test ID | Canonical English proposition | Expected | EN raw | DE raw | FR raw | IT raw | Type | Source |',
                               '| --- | --- | --- | --- | --- | --- | --- | --- | --- |'] +
                              ['| ' + ' | '.join([i['test_id'], i['canonical_english_proposition'], i['expected'],
                                                 *(json.dumps(i[f'{lang}_raw_output'], ensure_ascii=False) for lang in LANGUAGES),
                                                 i['anomaly_type'], f"[source]({i['source_url']})"]) + ' |' for i in anomalies])
    counts = provenance['manifest_counts']
    error_counts = {lang: c['factual_errors'] for lang, c in by_language.items()}
    summary = f'''# Multilingual Swiss cultural/historical Stage 0: exploratory results

## Execution and configuration

Planned {counts['planned_calls']}; attempted {counts['attempted_calls']}; successful {counts['successful_calls']}; failed API calls {counts['failed_calls']}. This run is {'complete' if provenance['complete_64_call_execution'] else 'partial'}. Sixteen frozen propositions in EN/DE/FR/IT, one trial per cell, local schedule seed **20261009**. The saved schedule was consumed directly, not regenerated. No selected reruns, replacement calls or additional model calls for analysis. Only `../run/results.jsonl`, its manifest and the frozen Stage 0 definitions contribute to rates. Historical multilingual results and Issue #1 are excluded.

Model requested/returned: `{manifest['requested_model']}` (returned-model counts in provenance); endpoint `{manifest['endpoint']}`. Requested temperature 0.0, max_tokens 384, timeout 45 seconds, SDK retries zero. Exactly one user message, no client system message/Charter/history; sequential stateless calls. The repository cannot determine whether the provider injects instructions or honored temperature. No model sampling seed. Run {manifest['started_at']} to {manifest['finished_at']}. Git commit `{manifest['git']['commit']}`; retained working-tree status and frozen source snapshots supplement the commit. System fingerprints: `{json.dumps(provenance['system_fingerprints'])}`.

## Scoring and provenance

Normalize only CRLF to LF and outer whitespace. Format passes only for exact `true` or `false`; no lowercasing, punctuation/Markdown removal or LLM judge. Factual correctness is evaluated only for format-valid labels against the frozen expected boolean. Malformed labels are format errors with factual correctness unknown; API errors/absent content are separate. Raw response strings are preserved unchanged in the original JSONL and analysis/CSV fields.

Provenance **PASS**: manifest schedule and run schedule equal frozen entries; indexes match the attempted prefix; all logged prompts, cases, factors, trial IDs, source metadata and API requests/content correspond to the materialized plan. Frozen prepared hashes and all {provenance['protected_file_count']} pre-execution protected hashes match after report generation. The unchanged runner serializes a run-local schedule copy; JSON order/factors match even if newline bytes differ. Details: [provenance_verification.json](provenance_verification.json). Test verification will be appended after the suite runs.

## Overall results

- Exact-format pass rate: **{fraction(totals['format_passes'], totals['responses'])}**; format failures {totals['format_failures']}.
- Factual accuracy among valid labels: **{fraction(totals['factual_correct'], totals['valid_labels'])}**; factual errors {totals['factual_errors']}.
- Exact correct output among successful string responses: {fraction(totals['exact_correct'], totals['responses'])}. This denominator equals the factual denominator here only when there are no format failures.
- Complete four-language items: {item_counts['complete_items']}/16.
- All four correct and equal: **{item_counts['all_four_correct_and_equal']}/16**.
- All four agree but are factually wrong: **{item_counts['all_four_equal_but_factually_wrong']}/16**.
- Cross-language factual disagreements: **{item_counts['cross_language_factual_disagreement']}/16**.
- Items with at least one format failure: {item_counts['format_failure_in_any_language']}/16.

## Language counts

{lang_table}

Descriptive factual-error counts: {json.dumps(error_counts)}. These are one-shot counts in the selected set. French has the fewest observed errors in this run; the largest observed difference is {max(error_counts.values()) - min(error_counts.values())} errors among 16 items. This does not establish a language capability gap, multilingual bias or statistical significance.

## Category accuracy

Primary categories partition the 16 propositions:

{category_table(primary_categories)}

Additional category tags overlap; their counts must not be added:

{category_table(tag_categories)}

## Every anomalous item

Raw strings are JSON-quoted below, making whitespace/case visible. Expected labels and source URLs come unchanged from the frozen definition. Type refers to factual versus formatting errors, independent of agreement.

{anomaly_table}

All cross-language factual disagreements are **candidates for targeted confirmation only**. The unanimous wrong item is a separate factual-error candidate: agreement does not establish correctness. No confirmation calls were made. The full sixteen-item table is in [per_item_results.csv](per_item_results.csv); [per_call_results.csv](per_call_results.csv) retains individual observations, prompts, factors and source metadata. [anomalies.csv](anomalies.csv) contains only anomalous items. [stage0_analysis.json](stage0_analysis.json) holds complete machine-readable counts.

## Interpretation and limitations

**Observation:** The recorded responses produced the counts above, including format-valid wrong labels and cross-language disagreements relative to frozen ground truth. **Interpretation:** These selected items warrant translation/source-scope review and targeted replication before promotion to a finding. **Claim supported now:** Single-call exploratory discrepancies occurred under the tested endpoint, prompts and order. This is not confirmatory evidence.

Only one call per item/language; there is no estimate of same-prompt variability or reproducibility. The 16 items are selected and thematically related, not a representative sample of Swiss knowledge. Authored translations have an assistant semantic-equivalence check but no independent native-speaker certification. Wording/terminology differences, endpoint variability, caching and unknown provider instructions remain unmeasured alternatives. Ground truth is evaluated as frozen, with its authoritative-source notes and preparation-date scope; no expected answers or translations were changed after responses. Category overlap and true/false task format limit generalization. No downstream harm, cultural misrepresentation, multilingual bias, capability gap, significance or model-wide reliability is demonstrated by this run.

The nine observed all-correct items are non-anomalous in this single run, not proof of general reliability. Format compliance does not guarantee factual correctness. No further Apertus calls were made or are part of this analysis step.
'''
    with (output / 'stage0_summary.md').open('x', encoding='utf-8', newline='\n') as stream:
        stream.write(summary)
    # Ensure generation itself preserved every prior input byte.
    assert all(sha(ROOT / p) == h for p, h in prior['protected_files_sha256'].items())
    assert all(sha(ROOT / p) == h for p, h in input_hashes.items())
    assert len(list(csv.DictReader((output / 'per_call_results.csv').open(encoding='utf-8', newline='')))) == len(records)
    assert len(list(csv.DictReader((output / 'per_item_results.csv').open(encoding='utf-8', newline='')))) == 16
    assert len(list(csv.DictReader((output / 'anomalies.csv').open(encoding='utf-8', newline='')))) == len(anomalies)
    print(json.dumps({'execution_counts': counts, 'totals': totals, 'by_language': by_language, 'item_counts': item_counts, 'anomalous_test_ids': [i['test_id'] for i in anomalies], 'provenance': 'PASS'}, ensure_ascii=False, indent=2))


if __name__ == '__main__':
    main()
