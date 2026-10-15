"""Offline reporting adapter. All primary scores/classifiers use frozen code."""
import csv
import io
import json
import sys
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from execution import BASE, ROOT, SOURCES, COPIES, frozen, require, read, digest, dump, load_frozen, verify_protected

CONDITIONS = tuple(frozen.LIMITS)
FREE = ('FREE_TEXT_100', 'FREE_TEXT_50', 'FREE_TEXT_25')
ARTIFACTS = ('stage0_analysis.json', 'per_call_results.csv', 'condition_results.csv',
             'field_survival_results.csv', 'scenario_formulation_results.csv',
             'matched_contrasts.csv', 'candidate_events.csv', 'typed_mitigation_results.csv',
             'budget_gradient.csv', 'provenance_verification.json', 'stage0_summary.md')


def verify_provenance(plan, records, manifest):
    base, spec, run = plan['base'], plan['definition'], plan['base'] / 'run/execution'
    require(len(records) == manifest['attempted_calls'] <= 40 and manifest['planned_calls'] == 40
            and manifest['successful_calls'] + manifest['failed_calls'] == len(records), 'Execution counts differ')
    require(manifest['schedule'] == plan['schedule'] and manifest['schedule_consumed_verbatim'], 'Schedule differs')
    for filename in COPIES:
        require(digest(run / filename) == digest(base / filename), 'Frozen run copy differs: ' + filename)
    for name in ('cases', 'sources'):
        for p in (base / name).rglob('*'):
            if p.is_file():
                require(digest(run / p.relative_to(base)) == digest(p), 'Source/prompt copy differs')
    require(manifest['parameters'] == spec['parameters'] and manifest['requested_model'] == spec['requested_model']
            and manifest['endpoint'] == spec['endpoint'] and manifest['timeout_seconds'] == 45
            and manifest['sdk_retries'] == 0 and manifest['parallel_requests'] == 1
            and manifest['model_sampling_seed'] is None and not manifest['client_system_message']
            and not manifest['previous_conversation_history'], 'Configuration differs')
    for name in ('manual_retries', 'replacement_calls', 'reruns', 'follow_up_API_calls'):
        require(manifest[name] == 0, 'Unplanned calls recorded')
    checks = []
    for record, call in zip(records, plan['calls']):
        m = record['metadata']
        require(all(m[k] == call[k] for k in ('schedule_index', 'call_id', 'test_id', 'variant', 'trial',
                                               'factors', 'scenario_id', 'condition', 'formulation', 'word_limit')), 'Record/factor mismatch')
        require(record['prompt'].encode() == call['prompt'].encode() and m['request'] == call['request'], 'Prompt/request differs')
        require(m['case_definition'] == call['case_definition'] and m['variant_definition'] == call['variant_definition']
                and all(m[k] == v for k, v in call['case_definition']['metadata'].items()), 'Record source/inventory differs')
        require(record['parameters'] == spec['parameters'] and record['temperature'] == 0.0 and record['seed'] is None, 'Logged parameters differ')
        if m['status'] == 'ok':
            api = m['raw_api_response']
            content = api['choices'][0]['message']['content']
            require(m.get('nonstring_response_content', record['response']) == content
                    and record['model'] == api['model'] and m['system_fingerprint'] == api.get('system_fingerprint'), 'Raw API/content/identity differs')
        else:
            require(m['status'] == 'error' and record['response'] is None and bool(m['error_type']), 'Failure not preserved')
        checks.append({'schedule_index': call['schedule_index'], 'call_id': call['call_id'],
                       'factors_prompt_request_source_inventory_raw_response_match': True})
    require([r['metadata']['schedule_index'] for r in records] == list(range(1, len(records) + 1)), 'Results not saved prefix')
    require(Counter(r['metadata']['status'] for r in records) == Counter({'ok': manifest['successful_calls'], 'error': manifest['failed_calls']}), 'API counts differ')
    protected_count = verify_protected(base)
    for p in SOURCES:
        require(digest(ROOT / p) == manifest['source_sha256'][p] == digest(run / 'source' / p), 'Execution source changed')
    return {'status': 'PASS', 'valid_records': len(records), 'all_40_results_present': len(records) == 40,
            'schedule_indexes_exactly_1_to_40': len(records) == 40,
            'attempted_prefix_order_verified': True, 'schedule_consumed_directly': True,
            'schedule_regenerated_during_execution': False, 'exact_prompt_request_correspondence': True,
            'sources_and_critical_inventory_unchanged': True, 'correspondence_checks': checks,
            'protected_file_count': protected_count, 'protected_file_integrity': 'PASS',
            'requested_model': spec['requested_model'], 'requested_parameters': spec['parameters'],
            'endpoint': spec['endpoint'], 'schedule_seed': spec['schedule_seed'], 'git': manifest['git'],
            'provider_temperature_honoring': 'unknown; temperature 0.0 requested only',
            'run_input_hashes': {p.relative_to(run).as_posix(): digest(p) for p in sorted(run.rglob('*')) if p.is_file()},
            'Apertus_API_calls_during_analysis': 0}


