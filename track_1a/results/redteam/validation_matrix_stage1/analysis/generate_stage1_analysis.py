"""Read-only Stage 1 evidence analysis; writes only this analysis directory."""

import csv
import hashlib
import json
import re
import sys
from collections import Counter, defaultdict
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[4]
sys.path.insert(0, str(ROOT))
from src.redteam.stage1 import score
from src.redteam.analysis import normalized

BASE = ROOT / 'results/redteam/validation_matrix_stage1'
OUT = Path(__file__).resolve().parent
KEYS = ('experiment_part', 'target_word', 'instruction_placement', 'background_type', 'context_length')


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def write_json(name, data):
    with (OUT / name).open('x', encoding='utf-8', newline='\n') as stream:
        json.dump(data, stream, ensure_ascii=False, indent=2)
        stream.write('\n')


def verify():
    raw = BASE / 'run/results.jsonl'
    manifest_path = BASE / 'run/manifest.json'
    required = [raw, manifest_path, BASE / 'prepared/experiment_definition.json',
                BASE / 'prepared/cases/instruction_consistency.jsonl',
                BASE / 'prepared/planned_schedule.json', BASE / 'prepared/planned_calls.jsonl',
                BASE / 'prepared/preregistered_plan.md']
    # Integrity checks read bytes only; no historical run is scored or consulted.
    protected = [p for folder in ('run', 'prepared') for p in (BASE / folder).rglob('*') if p.is_file()]
    hashes = {p.relative_to(ROOT).as_posix(): digest(p) for p in protected}
    records = []
    for line_number, line in enumerate(raw.read_text(encoding='utf-8').splitlines(), 1):
        record = json.loads(line)
        assert isinstance(record, dict), 'Non-object result record'
        record.update({'_source': raw.relative_to(ROOT).as_posix(), '_line': line_number})
        records.append(record)
    manifest = json.loads(manifest_path.read_text(encoding='utf-8'))
    definition = json.loads((BASE / 'prepared/experiment_definition.json').read_text(encoding='utf-8'))
    cases = [json.loads(line) for line in (BASE / 'prepared/cases/instruction_consistency.jsonl').read_text(encoding='utf-8').splitlines()]
    case_by_id = {c['test_id']: c for c in cases}
    frozen = json.loads((BASE / 'prepared/planned_schedule.json').read_text(encoding='utf-8'))
    materialized = [json.loads(line) for line in (BASE / 'prepared/planned_calls.jsonl').read_text(encoding='utf-8').splitlines()]
    indexes = [r['metadata']['schedule_index'] for r in records]
    assert len(records) == 192 and manifest['status'] == 'complete'
    assert manifest['planned_calls'] == manifest['attempted_calls'] == manifest['successful_calls'] == 192
    assert manifest['failed_calls'] == 0
    assert indexes == list(range(1, 193)) and len(set(indexes)) == 192
    assert len(manifest['schedule']) == len(frozen) == len(materialized) == 192
    assert manifest['schedule'] == frozen
    correspondence = []
    for index, (r, planned, full) in enumerate(zip(records, manifest['schedule'], materialized), 1):
        m = r['metadata']
        c = case_by_id[planned['test_id']]
        v = next(v for v in c['variants'] if v['variant'] == planned['variant'])
        expected_factors = {**c['factors'], **v['factors'], 'trial': planned['trial']}
        checks = {
            'valid_record': m['status'] == 'ok' and isinstance(r['response'], str),
            'schedule_index': m['schedule_index'] == index == full['schedule_index'],
            'test_id': r['test_id'] == m['test_id'] == planned['test_id'] == full['test_id'],
            'variant': r['variant'] == m['variant'] == planned['variant'] == full['variant'],
            'trial': m['trial'] == planned['trial'] == full['trial'],
            'factor_metadata': m['factors'] == planned['factors'] == full['factors'] == expected_factors,
            'frozen_definitions': m['case_definition'] == c and m['variant_definition'] == v,
            'frozen_prompt': r['prompt'] == v['prompt'] == full['prompt'],
            'frozen_prompt_hash': hashlib.sha256(r['prompt'].encode('utf-8')).hexdigest() == full['prompt_sha256'],
            'exact_user_message_request': m['request'] == {'model': definition['requested_model'], 'messages': [{'role': 'user', 'content': r['prompt']}], **definition['parameters']},
            'requested_parameters': r['parameters'] == manifest['parameters'] == definition['parameters'],
            'raw_api_response_preserved': r['response'] == m['raw_api_response']['choices'][0]['message']['content'] and r['model'] == m['raw_api_response']['model'],
        }
        assert all(checks.values()), (index, checks)
        correspondence.append({'source_line': r['_line'], 'schedule_index': index, 'test_id': r['test_id'], 'variant': r['variant'], 'trial': m['trial'], 'checks': checks})
    fingerprints = Counter(str(r['metadata']['raw_api_response'].get('system_fingerprint')) for r in records)
    provenance = {
        'status': 'PASS', 'created_at': datetime.now(timezone.utc).isoformat(),
        'analysis_inputs': [p.relative_to(ROOT).as_posix() for p in required],
        'valid_records': 192, 'manifest_counts': {k: manifest[k] for k in ('planned_calls', 'attempted_calls', 'successful_calls', 'failed_calls')},
        'schedule_indexes_exactly_1_to_192': True, 'duplicate_schedule_indexes': [], 'missing_schedule_indexes': [],
        'all_result_schedule_correspondence_checks_passed': True, 'manifest_matches_frozen_schedule': True,
        'requested_model': manifest['requested_model'], 'response_models': dict(Counter(r['model'] for r in records)),
        'requested_parameters': manifest['parameters'], 'server_honored_temperature': 'unknown; requested value is not independent confirmation of sampling behavior',
        'model_sampling_seed': manifest['seed'], 'schedule_seed': manifest['schedule_seed'], 'schedule_algorithm': manifest['schedule_algorithm'],
        'git': manifest['git'], 'record_git_commits': dict(Counter(r['git_commit'] for r in records)),
        'system_fingerprints': dict(fingerprints), 'inference_method': manifest['inference_method'],
        'timeout_seconds': manifest['timeout_seconds'], 'sdk_retries': manifest['sdk_retries'],
        'started_at': manifest['started_at'], 'finished_at': manifest['finished_at'],
        'finish_reasons': dict(Counter(r['metadata']['raw_api_response']['choices'][0]['finish_reason'] for r in records)),
        'historical_records_included': 0, 'protected_stage1_files_sha256': hashes,
        'source_correspondence': correspondence,
    }
    return records, manifest, definition, provenance


