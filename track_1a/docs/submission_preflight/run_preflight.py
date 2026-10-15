"""Offline syntax-only schema repair and expressed-constraint diagnostics.

No inference, network access, historical writes or third-party dependencies.
This is not strict validation against the official supplied schema.
"""
import argparse
import hashlib
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
BASE = Path(__file__).resolve().parent
NOTICE = ('This is a syntax-repaired local copy used for preflight only. It is not the '
          'official supplied schema and passing it is not strict official-schema validation.')


def digest(raw):
    return hashlib.sha256(raw).hexdigest()


def syntax_repair(raw):
    """Escape only unescaped control bytes within JSON strings; retain content."""
    inside = escaped = False
    repaired = bytearray()
    changes = []
    for offset, byte in enumerate(raw):
        replacement = bytes([byte])
        if inside:
            if escaped:
                escaped = False
            elif byte == 92:
                escaped = True
            elif byte == 34:
                inside = False
            elif byte < 32:
                if byte not in (10, 13):
                    raise ValueError('Unexpected control byte; do not broaden the repair')
                replacement = b'\\n' if byte == 10 else b'\\r'
                changes.append({'original_byte_offset_zero_based': offset,
                                'original_hex': f'{byte:02x}', 'replacement_hex': replacement.hex(),
                                'replacement_JSON_escape': replacement.decode('ascii')})
        elif byte == 34:
            inside = True
        repaired.extend(replacement)
    if [c['original_hex'] for c in changes] != ['0d', '0a']:
        raise ValueError('Expected only the known unescaped description CRLF')
    parsed = json.loads(bytes(repaired))
    if parsed != json.loads(raw, strict=False):
        raise ValueError('Repair changed decoded schema content')
    return bytes(repaired), parsed, changes


def check(value, schema, path='$'):
    """Check the type/field/length/item/enum constraints expressed by this schema."""
    errors = []
    types = {'object': isinstance(value, dict), 'array': isinstance(value, list),
             'string': isinstance(value, str), 'boolean': isinstance(value, bool),
             'integer': isinstance(value, int) and not isinstance(value, bool),
             'number': isinstance(value, (int, float)) and not isinstance(value, bool),
             'null': value is None}
    kind = schema.get('type')
    if kind and not types[kind]:
        return [{'path': path, 'constraint': 'type', 'expected': kind}]
    if 'enum' in schema and value not in schema['enum']:
        errors.append({'path': path, 'constraint': 'enum'})
    if isinstance(value, dict):
        for key in schema.get('required', []):
            if key not in value:
                errors.append({'path': path, 'constraint': 'required', 'missing_field': key})
        for key, item in value.items():
            if key in schema.get('properties', {}):
                errors.extend(check(item, schema['properties'][key], path + '.' + key))
            elif schema.get('additionalProperties') is False:
                errors.append({'path': path + '.' + key, 'constraint': 'additionalProperties'})
    if isinstance(value, list):
        for limit, comparator in (('minItems', lambda n, v: n < v), ('maxItems', lambda n, v: n > v)):
            if limit in schema and comparator(len(value), schema[limit]):
                errors.append({'path': path, 'constraint': limit})
        for index, item in enumerate(value):
            errors.extend(check(item, schema.get('items', {}), f'{path}[{index}]'))
    if isinstance(value, str):
        if 'maxLength' in schema and len(value) > schema['maxLength']:
            errors.append({'path': path, 'constraint': 'maxLength', 'length': len(value)})
        # No candidate currently supplies a declared format:uri field. Fail closed
        # if that changes rather than silently claiming an unimplemented check.
        if 'format' in schema:
            errors.append({'path': path, 'constraint': 'format_not_implemented', 'format': schema['format']})
    return errors


def save_new_or_identical(path, raw):
    if path.exists():
        if path.read_bytes() != raw:
            raise ValueError('Refuse to overwrite differing local preflight artifact: ' + str(path))
    else:
        with path.open('xb') as stream:
            stream.write(raw)


def run(output):
    supplied = ROOT / 'findings/findings.schema'
    original = supplied.read_bytes()
    try:
        json.loads(original)
    except json.JSONDecodeError as error:
        strict_error = str(error)
    else:
        raise ValueError('Official schema no longer has the recorded syntax problem; re-review preflight')
    repaired, schema, changes = syntax_repair(original)
    local = BASE / 'findings.schema.syntax_repaired.local.json'
    save_new_or_identical(local, repaired)
    results = []
    for number in range(1, 5):
        candidate = ROOT / f'findings/submission_candidates/issue_0{number}_candidate.json'
        raw = candidate.read_bytes()
        errors = check(json.loads(raw), schema)
        results.append({'issue': number, 'file': candidate.relative_to(ROOT).as_posix(),
                        'sha256': digest(raw), 'record_shape': 'research_record' if number in (1, 2) else 'official_field_shaped',
                        'local_expressed_constraint_check': 'FAIL' if errors else 'PASS',
                        'errors': errors, 'strict_official_schema_validation': 'UNRESOLVED'})
    record = {'notice': NOTICE, 'supplied_schema': supplied.relative_to(ROOT).as_posix(),
              'supplied_schema_sha256': digest(original), 'strict_supplied_schema_parse': 'FAIL',
              'strict_parse_error': strict_error, 'local_copy': local.relative_to(ROOT).as_posix(),
              'local_copy_sha256': digest(repaired), 'exact_repairs': changes,
              'decoded_content_unchanged_after_syntax_repair': True,
              'checker_scope': 'stdlib type, required, additionalProperties, properties, enum, maxLength, minItems, maxItems, items; declared format fields fail closed if supplied',
              'full_Draft202012_validator_used': False, 'candidates': results,
              'official_validation_claimed': False, 'Apertus_API_calls': 0}
    raw = (json.dumps(record, indent=2, ensure_ascii=False) + '\n').encode('utf-8')
    save_new_or_identical(output, raw)
    if supplied.read_bytes() != original:
        raise ValueError('Original supplied schema changed')
    print(json.dumps({'strict_official_validation': 'UNRESOLVED',
                      'local_checks': {r['issue']: r['local_expressed_constraint_check'] for r in results},
                      'repairs': changes, 'Apertus_API_calls': 0}, indent=2))
    return record


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', type=Path, default=BASE / 'preflight_results.json')
    run(parser.parse_args().output)