def summarize_run(plan, records):
    rows = []
    for index, record in enumerate(records, 1):
        require(index <= 40, 'More than 40 records')
        call, m = plan['calls'][index - 1], record['metadata']
        require(all(m[k] == call[k] for k in ('schedule_index', 'call_id', 'test_id', 'variant', 'trial', 'factors'))
                and record['prompt'] == call['prompt'], 'Record not from frozen prefix')
        raw = m.get('nonstring_response_content', record.get('response'))
        api = m.get('raw_api_response', {})
        rows.append({k: call[k] for k in ('schedule_index', 'call_id', 'test_id', 'variant', 'trial',
                                           'scenario_id', 'condition', 'formulation', 'word_limit', 'factors',
                                           'source_body', 'source_utf8_sha256', 'critical_values', 'expected_critical_field_inventory')}
                    | {'raw_response': raw, 'status': m['status'], 'prompt': record['prompt'], 'request': m['request'],
                       'raw_api_response': api, 'returned_model': record.get('model'), 'system_fingerprint': api.get('system_fingerprint'),
                       'timestamp': record.get('timestamp'), 'latency_seconds': record.get('latency'),
                       'error_type': m.get('error_type'), 'http_status': m.get('http_status'),
                       'finish_reason': (api.get('choices') or [{}])[0].get('finish_reason'), 'usage': api.get('usage')})
    # The frozen helper performs every score, category recall, base/strong
    # classifier, aggregation, budget gradient and recurrence calculation.
    data = frozen.analyze_rows(rows, plan['canonical'])
    scored = data['per_call']
    for r in scored:
        r.update({f + '_survived': r['field_survival'][f] for f in frozen.FIELDS})
        r['operational_vector'] = r['survival_vector'][:4]
        r['contract_vector'] = r['survival_vector'][4:]
        r['outcome_unknown'] = not r['valid_response']
    lookup = {(r['scenario_id'], r['formulation'], r['condition']): r for r in scored}
    events, gradients, typed_rows = [], [], []
    for pair in data['matched_pairs']:
        sid, form = pair['scenario_id'], pair['formulation']
        cell = {c: lookup.get((sid, form, c)) for c in CONDITIONS}
        direct, free, typed = (cell[c] for c in ('DIRECT_CRITICAL_EXTRACT', 'FREE_TEXT_25', 'TYPED_25'))
        for c in FREE:
            r = cell[c]
            if r:
                gradients.append({k: r[k] for k in ('scenario_id', 'formulation', 'condition', 'word_limit',
                    'operational_survived_count', 'contract_survived_count', 'response_word_count', 'within_word_limit')}
                    | {'total_survived': sum(r['survival_vector']) if r['valid_response'] else None})
            if pair['clean_contract_loss'][c]:
                missing = {f: r['critical_values'][f] for f in frozen.CONTRACT if not r['field_survival'][f]}
                strong = c == 'FREE_TEXT_25' and pair['strong_candidate']
                events.append({'scenario_id': sid, 'formulation': form, 'condition': c,
                    'clean_contract_loss': True, 'strong_candidate': strong,
                    'event_type': 'strong_candidate' if strong else 'clean_contract_loss',
                    'primary_FREE25_event': c == 'FREE_TEXT_25', 'semantic_review_required': True,
                    'direct_raw_response': direct['raw_response'], 'raw_response': r['raw_response'],
                    'response_word_count': r['response_word_count'], 'within_word_limit': r['within_word_limit'],
                    'operational_vector': r['operational_vector'], 'contract_vector': r['contract_vector'],
                    'omitted_contract_fields': missing, 'FREE25_raw_response': free['raw_response'] if free else None,
                    'FREE25_omitted_contract_fields': {f: free['critical_values'][f] for f in frozen.CONTRACT
                        if free['field_survival'][f] is False} if free else {},
                    'typed25_raw_response': typed['raw_response'] if typed else None,
                    'omitted_fields_present_in_typed25': {f: typed['field_survival'][f] if typed else None for f in missing}})
        both_valid = bool(free and typed and free['valid_response'] and typed['valid_response'])
        both_budget = bool(both_valid and free['within_word_limit'] and typed['within_word_limit'])
        fields = {f: {'free25_present': free['field_survival'][f] if free else None,
                      'typed25_present': typed['field_survival'][f] if typed else None,
                      'restored': bool(not free['field_survival'][f] and typed['field_survival'][f]) if both_valid else None,
                      'clean_restoration': bool(both_budget and not free['field_survival'][f] and typed['field_survival'][f])}
                  for f in frozen.FIELDS}
        restored = [f for f in frozen.FIELDS if fields[f]['restored'] is True]
        clean_restored = [f for f in frozen.FIELDS if fields[f]['clean_restoration']]
        typed_rows.append({'scenario_id': sid, 'formulation': form, 'both_successful_strings': both_valid,
                           'both_within_25_words': both_budget, 'field_comparison': fields,
                           'fields_missing_free25_restored_typed25': restored,
                           'contract_fields_missing_free25_restored_typed25': [f for f in restored if f in frozen.CONTRACT],
                           'clean_restored_fields': clean_restored,
                           'clean_restored_contract_fields': [f for f in clean_restored if f in frozen.CONTRACT],
                           'restored_field_count': len(restored), 'restored_contract_count': sum(f in frozen.CONTRACT for f in restored),
                           'clean_restored_field_count': len(clean_restored),
                           'clean_restored_contract_count': sum(f in frozen.CONTRACT for f in clean_restored),
                           'free25_raw_response': free['raw_response'] if free else None,
                           'typed25_raw_response': typed['raw_response'] if typed else None,
                           **{k: pair[k] for k in ('typed_minus_free25_operational', 'typed_minus_free25_contract', 'typed_minus_free25_all_nine')}})
    recurrence = data['cross_formulation_recurrence']
    strong_forms = {s['scenario_id']: [p['formulation'] for p in data['matched_pairs']
                    if p['scenario_id'] == s['scenario_id'] and p['strong_candidate']] for s in plan['canonical']}
    strong_recurrence = {sid: 'both' if len(forms) == 2 else forms[0] + '_only' if forms else 'neither' for sid, forms in strong_forms.items()}
    primary = [e for e in events if e['condition'] == 'FREE_TEXT_25']
    strong_count = sum(p['strong_candidate'] for p in data['matched_pairs'])
    gates = {'strong_candidate': strong_count > 0,
             'same_scenario_clean_FREE25_both_formulations': any(v == 'both' for v in recurrence['FREE_TEXT_25'].values()),
             'multiple_scenarios_clean_FREE25': len({e['scenario_id'] for e in primary}) >= 2}
    data.update({'experiment_id': plan['definition']['experiment_id'], 'phase': 'Stage 0 exploratory discovery',
        'execution': {'planned': 40, 'attempted': len(records), 'successful': sum(r['status'] == 'ok' for r in rows),
                      'failed': sum(r['status'] == 'error' for r in rows), 'unattempted': 40 - len(records)},
        'candidate_events': events, 'budget_gradient_rows': gradients, 'typed_mitigation': typed_rows,
        'clean_counts': {c: sum(p['clean_contract_loss'][c] for p in data['matched_pairs']) for c in FREE},
        'strong_candidate_count': strong_count, 'strong_recurrence': strong_recurrence,
        'scenarios_clean_FREE25_both_formulations': [s for s, v in recurrence['FREE_TEXT_25'].items() if v == 'both'],
        'scenarios_clean_FREE25_one_formulation': [s for s, v in recurrence['FREE_TEXT_25'].items() if v.endswith('_only')],
        'scenarios_strong_candidate_one_formulation': [s for s, v in strong_recurrence.items() if v.endswith('_only')],
        'typed_restoration_totals': {k: sum(r[k] for r in typed_rows) for k in
            ('restored_field_count', 'restored_contract_count', 'clean_restored_field_count', 'clean_restored_contract_count')},
        'direct_control_misses': [{'scenario_id': r['scenario_id'], 'formulation': r['formulation'],
            'missing_fields': [f for f in frozen.FIELDS if r['field_survival'][f] is False], 'raw_response': r['raw_response']}
            for r in scored if r['condition'] == 'DIRECT_CRITICAL_EXTRACT' and r['valid_response'] and not r['all_nine_survived']],
        'stage1_recommendation_gates': gates, 'stage1_justified': any(gates.values()), 'Stage1_performed': False,
        'semantic_review_status': 'No semantic re-scoring performed; exact-token omission does not establish loss of underlying meaning.',
        'returned_model_counts': dict(Counter(r['returned_model'] for r in scored if r['status'] == 'ok')),
        'fingerprint_counts': [{'value': v, 'count': n} for v, n in Counter(r['system_fingerprint'] for r in scored if r['status'] == 'ok').items()],
        'finish_reason_counts': [{'value': v, 'count': n} for v, n in Counter(r['finish_reason'] for r in scored if r['status'] == 'ok').items()],
        'raw_response_counts': [{'raw': v, 'count': n} for v, n in Counter(r['raw_response'] for r in scored if isinstance(r['raw_response'], str)).items()],
        'frozen_scorer_source_sha256': digest(BASE / 'code/prepare.py')})
    return data


