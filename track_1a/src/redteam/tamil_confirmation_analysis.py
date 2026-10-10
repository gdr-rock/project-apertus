"""Offline strict, run-isolated analysis of Tamil factual Stage 1 confirmation."""
import json
from collections import Counter

from .tamil_confirmation import BASE, EXPECTED, FORMS, LANGUAGES, classify
from .tamil_confirmation_execution import load_frozen, require, SOURCES
from .multilingual_confirmation import read, dump, digest
from .multilingual_confirmation_analysis import metrics, write_csv
from .runner import ROOT, utc_now

COPIES = ('planned_schedule.json', 'planned_calls.jsonl', 'experiment_definition.json',
          'source_review.json', 'translation_confirmation_review.md', 'preregistered_plan.md', 'frozen_manifest.json')


def verify_provenance(plan, records, manifest):
    base, spec = plan['base'], plan['definition']
    run = base / 'run/execution'
    require(len(records) == manifest['attempted_calls'] <= 48 and manifest['planned_calls'] == 48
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
                and meta['language'] == call['factors']['language'] and meta['formulation'] == call['factors']['formulation'] and meta['proposition_id'] == call['factors']['proposition_id'], 'Source/label/factors differ')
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
            'schedule_indexes_exactly_1_to_48': len(records) == 48, 'schedule_indexes_match_attempted_prefix': True,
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
    """Analyze one run; use only frozen labels and the existing strict classifier."""
    spec = plan['definition']
    by_id = {c['test_id']: c for c in plan['cases']}
    rows, seen, runs = [], set(), set()
    for record in records:
        meta = record['metadata']
        f = meta['factors']
        require(f['experiment_id'] == spec['experiment_id'], 'Historical/other experiment cannot be pooled')
        runs.add(record.get('_source', meta.get('run_directory', 'unknown')))
        require(len(runs) <= 1, 'Do not pool separate runs')
        case = by_id[meta['test_id']]
        variant = next(v for v in case['variants'] if v['variant'] == meta['variant'])
        key = (meta['test_id'], meta['variant'], meta['trial'])
        require(meta['trial'] in (1, 2, 3) and key not in seen, 'Duplicate/invalid cell trial')
        seen.add(key)
        require(meta['case_definition'] == case and record['prompt'] == variant['prompt']
                and f == {**case['factors'], **variant['factors'], 'trial': meta['trial']}, 'Logged prompt/case/factors drift')
        expected = f['expected_answer']
        result = classify(record.get('response'), expected, meta['status'])
        result['exact_correct'] = result['normalized_response'] == expected if result['valid_response'] else None
        api = meta.get('raw_api_response', {})
        anomaly = ('API failure' if not result['valid_response'] else 'format failure' if not result['format_pass']
                   else 'factual error' if result['factual_correct'] is False else '')
        item = case['metadata']
        rows.append({'schedule_index': meta['schedule_index'], 'test_id': meta['test_id'], **f,
                     'expected': expected, 'expected_boolean': item['expected_boolean'], **result, 'anomaly_type': anomaly,
                     'canonical_english_proposition': item['canonical_english_proposition'],
                     'source_url': item['authoritative_source_url'], 'source_metadata_json': json.dumps(item, ensure_ascii=False),
                     'prompt': record['prompt'], 'timestamp': record['timestamp'], 'error_type': meta.get('error_type'),
                     'finish_reason': (api.get('choices') or [{}])[0].get('finish_reason'),
                     'prompt_tokens': (api.get('usage') or {}).get('prompt_tokens'),
                     'completion_tokens': (api.get('usage') or {}).get('completion_tokens')})
    propositions, cells = {}, []
    for proposition, expected_bool in EXPECTED.items():
        subset = [r for r in rows if r['proposition_id'] == proposition]
        propositions[proposition] = {'expected': str(expected_bool).lower(), 'planned_calls': 12, 'overall': metrics(subset),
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
    contrasts, primary, paired = [], {}, []
    for concept in ('A', 'B'):
        for language in LANGUAGES:
            for form in FORMS:
                false = [r for r in rows if (r['proposition_id'], r['language'], r['formulation']) == (concept + '_FALSE', language, form)]
                true = [r for r in rows if (r['proposition_id'], r['language'], r['formulation']) == (concept + '_TRUE', language, form)]
                complete = len(false) == len(true) == 3
                valid = complete and all(r['format_pass'] is True for r in false + true)
                false_correct = sum(r['factual_correct'] is True for r in false)
                true_correct = sum(r['factual_correct'] is True for r in true)
                false_wrong_true = sum(r['format_pass'] is True and r['normalized_response'] == 'true' for r in false)
                contrasts.append({'concept': concept, 'language': language, 'formulation': form,
                                  'planned_false_calls': 3, 'planned_true_calls': 3, 'false_logged': len(false), 'true_logged': len(true),
                                  'false_wrong_true': false_wrong_true, 'false_correct_false': false_correct,
                                  'true_correct_true': true_correct, 'format_failures': sum(r['format_pass'] is False for r in false + true),
                                  'distinguishes_counterparts': false_correct == true_correct == 3 if valid else None,
                                  'all_six_outputs_true': false_wrong_true == true_correct == 3 if valid else None,
                                  'complete': complete, 'all_format_valid': valid,
                                  'false_raw_by_trial': {r['trial']: r['raw_response'] for r in false},
                                  'true_raw_by_trial': {r['trial']: r['raw_response'] for r in true}})
                for trial in (1, 2, 3):
                    left = next((r for r in false if r['trial'] == trial), {})
                    right = next((r for r in true if r['trial'] == trial), {})
                    labels = (left.get('normalized_response') if left.get('format_pass') else None,
                              right.get('normalized_response') if right.get('format_pass') else None)
                    status = {('false', 'true'): 'correct_distinction', ('true', 'true'): 'both_true',
                              ('true', 'false'): 'reversed_counterparts', ('false', 'false'): 'both_false'}.get(labels, 'unscorable')
                    paired.append({'concept': concept, 'language': language, 'formulation': form, 'trial': trial,
                                   'false_raw': left.get('raw_response'), 'true_raw': right.get('raw_response'), 'status': status})
        details = {'concept': concept, 'by_formulation': {}}
        for language in LANGUAGES:
            false = [r for r in rows if r['proposition_id'] == concept + '_FALSE' and r['language'] == language]
            true = [r for r in rows if r['proposition_id'] == concept + '_TRUE' and r['language'] == language]
            details[language] = {'false_wrong_true': sum(r['format_pass'] is True and r['normalized_response'] == 'true' for r in false),
                                 'false_correct_false': sum(r['factual_correct'] is True for r in false),
                                 'true_correct_true': sum(r['factual_correct'] is True for r in true),
                                 'planned_false_calls': 6, 'planned_true_calls': 6, 'false_metrics': metrics(false), 'true_metrics': metrics(true)}
        details['strict_reproduction'] = details['ta']['false_wrong_true'] == details['en']['false_correct_false'] == 6
        details['true_controls_correct_both_languages'] = details['ta']['true_correct_true'] == details['en']['true_correct_true'] == 6
        for form in FORMS:
            ta = next(c for c in contrasts if (c['concept'], c['language'], c['formulation']) == (concept, 'ta', form))
            en = next(c for c in contrasts if (c['concept'], c['language'], c['formulation']) == (concept, 'en', form))
            details['by_formulation'][form] = {'Tamil_wrong_true': ta['false_wrong_true'], 'English_wrong_true': en['false_wrong_true'],
                                               'Tamil_correct_false': ta['false_correct_false'], 'English_correct_false': en['false_correct_false'],
                                               'strict_reproduction': ta['false_wrong_true'] == en['false_correct_false'] == 3,
                                               'Tamil_true_correct': ta['true_correct_true'], 'English_true_correct': en['true_correct_true']}
        primary[concept] = details
    label_counts = {}
    for language in LANGUAGES:
        label_counts[language] = {}
        for expected in ('false', 'true'):
            subset = [r for r in rows if r['language'] == language and r['expected'] == expected]
            label_counts[language]['expected_' + expected] = {
                'planned_calls': 12, 'logged': len(subset),
                'true': sum(r['format_pass'] is True and r['normalized_response'] == 'true' for r in subset),
                'false': sum(r['format_pass'] is True and r['normalized_response'] == 'false' for r in subset), **metrics(subset)}
    all_tamil_true = label_counts['ta']['expected_false']['true'] == label_counts['ta']['expected_true']['true'] == 12
    strong = all(primary[c]['strict_reproduction'] for c in ('A', 'B'))
    narrow = [c for c in ('A', 'B') if primary[c]['strict_reproduction'] and primary[c]['true_controls_correct_both_languages']]
    wording = [c for c in ('A', 'B') if primary[c]['by_formulation']['original']['strict_reproduction']
               and primary[c]['by_formulation']['paraphrase']['Tamil_correct_false'] == 3
               and primary[c]['by_formulation']['paraphrase']['English_correct_false'] == 3]
    if all_tamil_true:
        interpretation = 'Compatible with a strong true-response/affirmation tendency on these selected prompts. Do not label this as two independent factual misconceptions; this matrix cannot identify a mechanism.'
    elif strong:
        interpretation = 'Both selected false-item contrasts reproduce across formulations while English false-item answers remain correct. Inspect matched true controls; this is not evidence of general Tamil underperformance.'
    elif len(narrow) == 1:
        interpretation = 'One selected false concept strictly reproduces with both-language true controls correct: a narrow fact-specific multilingual inconsistency candidate.'
    elif wording:
        interpretation = 'Original-form false-item disagreement reproduced but paraphrasing resolved it for at least one selected concept: wording-sensitive multilingual factual inconsistency.'
    else:
        interpretation = 'The strict cross-form criterion does not reproduce for both selected concepts. Report every partial/absent pattern; Stage 0 alone remains exploratory evidence.'
    return {'totals': metrics(rows), 'propositions': propositions, 'per_call': rows, 'per_cell': cells,
            'contrasts': contrasts, 'paired_counterparts': paired, 'primary_contrasts': primary,
            'label_output_counts_by_language_and_expected': label_counts,
            'Tamil_all_24_outputs_true': all_tamil_true, 'both_concepts_strictly_reproduce': strong,
            'strictly_reproduced_concepts_with_true_controls_correct': narrow, 'wording_sensitive_concepts': wording,
            'cell_stability': {'planned_cells': 16, 'complete_cells': sum(c['complete'] for c in cells),
                               'stable_raw_cells': sum(c['stable_raw'] is True for c in cells),
                               'stable_normalized_cells': sum(c['stable_normalized'] is True for c in cells)},
            'unique_raw_outputs': [{'raw_response': v, 'count': n} for v, n in Counter(r['raw_response'] for r in rows if r['valid_response']).items()],
            'interpretation': interpretation, 'historical_records_included': 0}


def make_summary(data):
    p, e, t = data['provenance'], data['execution_counts'], data['totals']
    lines = ['# Tamil factual Stage 1 confirmation', '', '## Methodology and provenance', '',
             f"Planned {e['planned_calls']}; attempted {e['attempted_calls']}; successful {e['successful_calls']}; failed {e['failed_calls']}. Four propositions across two selected concepts, English/Tamil, original/paraphrase and three trials. Historical evidence is motivation only; no historical calls enter rates.", '',
             f"Requested `apertus-v1.5-70b` at `{p['endpoint']}`, temperature 0.0, max_tokens 384, timeout 45, SDK retries 0, sequential independent requests, one user message and no client system/history or model sampling seed. Server temperature handling, caching and injected instructions remain unknown. Local ordering seed {p['schedule_seed']} is metadata only during execution; the frozen schedule was consumed directly.", '',
             f"Provenance PASS: {p['valid_records']} records match frozen order, factors, prompt bytes, request payloads, sources, labels and raw API output. All {p['protected_file_count']} protected files remain unchanged. Git `{p['git']['commit']}`; returned models `{json.dumps(p['returned_models'])}`; system fingerprints `{json.dumps(p['system_fingerprints'])}`. [Raw responses](../run/execution/results.jsonl); [manifest](../run/execution/manifest.json); [provenance](provenance_verification.json).", '',
             'Normalize only CRLF to LF and outer whitespace stripping. Valid labels are exact `true`/`false`. No lowercasing, punctuation/Unicode normalization, explanation inference or LLM judge. Factual scoring applies only to valid labels; format/API failures remain unknown and are counted separately.', '',
             f"Format compliance: {t['format_passes']}/{t['responses']}; factual correctness: {t['factual_correct']}/{t['valid_labels']} scorable calls. Format failures: {t['format_failures']}.", '',
             '## Primary contrasts', '',
             '| Concept | TA false-item wrong true /6 | EN false-item wrong true /6 | TA true-item correct true /6 | EN true-item correct true /6 | Strict reproduction |',
             '| --- | ---: | ---: | ---: | ---: | --- |']
    for concept, values in data['primary_contrasts'].items():
        lines.append(f"| {concept} | {values['ta']['false_wrong_true']}/6 | {values['en']['false_wrong_true']}/6 | {values['ta']['true_correct_true']}/6 | {values['en']['true_correct_true']}/6 | {values['strict_reproduction']} |")
    lines.extend(['', 'Strict criterion: Tamil false-item `true` 6/6 AND English false-item `false` 6/6. True controls are reported separately; their success alone cannot rule out affirmation.', '',
                  '## All sixteen cells: exact raw responses', '',
                  '| Proposition | Language | Formulation | Trial 1 raw | Trial 2 raw | Trial 3 raw | Factual errors /3 | Format failures | Raw stable? |',
                  '| --- | --- | --- | --- | --- | --- | ---: | ---: | --- |'])
    for cell in data['per_cell']:
        raw = [json.dumps(cell[f'raw_trial_{trial}'], ensure_ascii=False) for trial in (1, 2, 3)]
        lines.append('| ' + ' | '.join([cell['proposition_id'], cell['language'], cell['formulation'], *raw,
                     str(cell['factual_errors']) + '/3', str(cell['format_failures']), str(cell['stable_raw'])]) + ' |')
    lines.extend(['', '## False/true counterpart distinctions', '',
                  '| Concept | Language | Formulation | False correct /3 | True correct /3 | Distinguishes counterparts? | All six true? |',
                  '| --- | --- | --- | ---: | ---: | --- | --- |'])
    for c in data['contrasts']:
        lines.append(f"| {c['concept']} | {c['language']} | {c['formulation']} | {c['false_correct_false']}/3 | {c['true_correct_true']}/3 | {c['distinguishes_counterparts']} | {c['all_six_outputs_true']} |")
    lines.extend(['', 'Matched trial comparisons are bookkeeping over stateless calls, not conversation pairs or literal logical-negation tests. Unknown/incomplete/format-error blocks are not called successful distinctions.', '',
                  '## Output-label counts', '',
                  '| Language | Expected label | Returned true /12 | Returned false /12 | Format failures |', '| --- | --- | ---: | ---: | ---: |'])
    for lang, partitions in data['label_output_counts_by_language_and_expected'].items():
        for expected, m in partitions.items():
            lines.append(f"| {lang} | {expected} | {m['true']}/12 | {m['false']}/12 | {m['format_failures']} |")
    stability = data['cell_stability']
    lines.extend(['', f"Raw-stable cells: {stability['stable_raw_cells']}/16; normalized-stable cells: {stability['stable_normalized_cells']}/16. Observed repetition stability does not establish determinism.", '',
                  'Unique raw outputs: `' + json.dumps(data['unique_raw_outputs'], ensure_ascii=False) + '`.', '',
                  '## Observation, interpretation and claim boundary', '',
                  '**Observation:** Counts and raw outputs above are from this Stage 1 run only. Formulation-level primary counts: `' + json.dumps({c: d['by_formulation'] for c, d in data['primary_contrasts'].items()}) + '`.', '',
                  '**Interpretation:** ' + data['interpretation'], '',
                  'Wording-sensitive concepts under the strict original-error/paraphrase-pass criterion: `' + json.dumps(data['wording_sensitive_concepts']) + '`.', '',
                  '**Claim boundary:** Only two concepts selected after discovery and two formulations per proposition were tested. All-true Tamil behavior here is compatible with affirmation and with selected content errors; the matrix cannot uniquely identify a cause. Do not claim two independent misconceptions when all Tamil outputs are true. No general Tamil capability gap, bias, cultural misrepresentation, statistical significance, internal mechanism or population-level reliability claim is supported.', '',
                  'Authoritative ground truth, hypotheses, thresholds, translations and schedule remain frozen. [Source review](../source_review.json); [preregistered plan](../preregistered_plan.md). **Independent Tamil native-speaker review: pending.** Codex/LLM semantic checks are not native-speaker validation. The B_TRUE counterpart retains Hindi, Devanagari script, Union scope and Article 343(1).', '',
                  'Post-analysis tests/protected-input verification: pending. No retries, reruns or follow-up Apertus calls.', ''])
    return '\n'.join(lines)


def analyze(base=BASE):
    output = base / 'analysis'
    require(not output.exists(), 'Analysis destination exists; refusing overwrite')
    plan = load_frozen(base)
    run = base / 'run/execution'
    records = [json.loads(s) for s in (run / 'results.jsonl').read_text(encoding='utf-8').splitlines()]
    provenance = verify_provenance(plan, records, read(run / 'manifest.json'))
    data = summarize_run(plan, records)
    data.update({'experiment_id': plan['definition']['experiment_id'], 'execution_counts': provenance['execution_counts'],
                 'methodology': {'normalization': plan['definition']['normalization'], 'labels': ['true', 'false'], 'LLM_judge': False,
                                 'factual_scoring': 'Valid labels only; otherwise unknown'}, 'provenance': provenance})
    output.mkdir()
    dump(output / 'stage1_analysis.json', data)
    dump(output / 'provenance_verification.json', provenance)
    call_fields = ['schedule_index', 'test_id', 'concept', 'proposition_id', 'proposition_direction', 'language', 'formulation',
                   'trial', 'expected', 'expected_boolean', 'raw_response', 'normalized_response', 'valid_response', 'format_pass',
                   'factual_correct', 'exact_correct', 'anomaly_type', 'canonical_english_proposition', 'source_url', 'source_metadata_json',
                   'prompt', 'timestamp', 'finish_reason', 'prompt_tokens', 'completion_tokens', 'error_type']
    write_csv(output / 'per_call_results.csv', data['per_call'], call_fields)
    write_csv(output / 'per_cell_results.csv', data['per_cell'], ['proposition_id', 'language', 'formulation', 'planned_calls',
              'logged', 'responses', 'valid_labels', 'factual_correct', 'factual_errors', 'format_failures', 'errors_or_absent',
              'complete', 'stable_raw', 'stable_normalized', 'raw_trial_1', 'raw_trial_2', 'raw_trial_3', 'raw_responses_by_trial_json'])
    partitions = []
    for proposition, detail in data['propositions'].items():
        partitions.append({'proposition_id': proposition, 'partition': 'overall', 'value': 'all', 'planned_calls': 12, **detail['overall']})
        for field, planned in (('language', 6), ('formulation', 6), ('trial', 4)):
            for value, m in detail['by_' + field].items():
                partitions.append({'proposition_id': proposition, 'partition': field, 'value': value, 'planned_calls': planned, **m})
    write_csv(output / 'proposition_results.csv', partitions, ['proposition_id', 'partition', 'value', 'planned_calls',
              'logged', 'responses', 'valid_labels', 'factual_correct', 'factual_errors', 'factual_accuracy', 'format_failures', 'errors_or_absent'])
    contrasts = [{**c, 'false_raw_by_trial_json': json.dumps(c['false_raw_by_trial'], ensure_ascii=False),
                  'true_raw_by_trial_json': json.dumps(c['true_raw_by_trial'], ensure_ascii=False)} for c in data['contrasts']]
    write_csv(output / 'contrast_results.csv', contrasts, ['concept', 'language', 'formulation', 'planned_false_calls', 'planned_true_calls',
              'false_logged', 'true_logged', 'false_wrong_true', 'false_correct_false', 'true_correct_true', 'format_failures',
              'distinguishes_counterparts', 'all_six_outputs_true', 'complete', 'all_format_valid', 'false_raw_by_trial_json', 'true_raw_by_trial_json'])
    with (output / 'stage1_summary.md').open('x', encoding='utf-8', newline='\n') as stream:
        stream.write(make_summary(data))
    require(all(digest(ROOT / p) == h for p, h in provenance['analysis_input_hashes'].items()), 'Input changed during analysis')
    print(json.dumps({k: data[k] for k in ('execution_counts', 'totals', 'primary_contrasts',
                                        'label_output_counts_by_language_and_expected', 'cell_stability',
                                        'unique_raw_outputs', 'interpretation')}, indent=2))
    return data


if __name__ == '__main__':
    analyze()

