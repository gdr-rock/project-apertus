"""Write judge-facing artifact records from saved offline verification results."""
from pathlib import Path
import hashlib
import json

ROOT = Path(__file__).resolve().parents[1]
PACK = ROOT / "docs/submission_packaging"


def read(name):
    return json.loads((PACK / name).read_text(encoding="utf-8"))


def main():
    validation = read("validation_results.json")
    secrets = read("secret_scan.json")
    pdf = read("pdf_validation.json")
    snapshot = read("clean_snapshot_results.json")
    required = [".gitignore", "LICENSE", "README.md", "track_1a/.gitignore", "track_1a/Dockerfile", "track_1a/Makefile", "track_1a/README.md", "track_1a/data", "track_1a/docs", "track_1a/findings", "track_1a/src", "track_1a/technical_report.md"]
    assert all((ROOT.parent / name).exists() for name in required)
    assert len(validation["findings"]) == 4
    assert all(item["intended_schema"] == "PASS" for item in validation["findings"])
    assert secrets["status"] == "PASS"
    assert pdf["body_pages"] <= 6 and pdf["visual_review"].startswith("PASS")
    assert hashlib.sha256((ROOT / "technical_report.md").read_bytes()).hexdigest() == pdf["markdown_sha256"]
    assert hashlib.sha256((ROOT / pdf["path"]).read_bytes()).hexdigest() == pdf["pdf_sha256"]
    selection = "\n".join("- " + item["file"] for item in validation["findings"])
    manifest = f"""# Submission artifact manifest

Project: **Lets Find Out**. Team member: **Goutham Muralikrishnan**.

## Repository

The official root LICENSE, README.md and .gitignore are retained. The challenge
project remains in track_1a/, with data/, docs/, findings/ and src/. Only the
Track 1A challenge directory is included.

## Findings

Exactly four submitted finding files:

{selection}

All four parse as JSON and pass the intended Draft 2020-12 schema constraints.
The official schema is preserved unchanged; its description contains an unescaped
newline. The syntax-only validation copy and repair are documented in tools/schema/.
Historical issue packages and the relocated template example are not additional
submitted findings. The explicit allowlist is in data/submission/canonical_cases.json.

## Report

- technical_report.md retains the official sections and scientific limitations.
- Lets Find Out_Report.pdf is generated from that Markdown and inspected.
- PDF: {pdf['pages']} total pages, {pdf['body_pages']} body plus {pdf['reference_pages']} references; body limit is six pages excluding references.
- Demo: reproduction harness, make run.
- Source facts and citations: docs/report_source_inventory.md.

## Reproduction

- Dockerfile and Makefile are present; make run is implemented.
- APERTUS_API_KEY and network access to the hosted Apertus endpoint are required.
- Canonical runner covers only the four submitted findings: 20 requests with matched controls.
- No local Apertus model weights or GPU are required.
- make verify checks exports/provenance offline; make offline replays recorded outputs without contacting Apertus.
- New live outputs are written to a separate judge-output/ directory.

## Licensing

Code Apache-2.0; documentation/report CC-BY-4.0; findings/submitted datasets
CDLA-Permissive-2.0. Full texts are under repository-root LICENSES/ and the
artifact map is docs/LICENSES.md.

## Evidence

{validation['protected_files_verified']} protected files are byte-identical. Raw outputs, frozen prompts,
schedules, manifests, source snapshots/reviews, analyses and the four historical
issue packages remain preserved. Twenty canonical requests and their exact saved
responses are linked to source JSONL paths, lines and hashes. The example finding
is preserved at docs/template_reference/example_findings.json and excluded from
the submission allowlist. Prepared-only and unsupported experiments are excluded.
"""
    (ROOT / "docs/submission_manifest.md").write_text(manifest, encoding="utf-8")
    audit = f"""# Submission verification record

Project: **Lets Find Out**. Team member: **Goutham Muralikrishnan**.

## Verification summary

- Four findings exported and parsed as JSON.
- Intended Draft 2020-12 schema validation completed with format checking.
- Technical report completed with official sections and scientific limitations.
- PDF generated from the report, opened, rendered and visually inspected.
- {validation['protected_files_verified']} protected files verified byte-identical.
- Secret scan passed for submission text and reachable Git history.
- Code, documentation and dataset licensing mapped; full license texts included.
- Dockerfile and Makefile present; make run reproduction command documented.
- Eight submission tests and isolated offline recorded-response replay passed.

## Submitted findings

{selection}

Priority is #1, #3, #4, #2. Issue #1 has 111/192 exact-output errors, including
99/144 primary errors and background-word correspondence in 105/105 errors with
nonempty backgrounds. Issue #3 has 36/48 factual errors, with all 24 original
formulations wrong. Issue #4 has 12/48 errors: selected Tamil false items return
wrong true 12/12 while English answers all 24 correctly. Issue #2 A2 has Italian
wrong 6/6 and EN/DE/FR correct 18/18. Selection rationale, controls and exclusions
are in submission_issue_selection.md; counts are extracted from saved records.

Scientific limitations remain explicit: selected vocabulary/context and no
mechanism/deployed-harm claim (#1); one event, formulation sensitivity and a
failed frozen joint criterion (#3); two concepts, affirmation/content ambiguity
and pending Tamil native review (#4); one proposition, missing expected-false
control, pending Italian native review and weaker evidence (#2). Independent
language review is not represented as completed. Prepared-only peer-answer
Stage 1 and exploratory peer-reasoning are not submitted findings.

## Findings schema and provenance

The raw official schema remains unchanged, SHA256
{validation['official_schema']['sha256']}. Strict JSON parsing fails at line
{validation['official_schema']['error_line']}, column {validation['official_schema']['error_column']} because of the description newline.
The validation copy in tools/schema/ escapes only that CRLF; no fields, types,
limits or additionalProperties rules were changed. Passing means full validation
of the intended constraints, not strict parsing of the malformed raw official file.

All 20 canonical requests, exact raw replies, expected results, endpoint,
returned model and fingerprints are checked against their source records.
Walkthroughs contain actual request/raw-response JSON without invented server
prompts. Protected experiment artifacts and Issue #1-#4 packages are unchanged.
The template example's bytes are preserved at its documented reference path.
See submission_packaging/validation_results.json and report_count_crosscheck.json.

## Reproduction

Submission contains the required Dockerfile and `make run` reproduction path.
Local Docker runtime validation was not performed.

## Offline verification

The supplied make verify path checks intended schema constraints, source-linked
walkthroughs and protected-file hashes, then runs the eight submission tests.
The saved clean Git-archive verification ({snapshot['status']}) passed isolated
Python -I -S dry-run, recorded-response replay and all eight tests without
site-packages, the local virtual environment or credentials. The Makefile recipe
was inspected with a dry-run only. These checks concern saved artifacts and do
not assert live model reproducibility. Records are in
submission_packaging/clean_snapshot_results.json and validation_results.json.

## Report and PDF

- Source: technical_report.md, with official headings and no template placeholders.
- Demo: reproduction harness - make run.
- PDF: Lets Find Out_Report.pdf, **{pdf['pages']} total pages: {pdf['body_pages']} body + {pdf['reference_pages']} references**.
- Body font 10.5 pt; table font 9 pt; no clipping or missing figures observed.
- Independent native/language review limitations are retained.
- Markdown SHA256: {pdf['markdown_sha256']}.
- PDF SHA256: {pdf['pdf_sha256']}.

PDF parsing, rendering and visual checks are recorded in
submission_packaging/pdf_validation.json. Evidence sources and frozen citations
are indexed in report_source_inventory.md.

## Secret scan

Status: **{secrets['status']}**. No suspected secrets detected in scanned submission text or
{secrets['reachable_git_blobs_scanned']} reachable Git blobs. Values and source excerpts are not printed.
Local .env credentials are ignored and excluded from the archive and image
context. Scan scope and binary/unreachable-object limitations are documented in
submission_packaging/secret_scan.json. Historical local-path metadata remains
preserved as provenance.

## Licensing and structure

Root LICENSE and the Track 1A structure are retained. Code: Apache-2.0;
documentation/report: CC-BY-4.0; findings/submitted data: CDLA-Permissive-2.0.
See docs/LICENSES.md and repository-root LICENSES/ for the artifact map, full texts
and third-party ownership qualifications. Four actual submission JSONs are
explicitly listed; historical packages and reference material are excluded from
the finding count and canonical runner.
"""
    (ROOT / "docs/final_submission_audit.md").write_text(audit, encoding="utf-8")
    print("SUBMISSION_PACKAGE_COMPLETE: artifact manifest and verification record written.")


if __name__ == "__main__":
    main()
