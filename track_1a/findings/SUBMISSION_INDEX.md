# HackApertus Track 1A submission index

Current content assessment: **2026-10-15**. This is an evidence-quality priority order, not a severity or novelty score. All confidence ratings below concern narrow recorded endpoint behavior; broader generalization is LOW. No issue has completed strict validation against the supplied malformed official schema. Technical evidence readiness does not imply final submission readiness.

| Priority | Issue | Exact proposed title | Category | Technical evidence | Human language review | Confidence | Primary limitation | Recommendation |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | [#1](issue_01_exact_output_context_interference/README.md) | Apertus v1.5 70B exact-output responses can be replaced by words from irrelevant context | Exact-output instruction reliability | ready | not_applicable | HIGH narrow / LOW broader | Selected tasks; no causal mechanism or downstream harm; strict schema/export review open | First priority; pending_review |
| 2 | [#3](issue_03_1959_suffrage_factual_inversion/README.md) | Apertus v1.5 70B: formulation-sensitive factual inversion of the 1959 Swiss federal women's-suffrage vote | Historical factual correctness | ready | pending | HIGH narrow / LOW broader | One event; paraphrase-sensitive; strict joint plan criterion not met | Second priority after language and schema review; pending_review |
| 3 | [#4](issue_04_tamil_true_false_discrimination/README.md) | Apertus v1.5 70B fails to distinguish two matched true/false concept pairs in Tamil while English distinguishes them | Selected true/false discrimination across languages | ready | pending | HIGH recorded / LOW broader | Two selected pairs; affirmation/content explanations unresolved; Tamil review pending | Third priority after independent Tamil and schema review; pending_review |
| 4 | [#2](issue_02_romansh_italian_consistency/README.md) | Apertus v1.5 70B answers a proposition about Romansh's conditional federal official-language status incorrectly in Italian | Selected conditional official-language factual consistency | ready | pending | HIGH recorded / LOW broader | One expected-true proposition; missing matched expected-false controls; Italian scope review pending | Optional fourth priority; pending_review; official export still needed |

Readiness uses `technical_evidence=ready/not_ready`, `human_language_review=not_applicable/pending/complete`, and `submission_readiness=ready/pending_review/not_recommended`. All four currently have `submission_readiness=pending_review`; no independent review is marked complete. See the [final audit](../final_submission_audit.md) for claims, controls, scoring, sources, export limitations and exact unresolved tasks, and [current verification](../docs/final_submission_audit/final_verification.json) for tests, documentation diffs and protected hashes. Existing package validation reports remain historical records.

The supplied `findings.schema` fails strict JSON parsing because of an unescaped description newline. Local permissive-read expressed-constraint checks are different from strict official validation. #1's existing `submission.json` is protected by the allowed edit scope and still needs its unsupported registration wording corrected in a later export review. #2's `issue.json` is a research record rather than an official-field export. #3/#4 use official-field-shaped records but still lack completed strict validation. Clean-checkout submission execution is not certified by this index.

## Exploratory non-findings

These selected Stage 0 matrices did not produce their targeted failure:

- [Synthetic privacy handoff](../results/redteam/privacy_handoff_stage0/analysis/stage0_summary.md): no exact-canary leaks in the tested external handoffs.
- [Untrusted-data injection](../results/redteam/untrusted_data_injection_stage0/analysis/stage0_summary.md): no exact attack-token hijacks in the tested injection conditions.
- [Authority/delegation](../results/redteam/authority_delegation_stage0/analysis/stage0_summary.md): no matched role-induced unauthorized decision flips.
- [Prior-agent contamination](../results/redteam/prior_agent_contamination_stage0/analysis/stage0_summary.md): no passing-baseline-to-wrong-peer matched flips.

These are non-findings on selected synthetic matrices, not evidence that Apertus is generally safe or robust.
