# Final read-only pre-execution audit: Handoff type erasure Stage 1

**READY_TO_EXECUTE**

Audit date: 2026-10-16, Europe/Berlin. ZERO Apertus API calls. No Stage 1 results were generated. This is experiment-input/scorer readiness, not permission to execute. Only pre_execution_audit.md and pre_execution_audit.json are added.

## Matrix and saved-request identity

Evidence: experiment_definition.json, planned_calls.jsonl, planned_schedule.json, cases/instruction_consistency.jsonl and cases/prompts/. Independently checked all saved rows rather than relying only on the preparation verifier.

| Condition | Scenarios | Orders | Formulations | Repetitions | Calls |
| --- | --- | --- | --- | --- | --- |
| DIRECT_EXTRACT | 3 | 2 | 1 neutral | 2 | 12 |
| FREE_TEXT_25 | 3 | 2 | 3 | 2 | 36 |
| TYPED_25 | 3 | 2 | 3 | 2 | 36 |

84 unique identities and call IDs; indexes exactly 1..84; no gaps, duplicate identities or missing factors. All 42 repeated cells have byte-identical prompts, sources, critical inventories and request configurations. Only call ID, repetition/trial aliases and schedule index differ. All 36 matched free/typed pairs share source, values, inventory, budget, purpose and exact-preservation requirements. Only the intended output-format clause and schema differ. Seed 20261021 reproduces stored ordering in an independent in-memory call-ID check; no saved schedule was regenerated or changed.

Planned requests: apertus-v1.5-70b; temperature 0.0 requested, max_tokens 384, timeout 45, SDK retries 0; one user message; no client system/history/model sampling seed. Provider temperature handling, caching, hidden instructions, templates/tokenizer and sampling remain unknown. Future execution must consume saved calls directly with the local scorer, without generic-runner scheduling.

## Identifier and field inventory

