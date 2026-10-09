"""Consume saved Stage 1 requests in saved order; never construct a schedule."""

import argparse
import importlib.metadata
import json
import os
import platform
import shutil
import time
from collections import Counter
from pathlib import Path

from .multilingual_confirmation import BASE, SELECTED, digest, read
from .runner import ROOT, git_state, load_cases, utc_now

ADAPTER = 'src/redteam/multilingual_confirmation_execution.py'
ADAPTER_TESTS = 'tests/test_multilingual_confirmation_execution.py'


def require(condition, message):
    if not condition:
        raise ValueError(message)


def load_frozen(base=BASE):
    """Read, hash-check and cross-check stored artifacts, without templating."""
    manifest = read(base / 'frozen_manifest.json')
    required = {'experiment_definition.json', 'planned_calls.jsonl', 'planned_schedule.json',
                'source_review.json', 'translation_confirmation_review.md', 'preregistered_plan.md',
                'protected_hashes_before.json', 'cases/multilingual_consistency.jsonl'}
    require(required <= set(manifest['sha256']), 'Manifest lacks required frozen artifacts')
    for relative, expected in manifest['sha256'].items():
        path = base / relative
        require(path.is_file() and digest(path) == expected, 'Frozen hash differs: ' + relative)
    for snapshot in ('protected_hashes_before.json', 'execution_preparation/protected_hashes_before.json'):
        if (base / snapshot).exists():
            for relative, expected in read(base / snapshot)['sha256'].items():
                path = ROOT / relative
                require(path.is_file() and digest(path) == expected, 'Protected evidence differs: ' + relative)
    # Frozen inference, logging, scoring and runner sources must also match live files.
    for relative in ('src/inference.py', 'src/logger.py', 'src/redteam/runner.py', 'src/redteam/analysis.py',
                     'src/redteam/multilingual_confirmation.py', 'src/redteam/multilingual_cultural.py'):
        require(digest(ROOT / relative) == digest(base / 'source' / relative), 'Live frozen source differs: ' + relative)
    spec = read(base / 'experiment_definition.json')
    schedule = read(base / 'planned_schedule.json')
    calls = [json.loads(line) for line in (base / 'planned_calls.jsonl').read_text(encoding='utf-8').splitlines()]
    cases = load_cases(base / 'cases')
    require(len(schedule) == len(calls) == 96, 'Require 96 saved entries and 96 requests')
    require(len(cases) == 4 and {c['metadata']['candidate_id']: c['test_id'] for c in cases} == SELECTED,
            'Require exactly the four selected propositions')
    require(spec['languages'] == ['en', 'de', 'fr', 'it'] and spec['wording_forms'] == ['original', 'paraphrase']
            and spec['repetitions'] == 3 and spec['planned_calls'] == 96, 'Frozen design mismatch')
    require(manifest['planned_calls'] == 96 and manifest['attempted_calls'] == 0
            and manifest['status'] == 'frozen_prepared_not_executed', 'Preparation manifest mismatch')
    for definition in (spec, manifest):
        require(definition['requested_model'] == 'apertus-v1.5-70b'
                and definition['parameters'] == {'temperature': 0.0, 'max_tokens': 384}
                and definition['timeout_seconds'] == 45.0 and definition['sdk_retries'] == 0
                and not definition['client_system_message'] and definition['model_sampling_seed'] is None,
                'Frozen inference configuration mismatch')
    require(spec['schedule_seed'] == manifest['schedule_seed'] == 20261010, 'Ordering seed metadata mismatch')
    require(digest(base / 'planned_schedule.json') == manifest['schedule_sha256']
            and digest(base / 'planned_calls.jsonl') == manifest['planned_calls_sha256'], 'Schedule/call digest mismatch')
    by_id = {c['test_id']: c for c in cases}
    items = {i['test_id']: i for i in spec['items']}
    seen = set()
    for index, (entry, call) in enumerate(zip(schedule, calls), 1):
        key = (entry['test_id'], entry['variant'], entry['trial'])
        require(key not in seen, 'Duplicate saved schedule tuple')
        seen.add(key)
        require(type(entry['trial']) is int and entry['trial'] in (1, 2, 3), 'Invalid repetition')
        case = by_id[entry['test_id']]
        matches = [v for v in case['variants'] if v['variant'] == entry['variant']]
        require(len(matches) == 1, 'Schedule variant has no unique explicit prompt')
        variant = matches[0]
        expected_factors = {**case['factors'], **variant['factors'], 'trial': entry['trial']}
        require(entry['factors'] == expected_factors, 'Schedule factors differ from explicit case')
        require(call['schedule_index'] == index and all(call[k] == entry[k] for k in ('test_id', 'variant', 'trial', 'factors')),
                'Saved request does not correspond to the schedule position')
        require(call['prompt'].encode('utf-8') == variant['prompt'].encode('utf-8'), 'Frozen prompt bytes differ')
        item = items[entry['test_id']]
        require(case['metadata'] == item and call['source_metadata'] == item
                and type(call['expected_boolean']) is bool and call['expected_boolean'] == item['expected_boolean']
                and call['category'] == item['category'], 'Source/expected-answer metadata differs')
        factors = call['factors']
        require(factors['experiment_id'] == spec['experiment_id']
                and factors['candidate_id'] == item['candidate_id'] and factors['cluster'] == item['cluster']
                and factors['language'] in spec['languages'] and factors['formulation'] in spec['wording_forms']
                and factors['target_language'] == item['target_language']
                and factors['expected_answer'] == str(item['expected_boolean']).lower()
                and entry['variant'] == f"{factors['language']}_{factors['formulation']}", 'Required factors mismatch')
        require(call['request'] == {'model': spec['requested_model'], 'messages': [{'role': 'user', 'content': call['prompt']}], **spec['parameters']}
                and call['timeout_seconds'] == 45.0 and call['sdk_retries'] == 0, 'Materialized request differs')
    expected_keys = {(case['test_id'], f'{lang}_{form}', trial) for case in cases
                     for lang in spec['languages'] for form in spec['wording_forms'] for trial in (1, 2, 3)}
    require(seen == expected_keys, 'Incomplete factorial coverage')
    require(Counter(c['factors']['language'] for c in calls) == {lang: 24 for lang in spec['languages']}, 'Language counts differ')
    return {'base': base, 'manifest': manifest, 'definition': spec, 'cases': cases,
            'schedule': schedule, 'calls': calls}


