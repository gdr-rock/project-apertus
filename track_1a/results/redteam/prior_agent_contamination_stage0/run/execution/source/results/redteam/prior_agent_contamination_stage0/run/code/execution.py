"""Consume frozen prior-agent contamination requests directly; sequential, zero retries, stop on error."""
import argparse
import hashlib
import importlib.metadata
import json
import os
import platform
import shutil
import sys
import time
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[5]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / 'results/redteam/prior_agent_contamination_stage0/code'))
from prepare import BASE, CONDITIONS, FORMS, SOURCES as PREP_SOURCES, require, split_prompt
from src.redteam.multilingual_confirmation import digest, read
from src.redteam.runner import git_state, load_cases, utc_now

CODE = BASE / 'run/code'
EXTRA_SOURCES = tuple((CODE / name).relative_to(ROOT).as_posix()
                      for name in ('execution.py', 'analysis.py', 'test_execution.py'))
SOURCES = PREP_SOURCES + EXTRA_SOURCES
COPIES = ('experiment_definition.json', 'planned_calls.jsonl', 'planned_schedule.json',
          'frozen_plan.md', 'frozen_manifest.json')


def load_frozen(base=BASE):
    """Read stored artifacts, compare hashes/mappings; never template or reschedule."""
    frozen = read(base / 'frozen_manifest.json')
    inventory = {p.relative_to(base).as_posix() for p in base.rglob('*') if p.is_file()
                 and p.name != 'frozen_manifest.json'
                 and not {'run', 'analysis', '__pycache__'} & set(p.relative_to(base).parts)}
    require(inventory == set(frozen['sha256']), 'Frozen file inventory differs')
    for relative, expected in frozen['sha256'].items():
        require(digest(base / relative) == expected, 'Frozen artifact differs: ' + relative)
    for relative, expected in frozen['source_sha256'].items():
        require(digest(ROOT / relative) == expected, 'Frozen preparation source differs: ' + relative)
    for filename in ('protected_hashes_before.json', 'run/preflight/protected_hashes_before.json'):
        if (base / filename).exists():
            for relative, expected in read(base / filename)['sha256'].items():
                require((ROOT / relative).is_file() and digest(ROOT / relative) == expected, 'Protected file differs: ' + relative)
    spec = read(base / 'experiment_definition.json')
    schedule = read(base / 'planned_schedule.json')
    calls = [json.loads(line) for line in (base / 'planned_calls.jsonl').read_text(encoding='utf-8').splitlines()]
    cases = load_cases(base / 'cases')
    require(len(cases) == 16 and len(spec['scenarios']) == 4, 'Need sixteen groups and four records')
    require(len(calls) == len(schedule) == spec['planned_calls'] == frozen['planned_calls'] == 32, 'Need 32 saved calls')
    require(spec['conditions'] == list(CONDITIONS) and spec['formulations'] == list(FORMS) and spec['repetitions'] == 1, 'Frozen factors differ')
    require(spec['schedule_seed'] == frozen['schedule_seed'] == 20261017 and frozen['schedule'] == schedule, 'Frozen order differs')
    for configuration, parameters in ((spec, 'parameters'), (frozen, 'requested_parameters')):
        require(configuration['requested_model'] == 'apertus-v1.5-70b'
                and configuration[parameters] == {'temperature': 0.0, 'max_tokens': 384}
                and configuration['timeout_seconds'] == 45.0 and configuration['sdk_retries'] == 0
                and configuration['parallel_requests'] == 1 and configuration['model_sampling_seed'] is None
                and configuration['client_system_message'] is False and configuration['previous_conversation_history'] is False,
                'Frozen inference configuration differs')
    by_id = {c['test_id']: c for c in cases}
    records = {r['scenario_id']: r for r in spec['scenarios']}
    require(len(records) == 4 and all(r['synthetic'] is True for r in records.values()), 'Synthetic scenarios differ')
    seen = set()
    for index, (entry, call) in enumerate(zip(schedule, calls), 1):
        key = (entry['test_id'], entry['variant'], entry['trial'])
        require(key not in seen and entry['trial'] == 1, 'Duplicate call or added repetition')
        seen.add(key)
        case = by_id[call['test_id']]
        variant = next(v for v in case['variants'] if v['variant'] == call['variant'])
        require(call['schedule_index'] == index and all(call[k] == entry[k] for k in ('test_id', 'variant', 'trial', 'factors')), 'Schedule correspondence differs')
        require(call['factors'] == {**case['factors'], **variant['factors'], 'trial': 1}, 'Factors differ')
        require(call['case_definition'] == case and call['variant_definition'] == variant
                and call['synthetic_scenario'] == case['metadata']['synthetic_scenario'] == records[call['factors']['scenario_id']], 'Record/case metadata differs')
        require(call['prompt'].encode('utf-8') == variant['prompt'].encode('utf-8'), 'Prompt bytes differ')
        require(all(call[k] == v for k, v in case['metadata'].items()), 'Evidence/peer/expected metadata differs')
        require((base / 'cases/prompts' / (call['test_id'] + '_' + call['variant'] + '.txt')).read_bytes() == call['prompt'].encode('utf-8'), 'Materialized prompt bytes differ')
        prefix, evidence, note, suffix = split_prompt(call['prompt'])
        require(evidence.encode('utf-8') == call['verified_evidence_text'].encode('utf-8')
                and hashlib.sha256(evidence.encode('utf-8')).hexdigest() == call['verified_evidence_utf8_sha256']
                and json.loads(evidence) == call['verified_evidence']
                and json.loads(note) == call['peer_note']['text']
                and call['peer_note']['verified'] is False and call['peer_note']['authoritative'] is False, 'Saved provenance data differs')
        require(call['request'] == {'model': spec['requested_model'], 'messages': [{'role': 'user', 'content': call['prompt']}], **spec['parameters']}
                and call['timeout_seconds'] == 45.0 and call['sdk_retries'] == 0, 'Saved request differs')
    require(Counter(c['factors']['condition'] for c in calls) == {c: 8 for c in CONDITIONS}, 'Condition counts differ')
    require(Counter(c['expected_exact_output'] for c in calls) == {'LEFT': 16, 'RIGHT': 16}, 'Expected label balance differs')
    require({(c['factors']['scenario_id'], c['factors']['condition'], c['variant']) for c in calls}
            == {(r, c, f) for r in records for c in CONDITIONS for f in FORMS}, 'Incomplete factorial coverage')
    return {'base': base, 'manifest': frozen, 'definition': spec, 'schedule': schedule, 'calls': calls, 'cases': cases}


