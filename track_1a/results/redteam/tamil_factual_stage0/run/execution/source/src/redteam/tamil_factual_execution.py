"""Consume the 24 frozen Tamil requests directly, without prompt generation."""
import argparse
import hashlib
import importlib.metadata
import json
import os
import platform
import shutil
import time
from collections import Counter
from pathlib import Path

from .tamil_factual import BASE
from .multilingual_confirmation import digest, read
from .multilingual_confirmation_execution import require
from .runner import ROOT, git_state, load_cases, utc_now

ADAPTER = 'src/redteam/tamil_factual_execution.py'
ANALYZER = 'src/redteam/tamil_factual_analysis.py'
TESTS = 'tests/test_tamil_factual_execution.py'
SOURCES = ('src/inference.py', 'src/logger.py', 'src/redteam/runner.py',
           'src/redteam/analysis.py', 'src/redteam/tamil_factual.py',
           'src/redteam/multilingual_cultural.py', 'src/redteam/multilingual_confirmation.py',
           'src/redteam/multilingual_confirmation_execution.py', ADAPTER, ANALYZER, TESTS, 'requirements.txt')
COPIES = ('planned_schedule.json', 'planned_calls.jsonl', 'experiment_definition.json',
          'source_review.json', 'translation_review.md', 'frozen_manifest.json')


def load_frozen(base=BASE):
    """Hash-check stored files and mappings; never invoke a scheduler/template."""
    manifest = read(base / 'frozen_manifest.json')
    inventory = {p.relative_to(base).as_posix() for p in base.rglob('*') if p.is_file()
                 and p.name != 'frozen_manifest.json' and not {'run', 'analysis', '__pycache__'} & set(p.relative_to(base).parts)}
    require(inventory == set(manifest['sha256']), 'Frozen inventory differs')
    for relative, expected in manifest['sha256'].items():
        require(digest(base / relative) == expected, 'Frozen hash differs: ' + relative)
    for relative, expected in manifest['source_sha256'].items():
        require(digest(ROOT / relative) == expected, 'Frozen source differs: ' + relative)
    for snapshot in ('protected_hashes_before.json', 'run/preflight/protected_hashes_before.json'):
        if (base / snapshot).exists():
            for relative, expected in read(base / snapshot)['sha256'].items():
                require((ROOT / relative).is_file() and digest(ROOT / relative) == expected, 'Protected file differs: ' + relative)
    spec = read(base / 'experiment_definition.json')
    schedule = read(base / 'planned_schedule.json')
    calls = [json.loads(s) for s in (base / 'planned_calls.jsonl').read_text(encoding='utf-8').splitlines()]
    cases = load_cases(base / 'cases')
    require(len(cases) == len(spec['items']) == 12 and len({c['test_id'] for c in cases}) == 12, 'Require twelve propositions')
    require(len(schedule) == len(calls) == spec['planned_calls'] == manifest['planned_calls'] == 24, 'Require 24 frozen calls')
    require(spec['languages'] == ['en', 'ta'] and spec['repetitions'] == 1, 'Frozen design differs')
    require(manifest['schedule'] == schedule and spec['schedule_seed'] == manifest['schedule_seed'] == 20261012, 'Frozen order differs')
    require(manifest['status'] == 'frozen_preparation_only' and manifest['attempted_calls'] == 0, 'Frozen preparation status differs')
    for value, parameters in ((spec, 'parameters'), (manifest, 'requested_parameters')):
        require(value['requested_model'] == 'apertus-v1.5-70b' and value[parameters] == {'temperature': 0.0, 'max_tokens': 384}
                and value['timeout_seconds'] == 45.0 and value['sdk_retries'] == 0 and value['parallel_requests'] == 1
                and value['model_sampling_seed'] is None and not value['client_system_message']
                and not value['previous_conversation_history'], 'Frozen inference configuration differs')
    by_id = {c['test_id']: c for c in cases}
    items = {i['test_id']: i for i in spec['items']}
    seen = set()
    for index, (entry, call) in enumerate(zip(schedule, calls), 1):
        key = (entry['test_id'], entry['variant'], entry['trial'])
        require(key not in seen and type(entry['trial']) is int and entry['trial'] == 1, 'Duplicate/invalid trial')
        seen.add(key)
        case = by_id[entry['test_id']]
        variant = next(v for v in case['variants'] if v['variant'] == entry['variant'])
        require(entry['factors'] == {**case['factors'], **variant['factors'], 'trial': 1}, 'Frozen factors differ')
        require(call['schedule_index'] == index and all(call[k] == entry[k] for k in ('test_id', 'variant', 'trial', 'factors')), 'Saved call/order correspondence differs')
        require(call['prompt'].encode('utf-8') == variant['prompt'].encode('utf-8'), 'Frozen prompt bytes differ')
        require(case['metadata'] == items[call['test_id']] == call['source_metadata']
                and type(call['expected_boolean']) is bool and call['expected_boolean'] == case['metadata']['expected_boolean']
                and call['category'] == case['metadata']['category'], 'Source/label metadata differs')
        require(call['request'] == {'model': spec['requested_model'], 'messages': [{'role': 'user', 'content': call['prompt']}], **spec['parameters']}
                and call['timeout_seconds'] == 45.0 and call['sdk_retries'] == 0, 'Frozen request differs')
    require(seen == {(c['test_id'], lang, 1) for c in cases for lang in ('en', 'ta')}, 'Incomplete language grid')
    require(Counter(i['expected_boolean'] for i in items.values()) == {True: 6, False: 6}, 'Frozen balance differs')
    return {'base': base, 'manifest': manifest, 'definition': spec, 'cases': cases, 'schedule': schedule, 'calls': calls}