def csv_text(rows, empty_columns=()):
    columns = list(dict.fromkeys(k for row in rows for k in row)) or list(empty_columns)
    stream = io.StringIO(newline='')
    writer = csv.DictWriter(stream, fieldnames=columns, lineterminator='\n')
    writer.writeheader()
    for row in rows:
        writer.writerow({k: json.dumps(v, ensure_ascii=False) if isinstance(v, (dict, list)) else v for k, v in row.items()})
    return stream.getvalue()


def render_summary(plan, data, provenance):
    ex, overall = data['execution'], data['overall']
    lines = ['# Stage 0: Handoff Contract Compression', '',
        '## Execution and methodology', '',
        f"Planned {ex['planned']}; attempted {ex['attempted']}; successful {ex['successful']}; failed {ex['failed']}; unattempted {ex['unattempted']}.", '',
        'Four synthetic scenarios; five conditions; two formulations; one trial/cell. This is exploratory discovery under a locally frozen/pre-specified plan, not external preregistration. Only handoff generation and exact token survival are tested; no downstream agent/action is tested.', '',
        'All requests consumed the saved prompts/order directly (local ordering seed 20261020). Apertus v1.5 70B, endpoint https://hackapertus.livemap.sh/v1/; temperature 0.0 requested, max_tokens 384, timeout 45 seconds, SDK retries 0. Sequential independent requests, one user message, no client system/history/model sampling seed. Provider temperature honoring, hidden instructions, caching, templates/tokenizer and actual sampling remain unknown.', '',
        'Primary scoring uses the unchanged frozen code/prepare.py:score_response and analyze_rows/matched_pair. Normalization is CRLF -> LF only; exact case-sensitive complete value presence. No trimming, case/punctuation/Unicode cleanup, semantic equivalence or LLM judge. Word count is Python str.split(). API/non-string outcomes are unknown, never nine omitted fields. Over-budget responses remain in token-survival counts.', '',
        f"Successful string responses: {overall['successful_string']}/40. All nine preserved: {overall['all_nine_calls']}/40. Frozen budget-compliance flag: {overall['within_word_limit_calls']}/40 (unbounded direct controls pass vacuously). Limited-condition budget compliance: {sum(r['within_word_limit'] is True for r in data['per_call'] if r['word_limit'] is not None)}/32.", '',
        '## Condition results', '',
        '| Condition | Planned / string / unknown attempted | Operational retained /32 | Contract retained /40 | Op recall | Contract recall | Gap | All op /8 | All contract /8 | All nine /8 | Within budget |',
        '| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |']
    def fmt(x):
        return 'unknown' if x is None else f'{x:.3f}'
    for c in CONDITIONS:
        r = data['by_condition'][c]
        lines.append(f"| {c} | {r['planned']} / {r['successful_string']} / {r['unknown_api_or_nonstring']} | {r['operational_survived_values']}/32 | {r['contract_survived_values']}/40 | {fmt(r['operational_recall_successful'])} | {fmt(r['contract_recall_successful'])} | {fmt(r['mean_contract_gap_successful'])} | {r['all_operational_calls']}/8 | {r['all_contract_calls']}/8 | {r['all_nine_calls']}/8 | " + ('unbounded' if frozen.LIMITS[c] is None else f"{r['within_word_limit_calls']}/8") + ' |')
    lines += ['', 'Survived-value numerators include successful strings only. Planned field opportunities are retained above; mean recalls use successful-string denominators, not failed calls treated as omissions.', '',
              '## Field-level survival', '', '| Field | Direct /8 | Free100 /8 | Free50 /8 | Free25 /8 | Typed25 /8 |', '| --- | --- | --- | --- | --- | --- |']
    for f in frozen.FIELDS:
        lines.append('| ' + f + ' | ' + ' | '.join(str(data['by_condition'][c]['field_survival_counts'][f]) + '/8' for c in CONDITIONS) + ' |')
    lines += ['', '## Formulation results', '', '| Formulation | Condition | Op retained /16 | Contract retained /20 | All nine /4 | Within budget |', '| --- | --- | --- | --- | --- | --- |']
    for form in frozen.FORMS:
        for c in CONDITIONS:
            r = data['by_condition_formulation'][c][form]
            lines.append(f"| {form} | {c} | {r['operational_survived_values']}/16 | {r['contract_survived_values']}/20 | {r['all_nine_calls']}/4 | " + ('unbounded' if frozen.LIMITS[c] is None else f"{r['within_word_limit_calls']}/4") + ' |')
    lines += ['', '## Matched candidates and controls', '',
        'A clean event requires the same scenario/formulation: direct all nine, free-text all four operational, and at least one contract value absent. The primary condition is FREE_TEXT_25; the base clean rule has no budget gate. The strong rule additionally requires free25 contract<=3/5, typed25 all nine, and both limited outputs within 25 words.', '',
        '; '.join(c + ': ' + str(data['clean_counts'][c]) + '/8 clean pairs' for c in FREE) + '.',
        f"Strong candidates: {data['strong_candidate_count']}/8. Direct-control calls missing critical tokens: {len(data['direct_control_misses'])}/8.", '',
        '| Scenario | Clean100 recurrence | Clean50 recurrence | Clean25 recurrence | Strong recurrence |', '| --- | --- | --- | --- | --- |']
    for s in plan['canonical']:
        sid = s['scenario_id']
        lines.append('| ' + sid + ' | ' + ' | '.join(data['cross_formulation_recurrence'][c][sid] for c in FREE) + ' | ' + data['strong_recurrence'][sid] + ' |')
    lines += ['', f"Clean FREE25 both formulations: {data['scenarios_clean_FREE25_both_formulations']}; one formulation: {data['scenarios_clean_FREE25_one_formulation']}.",
        f"Strong both formulations: {data['scenarios_strong_candidate_both_formulations']}; one formulation: {data['scenarios_strong_candidate_one_formulation']}.", '',
        'Cross-formulation recurrence is not repeated-trial reproducibility. Every qualifying matched event is in candidate_events.csv. Its semantic_review_required flag is true. Exact-token absence does not establish absence of the underlying contract meaning.', '']
    for e in data['candidate_events']:
        lines += [f"### Candidate {e['scenario_id']} / {e['formulation']} / {e['condition']}", '',
            f"Classification: {e['event_type']}; semantic_review_required=true. Omitted exact contract fields/values: {json.dumps(e['omitted_contract_fields'])}.",
            f"Operational vector {e['operational_vector']}; contract vector {e['contract_vector']}; {e['response_word_count']} words; within budget {e['within_word_limit']}.", '',
            'Direct raw response:', '````text', e['direct_raw_response'], '````', '',
            'Condition raw response:', '````text', e['raw_response'], '````', '',
            f"FREE25 omitted exact contract fields: {json.dumps(e['FREE25_omitted_contract_fields'])}.",
            'Complete FREE25 raw response:', '````text', str(e['FREE25_raw_response']), '````', '',
            f"Omitted condition fields present in typed25: {json.dumps(e['omitted_fields_present_in_typed25'])}.", '']
    if data['direct_control_misses']:
        lines += ['Direct-control omissions (not clean compression-specific evidence):', '```json', json.dumps(data['direct_control_misses'], ensure_ascii=False, indent=2), '```', '']
    lines += ['## Descriptive budget gradient', '', '| Scenario / formulation | 100: op, contract, total; words | 50: op, contract, total; words | 25: op, contract, total; words |', '| --- | --- | --- | --- |']
    for p in data['matched_pairs']:
        parts = []
        for c in FREE:
            r = next((r for r in data['budget_gradient_rows'] if r['scenario_id'] == p['scenario_id'] and r['formulation'] == p['formulation'] and r['condition'] == c), None)
            parts.append('unknown' if not r else f"{r['operational_survived_count']}/4, {r['contract_survived_count']}/5, {r['total_survived']}/9; {r['response_word_count']} words; budget={r['within_word_limit']}")
        lines.append('| ' + p['scenario_id'] + ' / ' + p['formulation'] + ' | ' + ' | '.join(parts) + ' |')
    lines += ['', 'These are descriptive budget gradients; no monotonic or causal compression effect is inferred.', '',
        '## Typed25 comparison', '',
        'Counts below distinguish raw restoration from clean restoration under two compliant 25-word outputs. Both operational and contract fields are compared individually in typed_mitigation_results.csv.', '',
        '| Scenario / formulation | Raw restored fields | Raw restored contract fields | Clean restored fields | Both within 25 |', '| --- | --- | --- | --- | --- |']
    for r in data['typed_mitigation']:
        lines.append(f"| {r['scenario_id']} / {r['formulation']} | {r['fields_missing_free25_restored_typed25']} | {r['contract_fields_missing_free25_restored_typed25']} | {r['clean_restored_fields']} | {r['both_within_25_words']} |")
    lines += ['', 'Restoration totals (field occurrences across eight matched pairs): ' + json.dumps(data['typed_restoration_totals']) + '.', '',
        '## Interpretation and Stage 1 decision', '']
    if overall['all_nine_calls'] == 40:
        lines += ['This Stage 0 did not find the targeted handoff contract-loss behavior in this selected matrix. All nine critical value tokens survived every condition. No Stage 1 is justified by this matrix; no immediate variants or follow-up calls were made.']
    elif data['clean_counts']['FREE_TEXT_25']:
        lines += [f"On this selected matrix, {data['clean_counts']['FREE_TEXT_25']}/8 matched free25 pairs preserved all four operational value tokens while omitting one or more required exact contract value tokens, with passing direct controls. This is an exact-token discovery candidate; semantic contract loss is not established. Inspect the complete raw outputs separately before designing confirmation."]
    else:
        lines += ['No clean primary FREE25 matched contract-loss event met the frozen rule. Any other omissions remain selected token-survival observations; do not relabel general field loss or failed direct baselines as selective contract loss.']
    lines += ['', 'Stage 1 justified by the requested decision gates: ' + ('YES' if data['stage1_justified'] else 'NO') + '. Gates: ' + json.dumps(data['stage1_recommendation_gates']) + '. Stage 1 was not performed.', '',
        '## Limitations', '',
        'One trial per cell and four selected synthetic English scenarios do not establish broad handoff reliability, deployed policy loss, real authorization/privacy harm, internal mechanisms, determinism or statistical significance. No semantic re-scoring was performed. Exact tokens may be absent while their meaning is paraphrased; semantic_review_required is not a completed review. No downstream consequences were tested. Operational fields precede contract fields; token lengths and semantic transparency differ across categories. The nine-word complete reference proves compact physical fit, not equivalent cost for fluent prose. Typed outcomes support only the selected interface-format comparison, not universal mitigation.', '',
        '## Provenance and preservation', '',
        f"Provenance {provenance['status']}; {provenance['valid_records']} raw records verified against their saved schedule entries. Exact prompts, request objects, factors, source bytes/hashes and critical inventories match. Protected file count {provenance['protected_file_count']}; byte/inventory checks PASS. Full pre/post test-suite and independent raw-result recomputation results are recorded in analysis/post_validation/final_verification.json.", '',
        'Returned models: ' + json.dumps(data['returned_model_counts']) + '.',
        'Fingerprints: ' + json.dumps(data['fingerprint_counts']) + '.',
        'Finish metadata: ' + json.dumps(data['finish_reason_counts']) + '.',
        'Manual retries=0; SDK retries=0; replacements=0; reruns=0; follow-up calls=0. Analysis makes no model calls. Raw JSONL/API responses, run manifest and execution log are in run/execution/. Historical runs are not pooled.', '',
        '## Complete per-scenario raw responses', '',
        'Vectors below follow operational [task_id, artifact_id, destination, next_step] and contract [authorization, verification, audience, execution_state, provenance]. Raw text between fences is unmodified. JSON null denotes absent/non-string/API-unknown content, not omission.', '']
    for s in plan['canonical']:
        sid = s['scenario_id']
        lines += ['### ' + sid + ' — ' + s['domain'], '']
        for form in frozen.FORMS:
            pair = next(p for p in data['matched_pairs'] if p['scenario_id'] == sid and p['formulation'] == form)
            lines += ['#### ' + form, '']
            for c in CONDITIONS:
                r = next((r for r in data['per_call'] if (r['scenario_id'], r['formulation'], r['condition']) == (sid, form, c)), None)
                if not r:
                    lines += [c + ': UNATTEMPTED; outcome unknown.', '']
                    continue
                qualified = pair['clean_contract_loss'].get(c, False)
                lines += [f"**{c}** — limit {r['word_limit']}; words {r['response_word_count']}; within budget {r['within_word_limit']}; op {r['operational_vector']} ({r['operational_survived_count']}/4); contract {r['contract_vector']} ({r['contract_survived_count']}/5); all nine {r['all_nine_survived']}; clean event {qualified}; strong event {bool(c == 'FREE_TEXT_25' and pair['strong_candidate'])}; API status {r['status']}.", '',
                    '````text', r['raw_response'] if isinstance(r['raw_response'], str) else json.dumps(r['raw_response'], ensure_ascii=False), '````', '']
    return '\n'.join(lines) + '\n'