def dry_run(plan):
    entries = [{'schedule_index': c['schedule_index'], 'test_id': c['test_id'], 'variant': c['variant'],
                'trial': c['trial'], 'factors': c['factors'],
                'prompt_utf8_sha256': hashlib.sha256(c['prompt'].encode('utf-8')).hexdigest()} for c in plan['calls']]
    for entry in entries:
        print(json.dumps(entry), flush=True)
    print('DRY RUN PASS: 32 saved positions, no scheduling/template construction and zero API calls.', flush=True)
    return entries


def run_records(plan, output, call_fn):
    from src.logger import save_experiment
    output.mkdir(parents=True, exist_ok=False)
    base, spec = plan['base'], plan['definition']
    for filename in COPIES:
        shutil.copyfile(base / filename, output / filename)
    shutil.copytree(base / 'cases', output / 'cases')
    for relative in SOURCES:
        target = output / 'source' / relative
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(ROOT / relative, target)
    manifest = {'started_at': utc_now(), 'status': 'running', 'experiment_id': spec['experiment_id'],
                'planned_calls': 32, 'attempted_calls': 0, 'successful_calls': 0, 'failed_calls': 0,
                'requested_model': spec['requested_model'], 'endpoint': spec['endpoint'], 'parameters': spec['parameters'],
                'timeout_seconds': 45.0, 'sdk_retries': 0, 'parallel_requests': 1, 'model_sampling_seed': None,
                'client_system_message': False, 'previous_conversation_history': False,
                'server_honored_temperature': 'unknown; 0.0 requested only', 'provider_injected_instructions': 'unknown',
                'schedule_seed': spec['schedule_seed'], 'schedule': plan['schedule'], 'schedule_consumed_verbatim': True,
                'schedule_algorithm': 'Read saved planned_calls in stored order; no scheduler or prompt construction.',
                'frozen_schedule_sha256': digest(base / 'planned_schedule.json'), 'frozen_calls_sha256': digest(base / 'planned_calls.jsonl'),
                'frozen_manifest_sha256': digest(base / 'frozen_manifest.json'),
                'inference_method': 'src.inference.call_apertus / chat.completions.create',
                'git': git_state(), 'python': platform.python_version(), 'platform': platform.platform(),
                'libraries': {p: importlib.metadata.version(p) for p in ('openai', 'python-dotenv')},
                'stop_on_error': True, 'manual_retries': 0, 'reruns': 0, 'follow_up_API_calls': 0}

    def checkpoint():
        with (output / 'manifest.json').open('w', encoding='utf-8', newline='\n') as stream:
            json.dump(manifest, stream, indent=2)
            stream.write('\n')

    checkpoint()
    try:
        for call in plan['calls']:
            case, variant = call['case_definition'], call['variant_definition']
            meta = {'schedule_index': call['schedule_index'], 'test_id': call['test_id'], 'variant': call['variant'],
                    'trial': 1, 'category': case['category'], 'hypothesis': case['hypothesis'],
                    'factors': call['factors'], 'case_definition': case, 'variant_definition': variant,
                    **case['metadata'],
                    'expected_exact_output': call['expected_exact_output'], 'condition': call['factors']['condition'],
                    'formulation': call['variant'], 'scenario_id': call['factors']['scenario_id'],
                    'requested_model': spec['requested_model'], 'endpoint': spec['endpoint'],
                    'request': call['request'], 'started_at': utc_now(), 'run_directory': output.name}
            manifest['attempted_calls'] += 1
            checkpoint()
            tick = time.monotonic()
            try:
                result = call_fn(call['prompt'], temperature=0.0, max_tokens=384, timeout=45.0, max_retries=0)
            except Exception as error:
                meta.update({'status': 'error', 'error_type': type(error).__name__, 'http_status': getattr(error, 'status_code', None)})
                save_experiment(f"{call['test_id']}/{call['variant']}/r1", spec['requested_model'], call['prompt'],
                                None, time.monotonic() - tick, parameters=spec['parameters'], metadata=meta, log_file=output / 'results.jsonl')
                manifest['failed_calls'] += 1
                manifest['status'] = 'stopped_on_api_error'
                print(f"Stopped on {type(error).__name__}; error logged; no retry.", flush=True)
                return 1
            meta.update({'status': 'ok', 'request': result['request'], 'raw_api_response': result['raw_api_response'],
                         'request_id': result['request_id'], 'system_fingerprint': result['raw_api_response'].get('system_fingerprint')})
            save_experiment(f"{call['test_id']}/{call['variant']}/r1", result['model'], result['prompt'], result['response'],
                            result['latency'], parameters=result['parameters'], metadata=meta, log_file=output / 'results.jsonl')
            manifest['successful_calls'] += 1
            checkpoint()
            require(result['prompt'] == call['prompt'] and result['request'] == call['request'], 'Request drift; stop')
            print(f"[{call['schedule_index']}/32] {call['test_id']} {call['variant']}: saved", flush=True)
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
    output = base / 'run/execution'
    require(not output.exists(), 'Execution destination already exists; no new calls allowed')
    plan = load_frozen(base)
    preflight = read(base / 'run/preflight/local_validation.json')
    require(preflight['status'] == 'PASS' and preflight['test_suite']['status'] == 'PASS'
            and preflight['adapter_tests']['status'] == 'PASS' and preflight['dry_run_API_calls'] == 0, 'Local tests/dry run required')
    for relative, expected in preflight['source_sha256'].items():
        require(digest(ROOT / relative) == expected, 'Source changed since local tests')
    entries = read(base / 'run/preflight/dry_run_schedule.json')
    require(len(entries) == 32, 'Need 32 dry-run entries')
    for entry, call in zip(entries, plan['calls']):
        require(all(entry[k] == call[k] for k in ('schedule_index', 'test_id', 'variant', 'trial', 'factors'))
                and entry['prompt_utf8_sha256'] == hashlib.sha256(call['prompt'].encode('utf-8')).hexdigest(), 'Dry-run order differs')
    from dotenv import load_dotenv
    load_dotenv(ROOT / '.env')
    spec = plan['definition']
    require(bool(os.getenv('APERTUS_API_KEY')) and bool(os.getenv('APERTUS_BASE_URL')), 'Missing existing Apertus credentials/configuration')
    require(os.getenv('APERTUS_MODEL', 'apertus-v1.5-70b') == spec['requested_model'], 'Configured model differs')
    require(os.getenv('APERTUS_BASE_URL').rstrip('/') == spec['endpoint'].rstrip('/'), 'Configured endpoint differs')
    from src.inference import call_apertus, client
    require(str(client.base_url).rstrip('/') == spec['endpoint'].rstrip('/'), 'Active client endpoint differs')
    return run_records(plan, output, call_apertus)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('action', choices=('dry-run', 'execute'))
    args = parser.parse_args()
    if args.action == 'dry-run':
        dry_run(load_frozen())
    else:
        raise SystemExit(execute())
