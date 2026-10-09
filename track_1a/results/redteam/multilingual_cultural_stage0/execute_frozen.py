"""Execute the saved schedule once using unchanged inference, logger and runner.

Never call make_schedule or regenerate definitions. The runtime schedule hook
supplies the saved entries to runner.main; API behavior remains unchanged.
"""
import hashlib
import json
import os
import sys
from collections import Counter
from pathlib import Path
from unittest.mock import patch

BASE = Path(__file__).resolve().parent
ROOT = BASE.parents[2]
sys.path.insert(0, str(ROOT))

from dotenv import load_dotenv
from src.redteam import runner


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main():
    prepared = BASE / 'prepared'
    output = BASE / 'run'
    checkpoint = BASE / 'execution_verification_before.json'
    if output.exists() or checkpoint.exists():
        raise FileExistsError('A run or execution checkpoint exists; do not run this experiment twice')
    planned = json.loads((prepared / 'planned_manifest.json').read_text(encoding='utf-8'))
    definition = json.loads((prepared / 'experiment_definition.json').read_text(encoding='utf-8'))
    entries = json.loads((prepared / 'planned_schedule.json').read_text(encoding='utf-8'))
    calls = [json.loads(s) for s in (prepared / 'planned_calls.jsonl').read_text(encoding='utf-8').splitlines()]
    protected = json.loads((BASE / 'protected_hashes_before.json').read_text(encoding='utf-8'))['protected_files']
    if any(not (ROOT / p).is_file() or sha(ROOT / p) != h for p, h in protected.items()):
        raise ValueError('Historical/Issue #1 protected hashes differ')
    for path, digest in planned['sha256'].items():
        if sha(prepared / path) != digest:
            raise ValueError('Frozen prepared hash differs: ' + path)
    for relative in ('src/inference.py', 'src/logger.py', 'src/redteam/runner.py', 'src/redteam/analysis.py', 'src/redteam/multilingual_cultural.py', 'requirements.txt'):
        if sha(ROOT / relative) != planned['sha256']['source/' + relative]:
            raise ValueError('Current source differs from frozen snapshot: ' + relative)
    cases = runner.load_cases(prepared / 'cases')
    by_id = {c['test_id']: c for c in cases}
    if len(cases) != 16 or len(entries) != 64 or len(calls) != 64:
        raise ValueError('Unexpected frozen experiment size')
    if planned['schedule_seed'] != 20261009 or planned['parameters'] != {'temperature': 0.0, 'max_tokens': 384}:
        raise ValueError('Unexpected frozen configuration')
    if Counter(e['variant'] for e in entries) != {'en': 16, 'de': 16, 'fr': 16, 'it': 16}:
        raise ValueError('Unexpected language coverage')
    if len({(e['test_id'], e['variant'], e['trial']) for e in entries}) != 64:
        raise ValueError('Duplicate scheduled condition')
    if Counter(i['expected_boolean'] for i in definition['items']) != {True: 8, False: 8}:
        raise ValueError('Unexpected ground-truth balance')
    tuples = []
    for index, (entry, call) in enumerate(zip(entries, calls), 1):
        case = by_id[entry['test_id']]
        variant = next(v for v in case['variants'] if v['variant'] == entry['variant'])
        expected_factors = {**case['factors'], **variant['factors'], 'trial': 1}
        if entry['trial'] != 1 or entry['factors'] != expected_factors:
            raise ValueError('Frozen factors/trial mismatch')
        if call['schedule_index'] != index or any(call[k] != entry[k] for k in ('test_id', 'variant', 'trial', 'factors')):
            raise ValueError('Frozen schedule/materialized call mismatch')
        if call['prompt'] != variant['prompt'] or call['source_metadata'] != case['metadata']:
            raise ValueError('Frozen prompt/source metadata mismatch')
        if call['requested_model'] != planned['requested_model'] or call['requested_parameters'] != planned['parameters']:
            raise ValueError('Frozen requested model/parameters mismatch')
        tuples.append((case, variant, 1))
    load_dotenv(ROOT / '.env')
    if not os.getenv('APERTUS_API_KEY') or not os.getenv('APERTUS_BASE_URL'):
        raise ValueError('Missing existing Apertus credential/configuration; no calls made')
    if os.getenv('APERTUS_MODEL', 'apertus-v1.5-70b') != planned['requested_model']:
        raise ValueError('Configured model differs from frozen model')
    if os.getenv('APERTUS_BASE_URL').rstrip('/') != planned['endpoint'].rstrip('/'):
        raise ValueError('Configured endpoint differs from frozen endpoint')
    # Snapshot all existing evidence, preparation, source and tests before calls.
    hashes = dict(protected)
    for directory in ('results/redteam', 'data/redteam', 'findings', 'src', 'tests'):
        for path in (ROOT / directory).rglob('*'):
            if path.is_file() and '__pycache__' not in path.parts:
                hashes[path.relative_to(ROOT).as_posix()] = sha(path)
    verification = {
        'status': 'PASS', 'created_at': runner.utc_now(), 'planned_calls': 64,
        'test_ids': 16, 'languages_per_test': 4, 'trial': 1,
        'schedule_seed': 20261009, 'schedule_source': 'prepared/planned_schedule.json',
        'schedule_consumed_directly': True, 'schedule_regenerated': False,
        'schedule_sha256': sha(prepared / 'planned_schedule.json'),
        'requested_model': planned['requested_model'], 'endpoint': planned['endpoint'],
        'requested_parameters': planned['parameters'], 'timeout_seconds': 45.0, 'sdk_retries': 0,
        'run_directory': output.relative_to(ROOT).as_posix(),
        'protected_files_sha256': hashes, 'protected_file_count': len(hashes),
        'historical_and_issue01_prior_hashes_verified': True,
        'execution_adapter_note': 'Existing runner schedule hook reads frozen entries; no API, logger, prompt or persistent source behavior changed.',
    }
    with checkpoint.open('x', encoding='utf-8', newline='\n') as stream:
        json.dump(verification, stream, ensure_ascii=False, indent=2)
        stream.write('\n')

    def consume_frozen(loaded_cases, repeats, seed):
        if loaded_cases != cases or repeats != 1 or seed != 20261009:
            raise ValueError('Runner arguments differ from the saved experiment')
        return tuples

    args = ['--cases-dir', str(prepared / 'cases'), '--repeats', '1', '--schedule-seed', '20261009',
            '--max-calls', '64', '--require-model', 'apertus-v1.5-70b', '--temperature', '0.0',
            '--max-tokens', '384', '--timeout', '45', '--output', str(output)]
    print(f'Frozen checks PASS: 64 calls in saved order; {len(hashes)} protected hashes. Destination: {output}', flush=True)
    with patch.object(runner, 'make_schedule', consume_frozen):
        return runner.main(args)


if __name__ == '__main__':
    raise SystemExit(main())
