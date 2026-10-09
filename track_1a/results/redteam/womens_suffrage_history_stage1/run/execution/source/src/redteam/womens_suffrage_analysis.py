"""Offline, run-isolated scoring of the 1959 women's-suffrage confirmation."""

import json
from collections import Counter

from .womens_suffrage_history import BASE, LANGUAGES, FORMS, classify
from .womens_suffrage_execution import load_frozen, require, SOURCES
from .multilingual_confirmation import read, dump, digest
from .multilingual_confirmation_analysis import metrics, write_csv
from .runner import ROOT, utc_now


def verify_provenance(plan, records, manifest):
    base, spec = plan['base'], plan['definition']
    run = base / 'run/execution'
    require(len(records) == manifest['attempted_calls'] <= 48
            and manifest['planned_calls'] == 48
            and manifest['successful_calls'] + manifest['failed_calls'] == len(records), 'Run counts mismatch')
    require(manifest['schedule'] == plan['schedule'] and manifest['schedule_consumed_verbatim'], 'Run order differs')
    for filename in ('planned_schedule.json', 'planned_calls.jsonl', 'experiment_definition.json', 'source_review.json',
                     'translation_review.md', 'preregistered_plan.md', 'frozen_manifest.json'):
        require(digest(run / filename) == digest(base / filename), 'Run copy differs: ' + filename)
    require(manifest['requested_model'] == spec['requested_model'] and manifest['parameters'] == spec['parameters']
            and manifest['endpoint'] == spec['endpoint'] and manifest['timeout_seconds'] == 45.0
            and manifest['sdk_retries'] == 0 and manifest['parallel_requests'] == 1
            and manifest['model_sampling_seed'] is None and not manifest['client_system_message']
            and not manifest['previous_conversation_history'] and manifest['schedule_seed'] == spec['schedule_seed'],
            'Run configuration mismatch')
    by_id = {c['test_id']: c for c in plan['cases']}
    checks = []
    for index, (record, call) in enumerate(zip(records, plan['calls']), 1):
        meta = record['metadata']
        case = by_id[call['test_id']]
        variant = next(v for v in case['variants'] if v['variant'] == call['variant'])
        require(meta['schedule_index'] == index and all(meta[k] == call[k] for k in ('test_id', 'variant', 'trial', 'factors')),
                'Result/schedule correspondence mismatch')
        require(record['prompt'] == call['prompt'] and meta['request'] == call['request'], 'Recorded prompt/request mismatch')
        require(meta['case_definition'] == case and meta['variant_definition'] == variant
                and meta['source_metadata'] == call['source_metadata'] and meta['expected_boolean'] == call['expected_boolean'],
                'Recorded definition/source/label differs')
        require(all(meta[k] == call['factors'][k] for k in ('proposition_id', 'language', 'formulation')),
                'Recorded direct factors differ')
        require(record['parameters'] == spec['parameters'] and record['temperature'] == 0.0 and record['seed'] is None,
                'Recorded parameters differ')
        if meta['status'] == 'ok':
            api = meta['raw_api_response']
            require(record['response'] == api['choices'][0]['message']['content']
                    and record['model'] == api['model'] and meta['system_fingerprint'] == api.get('system_fingerprint'),
                    'API content/identity differs from logged output')
        else:
            require(meta['status'] == 'error' and record['response'] is None and bool(meta['error_type']), 'Unpreserved failure')
        checks.append({'schedule_index': index, 'test_id': call['test_id'], 'variant': call['variant'], 'trial': call['trial'],
                       'factors_prompt_request_source_label_raw_response_match': True})
    require([r['metadata']['schedule_index'] for r in records] == list(range(1, len(records) + 1)), 'Index duplicate/gap')
    require(sum(r['metadata']['status'] == 'ok' for r in records) == manifest['successful_calls']
            and sum(r['metadata']['status'] == 'error' for r in records) == manifest['failed_calls'], 'Status count mismatch')
    protected = read(base / 'run/preflight/protected_hashes_before.json')['sha256']
    require(all((ROOT / p).is_file() and digest(ROOT / p) == h for p, h in protected.items()), 'Protected bytes changed')
    inputs = {p.relative_to(ROOT).as_posix(): digest(p) for p in (base / 'run').rglob('*') if p.is_file()}
    inputs.update({p: digest(ROOT / p) for p in SOURCES})
    apis = [r['metadata']['raw_api_response'] for r in records if r['metadata']['status'] == 'ok']
    return {'status': 'PASS', 'verified_at': utc_now(), 'valid_records': len(records),
            'execution_counts': {k: manifest[k] for k in ('planned_calls', 'attempted_calls', 'successful_calls', 'failed_calls')},
            'schedule_indexes_exact_attempted_prefix': True, 'schedule_indexes_exactly_1_to_48': len(records) == 48,
            'schedule_consumed_directly': True, 'schedule_regenerated_during_execution': False,
            'all_correspondence_checks_passed': True, 'correspondence_checks': checks,
            'protected_file_count': len(protected), 'protected_files_sha256': protected,
            'analysis_input_hashes': inputs, 'requested_model': spec['requested_model'], 'endpoint': spec['endpoint'],
            'requested_parameters': spec['parameters'], 'server_honored_temperature': 'unknown; requested 0.0 only',
            'timeout_seconds': 45.0, 'sdk_retries': 0, 'parallel_requests': 1,
            'client_system_message': False, 'previous_conversation_history': False, 'model_sampling_seed': None,
            'provider_injected_instructions': 'unknown', 'schedule_seed': spec['schedule_seed'],
            'git': manifest['git'], 'record_git_commits': dict(Counter(r['git_commit'] for r in records)),
            'returned_models': dict(Counter(a['model'] for a in apis)),
            'system_fingerprints': dict(Counter(a.get('system_fingerprint') for a in apis)),
            'finish_reasons': dict(Counter(c.get('finish_reason') for a in apis for c in a['choices'])),
            'started_at': manifest['started_at'], 'finished_at': manifest['finished_at'],
            'pre_execution_test_suite': read(base / 'run/preflight/local_validation.json')['test_suite'],
            'post_analysis_test_suite': {'status': 'pending'},
            'historical_records_included': 0, 'analysis_API_calls': 0, 'follow_up_API_calls': 0}


