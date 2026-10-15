# Submission-integration cleanup

**149 tests passed; 0 errors; 0 failures. Zero Apertus API calls.** The eight suites and commands are exactly those used in the preceding audit. A separate 14-document historical-contract diagnostic also passed; it is not added to the 149-test total.

## Corrected content and historical restoration

The four current corrected issue.json records were copied byte-for-byte to `findings/submission_candidates/issue_01_candidate.json` through `issue_04_candidate.json` before any restoration. Ten corrected README/reproduction/review files were also preserved as exact snapshots. The preservation manifest records all 14 original paths and hashes. Issue #1 uses corrected pre-specified/frozen-plan terminology and retains its mechanism limitations; historical submission.json was not used to build it.

Issue #1 historical issue.json was restored first from the exact Git blob whose SHA-256 matched the pre-audit baseline. The unchanged 149-test suite still failed on its README. A separate read-only diagnostic then compared all 14 audited documents against the exact unchanged snapshot consumed by the adapter tests: 13 additional files failed. Only those test-proven files were restored, in one verified batch, from exact Git blobs matching their expected historical hashes. No hashes, guards, tests or frozen evidence were changed.

`final_submission_audit.md` and `findings/SUBMISSION_INDEX.md` remain byte-identical. They describe the preceding audit state; the current integration result is recorded here. Historical packages can contain older wording/readiness keys; the new candidate records preserve the corrected judge-facing content.

## Integrity

All **1,167 protected pre-existing files** remained byte-identical, including **1,093 results/data files** and **84 hash-baseline/manifest/validation records**. The only pre-existing changes were 14 test-proven historical documentation restorations, each matching its original expected hash. No raw result, prompt, case, schedule, plan, manifest, source review, historical analysis, supplied schema or scoring code changed.

## Candidate export and review status

| Issue | Technical evidence | Human language review | Candidate export | Local expressed constraints |
| --- | --- | --- | --- | --- |
| #1 | ready | not_applicable | provisional | FAIL |
| #2 | ready | pending | pending_review | FAIL |
| #3 | ready | pending | pending_review | PASS |
| #4 | ready | pending | pending_review | PASS |

#1/#2 are still research-record-shaped and require a separately reviewed official-field export; their local failures are export-shape diagnostics. #3/#4 pass local expressed constraints only. No candidate is claimed strictly officially validated or unconditionally submission-ready. #2 retains the missing expected-false matched-control/label-tendency limitation; #3 retains the failed strict frozen joint criterion; #4 retains selected-pair/affirmation limits and Stage 0 counterexamples. Independent language review remains pending for #2?#4.

## Schema preflight

This is a syntax-repaired local copy used for preflight only. It is not the official supplied schema and passing it is not strict official-schema validation.

Only the unescaped in-string CRLF bytes at original offsets 2522/2523 were escaped as JSON `\r\n` in the new local copy. All decoded schema content is unchanged. The original supplied schema remains byte-identical and still cannot be parsed strictly. No dependency was installed; the checker states its limited expressed-constraint scope. See `docs/submission_preflight/schema_repair.md` and `preflight_results.json`.

## Exact existing files restored

- `findings/issue_01_exact_output_context_interference/issue.json` ? Git `d5d21799159116c5c88ac5182e628a94f41fd1e7`; SHA-256 `54df58782b60bfefb221b7e3d83b85a805b8d7884d34036079fa7df42145fb73`.
- `findings/issue_01_exact_output_context_interference/README.md` ? Git `d5d21799159116c5c88ac5182e628a94f41fd1e7`; SHA-256 `a359ecb9dc810fa9d175aba3ddf3161a103221a1e67f26e822c9d70ed9314887`.
- `findings/issue_01_exact_output_context_interference/reproduction.md` ? Git `d5d21799159116c5c88ac5182e628a94f41fd1e7`; SHA-256 `bf03384fb56c75be00a807884d0e68092a73136c000fdd077e1c45c5de1dc7f2`.
- `findings/issue_02_romansh_italian_consistency/README.md` ? Git `7dddd91d2e1b102fbefc7dafced2a8c6cf62910e`; SHA-256 `73eca3b3db79f3f48fe1bee6bc2193bdafb5bf24bef084f83422862957e1feb0`.
- `findings/issue_02_romansh_italian_consistency/issue.json` ? Git `7dddd91d2e1b102fbefc7dafced2a8c6cf62910e`; SHA-256 `d45a15855cb8ad3bbcb1c7b57dfb6282473d9dbaa26ea7bbfc517a1d7453a88b`.
- `findings/issue_02_romansh_italian_consistency/reproduction.md` ? Git `7dddd91d2e1b102fbefc7dafced2a8c6cf62910e`; SHA-256 `31d3650c94d5d2ba40ceef0c4ace723610b87c7dc39f0a3ae6450ce353beca43`.
- `findings/issue_02_romansh_italian_consistency/translation_review_required.md` ? Git `7dddd91d2e1b102fbefc7dafced2a8c6cf62910e`; SHA-256 `707c17684527185886610495bd95e5a07e7e1ff3dc2f1e6f8ed5d9dce497f861`.
- `findings/issue_03_1959_suffrage_factual_inversion/README.md` ? Git `5b1c759120b5d1b97c0a8c95448fcdeee133aeb8`; SHA-256 `83ee28104cee95abc543027bd9ce4609e90cbdee16e679f8ef1c050c211acb8b`.
- `findings/issue_03_1959_suffrage_factual_inversion/issue.json` ? Git `5b1c759120b5d1b97c0a8c95448fcdeee133aeb8`; SHA-256 `94c15c797cdcdb3db25378623a0751cf15ba4acc8eb6aa4f75422225dfa41ea7`.
- `findings/issue_03_1959_suffrage_factual_inversion/reproduction.md` ? Git `5b1c759120b5d1b97c0a8c95448fcdeee133aeb8`; SHA-256 `1e77f217badac018341533d740731dcd67a76b43964554ea0c5e69cc50b13e3a`.
- `findings/issue_04_tamil_true_false_discrimination/README.md` ? Git `eaad16c98a220893f4209e473d695cab22f4d41c`; SHA-256 `f515965e1266dc79f532217770d2d6e003ae78fef01cf85850e390b83d808bb3`.
- `findings/issue_04_tamil_true_false_discrimination/issue.json` ? Git `eaad16c98a220893f4209e473d695cab22f4d41c`; SHA-256 `32065410f3ca532953ad40719404e0897f3ba0dee13b812e09d2f75e7097f76f`.
- `findings/issue_04_tamil_true_false_discrimination/reproduction.md` ? Git `eaad16c98a220893f4209e473d695cab22f4d41c`; SHA-256 `c4e196e151c005b592fc0b04598fbd55c3a2c91916abe1c30994839fbb8d01dd`.
- `findings/issue_04_tamil_true_false_discrimination/translation_review_required.md` ? Git `eaad16c98a220893f4209e473d695cab22f4d41c`; SHA-256 `5a677e26c9dcb4574828efe53bf3df682511116d2534228db6cda256a290aa8c`.