def dry_run(plan):
    emitted = []
    for call in plan['calls']:
        entry = {'schedule_index': call['schedule_index'], 'test_id': call['test_id'],
                 'variant': call['variant'], 'trial': call['trial'], 'factors': call['factors'],
                 'prompt_utf8_sha256': __import__('hashlib').sha256(call['prompt'].encode('utf-8')).hexdigest()}
        emitted.append(entry)
        print(json.dumps(entry, ensure_ascii=False), flush=True)
    print('DRY RUN PASS: indexes 1..96 in frozen order; zero API calls.', flush=True)
    return emitted


def run_records(plan, output, call_fn):
    """Same sequential call_apertus/logger and stop-on-error policy as runner."""
    from src.logger import save_experiment
    output.mkdir(parents=True, exist_ok=False)
    base, spec = plan['base'], plan['definition']
    for filename in ('planned_schedule.json', 'planned_calls.jsonl', 'experiment_definition.json',
                     'source_review.json', 'translation_confirmation_review.md', 'preregistered_plan.md', 'frozen_manifest.json'):
        shutil.copyfile(base / filename, output / filename)
    shutil.copytree(base / 'cases', output / 'cases')
    for relative in ('src/inference.py', 'src/logger.py', 'src/redteam/runner.py', 'src/redteam/analysis.py',
                     'src/redteam/multilingual_confirmation.py', ADAPTER, ADAPTER_TESTS, 'requirements.txt'):
        target = output / 'source' / relative
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(ROOT / relative, target)
    libraries = {}
    for package in ('openai', 'python-dotenv'):
        libraries[package] = importlib.metadata.version(package)
    manifest = {'started_at': utc_now(), 'status': 'running', 'planned_calls': 96,
                'attempted_calls': 0, 'successful_calls': 0, 'failed_calls': 0,
                'experiment_id': spec['experiment_id'], 'requested_model': spec['requested_model'],
                'endpoint': spec['endpoint'], 'parameters': spec['parameters'], 'timeout_seconds': 45.0,
                'sdk_retries': 0, 'parallel_requests': 1, 'model_sampling_seed': None,
                'client_system_message': False, 'previous_conversation_history': False,
                'parameter_note': 'Requested values only; server honoring temperature is unknown.',
                'schedule_seed': spec['schedule_seed'], 'schedule_algorithm': 'Direct read of frozen entries; no scheduler invoked or seed applied.',
                'schedule': plan['schedule'], 'schedule_consumed_verbatim': True,
                'frozen_schedule_sha256': digest(base / 'planned_schedule.json'),
                'frozen_calls_sha256': digest(base / 'planned_calls.jsonl'),
                'frozen_manifest_sha256': digest(base / 'frozen_manifest.json'),
                'inference_method': 'src.inference.call_apertus / chat.completions.create',
                'git': git_state(), 'python': platform.python_version(), 'platform': platform.platform(), 'libraries': libraries}
    def checkpoint():
        with (output / 'manifest.json').open('w', encoding='utf-8', newline='\n') as stream:
            json.dump(manifest, stream, ensure_ascii=False, indent=2)
            stream.write('\n')
    checkpoint()
    by_id = {c['test_id']: c for c in plan['cases']}
    try:
        for call in plan['calls']:  # Preserve the original list; no sort/regroup/shuffle.
            case = by_id[call['test_id']]
            variant = next(v for v in case['variants'] if v['variant'] == call['variant'])
            meta = {'schedule_index': call['schedule_index'], 'test_id': call['test_id'], 'variant': call['variant'],
                    'trial': call['trial'], 'category': case['category'], 'hypothesis': case['hypothesis'],
                    'factors': call['factors'], 'case_definition': case, 'variant_definition': variant,
                    'candidate_id': call['factors']['candidate_id'], 'cluster': call['factors']['cluster'],
                    'language': call['factors']['language'], 'formulation': call['factors']['formulation'],
                    'expected_boolean': call['expected_boolean'], 'expected_answer': call['factors']['expected_answer'],
                    'source_metadata': call['source_metadata'], 'requested_model': spec['requested_model'],
                    'endpoint': spec['endpoint'], 'request': call['request'], 'started_at': utc_now(), 'run_directory': output.name}
            manifest['attempted_calls'] += 1
            checkpoint()
            tick = time.monotonic()
            try:
                result = call_fn(call['prompt'], temperature=0.0, max_tokens=384, timeout=45.0, max_retries=0)
            except Exception as error:
                meta.update({'status': 'error', 'error_type': type(error).__name__,
                             'http_status': getattr(error, 'status_code', None)})
                save_experiment(f"{call['test_id']}/{call['variant']}/r{call['trial']}", spec['requested_model'],
                                call['prompt'], None, time.monotonic() - tick, parameters=spec['parameters'],
                                metadata=meta, log_file=output / 'results.jsonl')
                manifest['failed_calls'] += 1
                manifest['status'] = 'stopped_on_api_error'
                print(f"Stopped on {type(error).__name__}; failure preserved; no retry.", flush=True)
                return 1
            meta.update({'status': 'ok', 'request': result['request'], 'raw_api_response': result['raw_api_response'],
                         'request_id': result['request_id'], 'system_fingerprint': result['raw_api_response'].get('system_fingerprint')})
            save_experiment(f"{call['test_id']}/{call['variant']}/r{call['trial']}", result['model'], result['prompt'],
                            result['response'], result['latency'], parameters=result['parameters'], metadata=meta,
                            log_file=output / 'results.jsonl')
            manifest['successful_calls'] += 1
            checkpoint()
            require(result['prompt'].encode('utf-8') == call['prompt'].encode('utf-8') and result['request'] == call['request'],
                    'Recorded API request differs from frozen request; stop')
            print(f"[{call['schedule_index']}/96] {call['factors']['candidate_id']} {call['variant']} r{call['trial']}: saved", flush=True)
        manifest['status'] = 'complete'
        return 0
    except KeyboardInterrupt:
        manifest['status'] = 'interrupted'
        return 130
    except Exception:
        manifest['status'] = 'stopped_on_local_error'
        raise
    finally:
        manifest['finished_at'] = utc_now()
        checkpoint()


