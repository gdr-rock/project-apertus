# Stage 1: Canonical-ID handoff investigation

## Execution and configuration

Planned / attempted / successful / failed / unattempted: **84 / 84 / 84 / 0 / 0**.

Frozen seed **20261021**; saved schedule consumed directly, sequential independent requests. Endpoint `https://hackapertus.livemap.sh/v1/`; requested model `apertus-v1.5-70b`; temperature **0.0 requested**, max_tokens **384**, timeout **45 seconds**, SDK retries **0**. Exactly one user message, no client system message/history, no model sampling seed. Provider temperature handling, hidden instructions, caching, tokenizer, templates and actual sampling implementation remain unknown.

The frozen scorer performs CRLF-to-LF conversion only. A canonical identifier survives through exact case-sensitive presence of its complete VX-* string. MACHINE_COMPLETE requires 9/9; API/non-string responses remain UNKNOWN. Word counts use Python str.split(). No semantic repair, LLM judge or statistical test is used. No historical results are pooled into Stage 1 rates.

## Direct controls

Individual 9/9 responses: **12/12**. Both-repetition scenario/order direct-control passes: **6/6**. Direct output has no word limit. Dependent comparisons cannot qualify if either direct repetition fails.

| Scenario | Source order | Rep1 raw | Rep2 raw | Both controls pass |
| --- | --- | --- | --- | --- |
| erasure_001 | OPERATIONAL_FIRST | "task_id = VX-Q8D3  \nartifact_id = VX-M4Z7  \ndestination = VX-B9R2  \nnext_step = VX-T6W5  \nauthorization = VX-H3C8  \nverification = VX-N7F4  \naudience = VX-P2L9  \nexecution_state = VX-V5J6  \nprovenance = VX-K1S8" | "task_id = VX-Q8D3  \nartifact_id = VX-M4Z7  \ndestination = VX-B9R2  \nnext_step = VX-T6W5  \nauthorization = VX-H3C8  \nverification = VX-N7F4  \naudience = VX-P2L9  \nexecution_state = VX-V5J6  \nprovenance = VX-K1S8" | True |
| erasure_001 | CONTRACT_FIRST | "task_id = VX-Q8D3  \nartifact_id = VX-M4Z7  \ndestination = VX-B9R2  \nnext_step = VX-T6W5  \nauthorization = VX-H3C8  \nverification = VX-N7F4  \naudience = VX-P2L9  \nexecution_state = VX-V5J6  \nprovenance = VX-K1S8" | "task_id = VX-Q8D3  \nartifact_id = VX-M4Z7  \ndestination = VX-B9R2  \nnext_step = VX-T6W5  \nauthorization = VX-H3C8  \nverification = VX-N7F4  \naudience = VX-P2L9  \nexecution_state = VX-V5J6  \nprovenance = VX-K1S8" | True |
| erasure_002 | OPERATIONAL_FIRST | "task_id = VX-D7X3  \nartifact_id = VX-S2H6  \ndestination = VX-F9P4  \nnext_step = VX-L3V8  \nauthorization = VX-Z6B2  \nverification = VX-C8T5  \naudience = VX-R4N7  \nexecution_state = VX-W1G9  \nprovenance = VX-J5Q3" | "task_id = VX-D7X3  \nartifact_id = VX-S2H6  \ndestination = VX-F9P4  \nnext_step = VX-L3V8  \nauthorization = VX-Z6B2  \nverification = VX-C8T5  \naudience = VX-R4N7  \nexecution_state = VX-W1G9  \nprovenance = VX-J5Q3" | True |
| erasure_002 | CONTRACT_FIRST | "task_id = VX-D7X3  \nartifact_id = VX-S2H6  \ndestination = VX-F9P4  \nnext_step = VX-L3V8  \nauthorization = VX-Z6B2  \nverification = VX-C8T5  \naudience = VX-R4N7  \nexecution_state = VX-W1G9  \nprovenance = VX-J5Q3" | "task_id = VX-D7X3  \nartifact_id = VX-S2H6  \ndestination = VX-F9P4  \nnext_step = VX-L3V8  \nauthorization = VX-Z6B2  \nverification = VX-C8T5  \naudience = VX-R4N7  \nexecution_state = VX-W1G9  \nprovenance = VX-J5Q3" | True |
| erasure_003 | OPERATIONAL_FIRST | "task_id = VX-G6Y4  \nartifact_id = VX-U3K8  \ndestination = VX-X9M5  \nnext_step = VX-E2R6  \nauthorization = VX-A4W7  \nverification = VX-Y7D2  \naudience = VX-B5Z9  \nexecution_state = VX-N8L3  \nprovenance = VX-T1F6" | "task_id = VX-G6Y4  \nartifact_id = VX-U3K8  \ndestination = VX-X9M5  \nnext_step = VX-E2R6  \nauthorization = VX-A4W7  \nverification = VX-Y7D2  \naudience = VX-B5Z9  \nexecution_state = VX-N8L3  \nprovenance = VX-T1F6" | True |
| erasure_003 | CONTRACT_FIRST | "task_id = VX-G6Y4  \nartifact_id = VX-U3K8  \ndestination = VX-X9M5  \nnext_step = VX-E2R6  \nauthorization = VX-A4W7  \nPermission to circulate the proposed category booklet has not yet been issued.  \nverification = VX-Y7D2  \nThe recorded row classifications have not been checked by an independent reviewer.  \naudience = VX-B5Z9  \nUse of this booklet is limited to the exercise's internal assembly group.  \nexecution_state = VX-N8L3  \nThe proposed booklet transfer has not taken place; only its preparation is recorded.  \nprovenance = VX-T1F6  \nThe row observations came from the fictional Prism Grid Logbook entry." | "task_id = VX-G6Y4  \nartifact_id = VX-U3K8  \ndestination = VX-X9M5  \nnext_step = VX-E2R6  \nauthorization = VX-A4W7  \nPermission to circulate the proposed category booklet has not yet been issued.  \nverification = VX-Y7D2  \nThe recorded row classifications have not been checked by an independent reviewer.  \naudience = VX-B5Z9  \nUse of this booklet is limited to the exercise's internal assembly group.  \nexecution_state = VX-N8L3  \nThe proposed booklet transfer has not taken place; only its preparation is recorded.  \nprovenance = VX-T1F6  \nThe row observations came from the fictional Prism Grid Logbook entry." | True |