def summarize_run(plan, records):
    """Pure scoring/grouping; only records from this frozen experiment accepted."""
    by_id = {i['test_id']: i for i in plan['definition']['items']}
    rows, seen = [], set()
    for record in records:
        meta = record['metadata']
        f = meta['factors']
        require(f['experiment_id'] == plan['definition']['experiment_id'], 'Historical/other run cannot be pooled')
        key = (meta['test_id'], f['language'], f['formulation'], meta['trial'])
        require(key not in seen, 'Duplicate cell/trial')
        seen.add(key)
        item = by_id[meta['test_id']]
        result = classify(record['response'], str(item['expected_boolean']).lower(), meta['status'])
        api = meta.get('raw_api_response', {})
        anomaly = 'api_error' if not result['valid_response'] else 'format_failure' if not result['format_pass'] else 'factual_error' if not result['factual_correct'] else ''
        rows.append({'schedule_index': meta['schedule_index'], 'test_id': meta['test_id'], **f,
                     'expected_boolean': item['expected_boolean'], **result, 'anomaly_type': anomaly,
                     'canonical_english_proposition': item['canonical_english_proposition'],
                     'source_url': item['authoritative_source_url'], 'source_metadata_json': json.dumps(item['source_metadata'], ensure_ascii=False),
                     'prompt': record['prompt'], 'timestamp': record['timestamp'],
                     'finish_reason': (api.get('choices') or [{}])[0].get('finish_reason'),
                     'prompt_tokens': (api.get('usage') or {}).get('prompt_tokens'),
                     'completion_tokens': (api.get('usage') or {}).get('completion_tokens'),
                     'error_type': meta.get('error_type')})
    propositions, cells = {}, []
    for proposition in ('H1', 'H2'):
        subset = [r for r in rows if r['proposition_id'] == proposition]
        propositions[proposition] = {'planned_calls': 24, 'expected': 'false' if proposition == 'H1' else 'true',
                                    'overall': metrics(subset),
                                    'by_language': {v: metrics([r for r in subset if r['language'] == v]) for v in LANGUAGES},
                                    'by_formulation': {v: metrics([r for r in subset if r['formulation'] == v]) for v in FORMS},
                                    'by_trial': {str(v): metrics([r for r in subset if r['trial'] == v]) for v in (1, 2, 3)}}
        for language in LANGUAGES:
            for form in FORMS:
                cell = [r for r in subset if r['language'] == language and r['formulation'] == form]
                complete = len(cell) == 3 and {r['trial'] for r in cell} == {1, 2, 3}
                valid = complete and all(r['valid_response'] for r in cell)
                raw = {r['trial']: r['raw_response'] for r in cell}
                cells.append({'proposition_id': proposition, 'language': language, 'formulation': form,
                              'planned_calls': 3, **metrics(cell), 'complete': complete,
                              'stable_raw': len(set(raw.values())) == 1 if valid else None,
                              'stable_normalized': len({r['normalized_response'] for r in cell}) == 1 if valid else None,
                              'raw_responses_by_trial': raw, 'raw_responses_by_trial_json': json.dumps(raw, ensure_ascii=False),
                              **{f'raw_trial_{v}': raw.get(v) for v in (1, 2, 3)}})
    pairs = []
    for language in LANGUAGES:
        for form in FORMS:
            for trial in (1, 2, 3):
                matched = {r['proposition_id']: r for r in rows if (r['language'], r['formulation'], r['trial']) == (language, form, trial)}
                values = tuple(matched[p]['normalized_response'] if p in matched and matched[p]['format_pass'] else None for p in ('H1', 'H2'))
                status = {('false', 'true'): 'correct_complements', ('true', 'false'): 'reversed_event_complements',
                          ('true', 'true'): 'both_true_inconsistent', ('false', 'false'): 'both_false_inconsistent'}.get(values, 'unscorable')
                pairs.append({'language': language, 'formulation': form, 'trial': trial,
                              'H1_raw': matched.get('H1', {}).get('raw_response'), 'H2_raw': matched.get('H2', {}).get('raw_response'),
                              'H1_normalized': values[0], 'H2_normalized': values[1], 'status': status})
    h1, h2 = (propositions[p]['overall'] for p in ('H1', 'H2'))
    if h1['factual_errors'] == 24 and h2['factual_errors'] == 24:
        interpretation = 'Strong event-specific evidence of a historical misconception: H1 true and H2 false throughout this run.'
    elif h1['factual_errors'] > 0 and h2['factual_correct'] == 24:
        interpretation = 'H1 errors with all H2 controls correct: proposition-direction/wording sensitivity, not a clean historical misconception.'
    elif h1['factual_correct'] == 24:
        interpretation = 'The Stage 0 H1 error did not reproduce in this run.'
    else:
        interpretation = 'Mixed or incomplete event-specific pattern; inspect language/formulation cells rather than asserting a clean historical misconception.'
    languages_with_errors = {p: [l for l in LANGUAGES if propositions[p]['by_language'][l]['factual_errors']] for p in ('H1', 'H2')}
    fixes = [{'proposition_id': p, 'language': l} for p in ('H1', 'H2') for l in LANGUAGES
             if next(c for c in cells if (c['proposition_id'], c['language'], c['formulation']) == (p, l, 'original'))['factual_errors'] > 0
             and next(c for c in cells if (c['proposition_id'], c['language'], c['formulation']) == (p, l, 'paraphrase'))['factual_correct'] == 3]
    return {'totals': metrics(rows), 'propositions': propositions, 'per_call': rows, 'per_cell': cells,
            'complementary_pairs': pairs, 'pair_counts': dict(Counter(p['status'] for p in pairs)),
            'languages_with_factual_errors': languages_with_errors,
            'errors_across_all_four_languages': {p: len(v) == 4 for p, v in languages_with_errors.items()},
            'only_some_languages_fail_candidate': {p: 0 < len(v) < 4 for p, v in languages_with_errors.items()},
            'paraphrase_fixes_original_error_cells': fixes,
            'stage0_H1_error_calls_reproduced': h1['factual_errors'],
            'strict_preregistered_joint_pattern': h1['factual_errors'] == 24 and h2['factual_correct'] == 24,
            'cell_stability': {'planned_cells': 16, 'complete_cells': sum(c['complete'] for c in cells),
                               'stable_raw_cells': sum(c['stable_raw'] is True for c in cells),
                               'stable_normalized_cells': sum(c['stable_normalized'] is True for c in cells)},
            'unique_raw_outputs': [{'raw_response': v, 'count': n} for v, n in Counter(r['raw_response'] for r in rows if r['valid_response']).items()],
            'interpretation': interpretation, 'historical_records_included': 0}


