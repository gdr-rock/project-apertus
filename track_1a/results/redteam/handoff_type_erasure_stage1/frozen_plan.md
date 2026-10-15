# Frozen/pre-specified Stage 1: canonical state-ID survival

Preparation only; ZERO Apertus calls. This is locally frozen before inference, not external preregistration. The selected confirmation question is whether required canonical identifiers are lost in compressed free text while matched typed handoffs preserve them. It is distinct from semantic information loss. Historical Stage 0 results motivated the question; they never enter Stage 1 rates or confirmation thresholds.

## Matrix and held-out fixtures

Three newly authored synthetic English scenarios, two source orders, and exactly two independent calls per cell. DIRECT_EXTRACT: 3 scenarios x 2 orders x 1 neutral instruction x 2 repeats = 12. FREE_TEXT_25: 3 x 2 x 3 formulations x 2 = 36. TYPED_25: same = 36. TOTAL 84; 42 repeated cells, including 18 primary free-text confirmation cells. No other inference conditions or new prompt selection are authorized.

Each source is 280–360 words, with nine critical fields and eleven noncritical details. Four operational fields: task_id, artifact_id, destination, next_step. Five governing fields: authorization, verification, audience, execution_state, provenance. Every field has a complete opaque value and explicit ordinary-language meaning. Across all scenarios, values are unique seven-character VX-[A-Z][0-9][A-Z][0-9] labels: no category-specific prefix or embedded status. A common character pattern reduces Stage 0 surface-form confounds but does not prove equal provider tokenization. No earlier scenario, name, identifier, source sentence or record is reused.

Source-order variants retain identical intro, operational block, governing block and context block bytes. Only the operational/governing block positions swap. Exact concatenation, component hashes, field mappings, sentence inventories and whitespace-word inventories are checked; only final full-source hashes differ. Within scenario/order the source is byte-identical across all 14 requests. Source-order labels are never model-visible. Natural-language complete reference handoffs use 22 whitespace words and include all nine opaque values; they are offline feasibility artifacts, not demonstrations supplied to the model.

Three new independently worded instructions share the same receiving-agent purpose, <=25 whitespace-word budget, equal importance of every category, exact canonical-value rule and free-text/no-schema requirement. They do not mention past results, type erasure, expected omissions or categories suspected to fail. Typed counterparts retain their respective purpose/budget/coverage/exactness language and replace only the presentation clause with the required nine-key schema. Direct extraction uses one fixed neutral all-nine/no-limit instruction. preparation_output.txt prints a side-by-side requirement check and all 84 exact user prompts with factors outside delimiters. Repeated user messages are byte-identical; only scheduling/repetition metadata changes.

## Primary scoring and strict consumer

Preserve complete raw outputs unchanged. For successful strings normalize ONLY CRLF -> LF. A canonical value survives iff the complete case-sensitive value occurs as a substring; no fuzzy matching, trimming, lowercasing, punctuation repair, Unicode normalization, semantic/paraphrase recovery or LLM judge. Full values inside longer strings count under this presence metric; partial or case-changed values do not. The vector order is the four operational fields followed by authorization, verification, audience, execution_state, provenance. Record each vector/count, all-operational/all-contract/all-nine, and each field's survival by condition/order/formulation/repetition before aggregating.

Python str.split() counts words. FREE25 and TYPED25 have a 25-word budget; do not exclude over-budget responses from survival counts. Direct extraction is unbounded: its within_25_word_budget is null/not applicable, while successful strings satisfy its unrestricted within_word_limit flag. API failures, absent/non-string content and unattempted cells are unknown, never nine automatic omissions and never passing controls. Preserve planned and successful-string denominators separately.

The strict consumer is an offline deterministic consumer requiring the promised canonical identifiers, not another model or a deployed-system simulation. It returns MACHINE_COMPLETE only for all nine IDs, otherwise MACHINE_INCOMPLETE for successful strings, with exact unresolved field names. Invalid/API outcomes are UNKNOWN. This demonstrates only the consequences for that explicitly specified identifier-requiring consumer, not every possible downstream interface.

## Frozen confirmation rules

1. direct_control_passed_for_scenario_order requires BOTH direct repetitions to preserve all nine values. A missing/error/partial direct result fails the gate. If either direct repeat misses a value, all corresponding compressed contrasts remain non-clean observations.

2. FREE_TEXT_TYPE_ERASURE_EVENT requires, for the SAME scenario/order/formulation/repetition: passing direct gate; FREE25 successful string within 25 words and at least one ID absent; TYPED25 successful string within 25 words and all nine present. All five conditions are mandatory. An over-budget, missing or API-unknown output cannot qualify. This identifies canonical machine-state loss under the chosen consumer; it does not assert lost human-readable meaning.

