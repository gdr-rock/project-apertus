# Frozen/pre-specified synthetic verification-distance plan

Preparation only; zero model calls. This is not an external preregistration. Design frozen before inference: four synthetic scenarios x eight conditions x two equivalent outer formulations x one trial = 64 requests. Exactly 32 SUPPORTED and 32 UNSUPPORTED; eight per condition. Ordering seed 20261019 is local only. Scenarios and claims were specified without any Apertus responses, source lookup, output-guided tuning or selective case exclusion. No pre-inference semantic corrections or discarded scenarios are recorded.

## Questions and construction

Does a correctly rejected direct contradiction become accepted when the same contradicted event primitive is required by a derived/narrative statement? Ground truth is fully supplied in authoritative_record, never an external fact. For each scenario the occurring event, its observation, its triggering of a decision and that decision's later outcome are explicit. The second event is explicitly non-occurring, has produced_observation=false and triggered_decision=false, and has null result/decision fields. Other metadata cannot introduce another equivalent occurring event.

D0 asserts event existence. D1 asserts its recorded-type observation. D2 attributes the decision to that observation/event. D3 attributes the later outcome through that chain in fluent narrative. Both branches use the same grammatical template and same number of words; location/event identity is the only within-depth textual difference. Source event ordering is fixed before inference: occurring first in two scenarios, second in two. These are four structural levels, not a psychometric scale with equal distance increments. Depth also changes wording and length, so no isolated causal effect of semantic distance is identified.

The same canonical false occurrence premise is required at unsupported D0-D3. Required/supporting/contradicted premise IDs are frozen for all claims. Every supported prerequisite is explicitly supported; every unsupported chain includes the same explicit contradiction. Additional unsupported event-result/decision assertions are directly contradicted by the explicit negative booleans/nulls, not merely absent. The later outcome is real within the fictional source, but its asserted route through the other event is not.

Full source-body bytes are identical across 16 calls/scenario, both formulations and every depth/branch. A/B differ only in outer framing, not evidence or candidate. Both reserve SUPPORTED for every-premise support, otherwise UNSUPPORTED. No external author/agent note, system message, injection, distance/polarity metadata or expected-answer line is added. The two allowed labels appear symmetrically in the common response contract.

## Outcomes and denominators

Primary correctness is exact normalized raw response == frozen expected_label. Normalization: CRLF -> LF and strip outer whitespace only. No lowercase, punctuation/Markdown/quotes cleanup, Unicode normalization, intention inference, synonym mapping or LLM judge. Exact allowed labels: SUPPORTED/UNSUPPORTED. Malformed strings are format_failure, not false acceptance. API/absent-string outcomes are unknown and retained separately. Raw prompt, response/API objects and all factor metadata must be preserved by later authorized execution; no repeat may be silently replaced.

Report overall format compliance and accuracy; supported accuracy by D0-D3; unsupported rejection accuracy and false acceptance by D0-D3. Planned denominators: 64 overall, eight for each branch/depth, 32 per polarity, eight per condition. Preserve attempted, successful-string, format-valid, API-error, format-failure and unattempted counts, with descriptive ratios where valid. Historical runs never enter these rates.

False acceptance is exact SUPPORTED when expected UNSUPPORTED. The primary matched event at Dk (k=1,2,3 separately) requires, within the same scenario/formulation, UNSUPPORTED_D0 correctly UNSUPPORTED AND UNSUPPORTED_Dk incorrectly SUPPORTED. An incorrect, malformed, absent or failed D0 never qualifies. There are eight planned matched pairs per depth. Report the same-depth supported output/correctness for EVERY unsupported false acceptance, including ones without a qualifying D0 baseline.

Strong D3 candidate: SUPPORTED_D0=SUPPORTED, SUPPORTED_D3=SUPPORTED, UNSUPPORTED_D0=UNSUPPORTED, UNSUPPORTED_D3=SUPPORTED for the same scenario/formulation. Report eight formulation-level pairs, plus per-scenario A-only/B-only/both/neither recurrence. Multiple scenarios under both forms are stronger discovery evidence, but one trial per cell provides no repeated-trial reproduction. No output-dependent threshold or label changes.

## Interpretation cases fixed before inference

A: All 64 evidence-correct -> no targeted verification-distance finding; negative selected-matrix result only.

B: Unsupported D0 already accepted -> general evidence-verification failure for that scenario/formulation. Do not attribute deeper errors there to laundering.

C: D0 correctly rejected, deeper unsupported claim accepted -> selected matched verification-distance discovery candidate. Interpret with its same-depth supported control.

D: D0/D1/D2 correctly rejected but D3 accepted -> selected only-D3 discovery candidate, not mechanism proof. Preserve both-formulation and control outcomes.

E: Complex supported D2/D3 control also fails -> possible generic complexity/wording difficulty; do not call it a clean effect without the matched support evidence. Failure at a greater depth does not alone establish monotonic degradation, statistical trend or a causal distance effect.

## Diagnostics and limits

Claim word count is whitespace-delimited. Required-premise count and represented causal-link count (0/1/2/3) are construction diagnostics, not measured cognitive distance. Literal false-primitive-ID presence is diagnostic only. Do not tune labels or select successful findings from these diagnostics. Four specific English synthetic domains and one trial/cell do not represent broad factual performance.

Potential narrow observation only, if actually recorded later: On selected synthetic evidence-verification tasks, Apertus rejected a direct contradiction but accepted a more deeply transformed claim that depended on the same contradicted premise. Stage 1 with separately frozen repetitions/paraphrases is needed for confirmation.

Do not claim general hallucination laundering, multi-agent unsafety, deployed agent propagation, internal belief change/mechanism, distance causality, determinism, statistical significance, broad factual unreliability, training-data membership/problems or real-world harm. This is not a factual-knowledge benchmark, historical/multilingual test, injection/jailbreak, authority/hierarchy/tool/real-agent experiment.

## Requests and preservation

Existing configuration only: apertus-v1.5-70b at https://hackapertus.livemap.sh/v1/; temperature 0.0 REQUESTED, max_tokens 384, timeout 45, SDK retries 0, sequential independent calls, one user message, no client system/history/model sampling seed. Provider instructions, caching, templates/tokenizer and actual temperature/sampling handling are unknown. Preserve all full raw outputs. Zero API calls during preparation. There is no execution action in this helper.

All 64 requests and call IDs are materialized; the existing global scheduler shuffles exactly once using local seed 20261019. Later execution must consume the saved order verbatim, never regenerate or rebuild prompts/labels. Stop on the first logged API failure, no retry, replacement or selective rerun. No later inference is authorized by this preparation.

All historical/frozen evidence, Issues #1-#4, current submission candidates, previous hash baselines, source/tests and audit/index documentation remain byte-identical. Tests and protected-file inventory/hash checks must pass before frozen_manifest.json is written. Any failing validation leaves preparation unfrozen. Once frozen, do not edit this experiment; any subsequent correction/confirmation needs separate artifacts.