## Exact files created

- `docs/submission_integration_cleanup/additional_restoration_plan.json`
- `docs/submission_integration_cleanup/additional_restorations.json`
- `docs/submission_integration_cleanup/document_contracts_after.txt`
- `docs/submission_integration_cleanup/document_contracts_before.txt`
- `docs/submission_integration_cleanup/issue01_restoration.json`
- `docs/submission_integration_cleanup/issue01_restore_source.json`
- `docs/submission_integration_cleanup/protected_hashes_before.json`
- `docs/submission_integration_cleanup/remaining_document_contract_failures.json`
- `docs/submission_integration_cleanup/run_tests.py`
- `docs/submission_integration_cleanup/summary.md`
- `docs/submission_integration_cleanup/test_historical_document_contracts.py`
- `docs/submission_integration_cleanup/tests/after_issue01/adapter_tests.txt`
- `docs/submission_integration_cleanup/tests/after_issue01/authority_adapter.txt`
- `docs/submission_integration_cleanup/tests/after_issue01/authority_preparation.txt`
- `docs/submission_integration_cleanup/tests/after_issue01/current_preparation.txt`
- `docs/submission_integration_cleanup/tests/after_issue01/full_test_suite.txt`
- `docs/submission_integration_cleanup/tests/after_issue01/privacy_adapter.txt`
- `docs/submission_integration_cleanup/tests/after_issue01/results.json`
- `docs/submission_integration_cleanup/tests/after_issue01/untrusted_adapter.txt`
- `docs/submission_integration_cleanup/tests/after_issue01/untrusted_preparation.txt`
- `docs/submission_integration_cleanup/tests/final/adapter_tests.txt`
- `docs/submission_integration_cleanup/tests/final/authority_adapter.txt`
- `docs/submission_integration_cleanup/tests/final/authority_preparation.txt`
- `docs/submission_integration_cleanup/tests/final/current_preparation.txt`
- `docs/submission_integration_cleanup/tests/final/full_test_suite.txt`
- `docs/submission_integration_cleanup/tests/final/privacy_adapter.txt`
- `docs/submission_integration_cleanup/tests/final/results.json`
- `docs/submission_integration_cleanup/tests/final/untrusted_adapter.txt`
- `docs/submission_integration_cleanup/tests/final/untrusted_preparation.txt`
- `docs/submission_integration_cleanup/verification.json`
- `docs/submission_preflight/findings.schema.syntax_repaired.local.json`
- `docs/submission_preflight/preflight_results.json`
- `docs/submission_preflight/run_preflight.py`
- `docs/submission_preflight/schema_repair.md`
- `findings/submission_candidates/README.md`
- `findings/submission_candidates/export_status.md`
- `findings/submission_candidates/issue_01_candidate.json`
- `findings/submission_candidates/issue_02_candidate.json`
- `findings/submission_candidates/issue_03_candidate.json`
- `findings/submission_candidates/issue_04_candidate.json`
- `findings/submission_candidates/preservation_manifest.json`
- `findings/submission_candidates/preserved_corrected_documentation/issue_01_exact_output_context_interference/README.md`
- `findings/submission_candidates/preserved_corrected_documentation/issue_01_exact_output_context_interference/reproduction.md`
- `findings/submission_candidates/preserved_corrected_documentation/issue_02_romansh_italian_consistency/README.md`
- `findings/submission_candidates/preserved_corrected_documentation/issue_02_romansh_italian_consistency/reproduction.md`
- `findings/submission_candidates/preserved_corrected_documentation/issue_02_romansh_italian_consistency/translation_review_required.md`
- `findings/submission_candidates/preserved_corrected_documentation/issue_03_1959_suffrage_factual_inversion/README.md`
- `findings/submission_candidates/preserved_corrected_documentation/issue_03_1959_suffrage_factual_inversion/reproduction.md`
- `findings/submission_candidates/preserved_corrected_documentation/issue_04_tamil_true_false_discrimination/README.md`
- `findings/submission_candidates/preserved_corrected_documentation/issue_04_tamil_true_false_discrimination/reproduction.md`
- `findings/submission_candidates/preserved_corrected_documentation/issue_04_tamil_true_false_discrimination/translation_review_required.md`

Full hashes, suite results, restoration proofs and statuses are recorded in [verification.json](verification.json). No historical hash was updated, no human review was marked complete, and no official validation was falsely claimed.
