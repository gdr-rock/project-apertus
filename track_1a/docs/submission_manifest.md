# Submission artifact manifest

Project: **Lets Find Out**. Team member: **Goutham Muralikrishnan**.

## Repository

The official root LICENSE, README.md and .gitignore are retained. The challenge
project remains in track_1a/, with data/, docs/, findings/ and src/. Only the
Track 1A challenge directory is included.

## Findings

Exactly four submitted finding files:

- findings/issue_01_context_intrusion.json
- findings/issue_03_1959_suffrage.json
- findings/issue_04_tamil_true_false.json
- findings/issue_02_romansh_italian.json

All four parse as JSON and pass the intended Draft 2020-12 schema constraints.
The official schema is preserved unchanged; its description contains an unescaped
newline. The syntax-only validation copy and repair are documented in tools/schema/.
Historical issue packages and the relocated template example are not additional
submitted findings. The explicit allowlist is in data/submission/canonical_cases.json.

## Report

- technical_report.md retains the official sections and scientific limitations.
- Lets Find Out_Report.pdf is generated from that Markdown and inspected.
- PDF: 5 total pages, 4 body plus 1 references; body limit is six pages excluding references.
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

2011 protected files are byte-identical. Raw outputs, frozen prompts,
schedules, manifests, source snapshots/reviews, analyses and the four historical
issue packages remain preserved. Twenty canonical requests and their exact saved
responses are linked to source JSONL paths, lines and hashes. The example finding
is preserved at docs/template_reference/example_findings.json and excluded from
the submission allowlist. Prepared-only and unsupported experiments are excluded.
