# Current submission-integration candidates

These are **new provisional judge-facing candidates**, separate from historical finding packages and frozen experiment evidence. They preserve the corrected content present before the integration cleanup. No candidate replaces or rewrites raw responses, prompts, schedules, source reviews, manifests, analyses or historical hash baselines. The older finding packages remain evidence/packaging records; their historical hash contracts take precedence over submission wording.

| Candidate | Contents | Status |
| --- | --- | --- |
| [Issue #1](issue_01_candidate.json) | Exact corrected research record; pre-specified/frozen-plan terminology and all mechanism limitations retained; not derived from historical submission.json | provisional |
| [Issue #2](issue_02_candidate.json) | Exact corrected A2 research record; expected-false matched-control and response-label limitations retained | pending_review |
| [Issue #3](issue_03_candidate.json) | Exact corrected official-field-shaped record; failed strict frozen joint criterion and formulation sensitivity retained | pending_review |
| [Issue #4](issue_04_candidate.json) | Exact corrected official-field-shaped record; selected-pair, affirmation and Stage 0 counterexamples retained | pending_review |

The candidates were copied byte-for-byte **before any historical restoration**. [preservation_manifest.json](preservation_manifest.json) records source paths and SHA-256 hashes. `preserved_corrected_documentation/` contains exact snapshots of the corrected package README/reproduction/review prose in case tests require restoration of those historical files too. Relative links within those snapshots retain their original package path base; use their original source paths from the manifest to resolve evidence links. They are content-preservation snapshots, not regenerated evidence.

All four candidates have technically documented narrow evidence. Human language review remains **not_applicable** for #1 and **pending** for #2–#4. No human review has been completed by this cleanup. [export_status.md](export_status.md) separates that status from provisional export formatting.

Strict official-schema validation remains unresolved because the supplied `findings/findings.schema` contains an unescaped description newline. Any syntax-repaired local schema and expressed-constraint preflight are diagnostic only, not official validation. #1/#2 currently remain research-record-shaped candidates and still need an official-field export; copying them does not silently turn them into exports. #3/#4 are official-field-shaped but are not officially validated or ready for unqualified submission.

The [integration verification](../../docs/submission_integration_cleanup/verification.json) and [summary](../../docs/submission_integration_cleanup/summary.md) record exact restorations, tests, protected-file integrity and local preflight status. Earlier audit/index documents are retained as records of the preceding audit state; this directory records the separate integration step. **Zero Apertus API calls.**
