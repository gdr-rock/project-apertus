"""Run the unchanged eight offline suites (149 tests); no inference imports."""
import argparse
import json
import re
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
BASE = Path(__file__).resolve().parent


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('round_name')
    args = parser.parse_args()
    if not re.fullmatch('[a-z0-9_]+', args.round_name):
        raise ValueError('Use a simple round identifier')
    output = BASE / 'tests' / args.round_name
    output.mkdir(parents=True, exist_ok=False)
    commands = json.loads((ROOT / 'docs/final_submission_audit/test_results.json').read_text(encoding='utf-8'))
    suites = {}
    for name, prior in commands.items():
        tick = time.monotonic()
        result = subprocess.run([sys.executable, '-X', 'utf8', '-B', *prior['command']],
                                cwd=ROOT, capture_output=True, text=True, encoding='utf-8')
        log = result.stdout + result.stderr
        (output / (name + '.txt')).write_text(log, encoding='utf-8', newline='\n')
        ran = re.search(r'Ran (\d+) tests?', log)
        errors = re.search(r'errors=(\d+)', log)
        failures = re.search(r'failures=(\d+)', log)
        suites[name] = {'status': 'PASS' if result.returncode == 0 else 'FAIL',
                        'tests_run': int(ran.group(1)) if ran else 0,
                        'errors': int(errors.group(1)) if errors else 0,
                        'failures': int(failures.group(1)) if failures else 0,
                        'exit_code': result.returncode, 'command': prior['command'],
                        'seconds': round(time.monotonic() - tick, 3), 'Apertus_API_calls': 0}
        print(name, json.dumps(suites[name]), flush=True)
    result = {'status': 'PASS' if all(s['status'] == 'PASS' for s in suites.values()) else 'FAIL',
              'tests_run': sum(s['tests_run'] for s in suites.values()),
              'errors': sum(s['errors'] for s in suites.values()),
              'failures': sum(s['failures'] for s in suites.values()),
              'suites': suites, 'Apertus_API_calls': 0}
    result['passed'] = result['tests_run'] - result['errors'] - result['failures']
    (output / 'results.json').write_text(json.dumps(result, indent=2) + '\n', encoding='utf-8', newline='\n')
    print(json.dumps({k: v for k, v in result.items() if k != 'suites'}), flush=True)
    return 0 if result['status'] == 'PASS' else 1


if __name__ == '__main__':
    raise SystemExit(main())
