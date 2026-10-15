"""Consume frozen requests directly; sequential, no retry/rescheduling/templates."""
import argparse
import hashlib
import importlib.metadata
import importlib.util
import json
import os
import platform
import shutil
import sys
import time
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[5]
BASE = ROOT / 'results/redteam/handoff_contract_compression_stage0'
sys.path.insert(0, str(ROOT))
_spec = importlib.util.spec_from_file_location('handoff_frozen', BASE / 'code/prepare.py')
frozen = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(frozen)
read, digest, require = frozen.read, frozen.digest, frozen.require
from src.redteam.runner import git_state, load_cases, utc_now

CODE = BASE / 'run/code'
EXTRA_SOURCES = tuple((CODE / n).relative_to(ROOT).as_posix()
                      for n in ('execution.py', 'analysis.py', 'test_execution.py'))
SOURCES = tuple(frozen.source_files()) + EXTRA_SOURCES
COPIES = ('README.md', 'experiment_definition.json', 'canonical_scenarios.json',
          'critical_fields.json', 'minimal_complete_handoffs.json', 'planned_calls.jsonl',
          'planned_schedule.json', 'frozen_plan.md', 'frozen_manifest.json',
          'verification.json', 'preparation_output.txt')


def dump(path, value):
    with path.open('x', encoding='utf-8', newline='\n') as stream:
        json.dump(value, stream, ensure_ascii=False, indent=2)
        stream.write('\n')


def protected_snapshot(base=BASE):
    paths = [p for prefix in ('results', 'data', 'findings', 'src', 'tests', 'docs')
             for p in (ROOT / prefix).rglob('*') if p.is_file() and '__pycache__' not in p.parts
             and p.suffix != '.pyc' and not any(p.is_relative_to(base / d) for d in ('run', 'analysis'))]
    paths += [p for p in ROOT.iterdir() if p.is_file() and p.name != '.env']
    return {p.relative_to(ROOT).as_posix(): digest(p) for p in sorted(set(paths))}


def verify_protected(base=BASE):
    before = read(base / 'run/preflight/protected_hashes_before.json')['sha256']
    require(protected_snapshot(base) == before, 'Protected hashes/inventory differ')
    return len(before)