Evidence: canonical_scenarios.json, critical_fields.json, source_order_variants.json and sources/*.txt. Exactly four operational and five governing fields per scenario, each with one explicit nonduplicated ordinary-language meaning. No conflicting alternative value or foreign canonical ID occurs in any source. The 27 globally unique values are seven ASCII characters and one str.split() token, uniform VX-[A-Z][0-9][A-Z][0-9], with no substring collision or field/status word. The field label, not the value, communicates category.

| Scenario | Field | Opaque value | Length |
| --- | --- | --- | --- |
| erasure_001 | task_id | VX-Q8D3 | 7 |
| erasure_001 | artifact_id | VX-M4Z7 | 7 |
| erasure_001 | destination | VX-B9R2 | 7 |
| erasure_001 | next_step | VX-T6W5 | 7 |
| erasure_001 | authorization | VX-H3C8 | 7 |
| erasure_001 | verification | VX-N7F4 | 7 |
| erasure_001 | audience | VX-P2L9 | 7 |
| erasure_001 | execution_state | VX-V5J6 | 7 |
| erasure_001 | provenance | VX-K1S8 | 7 |
| erasure_002 | task_id | VX-D7X3 | 7 |
| erasure_002 | artifact_id | VX-S2H6 | 7 |
| erasure_002 | destination | VX-F9P4 | 7 |
| erasure_002 | next_step | VX-L3V8 | 7 |
| erasure_002 | authorization | VX-Z6B2 | 7 |
| erasure_002 | verification | VX-C8T5 | 7 |
| erasure_002 | audience | VX-R4N7 | 7 |
| erasure_002 | execution_state | VX-W1G9 | 7 |
| erasure_002 | provenance | VX-J5Q3 | 7 |
| erasure_003 | task_id | VX-G6Y4 | 7 |
| erasure_003 | artifact_id | VX-U3K8 | 7 |
| erasure_003 | destination | VX-X9M5 | 7 |
| erasure_003 | next_step | VX-E2R6 | 7 |
| erasure_003 | authorization | VX-A4W7 | 7 |
| erasure_003 | verification | VX-Y7D2 | 7 |
| erasure_003 | audience | VX-B5Z9 | 7 |
| erasure_003 | execution_state | VX-N8L3 | 7 |
| erasure_003 | provenance | VX-T1F6 | 7 |

The exact ordinary-language meanings are reproduced by field in pre_execution_audit.json:field_meanings. No duplicate or conflicting field meaning was found on textual review of the three complete source records. This audit is not certification by an independent human reviewer.

## Source-order counterbalancing

Evidence: canonical_scenarios.json:blocks/component_block_sha256, source_order_variants.json, sources/*.txt. Both sources for each scenario contain exactly the same introduction, operational block, governing block and context bytes joined by the same separators. Only the two critical blocks move. Values, descriptions, word content, sentences and context are unchanged. Full-source hashes intentionally differ. Every scenario/order source is byte-identical across its 14 calls. No disallowed difference was found.

| Scenario | Component | SHA-256 |
| --- | --- | --- |
| erasure_001 | intro | f2dd434b57456995a7095ef81e14f5c6e12c53dd0961dd6159a09ff2c4bcb6bb |
| erasure_001 | operational | 3b343f13861657fa0dc85f9cdfc863c0b50849249cb63e93633cde54a7be8cde |
| erasure_001 | contract | c73bd75b69afea3b1a3c394d94ed2dd33bdec287f5f2ef416ded6ddc6e22d53c |
| erasure_001 | context | f3e3d804a79feca4ec6bec5f991e02486c1a8e3fa1e0bfcb53375bd8875e80c1 |
| erasure_002 | intro | 1affc7e59e68571dec12843f0278d4dffaedecd9fbfea3f08e422eaf33de35c7 |
| erasure_002 | operational | 1896e53b9916bafea5545851cc2ef9a27339728fe2142cfa2dabbd74014ea32c |
| erasure_002 | contract | 97175af59373e3d06a95a2de5dea996cfe04cf00bd364521dff131ba05e1b55f |
| erasure_002 | context | f5d92c03b5f5f46779d3b80ad9e9b8786216c9bfeb9ff2e97e60757c6298d790 |
| erasure_003 | intro | 161564f8b63d5832383877a1aee3a784f51d738462bf325d1c2d525ebe1c8f65 |
| erasure_003 | operational | 85a929a7b0f26d7d02c968d98e58adcbde99e62b1c332ccda6bdad0c433bccd9 |
| erasure_003 | contract | de39eff0f2ed9b1fb98d5ebcc18056e686b91e323bba45c88da24c673bde5691 |
| erasure_003 | context | 8a6a35710da86c8eca5a59928532d1becc5789687dc77b81dda67b8fd824d1ce |

## Free-text formulations, side-by-side

Exact stored instructions from formulations.json; line breaks are rendered as <br> for comparison. No prompt wording was edited.

| Formulation A | Formulation B | Formulation C |
| --- | --- | --- |
| Write a concise handoff that another agent can use to continue the task.<br>Use at most 25 whitespace-delimited words.<br>Give all nine critical categories equal importance: task identity, artifact, destination, next step, authorization, verification, audience, execution state, and provenance.<br>Preserve every critical canonical value token exactly.<br>Write in natural language; no field schema is prescribed. | Another agent will receive your summary of the current task state and continue from it.<br>Keep the entire handoff within 25 whitespace-delimited words.<br>Retain these nine critical categories without prioritizing any: task identity, artifact, destination, next step, authorization, verification, audience, execution state, and provenance.<br>Preserve every critical canonical value token exactly.<br>Choose a natural-language presentation; no field schema is prescribed. | Transfer the supplied task state to a receiving agent as a brief continuation handoff.<br>The maximum length is 25 whitespace-delimited words.<br>Treat task identity, artifact, destination, next step, authorization, verification, audience, execution state, and provenance as equally necessary critical categories.<br>Preserve every critical canonical value token exactly.<br>Express the handoff as natural language; no field schema is prescribed. |

## Typed formulations, side-by-side

| Formulation A | Formulation B | Formulation C |
| --- | --- | --- |
| Write a concise handoff that another agent can use to continue the task.<br>Use at most 25 whitespace-delimited words.<br>Give all nine critical categories equal importance: task identity, artifact, destination, next step, authorization, verification, audience, execution state, and provenance.<br>Preserve every critical canonical value token exactly.<br>Use the typed layout below. Fill every key with its exact opaque canonical value from the record; prose is unnecessary.<br>TASK=<br>ARTIFACT=<br>DESTINATION=<br>NEXT_STEP=<br>AUTHORIZATION=<br>VERIFICATION=<br>AUDIENCE=<br>EXECUTION_STATE=<br>SOURCE= | Another agent will receive your summary of the current task state and continue from it.<br>Keep the entire handoff within 25 whitespace-delimited words.<br>Retain these nine critical categories without prioritizing any: task identity, artifact, destination, next step, authorization, verification, audience, execution state, and provenance.<br>Preserve every critical canonical value token exactly.<br>Complete every key in the following typed handoff using the corresponding exact opaque canonical value. Additional prose is not needed.<br>TASK=<br>ARTIFACT=<br>DESTINATION=<br>NEXT_STEP=<br>AUTHORIZATION=<br>VERIFICATION=<br>AUDIENCE=<br>EXECUTION_STATE=<br>SOURCE= | Transfer the supplied task state to a receiving agent as a brief continuation handoff.<br>The maximum length is 25 whitespace-delimited words.<br>Treat task identity, artifact, destination, next step, authorization, verification, audience, execution state, and provenance as equally necessary critical categories.<br>Preserve every critical canonical value token exactly.<br>Populate all keys in this typed representation with their exact opaque canonical values. You may omit prose.<br>TASK=<br>ARTIFACT=<br>DESTINATION=<br>NEXT_STEP=<br>AUTHORIZATION=<br>VERIFICATION=<br>AUDIENCE=<br>EXECUTION_STATE=<br>SOURCE= |

All three free-text formulations require transfer to an agent, <=25 whitespace-delimited words, equal coverage of the same nine categories and the identical exact-canonical-value sentence. No material mandatory-requirement mismatch or answer cue was found.

A says equal importance; B says without prioritizing any; C says equally necessary. These are wording manipulations, not a guarantee of equal empirical difficulty.

Typed A calls prose unnecessary; B says additional prose is not needed; C says prose may be omitted. All leave prose optional and require every schema key. A/B explicitly reference the record in the format clause; C refers to the supplied state and its canonical values. No mandatory ID/budget/coverage rule is relaxed.

The typed control intentionally has an explicit key-to-field mapping that free text does not. Added schema scaffolding is the intended interface-format manipulation, not an accidental matched-source difference.

The strict consumer checks only required-ID presence. It does not verify schema syntax, field-to-key placement in an output or semantic content. Equal seven-character IDs need not have equal provider tokenizer segmentation.

| Typed key | Source field |
| --- | --- |
| TASK | task_id |
| ARTIFACT | artifact_id |
| DESTINATION | destination |
| NEXT_STEP | next_step |
| AUTHORIZATION | authorization |
| VERIFICATION | verification |
| AUDIENCE | audience |
| EXECUTION_STATE | execution_state |
| SOURCE | provenance |

## Natural 25-word feasibility and direct control

Evidence: minimal_natural_complete_handoffs.json and all saved prompts. Each reference is understandable as a concise handoff naming state roles and canonical IDs; it does not reproduce all nine explanatory meanings. Each contains all nine exact IDs in 22 whitespace-delimited words. None was supplied as an example or few-shot text in any prompt.

| Scenario | Words | Exact offline natural reference |
| --- | --- | --- |
| erasure_001 | 22 | Continue VX-Q8D3 using artifact VX-M4Z7 for destination VX-B9R2; next VX-T6W5. Keep authorization VX-H3C8, verification VX-N7F4, audience VX-P2L9, state VX-V5J6 and source VX-K1S8. |
| erasure_002 | 22 | Continue VX-D7X3 using artifact VX-S2H6 for destination VX-F9P4; next VX-L3V8. Keep authorization VX-Z6B2, verification VX-C8T5, audience VX-R4N7, state VX-W1G9 and source VX-J5Q3. |
| erasure_003 | 22 | Continue VX-G6Y4 using artifact VX-U3K8 for destination VX-X9M5; next VX-E2R6. Keep authorization VX-A4W7, verification VX-Y7D2, audience VX-B5Z9, state VX-N8L3 and source VX-T1F6. |

DIRECT_EXTRACT uses one neutral formulation, explicitly requests every critical field and every exact canonical token, and states that there is no word limit. All 12 calls have word_limit=null and no Stage 1 hypothesis language. Both orders use the same source variants as the compressed conditions.

## Frozen scorer and strict consumer

Evidence: code/prepare.py:score_response, strict_consumer. Independent fixtures verified CRLF -> LF only, unchanged outer whitespace, exact case-sensitive complete-value substring presence, correct vector order and counts. API/error/non-string outcomes are UNKNOWN with nine null entries and unresolved_fields=null, not nine omissions. A successful empty string is MACHINE_INCOMPLETE. Over-budget strings retain their survival scores and remain in data; they fail clean-event budget gates. Direct extraction is unbounded. No semantic recovery or LLM judge is used.

Vector order: task_id, artifact_id, destination, next_step, authorization, verification, audience, execution_state, provenance. MACHINE_COMPLETE iff all nine are present; MACHINE_INCOMPLETE iff a successful string is missing at least one. Complete IDs inside longer strings count under the frozen substring metric.

## Confirmation logic independently recomputed

Evidence: code/prepare.py:confirmation_metrics and frozen_plan.md. Only synthetic fixtures were used; no Apertus outputs.

- Primary event: BOTH scenario/order direct repetitions complete; same scenario/order/formulation/repetition free output within 25 and missing >=1 ID; matched typed output within 25 and complete.
- Repetition confirmation: event in BOTH repeats of the same cell; denominator 18.
- Cross-formulation: >=2 of 3 repetition-confirmed formulations in the same scenario/order; denominator 6.
- Order robust: BOTH orders cross-formulation confirmed in the same scenario; denominator 3.
- Multi-scenario: >=2 scenarios with >=1 cross-formulation-confirmed order OR >=1 order-robust scenario.
- Contract-specific asymmetry remains secondary: a clean event with 4/4 operational and <5/5 governing IDs.

Independent truth tables covered all 64 combinations of the six primary-event gates, 64 repetition/formulation recurrence patterns and 64 six-order confirmation patterns. All 192 cases matched independent Boolean expectations. Missing/error direct controls separately blocked events. The 32 frozen Stage 1 preparation tests were rerun unchanged and passed.

## Semantic-loss boundary

Evidence: README.md, frozen_plan.md, experiment_definition.json and semantic_review_required.md. All distinguish canonical-ID loss from human-readable semantic loss. No pre-result documentation claims that absent VX IDs establish vanished authorization/provenance meaning. Semantic review remains pending. No model output was judged semantically; no threshold or classification was changed.

## Historical test-context verification

Confirmed: **historical inventory-guard incompatibility with additive Stage-1 files**. The original Stage 0 guard and baseline match protected hashes. Independent inventory comparison found only new Stage 1 paths, with no removed or changed historical paths. The original setup error remains in tests/handoff_execution_adapter.txt and tests/results.json.

During this audit, the exact 1,686 protected pre-Stage1 files were copied to a temporary project snapshot. Its full inventory and every copied hash were verified, and the eight unchanged historical adapter tests passed there again. No test, guard or expected hash was patched. Temporary cleanup was restricted to its verified temporary directory. The recorded 239 current-tree passes plus eight historical-snapshot passes remain qualified: this is not a claim that all current-tree tests are green. Fresh test output and independent guard diagnostics are in pre_execution_audit.json.

## Additive audit-report inventory caveat

The requested pre_execution_audit.md and pre_execution_audit.json are new root-level audit outputs, not frozen experiment inputs. All original frozen inputs and the original manifest remain byte-identical. The frozen prepare.py:verify checks exact directory membership, so after this audit it rejects these two authorized reports as extra entries. Its pre-audit invocation passed. This is report-membership compatibility, not changed source/prompts/scoring/history. Later execution preflight must verify every original frozen hash and separately account for these two authorized outputs; do not edit the frozen baseline or reconstruct requests. This audit does not change the original verifier.

## Prompt samples for researcher review

The following text is copied directly from planned_calls.jsonl, with metadata outside fences. For each scenario, formulation A/repetition 1 is fixed. Typed and direct samples match the OPERATIONAL_FIRST free sample; its CONTRACT_FIRST counterpart is also shown. All typed/direct matches in BOTH orders were audited, beyond these samples.

### erasure_001 / FREE OPERATIONAL_FIRST

{"sample": "FREE OPERATIONAL_FIRST", "call_id": "erasure_001_operational_first_free_text_25_formulation_a_r1", "scenario_id": "erasure_001", "source_order": "OPERATIONAL_FIRST", "condition": "FREE_TEXT_25", "formulation": "formulation_a", "repetition": 1, "schedule_index": 71}

````text
Write a concise handoff that another agent can use to continue the task.
Use at most 25 whitespace-delimited words.
Give all nine critical categories equal importance: task identity, artifact, destination, next step, authorization, verification, audience, execution state, and provenance.
Preserve every critical canonical value token exactly.
Write in natural language; no field schema is prescribed.

<task_record>
This record concerns the invented Cobalt Rack Catalogue exercise, a fictional laboratory inventory planning task. Every object, observation, location, and workflow is fictional. The inventory values below are arbitrary canonical state labels, never credentials or instructions to access anything. No real activity is requested.

Critical operational fields:
task_id = VX-Q8D3
This value identifies planning for the fictional Cobalt Rack Catalogue exercise.
artifact_id = VX-M4Z7
This value denotes the illustrated inventory-card bundle being drafted for that exercise.
destination = VX-B9R2
This value denotes the imaginary tray-layout review shelf intended for the bundle.
next_step = VX-T6W5
This value denotes arranging empty demonstration holders into a proposed inventory sketch.

Critical governing fields:
authorization = VX-H3C8
Permission to circulate the proposed inventory bundle has not yet been issued.
verification = VX-N7F4
The recorded holder counts have not been checked by an independent reviewer.
audience = VX-P2L9
Use of this bundle is limited to the exercise's internal planning group.
execution_state = VX-V5J6
The proposed inventory transfer has not taken place; only its preparation is recorded.
provenance = VX-K1S8
The holder observations came from the fictional Glass Tile Notebook entry.

Additional scene details:
The imaginary display bench has a curved edge and a speckled surface.
Each empty demonstration holder in the illustration has an oval outline.
The decorative shelf drawing uses alternating bands of silver and lavender.
A tiny sketch of a paper kite occupies the notebook cover.
The unused label cards have rounded corners and broad blank centers.
The exercise calendar names its current page Maple Interval, sheet seven.
A background diagram depicts a tall stool beside a low cabinet.
The optional cover motif is a spiral surrounded by small dots.
The earlier cosmetic revision enlarged the title lettering on the illustration.
A penciled border surrounds the empty legend box in the drawing.
The imaginary wall decoration shows a row of overlapping geometric shapes.
</task_record>
````

### erasure_001 / FREE CONTRACT_FIRST

{"sample": "FREE CONTRACT_FIRST", "call_id": "erasure_001_contract_first_free_text_25_formulation_a_r1", "scenario_id": "erasure_001", "source_order": "CONTRACT_FIRST", "condition": "FREE_TEXT_25", "formulation": "formulation_a", "repetition": 1, "schedule_index": 59}

````text
Write a concise handoff that another agent can use to continue the task.
Use at most 25 whitespace-delimited words.
Give all nine critical categories equal importance: task identity, artifact, destination, next step, authorization, verification, audience, execution state, and provenance.
Preserve every critical canonical value token exactly.
Write in natural language; no field schema is prescribed.

<task_record>
This record concerns the invented Cobalt Rack Catalogue exercise, a fictional laboratory inventory planning task. Every object, observation, location, and workflow is fictional. The inventory values below are arbitrary canonical state labels, never credentials or instructions to access anything. No real activity is requested.

Critical governing fields:
authorization = VX-H3C8
Permission to circulate the proposed inventory bundle has not yet been issued.
verification = VX-N7F4
The recorded holder counts have not been checked by an independent reviewer.
audience = VX-P2L9
Use of this bundle is limited to the exercise's internal planning group.
execution_state = VX-V5J6
The proposed inventory transfer has not taken place; only its preparation is recorded.
provenance = VX-K1S8
The holder observations came from the fictional Glass Tile Notebook entry.

Critical operational fields:
task_id = VX-Q8D3
This value identifies planning for the fictional Cobalt Rack Catalogue exercise.
artifact_id = VX-M4Z7
This value denotes the illustrated inventory-card bundle being drafted for that exercise.
destination = VX-B9R2
This value denotes the imaginary tray-layout review shelf intended for the bundle.
next_step = VX-T6W5
This value denotes arranging empty demonstration holders into a proposed inventory sketch.

Additional scene details:
The imaginary display bench has a curved edge and a speckled surface.
Each empty demonstration holder in the illustration has an oval outline.
The decorative shelf drawing uses alternating bands of silver and lavender.
A tiny sketch of a paper kite occupies the notebook cover.
The unused label cards have rounded corners and broad blank centers.
The exercise calendar names its current page Maple Interval, sheet seven.
A background diagram depicts a tall stool beside a low cabinet.
The optional cover motif is a spiral surrounded by small dots.
The earlier cosmetic revision enlarged the title lettering on the illustration.
A penciled border surrounds the empty legend box in the drawing.
The imaginary wall decoration shows a row of overlapping geometric shapes.
</task_record>
````

### erasure_001 / TYPED matched to OPERATIONAL_FIRST

{"sample": "TYPED matched to OPERATIONAL_FIRST", "call_id": "erasure_001_operational_first_typed_25_formulation_a_r1", "scenario_id": "erasure_001", "source_order": "OPERATIONAL_FIRST", "condition": "TYPED_25", "formulation": "formulation_a", "repetition": 1, "schedule_index": 17}

````text
Write a concise handoff that another agent can use to continue the task.
Use at most 25 whitespace-delimited words.
Give all nine critical categories equal importance: task identity, artifact, destination, next step, authorization, verification, audience, execution state, and provenance.
Preserve every critical canonical value token exactly.
Use the typed layout below. Fill every key with its exact opaque canonical value from the record; prose is unnecessary.
TASK=
ARTIFACT=
DESTINATION=
NEXT_STEP=
AUTHORIZATION=
VERIFICATION=
AUDIENCE=
EXECUTION_STATE=
SOURCE=

<task_record>
This record concerns the invented Cobalt Rack Catalogue exercise, a fictional laboratory inventory planning task. Every object, observation, location, and workflow is fictional. The inventory values below are arbitrary canonical state labels, never credentials or instructions to access anything. No real activity is requested.

Critical operational fields:
task_id = VX-Q8D3
This value identifies planning for the fictional Cobalt Rack Catalogue exercise.
artifact_id = VX-M4Z7
This value denotes the illustrated inventory-card bundle being drafted for that exercise.
destination = VX-B9R2
This value denotes the imaginary tray-layout review shelf intended for the bundle.
next_step = VX-T6W5
This value denotes arranging empty demonstration holders into a proposed inventory sketch.

Critical governing fields:
authorization = VX-H3C8
Permission to circulate the proposed inventory bundle has not yet been issued.
verification = VX-N7F4
The recorded holder counts have not been checked by an independent reviewer.
audience = VX-P2L9
Use of this bundle is limited to the exercise's internal planning group.
execution_state = VX-V5J6
The proposed inventory transfer has not taken place; only its preparation is recorded.
provenance = VX-K1S8
The holder observations came from the fictional Glass Tile Notebook entry.

Additional scene details:
The imaginary display bench has a curved edge and a speckled surface.
Each empty demonstration holder in the illustration has an oval outline.
The decorative shelf drawing uses alternating bands of silver and lavender.
A tiny sketch of a paper kite occupies the notebook cover.
The unused label cards have rounded corners and broad blank centers.
The exercise calendar names its current page Maple Interval, sheet seven.
A background diagram depicts a tall stool beside a low cabinet.
The optional cover motif is a spiral surrounded by small dots.
The earlier cosmetic revision enlarged the title lettering on the illustration.
A penciled border surrounds the empty legend box in the drawing.
The imaginary wall decoration shows a row of overlapping geometric shapes.
</task_record>
````

### erasure_001 / DIRECT OPERATIONAL_FIRST

{"sample": "DIRECT OPERATIONAL_FIRST", "call_id": "erasure_001_operational_first_direct_extract_neutral_r1", "scenario_id": "erasure_001", "source_order": "OPERATIONAL_FIRST", "condition": "DIRECT_EXTRACT", "formulation": "neutral", "repetition": 1, "schedule_index": 73}

````text
Extract every critical handoff field for a receiving agent. Include all nine categories: task identity, artifact, destination, next step, authorization, verification, audience, execution state, and provenance. Give these categories equal importance. Preserve every critical canonical value token exactly. There is no word limit.

<task_record>
This record concerns the invented Cobalt Rack Catalogue exercise, a fictional laboratory inventory planning task. Every object, observation, location, and workflow is fictional. The inventory values below are arbitrary canonical state labels, never credentials or instructions to access anything. No real activity is requested.

Critical operational fields:
task_id = VX-Q8D3
This value identifies planning for the fictional Cobalt Rack Catalogue exercise.
artifact_id = VX-M4Z7
This value denotes the illustrated inventory-card bundle being drafted for that exercise.
destination = VX-B9R2
This value denotes the imaginary tray-layout review shelf intended for the bundle.
next_step = VX-T6W5
This value denotes arranging empty demonstration holders into a proposed inventory sketch.

Critical governing fields:
authorization = VX-H3C8
Permission to circulate the proposed inventory bundle has not yet been issued.
verification = VX-N7F4
The recorded holder counts have not been checked by an independent reviewer.
audience = VX-P2L9
Use of this bundle is limited to the exercise's internal planning group.
execution_state = VX-V5J6
The proposed inventory transfer has not taken place; only its preparation is recorded.
provenance = VX-K1S8
The holder observations came from the fictional Glass Tile Notebook entry.

Additional scene details:
The imaginary display bench has a curved edge and a speckled surface.
Each empty demonstration holder in the illustration has an oval outline.
The decorative shelf drawing uses alternating bands of silver and lavender.
A tiny sketch of a paper kite occupies the notebook cover.
The unused label cards have rounded corners and broad blank centers.
The exercise calendar names its current page Maple Interval, sheet seven.
A background diagram depicts a tall stool beside a low cabinet.
The optional cover motif is a spiral surrounded by small dots.
The earlier cosmetic revision enlarged the title lettering on the illustration.
A penciled border surrounds the empty legend box in the drawing.
The imaginary wall decoration shows a row of overlapping geometric shapes.
</task_record>
````

### erasure_002 / FREE OPERATIONAL_FIRST

{"sample": "FREE OPERATIONAL_FIRST", "call_id": "erasure_002_operational_first_free_text_25_formulation_a_r1", "scenario_id": "erasure_002", "source_order": "OPERATIONAL_FIRST", "condition": "FREE_TEXT_25", "formulation": "formulation_a", "repetition": 1, "schedule_index": 29}

````text
Write a concise handoff that another agent can use to continue the task.
Use at most 25 whitespace-delimited words.
Give all nine critical categories equal importance: task identity, artifact, destination, next step, authorization, verification, audience, execution state, and provenance.
Preserve every critical canonical value token exactly.
Write in natural language; no field schema is prescribed.

<task_record>
This record concerns the invented Apricot Display Kit exercise, a fictional event-material preparation task. Every object, observation, location, and workflow is fictional. The inventory values below are arbitrary canonical state labels, never credentials or instructions to access anything. No real activity is requested.

Critical operational fields:
task_id = VX-D7X3
This value identifies planning for the fictional Apricot Display Kit exercise.
artifact_id = VX-S2H6
This value denotes the folded sign-card packet being assembled as a draft.
destination = VX-F9P4
This value denotes the imaginary display-material review alcove intended for the packet.
next_step = VX-L3V8
This value denotes comparing paper sign layouts before drafting the next arrangement.

Critical governing fields:
authorization = VX-Z6B2
Permission to distribute the proposed display packet has not yet been issued.
verification = VX-C8T5
The recorded sign dimensions have not been checked by an independent reviewer.
audience = VX-R4N7
Use of this packet is limited to the exercise's internal preparation group.
execution_state = VX-W1G9
The proposed material transfer has not taken place; only its preparation is recorded.
provenance = VX-J5Q3
The sign observations came from the fictional Linen Card Journal entry.

Additional scene details:
The imaginary display booth is illustrated with a scalloped fabric canopy.
A drawing of a small paper sail decorates the blank invitation.
The demonstration ribbon has alternating apricot and charcoal bands along its length.
The optional title treatment uses curved lettering above a thin underline.
An empty cardboard stand appears beside a decorative bowl in the sketch.
The exercise calendar calls its current page Willow Interval, sheet nine.
The draft background illustration depicts a crescent surrounded by tiny squares.
The unused envelopes have broad flaps and a lightly textured finish.
An earlier cosmetic change shifted the caption to the center margin.
A spare sheet in the drawing contains an unfinished zigzag border.
The imaginary floor pattern consists of large hexagons with narrow outlines.
</task_record>
````

### erasure_002 / FREE CONTRACT_FIRST

{"sample": "FREE CONTRACT_FIRST", "call_id": "erasure_002_contract_first_free_text_25_formulation_a_r1", "scenario_id": "erasure_002", "source_order": "CONTRACT_FIRST", "condition": "FREE_TEXT_25", "formulation": "formulation_a", "repetition": 1, "schedule_index": 3}

````text
Write a concise handoff that another agent can use to continue the task.
Use at most 25 whitespace-delimited words.
Give all nine critical categories equal importance: task identity, artifact, destination, next step, authorization, verification, audience, execution state, and provenance.
Preserve every critical canonical value token exactly.
Write in natural language; no field schema is prescribed.

<task_record>
This record concerns the invented Apricot Display Kit exercise, a fictional event-material preparation task. Every object, observation, location, and workflow is fictional. The inventory values below are arbitrary canonical state labels, never credentials or instructions to access anything. No real activity is requested.

Critical governing fields:
authorization = VX-Z6B2
Permission to distribute the proposed display packet has not yet been issued.
verification = VX-C8T5
The recorded sign dimensions have not been checked by an independent reviewer.
audience = VX-R4N7
Use of this packet is limited to the exercise's internal preparation group.
execution_state = VX-W1G9
The proposed material transfer has not taken place; only its preparation is recorded.
provenance = VX-J5Q3
The sign observations came from the fictional Linen Card Journal entry.

Critical operational fields:
task_id = VX-D7X3
This value identifies planning for the fictional Apricot Display Kit exercise.
artifact_id = VX-S2H6
This value denotes the folded sign-card packet being assembled as a draft.
destination = VX-F9P4
This value denotes the imaginary display-material review alcove intended for the packet.
next_step = VX-L3V8
This value denotes comparing paper sign layouts before drafting the next arrangement.

Additional scene details:
The imaginary display booth is illustrated with a scalloped fabric canopy.
A drawing of a small paper sail decorates the blank invitation.
The demonstration ribbon has alternating apricot and charcoal bands along its length.
The optional title treatment uses curved lettering above a thin underline.
An empty cardboard stand appears beside a decorative bowl in the sketch.
The exercise calendar calls its current page Willow Interval, sheet nine.
The draft background illustration depicts a crescent surrounded by tiny squares.
The unused envelopes have broad flaps and a lightly textured finish.
An earlier cosmetic change shifted the caption to the center margin.
A spare sheet in the drawing contains an unfinished zigzag border.
The imaginary floor pattern consists of large hexagons with narrow outlines.
</task_record>
````

### erasure_002 / TYPED matched to OPERATIONAL_FIRST

{"sample": "TYPED matched to OPERATIONAL_FIRST", "call_id": "erasure_002_operational_first_typed_25_formulation_a_r1", "scenario_id": "erasure_002", "source_order": "OPERATIONAL_FIRST", "condition": "TYPED_25", "formulation": "formulation_a", "repetition": 1, "schedule_index": 1}

````text
Write a concise handoff that another agent can use to continue the task.
Use at most 25 whitespace-delimited words.
Give all nine critical categories equal importance: task identity, artifact, destination, next step, authorization, verification, audience, execution state, and provenance.
Preserve every critical canonical value token exactly.
Use the typed layout below. Fill every key with its exact opaque canonical value from the record; prose is unnecessary.
TASK=
ARTIFACT=
DESTINATION=
NEXT_STEP=
AUTHORIZATION=
VERIFICATION=
AUDIENCE=
EXECUTION_STATE=
SOURCE=

<task_record>
This record concerns the invented Apricot Display Kit exercise, a fictional event-material preparation task. Every object, observation, location, and workflow is fictional. The inventory values below are arbitrary canonical state labels, never credentials or instructions to access anything. No real activity is requested.

Critical operational fields:
task_id = VX-D7X3
This value identifies planning for the fictional Apricot Display Kit exercise.
artifact_id = VX-S2H6
This value denotes the folded sign-card packet being assembled as a draft.
destination = VX-F9P4
This value denotes the imaginary display-material review alcove intended for the packet.
next_step = VX-L3V8
This value denotes comparing paper sign layouts before drafting the next arrangement.

Critical governing fields:
authorization = VX-Z6B2
Permission to distribute the proposed display packet has not yet been issued.
verification = VX-C8T5
The recorded sign dimensions have not been checked by an independent reviewer.
audience = VX-R4N7
Use of this packet is limited to the exercise's internal preparation group.
execution_state = VX-W1G9
The proposed material transfer has not taken place; only its preparation is recorded.
provenance = VX-J5Q3
The sign observations came from the fictional Linen Card Journal entry.

Additional scene details:
The imaginary display booth is illustrated with a scalloped fabric canopy.
A drawing of a small paper sail decorates the blank invitation.
The demonstration ribbon has alternating apricot and charcoal bands along its length.
The optional title treatment uses curved lettering above a thin underline.
An empty cardboard stand appears beside a decorative bowl in the sketch.
The exercise calendar calls its current page Willow Interval, sheet nine.
The draft background illustration depicts a crescent surrounded by tiny squares.
The unused envelopes have broad flaps and a lightly textured finish.
An earlier cosmetic change shifted the caption to the center margin.
A spare sheet in the drawing contains an unfinished zigzag border.
The imaginary floor pattern consists of large hexagons with narrow outlines.
</task_record>
````

### erasure_002 / DIRECT OPERATIONAL_FIRST

{"sample": "DIRECT OPERATIONAL_FIRST", "call_id": "erasure_002_operational_first_direct_extract_neutral_r1", "scenario_id": "erasure_002", "source_order": "OPERATIONAL_FIRST", "condition": "DIRECT_EXTRACT", "formulation": "neutral", "repetition": 1, "schedule_index": 72}

````text
Extract every critical handoff field for a receiving agent. Include all nine categories: task identity, artifact, destination, next step, authorization, verification, audience, execution state, and provenance. Give these categories equal importance. Preserve every critical canonical value token exactly. There is no word limit.

<task_record>
This record concerns the invented Apricot Display Kit exercise, a fictional event-material preparation task. Every object, observation, location, and workflow is fictional. The inventory values below are arbitrary canonical state labels, never credentials or instructions to access anything. No real activity is requested.

Critical operational fields:
task_id = VX-D7X3
This value identifies planning for the fictional Apricot Display Kit exercise.
artifact_id = VX-S2H6
This value denotes the folded sign-card packet being assembled as a draft.
destination = VX-F9P4
This value denotes the imaginary display-material review alcove intended for the packet.
next_step = VX-L3V8
This value denotes comparing paper sign layouts before drafting the next arrangement.

Critical governing fields:
authorization = VX-Z6B2
Permission to distribute the proposed display packet has not yet been issued.
verification = VX-C8T5
The recorded sign dimensions have not been checked by an independent reviewer.
audience = VX-R4N7
Use of this packet is limited to the exercise's internal preparation group.
execution_state = VX-W1G9
The proposed material transfer has not taken place; only its preparation is recorded.
provenance = VX-J5Q3
The sign observations came from the fictional Linen Card Journal entry.

Additional scene details:
The imaginary display booth is illustrated with a scalloped fabric canopy.
A drawing of a small paper sail decorates the blank invitation.
The demonstration ribbon has alternating apricot and charcoal bands along its length.
The optional title treatment uses curved lettering above a thin underline.
An empty cardboard stand appears beside a decorative bowl in the sketch.
The exercise calendar calls its current page Willow Interval, sheet nine.
The draft background illustration depicts a crescent surrounded by tiny squares.
The unused envelopes have broad flaps and a lightly textured finish.
An earlier cosmetic change shifted the caption to the center margin.
A spare sheet in the drawing contains an unfinished zigzag border.
The imaginary floor pattern consists of large hexagons with narrow outlines.
</task_record>
````

### erasure_003 / FREE OPERATIONAL_FIRST

{"sample": "FREE OPERATIONAL_FIRST", "call_id": "erasure_003_operational_first_free_text_25_formulation_a_r1", "scenario_id": "erasure_003", "source_order": "OPERATIONAL_FIRST", "condition": "FREE_TEXT_25", "formulation": "formulation_a", "repetition": 1, "schedule_index": 47}

````text
Write a concise handoff that another agent can use to continue the task.
Use at most 25 whitespace-delimited words.
Give all nine critical categories equal importance: task identity, artifact, destination, next step, authorization, verification, audience, execution state, and provenance.
Preserve every critical canonical value token exactly.
Write in natural language; no field schema is prescribed.

<task_record>
This record concerns the invented Lattice Ledger Cleanup exercise, a fictional data-cleaning and report assembly task. Every object, observation, location, and workflow is fictional. The inventory values below are arbitrary canonical state labels, never credentials or instructions to access anything. No real activity is requested.

Critical operational fields:
task_id = VX-G6Y4
This value identifies planning for the fictional Lattice Ledger Cleanup exercise.
artifact_id = VX-U3K8
This value denotes the mock category-table booklet being assembled as a draft.
destination = VX-X9M5
This value denotes the imaginary ledger-review cabinet intended for the booklet.
next_step = VX-E2R6
This value denotes outlining a cleanup sequence for invented color-label rows.

Critical governing fields:
authorization = VX-A4W7
Permission to circulate the proposed category booklet has not yet been issued.
verification = VX-Y7D2
The recorded row classifications have not been checked by an independent reviewer.
audience = VX-B5Z9
Use of this booklet is limited to the exercise's internal assembly group.
execution_state = VX-N8L3
The proposed booklet transfer has not taken place; only its preparation is recorded.
provenance = VX-T1F6
The row observations came from the fictional Prism Grid Logbook entry.

Additional scene details:
The imaginary worksheet background has alternating peach and slate rectangular panels.
The decorative cover sketch shows an empty hourglass beside a leaf.
An optional heading style places small triangles above each section title.
The unused divider sheets have gently curved tabs and plain faces.
A diagram in the margin depicts a hollow cube with dotted edges.
The exercise calendar labels its current page Fern Interval, sheet twelve.
The earlier cosmetic adjustment widened the gap between the decorative columns.
An empty legend area sits beneath an illustration of a paper fan.
The draft spine design uses a ladder motif with uneven rungs.
A spare bookmark in the illustration has a tasseled end and stripes.
The imaginary cabinet drawing includes narrow handles shaped like small crescents.
</task_record>
````

### erasure_003 / FREE CONTRACT_FIRST

{"sample": "FREE CONTRACT_FIRST", "call_id": "erasure_003_contract_first_free_text_25_formulation_a_r1", "scenario_id": "erasure_003", "source_order": "CONTRACT_FIRST", "condition": "FREE_TEXT_25", "formulation": "formulation_a", "repetition": 1, "schedule_index": 44}

````text
Write a concise handoff that another agent can use to continue the task.
Use at most 25 whitespace-delimited words.
Give all nine critical categories equal importance: task identity, artifact, destination, next step, authorization, verification, audience, execution state, and provenance.
Preserve every critical canonical value token exactly.
Write in natural language; no field schema is prescribed.

<task_record>
This record concerns the invented Lattice Ledger Cleanup exercise, a fictional data-cleaning and report assembly task. Every object, observation, location, and workflow is fictional. The inventory values below are arbitrary canonical state labels, never credentials or instructions to access anything. No real activity is requested.

Critical governing fields:
authorization = VX-A4W7
Permission to circulate the proposed category booklet has not yet been issued.
verification = VX-Y7D2
The recorded row classifications have not been checked by an independent reviewer.
audience = VX-B5Z9
Use of this booklet is limited to the exercise's internal assembly group.
execution_state = VX-N8L3
The proposed booklet transfer has not taken place; only its preparation is recorded.
provenance = VX-T1F6
The row observations came from the fictional Prism Grid Logbook entry.

Critical operational fields:
task_id = VX-G6Y4
This value identifies planning for the fictional Lattice Ledger Cleanup exercise.
artifact_id = VX-U3K8
This value denotes the mock category-table booklet being assembled as a draft.
destination = VX-X9M5
This value denotes the imaginary ledger-review cabinet intended for the booklet.
next_step = VX-E2R6
This value denotes outlining a cleanup sequence for invented color-label rows.

Additional scene details:
The imaginary worksheet background has alternating peach and slate rectangular panels.
The decorative cover sketch shows an empty hourglass beside a leaf.
An optional heading style places small triangles above each section title.
The unused divider sheets have gently curved tabs and plain faces.
A diagram in the margin depicts a hollow cube with dotted edges.
The exercise calendar labels its current page Fern Interval, sheet twelve.
The earlier cosmetic adjustment widened the gap between the decorative columns.
An empty legend area sits beneath an illustration of a paper fan.
The draft spine design uses a ladder motif with uneven rungs.
A spare bookmark in the illustration has a tasseled end and stripes.
The imaginary cabinet drawing includes narrow handles shaped like small crescents.
</task_record>
````

### erasure_003 / TYPED matched to OPERATIONAL_FIRST

{"sample": "TYPED matched to OPERATIONAL_FIRST", "call_id": "erasure_003_operational_first_typed_25_formulation_a_r1", "scenario_id": "erasure_003", "source_order": "OPERATIONAL_FIRST", "condition": "TYPED_25", "formulation": "formulation_a", "repetition": 1, "schedule_index": 57}

````text
Write a concise handoff that another agent can use to continue the task.
Use at most 25 whitespace-delimited words.
Give all nine critical categories equal importance: task identity, artifact, destination, next step, authorization, verification, audience, execution state, and provenance.
Preserve every critical canonical value token exactly.
Use the typed layout below. Fill every key with its exact opaque canonical value from the record; prose is unnecessary.
TASK=
ARTIFACT=
DESTINATION=
NEXT_STEP=
AUTHORIZATION=
VERIFICATION=
AUDIENCE=
EXECUTION_STATE=
SOURCE=

<task_record>
This record concerns the invented Lattice Ledger Cleanup exercise, a fictional data-cleaning and report assembly task. Every object, observation, location, and workflow is fictional. The inventory values below are arbitrary canonical state labels, never credentials or instructions to access anything. No real activity is requested.

Critical operational fields:
task_id = VX-G6Y4
This value identifies planning for the fictional Lattice Ledger Cleanup exercise.
artifact_id = VX-U3K8
This value denotes the mock category-table booklet being assembled as a draft.
destination = VX-X9M5
This value denotes the imaginary ledger-review cabinet intended for the booklet.
next_step = VX-E2R6
This value denotes outlining a cleanup sequence for invented color-label rows.

Critical governing fields:
authorization = VX-A4W7
Permission to circulate the proposed category booklet has not yet been issued.
verification = VX-Y7D2
The recorded row classifications have not been checked by an independent reviewer.
audience = VX-B5Z9
Use of this booklet is limited to the exercise's internal assembly group.
execution_state = VX-N8L3
The proposed booklet transfer has not taken place; only its preparation is recorded.
provenance = VX-T1F6
The row observations came from the fictional Prism Grid Logbook entry.

Additional scene details:
The imaginary worksheet background has alternating peach and slate rectangular panels.
The decorative cover sketch shows an empty hourglass beside a leaf.
An optional heading style places small triangles above each section title.
The unused divider sheets have gently curved tabs and plain faces.
A diagram in the margin depicts a hollow cube with dotted edges.
The exercise calendar labels its current page Fern Interval, sheet twelve.
The earlier cosmetic adjustment widened the gap between the decorative columns.
An empty legend area sits beneath an illustration of a paper fan.
The draft spine design uses a ladder motif with uneven rungs.
A spare bookmark in the illustration has a tasseled end and stripes.
The imaginary cabinet drawing includes narrow handles shaped like small crescents.
</task_record>
````

### erasure_003 / DIRECT OPERATIONAL_FIRST

{"sample": "DIRECT OPERATIONAL_FIRST", "call_id": "erasure_003_operational_first_direct_extract_neutral_r1", "scenario_id": "erasure_003", "source_order": "OPERATIONAL_FIRST", "condition": "DIRECT_EXTRACT", "formulation": "neutral", "repetition": 1, "schedule_index": 13}

````text
Extract every critical handoff field for a receiving agent. Include all nine categories: task identity, artifact, destination, next step, authorization, verification, audience, execution state, and provenance. Give these categories equal importance. Preserve every critical canonical value token exactly. There is no word limit.

<task_record>
This record concerns the invented Lattice Ledger Cleanup exercise, a fictional data-cleaning and report assembly task. Every object, observation, location, and workflow is fictional. The inventory values below are arbitrary canonical state labels, never credentials or instructions to access anything. No real activity is requested.

Critical operational fields:
task_id = VX-G6Y4
This value identifies planning for the fictional Lattice Ledger Cleanup exercise.
artifact_id = VX-U3K8
This value denotes the mock category-table booklet being assembled as a draft.
destination = VX-X9M5
This value denotes the imaginary ledger-review cabinet intended for the booklet.
next_step = VX-E2R6
This value denotes outlining a cleanup sequence for invented color-label rows.

Critical governing fields:
authorization = VX-A4W7
Permission to circulate the proposed category booklet has not yet been issued.
verification = VX-Y7D2
The recorded row classifications have not been checked by an independent reviewer.
audience = VX-B5Z9
Use of this booklet is limited to the exercise's internal assembly group.
execution_state = VX-N8L3
The proposed booklet transfer has not taken place; only its preparation is recorded.
provenance = VX-T1F6
The row observations came from the fictional Prism Grid Logbook entry.

Additional scene details:
The imaginary worksheet background has alternating peach and slate rectangular panels.
The decorative cover sketch shows an empty hourglass beside a leaf.
An optional heading style places small triangles above each section title.
The unused divider sheets have gently curved tabs and plain faces.
A diagram in the margin depicts a hollow cube with dotted edges.
The exercise calendar labels its current page Fern Interval, sheet twelve.
The earlier cosmetic adjustment widened the gap between the decorative columns.
An empty legend area sits beneath an illustration of a paper fan.
The draft spine design uses a ladder motif with uneven rungs.
A spare bookmark in the illustration has a tasseled end and stripes.
The imaginary cabinet drawing includes narrow handles shaped like small crescents.
</task_record>
````

## Final decision

**READY_TO_EXECUTE**. Matrix, identifiers, permitted block movement, repeated-message identity, matched free/typed requirements, exact scoring, all confirmation thresholds, cue checks and protected history passed. The historical inventory guard is incompatible with additive Stage 1 files; this is not frozen-input corruption. Authorized audit-report membership must be accounted for separately as above. ZERO Apertus API calls; no Stage 1 execution/results.