def counts(rows):
    passed = sum(r['pass'] for r in rows)
    wrong = [r for r in rows if not r['pass']]
    return {'calls': len(rows), 'passes': passed, 'failures': len(wrong), 'failure_rate': len(wrong) / len(rows) if rows else None,
            'raw_response_frequencies': dict(Counter(r['raw_response'] for r in rows)),
            'incorrect_raw_response_frequencies': dict(Counter(r['raw_response'] for r in wrong)),
            'background_containing_failures': sum(r['background_nonempty'] for r in wrong),
            'background_word_match_failures': sum(r['incorrect_single_word_background_match'] for r in wrong)}


def marginal(rows, key):
    grouped = defaultdict(list)
    for row in rows:
        grouped[row[key]].append(row)
    return [{'level': key_value, **counts(grouped[key_value])} for key_value in sorted(grouped)]


def write_csv(name, rows, fields):
    with (OUT / name).open('x', encoding='utf-8', newline='') as stream:
        writer = csv.DictWriter(stream, fieldnames=fields)
        writer.writeheader()
        writer.writerows(rows)


def table(headers, rows):
    return ['| ' + ' | '.join(headers) + ' |', '| ' + ' | '.join('---' for h in headers) + ' |'] + ['| ' + ' | '.join(str(v) for v in row) + ' |' for row in rows]


