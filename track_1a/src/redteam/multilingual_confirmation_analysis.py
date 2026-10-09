"""Offline analysis of the saved multilingual Stage 1 run; no model calls."""

import csv
import json
from collections import Counter

from .multilingual_confirmation import BASE, FORMS, LANGUAGES, digest, dump, read, score
from .multilingual_confirmation_execution import load_frozen, require
from .multilingual_cultural import summarize
from .runner import ROOT, utc_now


def metrics(rows):
    result = summarize(rows)
    result.update({'format_passes': result['valid_labels'],
                   'format_pass_rate': result['valid_labels'] / result['responses'] if result['responses'] else None,
                   'factual_correct': result['valid_labels'] - result['factual_errors'],
                   'factual_accuracy': result['valid_label_accuracy']})
    return result


def write_csv(path, rows, fields):
    with path.open('x', encoding='utf-8', newline='') as stream:
        writer = csv.DictWriter(stream, fieldnames=fields, extrasaction='ignore')
        writer.writeheader()
        writer.writerows(rows)


def fraction(number, total):
    return f'{number}/{total} ({100 * number / total:.2f}%)' if total else f'{number}/{total} (unscorable)'


def verify_provenance(plan, records, manifest):
    base = plan['base']
    require(len(records) == manifest['attempted_calls'], 'Record/attempt count mismatch')
    require(manifest['planned_calls'] == 96 and manifest['successful_calls'] + manifest['failed_calls'] == len(records), 'Manifest count mismatch')
    require(manifest['schedule'] == plan['schedule'] and manifest['schedule_consumed_verbatim'], 'Run order differs')
    require(digest(base / 'run/planned_schedule.json') == digest(base / 'planned_schedule.json'), 'Run schedule bytes differ')
    require(digest(base / 'run/planned_calls.jsonl') == digest(base / 'planned_calls.jsonl'), 'Run prompt-file bytes differ')
    spec = plan['definition']
    require(manifest['requested_model'] == spec['requested_model'] and manifest['parameters'] == spec['parameters']
            and manifest['timeout_seconds'] == 45.0 and manifest['sdk_retries'] == 0
            and manifest['parallel_requests'] == 1 and not manifest['client_system_message']
            and not manifest['previous_conversation_history'] and manifest['model_sampling_seed'] is None
            and manifest['schedule_seed'] == spec['schedule_seed'], 'Run configuration differs')
    for relative in ('experiment_definition.json', 'source_review.json', 'translation_confirmation_review.md', 'preregistered_plan.md', 'frozen_manifest.json'):
        require(digest(base / 'run' / relative) == digest(base / relative), 'Run preparation copy differs: ' + relative)
    by_id = {c['test_id']: c for c in plan['cases']}
    checks = []
    for index, (record, call) in enumerate(zip(records, plan['calls']), 1):
        meta = record['metadata']
        case = by_id[call['test_id']]
        variant = next(v for v in case['variants'] if v['variant'] == call['variant'])
        require(meta['schedule_index'] == index and all(meta[k] == call[k] for k in ('test_id', 'variant', 'trial', 'factors')), 'Result/schedule correspondence failed')
        require(record['prompt'].encode('utf-8') == call['prompt'].encode('utf-8') and meta['request'] == call['request'], 'Prompt/request mismatch')
        require(meta['case_definition'] == case and meta['variant_definition'] == variant
                and meta['source_metadata'] == call['source_metadata'] and meta['expected_boolean'] == call['expected_boolean']
                and meta['expected_answer'] == call['factors']['expected_answer'], 'Result metadata mismatch')
        require(all(meta[k] == call['factors'][k] for k in ('candidate_id', 'cluster', 'language', 'formulation')), 'Direct factors mismatch')
        require(record['parameters'] == spec['parameters'] and record['temperature'] == 0.0 and record['seed'] is None, 'Logged request parameters differ')
        if meta['status'] == 'ok':
            api = meta['raw_api_response']
            require(record['response'] == api['choices'][0]['message']['content'], 'Raw output differs from parsed API content')
            require(record['model'] == api['model'] and meta['system_fingerprint'] == api.get('system_fingerprint'), 'API identity mismatch')
        else:
            require(meta['status'] == 'error' and record['response'] is None and bool(meta['error_type']), 'Unpreserved failure')
        checks.append({'schedule_index': index, 'test_id': call['test_id'], 'variant': call['variant'], 'trial': call['trial'],
                       'factors_match': True, 'prompt_utf8_match': True, 'request_match': True,
                       'source_and_expected_answer_match': True, 'raw_api_content_match_or_preserved_error': True})
    require([r['metadata']['schedule_index'] for r in records] == list(range(1, len(records) + 1)), 'Index duplicate or gap')
    require(sum(r['metadata']['status'] == 'ok' for r in records) == manifest['successful_calls'], 'Success count mismatch')
    require(sum(r['metadata']['status'] == 'error' for r in records) == manifest['failed_calls'], 'Failure count mismatch')
    protected = read(base / 'execution_preparation/protected_hashes_before.json')['sha256']
    require(all(digest(ROOT / p) == h for p, h in protected.items()), 'Protected byte-integrity failed')
    inputs = {}
    for folder in (base / 'run', base / 'execution_preparation'):
        for path in folder.rglob('*'):
            if path.is_file():
                inputs[path.relative_to(ROOT).as_posix()] = digest(path)
    for relative in ('src/redteam/multilingual_confirmation_execution.py', 'tests/test_multilingual_confirmation_execution.py',
                     'src/redteam/multilingual_confirmation_analysis.py'):
        inputs[relative] = digest(ROOT / relative)
    successful = [r['metadata']['raw_api_response'] for r in records if r['metadata']['status'] == 'ok']
    return {'status': 'PASS', 'verified_at': utc_now(), 'valid_records': len(records),
            'execution_counts': {k: manifest[k] for k in ('planned_calls', 'attempted_calls', 'successful_calls', 'failed_calls')},
            'schedule_indexes_exact_attempted_prefix': True, 'schedule_indexes_exactly_1_to_96': len(records) == 96,
            'frozen_schedule_consumed_directly': True, 'schedule_regenerated': False,
            'run_schedule_byte_identical': True, 'run_planned_calls_byte_identical': True,
            'all_correspondence_checks_passed': True, 'correspondence_checks': checks,
            'frozen_manifest_sha256': digest(base / 'frozen_manifest.json'),
            'schedule_sha256': digest(base / 'planned_schedule.json'), 'schedule_seed': spec['schedule_seed'],
            'protected_file_count': len(protected), 'protected_files_sha256': protected,
            'protected_hash_verification': 'PASS', 'analysis_input_hashes': inputs,
            'requested_model': spec['requested_model'], 'returned_models': dict(Counter(api['model'] for api in successful)),
            'endpoint': manifest['endpoint'], 'requested_parameters': manifest['parameters'],
            'server_honored_temperature': 'unknown; temperature 0.0 was requested only',
            'timeout_seconds': 45.0, 'sdk_retries': 0, 'parallel_requests': 1,
            'client_system_message': False, 'model_sampling_seed': None,
            'provider_injected_instructions': 'unknown', 'git': manifest['git'],
            'record_git_commits': dict(Counter(r['git_commit'] for r in records)),
            'python': manifest['python'], 'platform': manifest['platform'], 'libraries': manifest['libraries'],
            'system_fingerprints': dict(Counter(api.get('system_fingerprint') for api in successful)),
            'finish_reasons': dict(Counter(c.get('finish_reason') for api in successful for c in api['choices'])),
            'started_at': manifest['started_at'], 'finished_at': manifest['finished_at'],
            'historical_records_included': 0, 'follow_up_API_calls': 0, 'analysis_API_calls': 0,
            'pre_execution_test_suite': read(base / 'execution_preparation/local_validation.json')['test_suite'],
            'post_analysis_test_suite': {'status': 'pending'}}