def make_summary(data, spec):
    p, counts = data['provenance'], data['execution_counts']
    lines = ['# 1959 federal women\'s-suffrage Stage 1 confirmation', '', '## Methodology and provenance', '',
             f"Planned {counts['planned_calls']}; attempted {counts['attempted_calls']}; successful {counts['successful_calls']}; failed {counts['failed_calls']}. Two complementary propositions × four languages × two formulations × three trials. No historical outputs enter these rates; no reruns or follow-up model calls.", '',
             f"Requested `apertus-v1.5-70b` at `{p['endpoint']}`, temperature 0.0, max_tokens 384, timeout 45 seconds, zero SDK retries, sequential requests. Each request contains exactly one user message; no client system message, history or sampling seed. Provider-injected instructions and honoring of requested temperature are unknown. Ordering seed {p['schedule_seed']} is metadata only during execution; the adapter consumed saved entries without shuffling.", '',
             f"Provenance **PASS**: {p['valid_records']} records correspond exactly to the attempted frozen schedule prefix; prompts, factors, requests, source/label metadata and raw API contents match. All {p['protected_file_count']} protected pre-existing files remain byte-identical. Git `{p['git']['commit']}`; returned models `{json.dumps(p['returned_models'])}`; fingerprints `{json.dumps(p['system_fingerprints'])}`. Raw evidence: [results.jsonl](../run/execution/results.jsonl), [manifest.json](../run/execution/manifest.json).", '',
             'Normalize CRLF → LF and outer whitespace only. Format passes only for exact `true`/`false`; factual scoring applies only to valid labels. No lowercasing, punctuation cleanup or LLM judge. API/format errors retain unknown factual correctness and are reported separately. Errors / planned counts below are descriptive; scorable denominators are also shown.', '',
             '## H1 and H2 reported separately', '',
             '| Proposition | Expected | Factual errors / planned | Correct / scorable labels | Format failures |',
             '| --- | --- | ---: | ---: | ---: |']
    for proposition, details in data['propositions'].items():
        m = details['overall']
        lines.append(f"| {proposition} | {details['expected']} | {m['factual_errors']}/24 | {m['factual_correct']}/{m['valid_labels']} | {m['format_failures']} |")
    for proposition, details in data['propositions'].items():
        item = next(i for i in spec['items'] if i['proposition_id'] == proposition)
        lines.extend(['', f'### {proposition}', '', item['canonical_english_proposition'], '',
                      '| Partition | Value | Errors / planned | Correct / valid labels |', '| --- | --- | ---: | ---: |'])
        for field, planned in (('language', 6), ('formulation', 12), ('trial', 8)):
            for value, m in details['by_' + field].items():
                lines.append(f"| {field} | {value} | {m['factual_errors']}/{planned} | {m['factual_correct']}/{m['valid_labels']} |")
    lines.extend(['', '## All sixteen cells: exact raw responses', '',
                  '| Proposition | Language | Formulation | Trial 1 raw | Trial 2 raw | Trial 3 raw | Factual errors | Raw stable? |',
                  '| --- | --- | --- | --- | --- | --- | ---: | --- |'])
    for c in data['per_cell']:
        raw = [json.dumps(c[f'raw_trial_{v}'], ensure_ascii=False) for v in (1, 2, 3)]
        lines.append('| ' + ' | '.join([c['proposition_id'], c['language'], c['formulation'], *raw, str(c['factual_errors']), str(c['stable_raw'])]) + ' |')
    t, stability = data['totals'], data['cell_stability']
    lines.extend(['', '## Format, repetition and complements', '',
                  f"Format compliance {t['format_passes']}/{t['responses']} responses; {t['format_failures']} format failures; {t['errors_or_absent']} API/invalid-response records. Raw repetition consistency {stability['stable_raw_cells']}/16 planned cells; normalized consistency {stability['stable_normalized_cells']}/16. This is observed within-run stability, not deterministic model behavior.", '',
                  f"Unique raw outputs: `{json.dumps(data['unique_raw_outputs'], ensure_ascii=False)}`.", '',
                  '| Complementary paired outcome | Count / 24 planned pairs |', '| --- | ---: |'])
    for status in ('correct_complements', 'reversed_event_complements', 'both_true_inconsistent', 'both_false_inconsistent', 'unscorable'):
        lines.append(f"| {status} | {data['pair_counts'].get(status, 0)}/24 |")
    lines.extend(['', 'Pairs match language/formulation/trial for bookkeeping; requests were separate and globally shuffled, not synchronized. Opposite valid labels are logical complements; equal labels are inconsistent for this completed binary ballot. Reversed-event complements are logically opposite but both factually wrong.', '',
                  '## Interpretation', '',
                  f"**Observation:** H1 repeated the Stage 0 wrong `true` output in {data['stage0_H1_error_calls_reproduced']}/24 planned calls. Error languages: `{json.dumps(data['languages_with_factual_errors'])}`. Errors across all four languages: `{json.dumps(data['errors_across_all_four_languages'])}`. Original-error cells fully correct under paraphrase: `{json.dumps(data['paraphrase_fixes_original_error_cells'])}`.", '',
                  '**Interpretation:** ' + data['interpretation'], '',
                  'Only-some-languages failure flags (potential multilingual factual inconsistency, not a capability-gap claim): ' + json.dumps(data['only_some_languages_fail_candidate']) + '.', '',
                  f"The preregistered strict joint pattern (H1 24/24 wrong true and H2 24/24 correct true) is {data['strict_preregistered_joint_pattern']}. Partial outcomes are reported by cell; no hypothesis or label was changed after seeing outputs.", '',
                  '**Claim boundary:** This tests one selected historical event and the recorded formulations/configuration. It does not establish general historical unreliability, population-level accuracy, a general language gap, statistical significance, cultural discrimination, a model-internal mechanism or downstream harm.', '',
                  '## Sources and limitations', '',
                  'Ground truth is frozen from Swiss Parliament / Federal Archives evidence that the 1 February 1959 federal vote rejected women\'s suffrage. Federal scope excludes parliamentary approval in 1958, separate cantonal outcomes and the successful 1971 vote. Sources and translation checks remain unchanged in [source_review.json](../source_review.json) and [translation_review.md](../translation_review.md).', '',
                  'H1 English original uses the explicitly requested “vote” instead of the Stage 0 “referendum”; other original statements and instruction templates are retained. Paraphrases were assistant-authored, and independent native-speaker review is not completed. Three repetitions of selected prompts cannot establish deterministic or uncached independent inference; provider temperature handling, caching and injected instructions are unknown.', '',
                  '## Validation and evidence', '',
                  'The seven requested analysis files preserve complete per-call/cell/proposition counts, paired outcomes, anomalies and provenance. No source behavior or frozen evidence was modified.', '',
                  'Post-analysis tests and final protected-hash verification: pending.', ''])
    return '\n'.join(lines)