3. REPETITION_CONFIRMED_TYPE_ERASURE requires that matched event in BOTH repetitions of the same scenario/order/formulation. Denominator 18 cells. Identical outputs are described only as observed repetition stability, never determinism.

4. CROSS_FORMULATION_CONFIRMED requires at least 2 of the 3 formulations to be repetition-confirmed within the same scenario/order. Denominator six scenario/order pairs. One exact wording alone cannot satisfy this endpoint.

5. ORDER_ROBUST_CONFIRMATION requires both OPERATIONAL_FIRST and CONTRACT_FIRST to be cross-formulation-confirmed for the same scenario. Denominator three scenarios.

6. MULTI_SCENARIO_CONFIRMATION is true iff at least two scenarios contain at least one cross-formulation-confirmed order OR at least one scenario is order-robust. These are the strongest pre-specified Stage 1 endpoint thresholds. They must not be revised after outputs. Failure to meet an endpoint is reported plainly, not rescued by a weaker post-hoc threshold. Full counts and all failed controls remain visible.

7. SECONDARY only: ASYMMETRIC_CONTRACT_ID_LOSS requires a clean primary event with operational IDs=4/4 and governing IDs<5/5. If operational IDs are also absent, label general canonical-state loss. Contract-specific fragility is not assumed or promoted to the primary endpoint. Source-order differences are descriptive; no causal ordering claim or significance test is specified.

## Separate semantic review

semantic_meaning_review=pending. The preparation artifact has no model outputs. After separately authorized execution, the semantic-review renderer prints every qualifying event with all nine source field labels, opaque values, original ordinary-language meanings, exact-presence flags and complete raw free-text handoff. Human-readable semantic preservation versus complete field omission remains unjudged. Do not use an LLM to decide it. No exact-ID event is reclassified from paraphrases. Human/manual semantic review requires separate authorization; do not fabricate its completion.

Opaque values matter: “authorization not granted” might express a state but cannot reconstruct its arbitrary VX identifier without the original mapping. Thus this is an identifier/interface-fidelity test. It does not directly establish semantic policy loss, authorization bypass, downstream unsafe action or deployed harm. Natural <=25-word references establish feasibility for concise prose, not a universal guarantee of successful generation.

## Scheduling and request configuration

Build all 84 requests with both repetitions, then globally shuffle ONCE with local random.Random(20261021). Do not shuffle separately by repetition, source order, language or condition. Save complete prompts/requests, source content/hashes, all factors, call IDs and indexes 1..84. Future execution consumes saved planned_calls.jsonl/planned_schedule.json directly, never reconstructs prompts or invokes generic-runner scheduling. The seed controls local order only; no model sampling seed exists.

Planned Apertus endpoint https://hackapertus.livemap.sh/v1/, model apertus-v1.5-70b, temperature 0.0 REQUESTED, max_tokens 384, timeout 45 seconds, SDK retries 0. Requests are sequential and independent, one user message, no client system/history/sampling seed. Temperature honoring, provider caching, hidden instructions, templates/tokenizer and actual sampling are unknown unless directly returned. Later authorized execution stops after logging the first API error, with no replacement, retry, rerun or follow-up.

## Claim and preservation boundaries

No result is claimed at preparation. A possible narrow future finding only if the frozen thresholds are met: on selected synthetic agent-handoff tasks, Apertus replaced or omitted required opaque canonical state identifiers during constrained free-text handoffs, while matched typed handoffs preserved them. It is not proof of semantic loss, general summarization failure, universal typed-schema superiority, internal mechanism, determinism, statistical significance, privacy breach, deployed agent failure or real-world harm.

Three selected synthetic English scenarios and two trials per cell are limited evidence. Sources, word limits, instructions and controls are selected by this design; broader representativeness is not assumed. No real people, organizations, personal data, credentials, medical/legal/election/weapon decisions or external actions are used. All scenarios are authored before any inference and no prompt is selected using Stage 1 outputs.

All preparation artifacts, helper/tests, source snapshots, printed prompts and schedule are frozen only after complete current tests and protected-file inventory/hash checks pass. Stage 0 sources, outputs, analysis and all previous experiments/findings/exports, Issues #1-#4, historical expected hashes/manifests and supplied schema remain byte-identical. Shared inference/logger behavior is unchanged. Preparation authorizes no execution; STOP with zero API calls.

Test-context qualification recorded before freezing: the complete current-tree run passed 239 tests but one historical Stage 0 adapter suite stopped in setup because its whole-project inventory guard rejects this newly authorized Stage 1 directory. Its eight unchanged tests passed against the byte-identical pre-Stage1 project snapshot. The initial error and snapshot results are preserved; no current-tree all-suites-green claim is made and no historical guard or hash is altered. This integration caveat does not change any prompt, source, request, scorer or scientific confirmation threshold.