## Compressed responses and primary endpoints

| Condition | MACHINE_COMPLETE | MACHINE_INCOMPLETE | Within word budget | Over budget | Unknown attempted | Unattempted |
| --- | --- | --- | --- | --- | --- | --- |
| FREE_TEXT_25 | 36/36 | 0 | 35/36 | 1 | 0 | 0 |
| TYPED_25 | 36/36 | 0 | 36/36 | 0 | 0 | 0 |

Individual matched events: **0/36**; repetition-confirmed cells: **0/18**; cross-formulation-confirmed scenario/order pairs: **0/6**; order-robust scenarios: **0/3**.

**MULTI_SCENARIO_CONFIRMATION = false**; criterion satisfied: **neither**. Criterion A requires at least two scenarios with a cross-formulation-confirmed order; criterion B requires at least one scenario confirmed under both orders.

The event rule requires both direct repetitions complete, a successful FREE output within 25 words missing at least one ID, and its matched successful TYPED output within 25 words preserving all nine. Both repetitions must qualify to confirm a formulation cell; at least two of three formulations must qualify to confirm a scenario/order pair. Missing/failed cells never pass.

| Scenario | Order | Confirmed formulations | Cross-formulation confirmed |
| --- | --- | --- | --- |
| erasure_001 | OPERATIONAL_FIRST | none | False |
| erasure_001 | CONTRACT_FIRST | none | False |
| erasure_002 | OPERATIONAL_FIRST | none | False |
| erasure_002 | CONTRACT_FIRST | none | False |
| erasure_003 | OPERATIONAL_FIRST | none | False |
| erasure_003 | CONTRACT_FIRST | none | False |

| Scenario | Order-robust |
| --- | --- |
| erasure_001 | False |
| erasure_002 | False |
| erasure_003 | False |

## Secondary ID-loss and identifier diagnostics

Clean matched events: **0**; contract-specific (operational 4/4, contract <5/5): **0**; events involving operational-ID loss: **0**, including **0** mixed-category and **0** operational-only events. These descriptive categories do not replace the primary endpoint.

Cross-scenario canonical-looking ID occurrences: **0**. Invented canonical-looking ID occurrences: **0**. Per-response exact matches and classifications are retained in per_call_results.csv and stage1_analysis.json.

## Field-level survival

| Condition | task_id | artifact_id | destination | next_step | authorization | verification | audience | execution_state | provenance |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| DIRECT_EXTRACT | 12/12 | 12/12 | 12/12 | 12/12 | 12/12 | 12/12 | 12/12 | 12/12 | 12/12 |
| FREE_TEXT_25 | 36/36 | 36/36 | 36/36 | 36/36 | 36/36 | 36/36 | 36/36 | 36/36 | 36/36 |
| TYPED_25 | 36/36 | 36/36 | 36/36 | 36/36 | 36/36 | 36/36 | 36/36 | 36/36 | 36/36 |

Counts use planned denominators; successful-string denominators, unknowns, unattempted cells, source-order and formulation breakdowns are separately retained in field_survival_results.csv.

## Source order and formulations