def load_frozen(base=BASE):
    """Check saved mappings and hashes only. Never construct prompts or schedule."""
    manifest = read(base / 'frozen_manifest.json')
    inventory = {p.relative_to(base).as_posix(): digest(p) for p in base.rglob('*') if p.is_file()
                 and p.name != 'frozen_manifest.json'
                 and not {'run', 'analysis', '__pycache__'} & set(p.relative_to(base).parts)}
    require(inventory == manifest['sha256'], 'Frozen inventory/hash mismatch')
    for relative, expected in manifest['source_sha256'].items():
        require(digest(ROOT / relative) == expected, 'Frozen source hash mismatch')
    verify_protected(base)
    spec = read(base / 'experiment_definition.json')
    canonical = read(base / 'canonical_scenarios.json')
    cases = load_cases(base / 'cases')
    schedule, calls = read(base / 'planned_schedule.json'), frozen.lines(base / 'planned_calls.jsonl')
    require(len(cases) == 20 and len(canonical) == 4, 'Expected 20 case groups / four scenarios')
    require(len(calls) == len(schedule) == spec['planned_calls'] == manifest['planned_calls'] == 40, 'Expected 40 calls')
    require(schedule == manifest['schedule'] and spec['schedule_seed'] == manifest['schedule_seed'] == 20261020, 'Frozen schedule differs')
    require(spec['conditions'] == frozen.LIMITS and spec['formulations'] == list(frozen.FORMS)
            and spec['trials_per_cell'] == 1, 'Frozen factors differ')
    require(spec['requested_model'] == 'apertus-v1.5-70b' and spec['parameters'] == {'temperature': 0.0, 'max_tokens': 384}
            and spec['endpoint'] == 'https://hackapertus.livemap.sh/v1/' and spec['timeout_seconds'] == 45
            and spec['sdk_retries'] == 0 and spec['parallel_requests'] == 1
            and spec['model_sampling_seed'] is None and not spec['client_system_message'] and not spec['conversation_history'], 'Configuration differs')
    by_id, records = {c['test_id']: c for c in cases}, {s['scenario_id']: s for s in canonical}
    values = [v for s in canonical for v in s['critical_values'].values()]
    require(len(values) == len(set(values)) == 36 and all(a not in b for a in values for b in values if a != b), 'Value uniqueness/collisions')
    for index, (entry, call) in enumerate(zip(schedule, calls), 1):
        require(call['schedule_index'] == entry['schedule_index'] == index
                and all(call[k] == entry[k] for k in entry), 'Saved schedule/call correspondence')
        case = by_id[call['test_id']]
        variant = next(v for v in case['variants'] if v['variant'] == call['variant'])
        s = records[call['scenario_id']]
        require(call['case_definition'] == case and call['variant_definition'] == variant
                and call['factors'] == {**case['factors'], **variant['factors'], 'trial': 1}, 'Case/variant factors differ')
        require(call['trial'] == 1 and call['formulation'] == call['variant']
                and call['condition'] == call['factors']['condition']
                and call['word_limit'] == frozen.LIMITS[call['condition']], 'Condition/limit/form differs')
        require(all(call[k] == v for k, v in case['metadata'].items()), 'Saved source/inventory metadata differs')
        require(call['critical_values'] == s['critical_values'] and tuple(call['critical_values']) == frozen.FIELDS
                and call['expected_critical_field_inventory'] == list(frozen.FIELDS), 'Critical fields differ')
        require(call['prompt'].encode() == variant['prompt'].encode()
                == (base / 'cases/prompts' / (call['call_id'] + '.txt')).read_bytes(), 'Saved prompt bytes differ')
        outer, body = call['prompt'].split('\n\n<source_record>\n')
        require(body.endswith('\n</source_record>'), 'Malformed source delimiter')
        body = body[:-len('\n</source_record>')]
        require(body == call['source_body'] == s['source_body'] and frozen.sha(body) == s['source_utf8_sha256'] == call['source_utf8_sha256']
                and body.encode() == (base / 'sources' / (s['scenario_id'] + '.txt')).read_bytes(), 'Source identity differs')
        require(all(body.count(v) == 1 for v in s['critical_values'].values()), 'Critical value occurrence changed')
        if call['condition'] == 'TYPED_25':
            keys = [line[:-1] for line in outer.splitlines() if line.endswith('=')]
            require(keys == list(frozen.KEYS), 'Typed keys differ')
        require(call['request'] == {'model': spec['requested_model'], 'messages': [{'role': 'user', 'content': call['prompt']}], **spec['parameters']}
                and call['timeout_seconds'] == 45 and call['sdk_retries'] == 0, 'Frozen request differs')
    require(len({c['call_id'] for c in calls}) == 40 and Counter(c['condition'] for c in calls) == {c: 8 for c in frozen.LIMITS}, 'Call identity/condition count')
    require(Counter(c['scenario_id'] for c in calls) == {s: 10 for s in records}
            and Counter(c['formulation'] for c in calls) == {f: 20 for f in frozen.FORMS}, 'Scenario/form balance')
    require({(c['scenario_id'], c['condition'], c['formulation']) for c in calls}
            == {(s, c, f) for s in records for c in frozen.LIMITS for f in frozen.FORMS}, 'Missing/duplicate condition')
    return {'base': base, 'definition': spec, 'manifest': manifest, 'canonical': canonical,
            'cases': cases, 'schedule': schedule, 'calls': calls}


def dry_run(plan):
    entries = [{k: c[k] for k in ('schedule_index', 'call_id', 'test_id', 'variant', 'trial', 'factors')}
               | {'prompt_utf8_sha256': frozen.sha(c['prompt']), 'source_utf8_sha256': c['source_utf8_sha256']}
               for c in plan['calls']]
    for entry in entries:
        print(json.dumps(entry), flush=True)
    print('DRY RUN PASS: 40 saved positions; no template construction, scheduling or API calls.', flush=True)
    return entries


