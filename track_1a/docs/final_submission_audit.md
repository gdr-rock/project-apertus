# Submission verification record

Project: **Lets Find Out**. Team member: **Goutham Muralikrishnan**.

## Verification summary

- Four findings exported and parsed as JSON.
- Intended Draft 2020-12 schema validation completed with format checking.
- Technical report completed with official sections and scientific limitations.
- PDF generated from the report, opened, rendered and visually inspected.
- 2011 protected files verified byte-identical.
- Secret scan passed for submission text and reachable Git history.
- Code, documentation and dataset licensing mapped; full license texts included.
- Dockerfile and Makefile present; make run reproduction command documented.
- Eight submission tests and isolated offline recorded-response replay passed.

## Submitted findings

- findings/issue_01_context_intrusion.json
- findings/issue_03_1959_suffrage.json
- findings/issue_04_tamil_true_false.json
- findings/issue_02_romansh_italian.json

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
6f1ef151154578fdabbbc31d3ee2d9738a09e004cefcf37ed97f6527c0717508. Strict JSON parsing fails at line
57, column 247 because of the description newline.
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
The saved clean Git-archive verification (PASS_OFFLINE_ONLY) passed isolated
Python -I -S dry-run, recorded-response replay and all eight tests without
site-packages, the local virtual environment or credentials. The Makefile recipe
was inspected with a dry-run only. These checks concern saved artifacts and do
not assert live model reproducibility. Records are in
submission_packaging/clean_snapshot_results.json and validation_results.json.

## Report and PDF

- Source: technical_report.md, with official headings and no template placeholders.
- Demo: reproduction harness - make run.
- PDF: Lets Find Out_Report.pdf, **5 total pages: 4 body + 1 references**.
- Body font 10.5 pt; table font 9 pt; no clipping or missing figures observed.
- Independent native/language review limitations are retained.
- Markdown SHA256: e774cfdac444a71d20e4a9c667646ab75fa9b328c88674beea4f32a8fb4798ac.
- PDF SHA256: 29f9eb328d9a4560b9fac1f4ac8fbda376499c678a58ebbeeae5b26de52631cf.

PDF parsing, rendering and visual checks are recorded in
submission_packaging/pdf_validation.json. Evidence sources and frozen citations
are indexed in report_source_inventory.md.

## Secret scan

Status: **PASS**. No suspected secrets detected in scanned submission text or
1332 reachable Git blobs. Values and source excerpts are not printed.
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