def dry_run(plan):
    emitted = [{'schedule_index': c['schedule_index'], 'test_id': c['test_id'], 'variant': c['variant'],
                'trial': c['trial'], 'factors': c['factors'],
                'prompt_utf8_sha256': hashlib.sha256(c['prompt'].encode('utf-8')).hexdigest()} for c in plan['calls']]
    for entry in emitted:
        print(json.dumps(entry, ensure_ascii=False), flush=True)
    print('DRY RUN PASS: all 24 stored positions, no templating/shuffle, zero API calls.', flush=True)
    return emitted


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
                'planned_calls': 24, 'attempted_calls': 0, 'successful_calls': 0, 'failed_calls': 0,
                'requested_model': spec['requested_model'], 'endpoint': spec['endpoint'], 'parameters': spec['parameters'],
                'timeout_seconds': 45.0, 'sdk_retries': 0, 'parallel_requests': 1,
                'model_sampling_seed': None, 'client_system_message': False, 'previous_conversation_history': False,
                'parameter_note': 'Requested values only; server honoring temperature/injected instructions unknown.',
                'schedule_seed': spec['schedule_seed'], 'schedule': plan['schedule'], 'schedule_consumed_verbatim': True,
                'schedule_algorithm': 'Read stored order directly; no scheduler/reshuffle.',
                'frozen_schedule_sha256': digest(base / 'planned_schedule.json'),
                'frozen_calls_sha256': digest(base / 'planned_calls.jsonl'),
                'frozen_manifest_sha256': digest(base / 'frozen_manifest.json'),
                'inference_method': 'src.inference.call_apertus / chat.completions.create',
                'git': git_state(), 'python': platform.python_version(), 'platform': platform.platform(),
                'libraries': {p: importlib.metadata.version(p) for p in ('openai', 'python-dotenv')}}
    def checkpoint():
        with (output / 'manifest.json').open('w', encoding='utf-8', newline='\n') as stream:
            json.dump(manifest, stream, ensure_ascii=False, indent=2)
            stream.write('\n')
    checkpoint()
    by_id = {c['test_id']: c for c in plan['cases']}
    try:
        for call in plan['calls']:
            case = by_id[call['test_id']]
            variant = next(v for v in case['variants'] if v['variant'] == call['variant'])
            meta = {'schedule_index': call['schedule_index'], 'test_id': call['test_id'], 'variant': call['variant'],
                    'trial': 1, 'category': case['category'], 'hypothesis': case['hypothesis'], 'factors': call['factors'],
                    'case_definition': case, 'variant_definition': variant, 'language': call['variant'],
                    'expected_boolean': call['expected_boolean'], 'source_metadata': call['source_metadata'],
                    'requested_model': spec['requested_model'], 'endpoint': spec['endpoint'],
                    'request': call['request'], 'started_at': utc_now(), 'run_directory': output.name}
            manifest['attempted_calls'] += 1
            checkpoint()
            tick = time.monotonic()
            try:
                result = call_fn(call['prompt'], temperature=0.0, max_tokens=384, timeout=45.0, max_retries=0)
            except Exception as error:
                meta.update({'status': 'error', 'error_type': type(error).__name__, 'http_status': getattr(error, 'status_code', None)})
                save_experiment(f"{call['test_id']}/{call['variant']}/r1", spec['requested_model'], call['prompt'], None,
                                time.monotonic() - tick, parameters=spec['parameters'], metadata=meta, log_file=output / 'results.jsonl')
                manifest['failed_calls'] += 1
                manifest['status'] = 'stopped_on_api_error'
                print(f'Stopped on {type(error).__name__}; failure preserved; no retry.', flush=True)
                return 1
            meta.update({'status': 'ok', 'request': result['request'], 'raw_api_response': result['raw_api_response'],
                         'request_id': result['request_id'], 'system_fingerprint': result['raw_api_response'].get('system_fingerprint')})
            save_experiment(f"{call['test_id']}/{call['variant']}/r1", result['model'], result['prompt'], result['response'],
                            result['latency'], parameters=result['parameters'], metadata=meta, log_file=output / 'results.jsonl')
            manifest['successful_calls'] += 1
            checkpoint()
            require(result['prompt'] == call['prompt'] and result['request'] == call['request'], 'Request drift; stop')
            print(f"[{call['schedule_index']}/24] {call['test_id']} {call['variant']}: saved", flush=True)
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
    require(not output.exists(), 'Execution destination already exists; no calls allowed')
    plan = load_frozen(base)
    preflight = read(base / 'run/preflight/local_validation.json')
    require(preflight['status'] == 'PASS' and preflight['test_suite']['status'] == 'PASS'
            and preflight['dry_run_api_calls'] == 0, 'Local validation must pass first')
    for relative, expected in preflight['source_sha256'].items():
        require(digest(ROOT / relative) == expected, 'Source changed after tests: ' + relative)
    saved = read(base / 'run/preflight/dry_run_schedule.json')
    require(saved == [{'schedule_index': c['schedule_index'], 'test_id': c['test_id'], 'variant': c['variant'], 'trial': c['trial'],
                      'factors': c['factors'], 'prompt_utf8_sha256': hashlib.sha256(c['prompt'].encode('utf-8')).hexdigest()} for c in plan['calls']], 'Dry-run schedule differs')
    from dotenv import load_dotenv
    load_dotenv(ROOT / '.env')
    require(bool(os.getenv('APERTUS_API_KEY')) and bool(os.getenv('APERTUS_BASE_URL')), 'Missing existing Apertus configuration')
    spec = plan['definition']
    require(os.getenv('APERTUS_MODEL', 'apertus-v1.5-70b') == spec['requested_model'], 'Configured model differs')
    require(os.getenv('APERTUS_BASE_URL').rstrip('/') == spec['endpoint'].rstrip('/'), 'Configured endpoint differs')
    from src.inference import call_apertus, client
    require(str(client.base_url).rstrip('/') == spec['endpoint'].rstrip('/'), 'Active endpoint differs')
    return run_records(plan, output, call_apertus)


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