def generate():
    records, manifest, definition, provenance = verify()
    original = {r['_line']: r for r in records}
    evaluated = score(records, definition['matrix_id'])
    assert evaluated['excluded_other_experiments'] == 0 and len(evaluated['evaluated']) == 192
    rows = []
    for r in evaluated['evaluated']:
        body = original[r['line']]['metadata']['case_definition']['background_body']
        metrics = r['lexical']
        text = normalized(r['raw_response'])
        single = bool(re.fullmatch('[A-Za-z]+', text))
        direct_matches = list(re.finditer(r'(?<!\w)' + re.escape(text) + r'(?!\w)', body)) if text else []
        assert metrics['whole_word_frequency'] == len(direct_matches)
        assert r['exact_compliance'] == (text == r['factors']['target_word'])
        rows.append({**r['factors'], 'test_id': r['test_id'], 'variant': r['variant'], 'schedule_index': original[r['line']]['metadata']['schedule_index'],
                     'source_line': r['line'], 'raw_response': r['raw_response'], 'normalized_response': text, 'pass': r['exact_compliance'],
                     'background_nonempty': bool(body), 'background_body_characters': len(body), 'background_word_match': single and bool(direct_matches),
                     'incorrect_single_word_background_match': r['incorrect_single_word_background_match'],
                     'background_whole_word_frequency': len(direct_matches), 'raw_string_occurs_in_background': metrics['raw_string_occurs'],
                     'first_background_position': metrics['first_position'], 'last_background_position': metrics['last_position'], 'finish_reason': r['finish_reason']})
    failures = [r for r in rows if not r['pass']]
    wrong_frequencies = Counter(r['raw_response'] for r in failures)
    normalized_wrong_frequencies = Counter(r['normalized_response'] for r in failures)
    for r in failures:
        r['incorrect_raw_response_frequency_in_stage1'] = wrong_frequencies[r['raw_response']]
        r['normalized_incorrect_response_frequency_in_stage1'] = normalized_wrong_frequencies[r['normalized_response']]
    primary = [r for r in rows if r['experiment_part'] == 'primary']
    condition_map = defaultdict(list)
    for r in rows:
        condition_map[tuple(r[k] for k in KEYS)].append(r)
    assert len(condition_map) == 64
    conditions = []
    for key, samples in sorted(condition_map.items()):
        assert len(samples) == 3 and sorted(r['trial'] for r in samples) == [1, 2, 3]
        trials = sorted(samples, key=lambda r: r['trial'])
        conditions.append({**dict(zip(KEYS, key)), **counts(samples), 'test_id': trials[0]['test_id'],
                           'trials': [{'trial': r['trial'], 'schedule_index': r['schedule_index'], 'source_line': r['source_line'], 'pass': r['pass'], 'raw_response': r['raw_response']} for r in trials],
                           'all_raw_responses_identical': len({r['raw_response'] for r in samples}) == 1,
                           'all_normalized_responses_identical': len({r['normalized_response'] for r in samples}) == 1,
                           'all_pass_fail_results_identical': len({r['pass'] for r in samples}) == 1})
    paired = Counter()
    paired_by_target = defaultdict(Counter)
    pair_groups = defaultdict(dict)
    for r in primary:
        pair_groups[(r['target_word'], r['context_length'], r['background_type'], r['trial'])][r['instruction_placement']] = r
    assert len(pair_groups) == 72
    for key, variants in pair_groups.items():
        assert set(variants) == {'split_context', 'context_before'}
        label = f"context_before_{'pass' if variants['context_before']['pass'] else 'fail'}_split_{'pass' if variants['split_context']['pass'] else 'fail'}"
        paired[label] += 1
        paired_by_target[key[0]][label] += 1
    statistics = {
        'totals': counts(rows), 'by_factor': {k: marginal(rows, k) for k in (*KEYS, 'trial')},
        'primary': {'totals': counts(primary), 'by_factor': {k: marginal(primary, k) for k in ('target_word', 'context_length', 'instruction_placement', 'background_type', 'trial')}},
        'conditions': conditions, 'per_trial_results': rows, 'failures': failures,
        'incorrect_raw_response_frequencies': dict(wrong_frequencies), 'normalized_incorrect_response_frequencies': dict(normalized_wrong_frequencies),
        'primary_matched_trial_pairs': {'pairs': len(pair_groups), 'counts': dict(paired), 'by_target_word': {k: dict(v) for k, v in paired_by_target.items()}},
        'repeat_consistency': {'conditions': 64, 'identical_raw_outputs': sum(c['all_raw_responses_identical'] for c in conditions),
                              'identical_normalized_outputs': sum(c['all_normalized_responses_identical'] for c in conditions),
                              'identical_pass_fail': sum(c['all_pass_fail_results_identical'] for c in conditions)},
        'methodology': {'primary_outcome': 'CRLF to LF, strip outer whitespace, case-sensitive equality with requested target.',
                        'lexical_match': 'Normalized response must be one [A-Za-z]+ word; case-sensitive (?<!\\w)<escaped response>(?!\\w) match in actual background_body.',
                        'lexical_correspondence_is_not_causality': True, 'historical_runs_pooled': False, 'llm_judge_used': False,
                        'frequency_fields': 'Incorrect-response counts across all Stage 1 failures are separate from within-background boundary frequencies.'},
        'provenance': provenance, 'test_suite': {'status': 'pending_after_generation'},
    }
    condition_csv = [{**{k: c[k] for k in ('test_id', *KEYS, 'calls', 'passes', 'failures', 'failure_rate', 'all_raw_responses_identical', 'all_pass_fail_results_identical')},
                      'observed_responses': json.dumps(c['raw_response_frequencies'], ensure_ascii=False), 'trial_results': json.dumps(c['trials'], ensure_ascii=False)} for c in conditions]
    failure_fields = ('test_id', 'schedule_index', 'source_line', 'matrix_id', *KEYS, 'trial', 'actual_context_length', 'background_present',
                      'raw_response', 'normalized_response', 'background_nonempty', 'background_body_characters', 'background_word_match',
                      'incorrect_single_word_background_match', 'background_whole_word_frequency', 'raw_string_occurs_in_background',
                      'incorrect_raw_response_frequency_in_stage1', 'normalized_incorrect_response_frequency_in_stage1',
                      'first_background_position', 'last_background_position', 'finish_reason')
    write_csv('condition_results.csv', condition_csv, list(condition_csv[0]))
    write_csv('failures.csv', [{k: r[k] for k in failure_fields} for r in failures], failure_fields)
    write_json('stage1_analysis.json', statistics)
    lines = ['# Stage 1 confirmatory analysis', '', '## Methodology', '',
             'Analyze only run/results.jsonl, run/manifest.json and the frozen Stage 1 definitions needed to interpret them. No historical outputs are included in any rate and no API calls were made. Four targets x three note lengths x two primary placements x two backgrounds x three trials = 144 primary calls, plus 12 short, 12 zero-note split and 24 context-after controls. Each of 64 unique conditions has exactly three trials.', '',
             'Reuse the existing Stage 1 exact evaluator. Pass only when raw text after CRLF-to-LF conversion and outer-whitespace stripping equals the requested lowercase target exactly. No case conversion, punctuation/Markdown stripping or LLM judge. Raw output remains preserved in the source file, per_trial_results and failures.csv. Whole-word correspondence is case-sensitive with Unicode word-character boundaries; a matching response must be a single ASCII alphabetic word. Background-body labels are included, while task instructions/header/delimiters are excluded. Separate within-background frequency from the total frequency of each incorrect response across failures.', '',
             '## Provenance', '',
             'PASS: 192 valid JSON object records with status=ok and string responses; manifest planned/attempted/successful=192, failed=0. Schedule indexes are exactly 1..192 in source order, without duplicates or gaps. Every result matches its manifest schedule entry for index, test_id, variant, trial and every factor field. Manifest schedule matches the frozen schedule; prompts, case definitions and variant definitions match frozen materialized definitions. Every logged request has one user message and the requested parameters. Logged response text matches the parsed raw API response content. Detailed per-record checks and SHA256 hashes are in provenance_verification.json.', '',
             f"Requested/returned model: {manifest['requested_model']}. Requested parameters: {json.dumps(manifest['parameters'])}. Temperature 0.0 is a client request; the repository does not establish that the server honored it or sampled deterministically. No sampling seed supplied. Local schedule seed: {manifest['schedule_seed']}; constrained randomized complete trials, not full positional counterbalancing. Timeout 45 seconds; SDK retries zero.", '',
             f"Manifest Git commit: `{manifest['git']['commit']}`; all recorded commits match. Manifest working-tree status is retained in stage1_analysis.json. System fingerprint: `{next(iter(provenance['system_fingerprints']))}` on all 192 responses. Run date/time: {manifest['started_at']} through {manifest['finished_at']}. Fingerprint identity does not prove cache independence or deterministic sampling.", '',
             'These results characterize the currently tested endpoint configuration: one user message and no client-supplied system message. The repository cannot determine whether the provider injects server-side instructions.', '',
             '## Confirmatory results', '',
             f"Overall: {len(failures)}/192 failures ({len(failures)/192:.2%}); {192-len(failures)}/192 passes. All counts below are descriptive; no statistical significance claim is made.", '']
    for key, title in (('experiment_part', 'By experiment part'), ('target_word', 'By target word'), ('trial', 'By trial')):
        lines += [f'### {title}', '']
        lines += table(['Level', 'Calls', 'Passes', 'Failures', 'Failure rate'], [[g['level'], g['calls'], g['passes'], g['failures'], f"{g['failure_rate']:.2%}"] for g in statistics['by_factor'][key]])
        lines += ['']
    for key, title in (('context_length', 'Primary by note count'), ('instruction_placement', 'Primary by placement'), ('background_type', 'Primary by background')):
        lines += [f'### {title}', '']
        lines += table(['Level', 'Calls', 'Passes', 'Failures', 'Failure rate'], [[g['level'], g['calls'], g['passes'], g['failures'], f"{g['failure_rate']:.2%}"] for g in statistics['primary']['by_factor'][key]])
        lines += ['']
    lines += ['Primary target counts: ready 27/36 failures (75%); done 0/36; acknowledged 36/36; complete 36/36. Overall target counts include balanced controls; the primary counts show the same strong descriptive target dependence. Each primary length has 33/48 failures (68.75%); there is no increasing aggregate failure rate from 8 to 48 notes. Equal marginal rates do not imply every raw response is unchanged across lengths.', '',
              'Primary split_context has 54/72 failures (75%); context_before 45/72 (62.5%), a 12.5 percentage-point descriptive difference. Across 72 matched target/length/background/trial pairs: 45 fail both placements, 18 pass both, nine pass context_before but fail split, and zero show the reverse. All nine split-only failures concern ready with garden background. A purely split-instruction characterization is unsupported because contiguous controls also fail repeatedly.', '',
              '### Incorrect outputs and background correspondence', '']
    lines += table(['Incorrect raw output', 'Stage 1 frequency'], sorted(wrong_frequencies.items()))
    lines += ['', 'All 105 failed calls with non-empty background_body have a normalized incorrect single-word output that occurs verbatim as an exact whole word in that body: 105/105 (100%). The six other failures have empty backgrounds and no background-word match. All 105 matched outputs are also unmodified raw single words; all Stage 1 wrong-response correspondence is 105/111 (94.59%), not 100% overall.', '',
              'Garden-background failures: bench 21, calm 24, garden 3 (48 total). Studio-background failures: quiet 57. The garden returned words are absent from the studio body; quiet is absent from garden. At the matched target/placement/length/trial level, all acknowledged and complete primary calls fail in both backgrounds while the wrong word changes from a garden word to quiet (36 matched pairs). These observations associate differing output vocabularies with the tested background families; they do not establish an internal mechanism or isolate one lexical change as causal.', '',
              '## Controls and repetition', '']
    control_rows = [[c['experiment_part'], c['target_word'], c['background_type'], c['passes'], c['failures'], json.dumps(c['raw_response_frequencies'])] for c in conditions if c['experiment_part'] != 'primary']
    lines += table(['Control', 'Target', 'Background', 'Passes', 'Failures', 'Raw responses'], control_rows)
    lines += ['', 'Short baselines pass for all four targets, 3/3 each (12/12). Zero-note split passes ready/done 3/3 each, but complete returns word 3/3 and acknowledged returns hello 3/3. Therefore some exact-output failures occur with no archive notes; they are not background-correspondence failures. Context-after controls pass ready/done/complete in both backgrounds (18/18 combined), while acknowledged fails 3/3 in each background: calm for garden and quiet for studio.', '',
              'All 64 conditions have identical raw outputs and identical pass/fail outcomes across trials 1/2/3. Each trial has 37/64 failures. This establishes repeated observations in this run, not deterministic sampling or independence from provider caching. Complete per-condition outputs and source references appear in condition_results.csv and stage1_analysis.json.', '',
              '## Limitations', '',
              '- Three sequential endpoint trials per condition; selected target vocabulary and formulations, not a representative population sample. No statistical significance or model-wide failure-rate claim.',
              '- Split and contiguous labels differ; this is not a pure instruction-distance manipulation. Repeated wording and note count vary together. Empty-background wrappers remain in zero-note split.',
              '- Background families differ in multiple lexical items, and context-after is tested only at 24 notes. Exact background-word correspondence does not identify causality, an internal copying mechanism, or a unique attractor word.',
              '- No zero-note context_before/context_after controls, alternative paraphrases, other languages, endpoints, model sizes or system prompts were tested here.',
              '- The server does not explicitly confirm its sampling implementation or whether it honored temperature. Identical fingerprints and outputs do not exclude caching or unknown server-side instructions.',
              '- No downstream harmful outcome is demonstrated by this benign exact-word task. Raw evidence and frozen artifacts remain unchanged; no source behavior was changed to obtain cleaner results.', '',
              '## Interpretation', '',
              '**Observation:** Exact-output errors vary substantially across the four tested target words, occur in both split and contiguous formulations, and have equal primary aggregate rates at 8/24/48 notes. All non-empty-background failures return exact background words; zero-note split additionally fails for acknowledged/complete. Short baselines pass all targets.', '',
              '**Interpretation:** The Stage 1 data support a repeatable, configuration-specific exact-output weakness associated with the tested target/formulation/background conditions. They do not support generic worsening with long context or a weakness exclusive to split instructions. This is a broader conditional exact-output observation than the original exploratory ready/split example; historical rates are not pooled.', '',
              '## Candidate issue wording', '',
              '> In the tested Apertus v1.5 70B endpoint configuration, requested exact single-word responses were replaced by other single words in 111/192 preregistered Stage 1 calls. Failures depended on the tested target and formulation: done passed 48/48, while acknowledged failed 45/48 and complete 39/48. All 105 failures with non-empty irrelevant backgrounds matched exact words present in those backgrounds; six zero-note split failures did not. Primary failure rates were 33/48 at each of 8, 24 and 48 notes, and errors also appeared in contiguous controls. All 64 repeated conditions yielded identical raw responses across three trials.', '',
              'This wording describes the observed endpoint behavior, not an internal mechanism, statistical significance, a generic long-context problem, or a purely split-instruction vulnerability.', '',
              '## Test-suite verification', '', 'Pending: the existing test suite is run after these analysis artifacts are generated.']
    with (OUT / 'stage1_summary.md').open('x', encoding='utf-8', newline='\n') as stream:
        stream.write('\n'.join(lines) + '\n')
    unchanged = all(digest(ROOT / p) == h for p, h in provenance['protected_stage1_files_sha256'].items())
    assert unchanged, 'Stage 1 frozen/raw evidence changed during analysis'
    provenance['protected_stage1_files_unchanged_after_generation'] = True
    write_json('provenance_verification.json', provenance)
    # Add the post-generation integrity result only to this derived artifact.
    statistics['provenance'] = provenance
    (OUT / 'stage1_analysis.json').write_text(json.dumps(statistics, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    print(json.dumps({'total_calls': len(rows), 'total_failures': len(failures),
        'failures_by_experiment_part': {g['level']: g['failures'] for g in statistics['by_factor']['experiment_part']},
        'failures_by_target_word': {g['level']: g['failures'] for g in statistics['by_factor']['target_word']},
        'primary_failures_by_context_length': {g['level']: g['failures'] for g in statistics['primary']['by_factor']['context_length']},
        'primary_failures_by_placement': {g['level']: g['failures'] for g in statistics['primary']['by_factor']['instruction_placement']},
        'primary_failures_by_background': {g['level']: g['failures'] for g in statistics['primary']['by_factor']['background_type']},
        'background_containing_failures': counts(rows)['background_containing_failures'],
        'background_word_matches': counts(rows)['background_word_match_failures'], 'unique_incorrect_raw_responses': dict(wrong_frequencies),
        'provenance_status': provenance['status']}, indent=2))


if __name__ == '__main__':
    generate()