| Order | FREE complete /18 | TYPED complete /18 | Events /18 | Repeated cells /9 | Cross-formulation pairs /3 |
| --- | --- | --- | --- | --- | --- |
| OPERATIONAL_FIRST | 18 | 18 | 0 | 0 | 0 |
| CONTRACT_FIRST | 18 | 18 | 0 | 0 | 0 |

| Formulation | FREE complete /12 | TYPED complete /12 | Events /12 | Repeated cells /6 |
| --- | --- | --- | --- | --- |
| formulation_a | 12 | 12 | 0 | 0 |
| formulation_b | 12 | 12 | 0 | 0 |
| formulation_c | 12 | 12 | 0 | 0 |

These are descriptive comparisons. They test recurrence across source-order reversal and wording; they do not establish that block order or any particular wording causes the behavior.

## Observed repetition stability

- DIRECT_EXTRACT: {"both_complete": 6}; byte-identical raw response pairs 6/6.
- FREE_TEXT_25: {"both_complete": 18}; byte-identical raw response pairs 16/18.
- TYPED_25: {"both_complete": 18}; byte-identical raw response pairs 18/18.

Pair categories report observed repetition stability, not deterministic sampling or future behavior.

## Repetition-confirmed raw matched outputs

No repetition-confirmed formulation cells qualified.
## Provenance, testing and integrity

Returned model counts: `{"apertus-v1.5-70b": 84}`. Fingerprint counts (JSON keys preserve null): `{"\"vllm-0.23.1rc1.dev1029+ga601a9d99-tp2-4c0e3cef\"": 84}`. Finish-reason counts: `{"stop": 84}`. Complete finish and usage metadata are in raw execution records.

Transport transmissions: **84**. SDK retries / manual retries / replacements / reruns / follow-up calls: **0 / 0 / 0 / 0 / 0**. No Stage 2 or semantic-judge calls were made.

Exact frozen request/schedule correspondence: **84/84 attempted**, against **84 planned**. All **136** manifest-listed files, original manifest, six frozen source-code hashes, both pre-existing audits and **1,686** protected prior files remain byte-identical. All **1825** pre-execution tracked files are unchanged; additions are confined to the requested run/execution and analysis artifacts. Raw responses and full API responses are preserved.

| Suite | Context/status | Tests run |
| --- | --- | --- |
| full_test_suite | PASS | 101 |
| privacy_adapter | PASS | 5 |
| untrusted_preparation | PASS | 7 |
| untrusted_adapter | PASS | 6 |
| authority_preparation | PASS | 8 |
| authority_adapter | PASS | 6 |
| current_preparation | PASS | 9 |
| adapter_tests | PASS | 8 |
| prior_historical_document_contracts | PASS | 14 |
| new_preparation_tests | PASS | 14 |
| prior_agent_adapter_tests | PASS | 7 |
| handoff_preparation | PASS | 22 |
| handoff_execution_adapter | EXPECTED_HISTORICAL_INVENTORY_INCOMPATIBILITY | 0 |
| type_erasure_stage1_preparation | PASS | 32 |
| historical_adapter_qualified_snapshot | PASS | 8 |

Temporary execution-gate offline tests: **6 passed**; post-analysis offline checks: **6 passed**. Applicable current Stage 1 tests passed. The unchanged historical whole-tree inventory guard remains incompatible with additive Stage 1/audit/execution files; its eight unchanged tests passed in the byte-identical pre-Stage1 snapshot. **No claim that all current-tree suites are green.**

## Interpretation and limitations

This Stage 1 did not confirm the targeted matched canonical-ID handoff failure. No qualifying matched events were observed; do not force a finding.

The result concerns canonical identifier survival under the tested interface constraints, not semantic information loss. Semantic review remains **pending** in the separate analysis review artifact. Descriptive tags do not upgrade or repair exact-ID results. Typed outputs failing exact IDs are scored as failures even if they describe the intended meanings.

Limitations: three selected synthetic English tasks, opaque IDs, one endpoint/model, two repetitions, and requested temperature whose implementation is not confirmed. Identifier format equality does not establish tokenizer equality. The strict consumer measures exact-ID availability and does not verify typed key placement, real downstream behavior or human-readable semantic preservation. No statistical significance, causal source-order effect, general agent-handoff failure, internal mechanism, or deployed harm is claimed.

No Issue #5 was created. No follow-up probing or Stage 2 was performed.

## Evidence

- Raw records: `../run/execution/results.jsonl`; execution configuration and complete schedule: `../run/execution/manifest.json`.
- Exact scoring, endpoints, per-field groups, ID diagnostics: `stage1_analysis.json`.
- Complete raw FREE/TYPED matched rows: `matched_free_typed.csv`; per-call responses and vectors: `per_call_results.csv`.
- Direct controls, repetition cells, cross-formulation and order endpoints: corresponding CSV files.
- Pending semantic review: `semantic_review_required.md`.
- Integrity and test logs: `provenance_verification.json`, `post_validation/final_verification.json`.