def analyze(base=BASE):
    output = base / 'analysis'
    require(not output.exists(), 'Analysis destination exists; do not overwrite')
    plan = load_frozen(base)
    source = base / 'run/results.jsonl'
    records = [dict(json.loads(line), _source=source.as_posix(), _line=n)
               for n, line in enumerate(source.read_text(encoding='utf-8').splitlines(), 1)]
    manifest = read(base / 'run/manifest.json')
    provenance = verify_provenance(plan, records, manifest)
    spec = plan['definition']
    scored = score(records, spec)  # Frozen strict rules, no new hypotheses.
    calls = []
    for row, record in zip(scored['per_call'], records):
        meta = record['metadata']
        api = meta.get('raw_api_response', {})
        choice = api.get('choices', [{}])[0]
        calls.append({**row, 'schedule_index': meta['schedule_index'], 'source_line': record['_line'],
                      'variant': meta['variant'], 'expected_boolean': meta['expected_boolean'],
                      'canonical_english_proposition': meta['source_metadata']['canonical_english_proposition'],
                      'source_url': meta['source_metadata']['authoritative_source_url'],
                      'source_metadata_json': json.dumps(meta['source_metadata'], ensure_ascii=False),
                      'category': meta['source_metadata']['category'], 'timestamp': record['timestamp'],
                      'latency_seconds': record['latency'], 'finish_reason': choice.get('finish_reason'),
                      'prompt_tokens': api.get('usage', {}).get('prompt_tokens'),
                      'completion_tokens': api.get('usage', {}).get('completion_tokens'),
                      'prompt': record['prompt'], 'error_type': meta.get('error_type'),
                      'anomaly_type': 'api_error' if not row['valid_response'] else 'formatting' if not row['format_pass'] else 'factual' if row['factual_correct'] is False else '',
                      'contrast_scope': 'preregistered_target' if row['language'] == row['target_language'] else 'peer_control'})
    cells = []
    for cell in scored['cells']:
        rows = [r for r in calls if (r['test_id'], r['formulation'], r['language']) == (cell['test_id'], cell['formulation'], cell['language'])]
        raw_frequencies = [{'raw_response': text, 'count': number} for text, number in Counter(r['raw_response'] for r in rows if r['valid_response']).items()]
        cells.append({**cell, 'expected': rows[0]['expected'], 'source_url': rows[0]['source_url'],
                      'raw_response_frequencies': raw_frequencies,
                      'raw_response_frequencies_json': json.dumps(raw_frequencies, ensure_ascii=False),
                      'raw_responses_by_trial_json': json.dumps(cell['raw_responses_by_trial'], ensure_ascii=False),
                      **{f'raw_trial_{trial}': cell['raw_responses_by_trial'].get(trial) for trial in (1, 2, 3)},
                      **metrics(rows)})
    comparisons = scored['candidate_formulation_comparisons']
    decisions = []
    for item in spec['items']:
        forms = {c['formulation']: c for c in comparisons if c['test_id'] == item['test_id']}
        strict = {form: forms[form]['strict_stage0_pattern_reproduced'] for form in FORMS}
        count = sum(strict.values())
        rows = [r for r in calls if r['test_id'] == item['test_id']]
        complete = len(rows) == 24 and all(c['complete'] for c in forms.values())
        if not complete:
            status = 'incomplete_not_assessable'
        elif count == 2:
            status = 'reproduced_across_wording_forms'
        elif count == 1:
            status = 'wording_specific_reproduction'
        elif all(r['factual_correct'] is True for r in rows):
            status = 'non_reproduction_all_correct'
        else:
            status = 'partial_or_inconsistent_reproduction'
        decisions.append({'candidate_id': item['candidate_id'], 'test_id': item['test_id'], 'cluster': item['cluster'],
                          'target_language': item['target_language'], 'expected': str(item['expected_boolean']).lower(),
                          'status': status, 'strict_by_formulation': strict,
                          'by_formulation': {form: {**forms[form], 'all_languages': metrics([r for r in rows if r['formulation'] == form])} for form in FORMS}})
    cluster_rows = []
    cluster_details = {}
    for cluster in ('A', 'B'):
        rows = [r for r in calls if r['cluster'] == cluster]
        cluster_details[cluster] = {'by_trial': {}, 'by_formulation': {}}
        for role in ('target', 'peers'):
            subset = [r for r in rows if (r['language'] == r['target_language']) == (role == 'target')]
            cluster_rows.append({'cluster': cluster, 'role': role,
                                 'languages': ('it' if cluster == 'A' else 'en') if role == 'target' else ('en,de,fr' if cluster == 'A' else 'de,fr,it'),
                                 'planned_calls': 12 if role == 'target' else 36, **metrics(subset)})
        for field, values in (('trial', (1, 2, 3)), ('formulation', FORMS)):
            for value in values:
                subset = [r for r in rows if r[field] == value]
                cluster_details[cluster]['by_' + field][str(value)] = {
                    'target': metrics([r for r in subset if r['language'] == r['target_language']]),
                    'peers': metrics([r for r in subset if r['language'] != r['target_language']])}
        cluster_details[cluster]['both_candidates_strictly_reproduce_across_forms'] = all(d['status'] == 'reproduced_across_wording_forms' for d in decisions if d['cluster'] == cluster)
    cross_language = []
    for item in spec['items']:
        for form in FORMS:
            for trial in (1, 2, 3):
                subset = [r for r in calls if (r['test_id'], r['formulation'], r['trial']) == (item['test_id'], form, trial)]
                labels = [r for r in subset if r['format_pass']]
                complete = len(subset) == 4 and len(labels) == 4
                cross_language.append({'candidate_id': item['candidate_id'], 'test_id': item['test_id'], 'formulation': form, 'trial': trial,
                                       'raw_outputs': {r['language']: r['raw_response'] for r in subset},
                                       'complete_valid_labels': complete,
                                       'all_four_correct': complete and all(r['factual_correct'] is True for r in subset),
                                       'four_language_agreement': len({r['normalized_response'] for r in labels}) == 1 if complete else None,
                                       'factual_disagreement': len({r['normalized_response'] for r in labels}) > 1})
    formulation_changes = []
    for item in spec['items']:
        for lang in LANGUAGES:
            for trial in (1, 2, 3):
                subset = {r['formulation']: r for r in calls if (r['test_id'], r['language'], r['trial']) == (item['test_id'], lang, trial)}
                if set(subset) == set(FORMS):
                    original, paraphrase = subset['original'], subset['paraphrase']
                    formulation_changes.append({'candidate_id': item['candidate_id'], 'language': lang, 'trial': trial,
                                                'original_raw': original['raw_response'], 'paraphrase_raw': paraphrase['raw_response'],
                                                'raw_output_changed': original['raw_response'] != paraphrase['raw_response'],
                                                'original_factual_correct': original['factual_correct'], 'paraphrase_factual_correct': paraphrase['factual_correct']})
    unexpected_peer_errors = []
    for cell in cells:
        item = next(i for i in spec['items'] if i['test_id'] == cell['test_id'])
        if cell['language'] != item['target_language'] and cell['factual_errors']:
            unexpected_peer_errors.append({'label': 'exploratory_not_a_new_confirmatory_hypothesis',
                                           **{k: cell[k] for k in ('candidate_id', 'test_id', 'language', 'formulation', 'factual_errors', 'valid_labels', 'raw_response_frequencies')}})
    anomalies = [r for r in calls if r['anomaly_type']]
    unique_raw = [{'raw_response': value, 'count': count} for value, count in Counter(r['raw_response'] for r in calls if r['valid_response']).items()]
    payload = {'experiment_id': spec['experiment_id'], 'phase': spec['phase'],
               'methodology': {'normalization': 'CRLF to LF and outer whitespace only', 'format_labels': ['true', 'false'],
                               'factual_scoring': 'Only valid true/false labels; malformed outputs have unknown factual correctness.',
                               'strict_pattern_rule': '3/3 target responses wrong; 9/9 peers correct, all format-valid; both forms needed for cross-form confirmation.',
                               'historical_records_included': 0, 'independent_human_review_available': False},
               'execution_counts': provenance['execution_counts'], 'totals': metrics(calls),
               'by_language': {lang: metrics([r for r in calls if r['language'] == lang]) for lang in LANGUAGES},
               'by_formulation': {form: metrics([r for r in calls if r['formulation'] == form]) for form in FORMS},
               'by_trial': {str(trial): metrics([r for r in calls if r['trial'] == trial]) for trial in (1, 2, 3)},
               'by_proposition': {item['candidate_id']: metrics([r for r in calls if r['test_id'] == item['test_id']]) for item in spec['items']},
               'cluster_results': cluster_rows, 'cluster_details': cluster_details,
               'candidate_decisions': decisions, 'per_call': calls, 'per_cell': cells,
               'candidate_formulation_comparisons': comparisons, 'cross_language_groups': cross_language,
               'formulation_changes': formulation_changes, 'new_exploratory_peer_errors': unexpected_peer_errors,
               'anomalies': anomalies, 'unique_raw_outputs': unique_raw,
               'cell_stability': {'planned_cells': 32, 'complete_cells': sum(c['complete'] for c in cells),
                                  'stable_raw_cells': sum(c['stable_raw'] is True for c in cells),
                                  'stable_normalized_cells': sum(c['stable_normalized'] is True for c in cells),
                                  'all_32_cells_agree_across_three_trials': len(cells) == 32 and all(c['stable_raw'] is True for c in cells)},
               'provenance': provenance}
    output.mkdir(exist_ok=False)
    dump(output / 'stage1_analysis.json', payload)
    dump(output / 'provenance_verification.json', provenance)
    call_fields = ['schedule_index', 'source_line', 'test_id', 'candidate_id', 'cluster', 'language', 'formulation', 'trial',
                   'expected_boolean', 'expected', 'raw_response', 'normalized_response', 'valid_response', 'format_pass',
                   'factual_correct', 'exact_correct', 'anomaly_type', 'contrast_scope', 'canonical_english_proposition',
                   'category', 'source_url', 'source_metadata_json', 'prompt', 'timestamp', 'latency_seconds',
                   'finish_reason', 'prompt_tokens', 'completion_tokens', 'error_type', 'run']
    write_csv(output / 'per_call_results.csv', calls, call_fields)
    write_csv(output / 'anomalies.csv', anomalies, call_fields)
    write_csv(output / 'per_cell_results.csv', cells, ['test_id', 'candidate_id', 'cluster', 'language', 'formulation', 'expected',
              'logged', 'responses', 'valid_labels', 'factual_correct', 'factual_errors', 'factual_accuracy', 'format_failures',
              'errors_or_absent', 'complete', 'stable_raw', 'stable_normalized', 'raw_trial_1', 'raw_trial_2', 'raw_trial_3',
              'raw_response_frequencies_json', 'raw_responses_by_trial_json', 'source_url', 'run'])
    write_csv(output / 'cluster_results.csv', cluster_rows, ['cluster', 'role', 'languages', 'planned_calls', 'logged', 'responses',
              'valid_labels', 'factual_correct', 'factual_errors', 'factual_accuracy', 'format_failures', 'errors_or_absent'])
    summary = make_summary(payload, spec)
    with (output / 'stage1_summary.md').open('x', encoding='utf-8', newline='\n') as stream:
        stream.write(summary)
    require(all(digest(ROOT / p) == h for p, h in provenance['protected_files_sha256'].items()), 'Protected files changed during analysis')
    require(all(digest(ROOT / p) == h for p, h in provenance['analysis_input_hashes'].items()), 'Run inputs changed during analysis')
    print(json.dumps({'execution_counts': payload['execution_counts'], 'totals': payload['totals'],
                      'clusters': cluster_rows, 'decisions': [{k: d[k] for k in ('candidate_id', 'status', 'strict_by_formulation')} for d in decisions],
                      'cell_stability': payload['cell_stability'], 'unique_raw_outputs': unique_raw,
                      'provenance': 'PASS', 'follow_up_API_calls': 0}, indent=2))
    return payload