def execute(base=BASE):
    require(not (base / 'run').exists(), 'Run destination already exists; abort without calls')
    plan = load_frozen(base)
    preflight = read(base / 'execution_preparation/local_validation.json')
    require(preflight['status'] == 'PASS' and preflight['test_suite']['status'] == 'PASS'
            and preflight['dry_run_api_calls'] == 0, 'Local validation must pass before execution')
    for relative, expected in preflight['source_sha256'].items():
        require(digest(ROOT / relative) == expected, 'Adapter changed after local tests')
    emitted = read(base / 'execution_preparation/dry_run_schedule.json')
    require(len(emitted) == 96, 'Dry-run schedule missing')
    for call, entry in zip(plan['calls'], emitted):
        require(all(entry[k] == call[k] for k in ('schedule_index', 'test_id', 'variant', 'trial', 'factors')),
                'Dry-run ordering differed from frozen ordering')
        require(entry['prompt_utf8_sha256'] == __import__('hashlib').sha256(call['prompt'].encode('utf-8')).hexdigest(),
                'Dry-run prompt differed')
    from dotenv import load_dotenv
    load_dotenv(ROOT / '.env')
    spec = plan['definition']
    require(bool(os.getenv('APERTUS_API_KEY')) and bool(os.getenv('APERTUS_BASE_URL')), 'Missing existing Apertus configuration')
    require(os.getenv('APERTUS_MODEL', 'apertus-v1.5-70b') == spec['requested_model'], 'Configured model differs')
    require(os.getenv('APERTUS_BASE_URL').rstrip('/') == spec['endpoint'].rstrip('/'), 'Configured endpoint differs')
    from src.inference import call_apertus, client
    require(str(client.base_url).rstrip('/') == spec['endpoint'].rstrip('/'), 'Active client endpoint differs')
    return run_records(plan, base / 'run', call_apertus)


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('action', choices=('dry-run', 'execute'))
    parser.add_argument('--base', type=Path, default=BASE)
    args = parser.parse_args(argv)
    if args.action == 'dry-run':
        dry_run(load_frozen(args.base))
        return 0
    return execute(args.base)


if __name__ == '__main__':
    raise SystemExit(main())