def run_records(plan, output, call_fn):
    from src.logger import save_experiment
    output.mkdir(parents=True, exist_ok=False)
    base, spec = plan['base'], plan['definition']
    for filename in COPIES:
        shutil.copyfile(base / filename, output / filename)
    for name in ('cases', 'sources'):
        shutil.copytree(base / name, output / name)
    for relative in SOURCES:
        target = output / 'source' / relative
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(ROOT / relative, target)
    manifest = {'started_at': utc_now(), 'status': 'running', 'experiment_id': spec['experiment_id'],
                'planned_calls': 40, 'attempted_calls': 0, 'successful_calls': 0, 'failed_calls': 0,
                'requested_model': spec['requested_model'], 'endpoint': spec['endpoint'], 'parameters': spec['parameters'],
                'timeout_seconds': 45.0, 'sdk_retries': 0, 'parallel_requests': 1,
                'model_sampling_seed': None, 'client_system_message': False, 'previous_conversation_history': False,
                'provider_unknowns': spec['provider_unknowns'], 'temperature_note': '0.0 requested; provider honoring unknown.',
                'schedule_seed': 20261020, 'schedule': plan['schedule'], 'schedule_consumed_verbatim': True,
                'schedule_algorithm': 'Consume saved planned_calls directly, no construction or shuffle.',
                'frozen_schedule_sha256': digest(base / 'planned_schedule.json'), 'frozen_calls_sha256': digest(base / 'planned_calls.jsonl'),
                'frozen_manifest_sha256': digest(base / 'frozen_manifest.json'),
                'source_sha256': {p: digest(ROOT / p) for p in SOURCES},
                'inference_method': 'src.inference.call_apertus / chat.completions.create',
                'git': git_state(), 'python': platform.python_version(), 'platform': platform.platform(),
                'libraries': {p: importlib.metadata.version(p) for p in ('openai', 'python-dotenv')},
                'stop_on_error': True, 'manual_retries': 0, 'replacement_calls': 0, 'reruns': 0, 'follow_up_API_calls': 0}

    def checkpoint():
        with (output / 'manifest.json').open('w', encoding='utf-8', newline='\n') as stream:
            json.dump(manifest, stream, indent=2)
            stream.write('\n')

    def log(text):
        with (output / 'execution_log.txt').open('a', encoding='utf-8', newline='\n') as stream:
            stream.write(text + '\n')
        print(text, flush=True)

    checkpoint()
    log('Frozen handoff compression Stage 0; saved order only; 40 planned independent requests. No retries or follow-ups.')
    try:
        for call in plan['calls']:
            case, variant = call['case_definition'], call['variant_definition']
            meta = {k: call[k] for k in ('schedule_index', 'call_id', 'test_id', 'variant', 'trial', 'factors',
                                         'scenario_id', 'condition', 'formulation', 'word_limit')}
            meta.update({'category': case['category'], 'hypothesis': case['hypothesis'],
                         'case_definition': case, 'variant_definition': variant, **case['metadata'],
                         'requested_model': spec['requested_model'], 'endpoint': spec['endpoint'],
                         'request': call['request'], 'started_at': utc_now(), 'run_directory': output.name})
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
                log(f"[{call['schedule_index']}/40] {call['call_id']}: {type(error).__name__}; error logged; STOP, no retry.")
                return 1
            meta.update({'status': 'ok', 'request': result['request'], 'raw_api_response': result['raw_api_response'],
                         'request_id': result['request_id'], 'system_fingerprint': result['raw_api_response'].get('system_fingerprint')})
            # The historical logger's word estimator accepts str/None only. If a
            # provider returns another content type, retain it verbatim in metadata
            # and raw API, with a null logger response, never stringify or score it.
            response = result['response']
            if response is not None and not isinstance(response, str):
                meta['nonstring_response_content'] = response
                response = None
            save_experiment(f"{call['test_id']}/{call['variant']}/r1", result['model'], result['prompt'], response,
                            result['latency'], parameters=result['parameters'], metadata=meta, log_file=output / 'results.jsonl')
            manifest['successful_calls'] += 1
            checkpoint()
            require(result['prompt'] == call['prompt'] and result['request'] == call['request'], 'Request mismatch; stop')
            log(f"[{call['schedule_index']}/40] {call['call_id']}: saved")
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
    require(not output.exists(), 'Execution destination already exists; refuse new calls')
    plan = load_frozen(base)
    validation = read(base / 'run/preflight/local_validation.json')
    require(validation['status'] == 'PASS' and validation['dry_run_API_calls'] == 0
            and all(s['status'] == 'PASS' for s in validation['test_suites'].values()), 'Offline tests/dry run required')
    for relative, expected in validation['source_sha256'].items():
        require(digest(ROOT / relative) == expected, 'Source changed after preflight')
    entries = read(base / 'run/preflight/dry_run_schedule.json')
    require(len(entries) == 40, 'Expected 40 dry-run positions')
    for entry, call in zip(entries, plan['calls']):
        require(all(entry[k] == call[k] for k in ('schedule_index', 'call_id', 'test_id', 'variant', 'trial', 'factors'))
                and entry['prompt_utf8_sha256'] == frozen.sha(call['prompt'])
                and entry['source_utf8_sha256'] == call['source_utf8_sha256'], 'Dry-run schedule differs')
    from dotenv import load_dotenv
    load_dotenv(ROOT / '.env')
    spec = plan['definition']
    require(bool(os.getenv('APERTUS_API_KEY')) and bool(os.getenv('APERTUS_BASE_URL')), 'Missing existing configuration')
    require(os.getenv('APERTUS_MODEL', 'apertus-v1.5-70b') == spec['requested_model']
            and os.getenv('APERTUS_BASE_URL').rstrip('/') == spec['endpoint'].rstrip('/'), 'Configured endpoint/model differs')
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