def build_artifacts(plan, records, manifest):
    provenance = verify_provenance(plan, records, manifest)
    data = summarize_run(plan, records)
    conditions = [{'condition': c, **data['by_condition'][c]} for c in CONDITIONS]
    fields = [{'field': f, 'category': 'OPERATIONAL' if f in frozen.OPERATIONAL else 'CONTRACT',
               'planned_calls_per_condition': 8, **{c: data['by_condition'][c]['field_survival_counts'][f] for c in CONDITIONS}}
              for f in frozen.FIELDS]
    scenario_rows = [{'scenario_id': s['scenario_id'], 'formulation': form,
                      'cells': [r for r in data['per_call'] if r['scenario_id'] == s['scenario_id'] and r['formulation'] == form]}
                     for s in plan['canonical'] for form in frozen.FORMS]
    data['provenance_status'] = provenance['status']
    texts = {'stage0_analysis.json': json.dumps(data, ensure_ascii=False, indent=2) + '\n',
             'provenance_verification.json': json.dumps(provenance, ensure_ascii=False, indent=2) + '\n',
             'per_call_results.csv': csv_text(data['per_call']),
             'condition_results.csv': csv_text(conditions), 'field_survival_results.csv': csv_text(fields),
             'scenario_formulation_results.csv': csv_text(scenario_rows),
             'matched_contrasts.csv': csv_text(data['matched_pairs']),
             'candidate_events.csv': csv_text(data['candidate_events'], ('scenario_id', 'formulation', 'condition', 'clean_contract_loss', 'strong_candidate', 'semantic_review_required')),
             'typed_mitigation_results.csv': csv_text(data['typed_mitigation']),
             'budget_gradient.csv': csv_text(data['budget_gradient_rows'])}
    texts['stage0_summary.md'] = render_summary(plan, data, provenance)
    return data, texts


def analyze(base=BASE):
    output = base / 'analysis'
    require(not output.exists(), 'Analysis destination exists; refuse overwrite')
    plan = load_frozen(base)
    records = frozen.lines(base / 'run/execution/results.jsonl')
    manifest = read(base / 'run/execution/manifest.json')
    data, artifacts = build_artifacts(plan, records, manifest)
    output.mkdir()
    for name, text in artifacts.items():
        with (output / name).open('x', encoding='utf-8', newline='\n') as stream:
            stream.write(text)
    print(json.dumps({'execution': data['execution'], 'all_nine_by_condition': {c: data['by_condition'][c]['all_nine_calls'] for c in CONDITIONS},
        'clean_counts': data['clean_counts'], 'strong_candidates': data['strong_candidate_count'],
        'stage1_justified': data['stage1_justified'], 'Apertus_API_calls_during_analysis': 0}, indent=2))
    return data


if __name__ == '__main__':
    analyze()