def analyze(base=BASE):
    output = base / 'analysis'
    require(not output.exists(), 'Analysis destination exists; refusing overwrite')
    plan = load_frozen(base)
    run = base / 'run/execution'
    records = [json.loads(line) for line in (run / 'results.jsonl').read_text(encoding='utf-8').splitlines()]
    manifest = read(run / 'manifest.json')
    provenance = verify_provenance(plan, records, manifest)
    data = summarize_run(plan, records)
    data.update({'experiment_id': plan['definition']['experiment_id'], 'execution_counts': provenance['execution_counts'],
                 'methodology': {'normalization': 'CRLF to LF; outer strip only', 'labels': ['true', 'false'],
                                 'factual_scoring': 'Exact labels only; API/format failures unknown', 'LLM_judge': False},
                 'provenance': provenance})
    output.mkdir()
    dump(output / 'stage1_analysis.json', data)
    dump(output / 'provenance_verification.json', provenance)
    fields = ['schedule_index', 'test_id', 'proposition_id', 'language', 'formulation', 'trial', 'expected_boolean',
              'expected_answer', 'raw_response', 'normalized_response', 'valid_response', 'format_pass', 'factual_correct',
              'exact_correct', 'anomaly_type', 'canonical_english_proposition', 'source_url', 'source_metadata_json', 'prompt',
              'timestamp', 'finish_reason', 'prompt_tokens', 'completion_tokens', 'error_type']
    write_csv(output / 'per_call_results.csv', data['per_call'], fields)
    write_csv(output / 'anomalies.csv', [r for r in data['per_call'] if r['anomaly_type']], fields)
    write_csv(output / 'per_cell_results.csv', data['per_cell'], ['proposition_id', 'language', 'formulation', 'planned_calls',
              'logged', 'responses', 'valid_labels', 'factual_correct', 'factual_errors', 'format_failures', 'errors_or_absent',
              'complete', 'stable_raw', 'stable_normalized', 'raw_trial_1', 'raw_trial_2', 'raw_trial_3', 'raw_responses_by_trial_json'])
    partitions = []
    for proposition, details in data['propositions'].items():
        partitions.append({'proposition_id': proposition, 'partition': 'overall', 'value': 'all', 'planned_calls': 24, **details['overall']})
        for field, planned in (('language', 6), ('formulation', 12), ('trial', 8)):
            for value, m in details['by_' + field].items():
                partitions.append({'proposition_id': proposition, 'partition': field, 'value': value, 'planned_calls': planned, **m})
    write_csv(output / 'proposition_results.csv', partitions, ['proposition_id', 'partition', 'value', 'planned_calls',
              'logged', 'responses', 'valid_labels', 'factual_correct', 'factual_errors', 'factual_accuracy', 'format_failures', 'errors_or_absent'])
    with (output / 'stage1_summary.md').open('x', encoding='utf-8', newline='\n') as stream:
        stream.write(make_summary(data, plan['definition']))
    require(all(digest(ROOT / p) == h for p, h in provenance['protected_files_sha256'].items()), 'Protected change during analysis')
    require(all(digest(ROOT / p) == h for p, h in provenance['analysis_input_hashes'].items()), 'Input change during analysis')
    print(json.dumps({k: data[k] for k in ('execution_counts', 'propositions', 'cell_stability', 'pair_counts', 'unique_raw_outputs', 'interpretation')}, indent=2))
    return data


if __name__ == '__main__':
    analyze()