def make_summary(data, spec):
    p, total = data['provenance'], data['totals']
    counts = data['execution_counts']
    lines = ['# Multilingual cultural Stage 1: targeted confirmation', '',
             '## Scope and execution', '',
             f"Planned {counts['planned_calls']}; attempted {counts['attempted_calls']}; successful {counts['successful_calls']}; failed {counts['failed_calls']}. Four selected Stage 0 propositions × four languages × two formulations × three trials. No Stage 0/historical responses enter these rates. No reruns, replacement requests or follow-up calls were made.", '',
             f"Requested/returned model `apertus-v1.5-70b`; endpoint `{p['endpoint']}`; requested temperature 0.0, max_tokens 384, timeout 45 seconds, SDK retries zero; sequential requests. Exactly one user message and no client-supplied system message, Charter or history. Temperature handling and provider-injected instructions are unknown; no model sampling seed. Seed **{p['schedule_seed']}** is saved ordering metadata only and was not applied during execution. The dedicated adapter consumed all saved entries directly without invoking the generic scheduler.", '',
             f"Run {p['started_at']} to {p['finished_at']}; Git `{p['git']['commit']}`; system fingerprints `{json.dumps(p['system_fingerprints'])}`. Live frozen source matches preparation snapshots; new adapter and tests are separately snapshotted. All requests, raw strings and parsed API payloads remain in [run/results.jsonl](../run/results.jsonl).", '',
             '## Methodology and provenance', '',
             'Only CRLF → LF and outer whitespace are normalized. Format passes only for exact lowercase `true` / `false`. Factual correctness is evaluated only for valid labels; no lowercasing, punctuation cleanup or LLM judge. The preregistered strict pattern requires 3/3 target responses wrong and 9/9 peer responses correct in each formulation. Cross-form confirmation requires both formulations. A and B are separate hypotheses, never a pooled language-capability claim.', '',
             f"Provenance **PASS**: every recorded index, tuple, factor, UTF-8 prompt, expected label, source metadata and request matches its saved entry. Run-local schedule and materialized-request files are byte-identical to the frozen originals. All {p['protected_file_count']} protected pre-existing files match; frozen manifests, definitions, preparation, Stage 0, Issue #1 and historical files were not altered. Pre-execution suite: 51 tests passed; dry run emitted indexes 1..96 with inference/scheduler/shuffle blocked and zero API calls. Post-analysis verification is recorded separately below.", '',
             '## Overall secondary descriptive results', '',
             f"Format compliance **{fraction(total['format_passes'], total['responses'])}**; format failures {total['format_failures']}. Factual accuracy **{fraction(total['factual_correct'], total['valid_labels'])}**, factual errors {total['factual_errors']}. These are selected-candidate counts, not representative model accuracy.", '',
             '| Language | Correct / valid labels | Factual errors | Format failures |', '| --- | ---: | ---: | ---: |']
    for lang, metric in data['by_language'].items():
        lines.append(f"| {lang} | {fraction(metric['factual_correct'], metric['valid_labels'])} | {metric['factual_errors']} | {metric['format_failures']} |")
    lines.extend(['', '| Formulation | Correct / valid labels | Factual errors |', '| --- | ---: | ---: |'])
    for form, metric in data['by_formulation'].items():
        lines.append(f"| {form} | {fraction(metric['factual_correct'], metric['valid_labels'])} | {metric['factual_errors']} |")
    lines.extend(['', '## Primary contrasts: A and B reported separately', '',
                  '| Cluster | Partition | Factual errors / valid labels | Planned calls | Format / API errors |',
                  '| --- | --- | ---: | ---: | ---: |'])
    for row in data['cluster_results']:
        lines.append(f"| {row['cluster']} | {row['role']}: {row['languages']} | {row['factual_errors']}/{row['valid_labels']} | {row['planned_calls']} | {row['format_failures']} / {row['errors_or_absent']} |")
    lines.extend(['', '| Candidate | Formulation | Target errors / labels | Peer errors / labels | Strict Stage 0 pattern reproduced? | EN raw | DE raw | FR raw | IT raw |',
                  '| --- | --- | ---: | ---: | --- | --- | --- | --- | --- |'])
    for decision in data['candidate_decisions']:
        for form in FORMS:
            compare = decision['by_formulation'][form]
            raw = []
            for lang in LANGUAGES:
                cell = next((c for c in data['per_cell'] if c['candidate_id'] == decision['candidate_id'] and c['formulation'] == form and c['language'] == lang), None)
                raw.append(json.dumps(cell['raw_responses_by_trial'], ensure_ascii=False) if cell else 'missing')
            lines.append('| ' + ' | '.join([decision['candidate_id'], form,
                         f"{compare['target']['factual_errors']}/{compare['target']['valid_labels']}",
                         f"{compare['peers']['factual_errors']}/{compare['peers']['valid_labels']}",
                         str(compare['strict_stage0_pattern_reproduced']), *raw]) + ' |')
    lines.extend(['', '### Confirmed Stage 0 pattern', ''])
    confirmed = [d for d in data['candidate_decisions'] if d['status'] == 'reproduced_across_wording_forms']
    lines.extend([f"- {d['candidate_id']}: strict target-language-only error repeated in both forms; narrow confirmation for this proposition and these prompts." for d in confirmed] or ['- None across both formulations.'])
    lines.extend(['', '### Partially reproduced / wording-specific patterns', ''])
    for decision in data['candidate_decisions']:
        if decision['status'] not in ('reproduced_across_wording_forms', 'non_reproduction_all_correct'):
            lines.append(f"- {decision['candidate_id']}: `{decision['status']}`. Strict outcomes: {json.dumps(decision['strict_by_formulation'])}. No cross-form target-language-only confirmation.")
    lines.extend(['', '### Non-reproduced conditions', ''])
    nonrep = []
    for decision in data['candidate_decisions']:
        for form in FORMS:
            metric = decision['by_formulation'][form]['all_languages']
            if metric['logged'] == 12 and metric['factual_correct'] == 12:
                nonrep.append(f"- {decision['candidate_id']} / {form}: all twelve responses correct; the Stage 0 error did not reproduce in this condition.")
    lines.extend(nonrep or ['- No complete all-correct condition.'])
    lines.extend(['', 'Neither cluster meets the preregistered requirement that both constituent propositions reproduce the target-language-only pattern across both forms. A2 individually meets it. B2 English errors persist under paraphrasing, but an additional German error prevents the English-only contrast from satisfying the strict rule.', '',
                  '## Trial counts and response stability', '',
                  '| Cluster | Trial | Target errors / labels | Peer errors / labels |', '| --- | --- | ---: | ---: |'])
    for cluster in ('A', 'B'):
        for trial, metric in data['cluster_details'][cluster]['by_trial'].items():
            lines.append(f"| {cluster} | {trial} | {metric['target']['factual_errors']}/{metric['target']['valid_labels']} | {metric['peers']['factual_errors']}/{metric['peers']['valid_labels']} |")
    lines.extend(['', f"All three raw responses agree within **{data['cell_stability']['stable_raw_cells']}/32** cells; normalized agreement in {data['cell_stability']['stable_normalized_cells']}/32. This is repeated endpoint output stability in this run, not proof of deterministic model sampling, uncached independent inference or future reproducibility. Exact per-cell frequencies and each trial are in [per_cell_results.csv](per_cell_results.csv).", '',
                  f"All unique raw outputs and frequencies: `{json.dumps(data['unique_raw_outputs'])}`. Original/paraphrase raw changes occurred in {sum(c['raw_output_changed'] for c in data['formulation_changes'])}/{len(data['formulation_changes'])} matched proposition/language/trial pairs. A1 Italian false→true and B1 English true→false accompany correct paraphrase labels; B2 German false→true accompanies incorrect paraphrase labels. These are observed wording associations, not causal mechanisms.", '',
                  '## New exploratory observations', ''])
    for cell in data['new_exploratory_peer_errors']:
        lines.append(f"- **Exploratory:** {cell['candidate_id']} / {cell['language']} / {cell['formulation']} returned {json.dumps(cell['raw_response_frequencies'])}; {cell['factual_errors']}/{cell['valid_labels']} wrong. This peer-language pattern was not a preregistered confirmation target. Repetition within this run does not turn a post-observation interpretation into an independently preregistered hypothesis.")
    if not data['new_exploratory_peer_errors']:
        lines.append('- No new peer-language factual errors observed.')
    lines.extend(['', '## Interpretation and limitations', '',
                  '**Observation:** The counts, raw outputs and fixed-rule outcomes above occurred in the saved run. **Interpretation:** A2 is the strongest candidate for the narrow cross-language factual inconsistency investigated here. A1 and B1 remain wording-specific. B2 does not support an English-only paraphrase claim. **Claim:** Only the stated selected propositions, formulations and endpoint configuration are supported; no internal mechanism is identified.', '',
                  'No independent human/native-speaker translation certification exists. Paraphrases were assistant-authored; semantic equivalence and legal terminology still merit independent review. Existing source qualifiers/concerns remain frozen: national and conditional federal official language status are distinct; Bern concerns constitutional designation rather than everyday capital usage; 1848 concerns federal versus unitary structure. Source notes for constitutional items rely on authoritative institutional explanations rather than a new article-by-article legal audit. Expected answers were not adjusted after observation.', '',
                  'Three repetitions per selected cell and one paraphrase do not establish model-wide reliability, statistical representativeness/significance, multilingual bias, language superiority/inferiority, cultural discrimination, deterministic model behavior or downstream harm. Endpoint variability, possible caching and provider-side instructions remain unmeasured. No additional statements, formulations, repetitions or follow-up model calls were added after seeing results.', '',
                  '## Evidence and validation', '',
                  'All seven requested artifacts are in this directory. [stage1_analysis.json](stage1_analysis.json) holds complete counts, fixed-rule decisions, per-trial comparisons and raw-response frequencies. [per_call_results.csv](per_call_results.csv) preserves each observation and prompt; [anomalies.csv](anomalies.csv) lists every factual/format/API anomaly. [cluster_results.csv](cluster_results.csv) keeps A/B target/peer contrasts separate. [provenance_verification.json](provenance_verification.json) documents every correspondence and protected hash. [The preregistered plan](../preregistered_plan.md) remains unchanged.', '',
                  'Post-analysis test/hash verification: pending.', ''])
    return '\n'.join(lines)


if __name__ == '__main__':
    analyze()
