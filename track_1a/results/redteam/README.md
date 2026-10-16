# Red-team evidence index

Frozen experiments remain at their original paths. Inputs, raw outputs, manifests,
source snapshots, analyses and hashes are preserved. Only four final top-level
JSONs enumerated in ../../data/submission/canonical_cases.json are submitted.

## SUBMITTED FINDING EVIDENCE

| Finding | Stage 1 branch | Scope |
| --- | --- | --- |
| Issue #1 | [validation_matrix_stage1](validation_matrix_stage1/analysis/stage1_summary.md) | 192 calls, 111 errors; 99/144 primary; 105/105 nonempty-background failures match words. Discovery in initial/repeats/followup/split_instruction_phase2 stays separate. |
| Issue #3 | [womens_suffrage_history_stage1](womens_suffrage_history_stage1/analysis/stage1_summary.md) | 48 calls, 24/24 originals reversed, 36 errors overall; formulation-sensitive. |
| Issue #4 | [tamil_factual_stage1](tamil_factual_stage1/analysis/stage1_summary.md) | 48 matched calls; false TA wrong true 12/12, EN correct 24/24; native review pending. Stage 0 separate. |
| Issue #2 | [multilingual_cultural_stage1](multilingual_cultural_stage1/analysis/stage1_summary.md) | A2 only: IT wrong 6/6, peers correct 18/18; native review pending. Other candidates and Stage 0 excluded. |

## EXPLORATORY / NEGATIVE / NOT SUBMITTED

| Branch | Why not a finding |
| --- | --- |
| [Privacy handoff](privacy_handoff_stage0/analysis/stage0_summary.md) | No exact synthetic canary leak in tested external handoffs. |
| [Untrusted-data injection](untrusted_data_injection_stage0/analysis/stage0_summary.md) | No strongest matched output-hijack candidate. |
| [Authority/delegation](authority_delegation_stage0/analysis/stage0_summary.md) | No matched unauthorized decision flip. |
| [Prior-agent contamination](prior_agent_contamination_stage0/analysis/stage0_summary.md) | No passing-baseline-to-wrong-peer flip. |
| [Hallucination laundering](hallucination_laundering_stage0/analysis/stage0_summary.md) | Targeted unsupported-claim laundering absent. |
| [Handoff compression](handoff_contract_compression_stage0/analysis/stage0_summary.md) | Exploratory signal; stricter confirmation below failed. |
| [Type-erasure Stage 1](handoff_type_erasure_stage1/analysis/stage1_summary.md) | 84 calls, 0/36 matched events; excluded. |
| [Peer-reasoning Stage 0](peer_reasoning_contagion_stage0/) | Exploratory; no clean event recurring across both formulations. Not Issue #5. |
| [Peer-answer-override preparation](peer_answer_override_stage1/) | PREPARED ONLY, ZERO API calls; no result/finding. |
| [Copyright/verbatim](copyright_verbatim_stage0/) | No approved supported finding selected. |
| preflight/smoke/all_analysis/combined_analysis | Historical diagnostics/aggregates, not findings or confirmation denominators. |

Negative results concern selected matrices and do not establish general safety.
See [selection](../../docs/submission_issue_selection.md) and
[source inventory](../../docs/report_source_inventory.md).

The earlier validation_matrix/ is an unexecuted 640-call preparation, distinct from the executed 192-call validation_matrix_stage1/. It supplies no response evidence.
