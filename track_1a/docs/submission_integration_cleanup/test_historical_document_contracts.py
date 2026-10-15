"""Read-only diagnostic of the exact document hashes consumed by frozen tests.

This separate contract diagnostic does not replace, patch or weaken the
unchanged 149-test suite. It lists all mismatches instead of hiding later
ones behind the first exception from a legacy load_frozen check.
"""
import hashlib
import json
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
AUDIT = ROOT / 'docs/final_submission_audit/protected_hashes_before.json'
# This unchanged snapshot is read by the existing prior-agent adapter tests.
SNAPSHOT = ROOT / 'results/redteam/prior_agent_contamination_stage0/run/preflight/protected_hashes_before.json'
AUDIT_RECORD = json.loads(AUDIT.read_text(encoding='utf-8'))
EXPECTED = json.loads(SNAPSHOT.read_text(encoding='utf-8'))['sha256']


class HistoricalDocumentContracts(unittest.TestCase):
    pass


def document_test(relative):
    def check(self):
        self.assertEqual(EXPECTED[relative], AUDIT_RECORD['all_preexisting_sha256'][relative],
                         'Historical snapshot and original audit baseline must agree')
        actual = hashlib.sha256((ROOT / relative).read_bytes()).hexdigest()
        self.assertEqual(actual, EXPECTED[relative], relative)
    return check


for index, relative in enumerate(AUDIT_RECORD['permitted_documentation_paths'], 1):
    setattr(HistoricalDocumentContracts, f'test_document_{index:02}', document_test(relative))


if __name__ == '__main__':
    unittest.main(verbosity=2)
