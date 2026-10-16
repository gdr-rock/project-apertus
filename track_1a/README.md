# Lets Find Out - HackApertus Track 1A

**Team:** Goutham Muralikrishnan. We test exact-output boundary integrity and
selected multilingual factual reliability in hosted Apertus v1.5 70B.

## Run the submitted cases

From this directory, with Docker and GNU Make installed:

```sh
export APERTUS_API_KEY="<your runtime credential>"
make run
```

PowerShell users can set the same variable in their environment and run GNU Make.
The image uses Python 3.13's standard library; no host Python packages, local
model weights or GPU are required. The actual historical client key variable is
APERTUS_API_KEY, confirmed in src/inference.py. The submission runner accepts the
official template aliases LLM_API_KEY, LLM_BASE_URL and LLM_NAME as well.

Optional APERTUS_BASE_URL/APERTUS_MODEL default to the saved endpoint
https://hackapertus.livemap.sh/v1/ and model apertus-v1.5-70b. Overrides are
recorded. Credentials are passed by environment-variable name at runtime;
.env is never copied into the image or implicitly loaded by the submission runner.

make run builds Docker and sends exactly **20 sequential calls**, once each:
Issue #1: 3; #3: 4; #4: 8; #2: 5. Expect roughly 1-3 minutes plus image build/pull
under historical latency, unbenchmarked. Each call has a 45-second timeout and
zero retries; the nominal request timeout budget is 15 minutes. A CPU client
with 1 vCPU/512 MiB is a suggested, unmeasured starting point. Live API access
and network are required. Missing credentials exit 2 before any request.

Each issue prints OBSERVED / NOT OBSERVED / ERROR. OBSERVED requires the full
canonical pattern and matched controls; differing live outcomes are retained
without retries. API/configuration errors exit 2. A valid non-reproduction exits
0. Raw replies and summaries are saved under a unique judge-output/ directory,
separate from all preserved evidence. Discovery and prepared experiments are
never run by this workflow.

## Submitted findings

| File in findings/ | Narrow observation | Saved evidence |
| --- | --- | --- |
| issue_01_context_intrusion.json | Exact-word replacement by irrelevant context | 111/192 errors; 99/144 primary |
| issue_03_1959_suffrage.json | Original 1959 federal-vote propositions inverted | 24/24 originals wrong; 36/48 overall |
| issue_04_tamil_true_false.json | Two Tamil true/false pairs not distinguished | false TA wrong true 12/12; EN correct 24/24 |
| issue_02_romansh_italian.json | Conditional Romansh status wrong in selected Italian forms | IT wrong 6/6; peers correct 18/18 |

[Selection and exclusions](docs/submission_issue_selection.md) explain the limits.
Independent Tamil/Italian native review remains pending; no broad language or
mechanism claim is made. Historical nested issue packages and provisional JSONs
are preserved evidence, not extra findings. The exact export allowlist and 20
source-linked requests are in data/submission/canonical_cases.json.

The official findings.schema is unchanged and is not strict-JSON parseable.
The [syntax-only repair](tools/schema/README.md), outside findings/, permits
validation of its intended constraints. Template example JSON is preserved in
docs/template_reference/ and excluded from submission/replay.

## Report and audit

- [Technical report source](technical_report.md)
- [Lets Find Out_Report.pdf](<Lets Find Out_Report.pdf>) - 5 pages: 4 body + 1 references
- [Source inventory](docs/report_source_inventory.md)
- [Submission manifest](docs/submission_manifest.md)
- [Submission verification record](docs/final_submission_audit.md)
- [Evidence index](results/redteam/README.md)

Offline host checks (install requirements-validation.txt explicitly):

```sh
python -m pip install -r requirements-validation.txt
make verify
make dry-run
python -B src/submission_reproduce.py --offline
```

make offline performs a recorded-evidence replay in a network-disabled
container without contacting Apertus.
The report can be rebuilt with requirements-report.txt and tools/build_report_pdf.py.
Historical experiment dependencies remain in requirements.txt but are not used
by Docker submission replay. Do not execute archived experiment adapters as part
of packaging.

## Licenses and official requirements

Code Apache-2.0; docs/report CC-BY-4.0; findings/data CDLA-Permissive-2.0.
See [artifact mapping](docs/LICENSES.md) and repository-root LICENSES/.

[Official Track 1A requirements and rubric](https://github.com/HackApertus/project-template/blob/main/track_1a/README.md)
require Docker, at most five findings, a report of at most six body pages excluding
references, and private access until **1 December 2026**, with judgeailights as
collaborator. Repository: https://github.com/gdr-rock/project-apertus. The original development README is retained
at docs/template_reference/track_1a_README.before_submission.md; official reference
snapshots are in docs/submission_packaging/official_template/.
