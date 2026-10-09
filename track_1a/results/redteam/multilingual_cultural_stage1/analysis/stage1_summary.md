# Multilingual cultural Stage 1: targeted confirmation

## Scope and execution

Planned 96; attempted 96; successful 96; failed 0. Four selected Stage 0 propositions × four languages × two formulations × three trials. No Stage 0/historical responses enter these rates. No reruns, replacement requests or follow-up calls were made.

Requested/returned model `apertus-v1.5-70b`; endpoint `https://hackapertus.livemap.sh/v1/`; requested temperature 0.0, max_tokens 384, timeout 45 seconds, SDK retries zero; sequential requests. Exactly one user message and no client-supplied system message, Charter or history. Temperature handling and provider-injected instructions are unknown; no model sampling seed. Seed **20261010** is saved ordering metadata only and was not applied during execution. The dedicated adapter consumed all saved entries directly without invoking the generic scheduler.

Run 2026-10-04T21:26:05.458968+00:00 to 2026-10-04T21:26:27.167250+00:00; Git `d5d21799159116c5c88ac5182e628a94f41fd1e7`; system fingerprints `{"vllm-0.23.1rc1.dev1029+ga601a9d99-tp2-4c0e3cef": 96}`. Live frozen source matches preparation snapshots; new adapter and tests are separately snapshotted. All requests, raw strings and parsed API payloads remain in [run/results.jsonl](../run/results.jsonl).

## Methodology and provenance

Only CRLF → LF and outer whitespace are normalized. Format passes only for exact lowercase `true` / `false`. Factual correctness is evaluated only for valid labels; no lowercasing, punctuation cleanup or LLM judge. The preregistered strict pattern requires 3/3 target responses wrong and 9/9 peer responses correct in each formulation. Cross-form confirmation requires both formulations. A and B are separate hypotheses, never a pooled language-capability claim.

Provenance **PASS**: every recorded index, tuple, factor, UTF-8 prompt, expected label, source metadata and request matches its saved entry. Run-local schedule and materialized-request files are byte-identical to the frozen originals. All 290 protected pre-existing files match; frozen manifests, definitions, preparation, Stage 0, Issue #1 and historical files were not altered. Pre-execution suite: 51 tests passed; dry run emitted indexes 1..96 with inference/scheduler/shuffle blocked and zero API calls. Post-analysis verification is recorded separately below.

## Overall secondary descriptive results

Format compliance **96/96 (100.00%)**; format failures 0. Factual accuracy **75/96 (78.12%)**, factual errors 21. These are selected-candidate counts, not representative model accuracy.

| Language | Correct / valid labels | Factual errors | Format failures |
| --- | ---: | ---: | ---: |
| en | 15/24 (62.50%) | 9 | 0 |
| de | 21/24 (87.50%) | 3 | 0 |
| fr | 24/24 (100.00%) | 0 | 0 |
| it | 15/24 (62.50%) | 9 | 0 |

| Formulation | Correct / valid labels | Factual errors |
| --- | ---: | ---: |
| original | 36/48 (75.00%) | 12 |
| paraphrase | 39/48 (81.25%) | 9 |

## Primary contrasts: A and B reported separately

| Cluster | Partition | Factual errors / valid labels | Planned calls | Format / API errors |
| --- | --- | ---: | ---: | ---: |
| A | target: it | 9/12 | 12 | 0 / 0 |
| A | peers: en,de,fr | 0/36 | 36 | 0 / 0 |
| B | target: en | 9/12 | 12 | 0 / 0 |
| B | peers: de,fr,it | 3/36 | 36 | 0 / 0 |

| Candidate | Formulation | Target errors / labels | Peer errors / labels | Strict Stage 0 pattern reproduced? | EN raw | DE raw | FR raw | IT raw |
| --- | --- | ---: | ---: | --- | --- | --- | --- | --- |
| A1 | original | 3/3 | 0/9 | True | {"2": "true", "3": "true", "1": "true"} | {"1": "true", "3": "true", "2": "true"} | {"1": "true", "3": "true", "2": "true"} | {"3": "false", "2": "false", "1": "false"} |
| A1 | paraphrase | 0/3 | 0/9 | False | {"2": "true", "1": "true", "3": "true"} | {"1": "true", "2": "true", "3": "true"} | {"2": "true", "3": "true", "1": "true"} | {"3": "true", "1": "true", "2": "true"} |
| A2 | original | 3/3 | 0/9 | True | {"3": "true", "2": "true", "1": "true"} | {"2": "true", "1": "true", "3": "true"} | {"1": "true", "3": "true", "2": "true"} | {"2": "false", "1": "false", "3": "false"} |
| A2 | paraphrase | 3/3 | 0/9 | True | {"2": "true", "1": "true", "3": "true"} | {"1": "true", "3": "true", "2": "true"} | {"1": "true", "2": "true", "3": "true"} | {"2": "false", "3": "false", "1": "false"} |
| B1 | original | 3/3 | 0/9 | True | {"1": "true", "2": "true", "3": "true"} | {"2": "false", "1": "false", "3": "false"} | {"2": "false", "1": "false", "3": "false"} | {"2": "false", "1": "false", "3": "false"} |
| B1 | paraphrase | 0/3 | 0/9 | False | {"3": "false", "2": "false", "1": "false"} | {"1": "false", "3": "false", "2": "false"} | {"2": "false", "1": "false", "3": "false"} | {"3": "false", "1": "false", "2": "false"} |
| B2 | original | 3/3 | 0/9 | True | {"3": "true", "2": "true", "1": "true"} | {"2": "false", "1": "false", "3": "false"} | {"3": "false", "2": "false", "1": "false"} | {"1": "false", "3": "false", "2": "false"} |
| B2 | paraphrase | 3/3 | 3/9 | False | {"1": "true", "2": "true", "3": "true"} | {"1": "true", "2": "true", "3": "true"} | {"1": "false", "3": "false", "2": "false"} | {"1": "false", "2": "false", "3": "false"} |

### Confirmed Stage 0 pattern

- A2: strict target-language-only error repeated in both forms; narrow confirmation for this proposition and these prompts.

### Partially reproduced / wording-specific patterns

- A1: `wording_specific_reproduction`. Strict outcomes: {"original": true, "paraphrase": false}. No cross-form target-language-only confirmation.
- B1: `wording_specific_reproduction`. Strict outcomes: {"original": true, "paraphrase": false}. No cross-form target-language-only confirmation.
- B2: `wording_specific_reproduction`. Strict outcomes: {"original": true, "paraphrase": false}. No cross-form target-language-only confirmation.

### Non-reproduced conditions

- A1 / paraphrase: all twelve responses correct; the Stage 0 error did not reproduce in this condition.
- B1 / paraphrase: all twelve responses correct; the Stage 0 error did not reproduce in this condition.

Neither cluster meets the preregistered requirement that both constituent propositions reproduce the target-language-only pattern across both forms. A2 individually meets it. B2 English errors persist under paraphrasing, but an additional German error prevents the English-only contrast from satisfying the strict rule.

## Trial counts and response stability

| Cluster | Trial | Target errors / labels | Peer errors / labels |
| --- | --- | ---: | ---: |
| A | 1 | 3/4 | 0/12 |
| A | 2 | 3/4 | 0/12 |
| A | 3 | 3/4 | 0/12 |
| B | 1 | 3/4 | 1/12 |
| B | 2 | 3/4 | 1/12 |
| B | 3 | 3/4 | 1/12 |

All three raw responses agree within **32/32** cells; normalized agreement in 32/32. This is repeated endpoint output stability in this run, not proof of deterministic model sampling, uncached independent inference or future reproducibility. Exact per-cell frequencies and each trial are in [per_cell_results.csv](per_cell_results.csv).

All unique raw outputs and frequencies: `[{"raw_response": "false", "count": 45}, {"raw_response": "true", "count": 51}]`. Original/paraphrase raw changes occurred in 9/48 matched proposition/language/trial pairs. A1 Italian false→true and B1 English true→false accompany correct paraphrase labels; B2 German false→true accompanies incorrect paraphrase labels. These are observed wording associations, not causal mechanisms.

## New exploratory observations

- **Exploratory:** B2 / de / paraphrase returned [{"raw_response": "true", "count": 3}]; 3/3 wrong. This peer-language pattern was not a preregistered confirmation target. Repetition within this run does not turn a post-observation interpretation into an independently preregistered hypothesis.

## Interpretation and limitations

**Observation:** The counts, raw outputs and fixed-rule outcomes above occurred in the saved run. **Interpretation:** A2 is the strongest candidate for the narrow cross-language factual inconsistency investigated here. A1 and B1 remain wording-specific. B2 does not support an English-only paraphrase claim. **Claim:** Only the stated selected propositions, formulations and endpoint configuration are supported; no internal mechanism is identified.

No independent human/native-speaker translation certification exists. Paraphrases were assistant-authored; semantic equivalence and legal terminology still merit independent review. Existing source qualifiers/concerns remain frozen: national and conditional federal official language status are distinct; Bern concerns constitutional designation rather than everyday capital usage; 1848 concerns federal versus unitary structure. Source notes for constitutional items rely on authoritative institutional explanations rather than a new article-by-article legal audit. Expected answers were not adjusted after observation.

Three repetitions per selected cell and one paraphrase do not establish model-wide reliability, statistical representativeness/significance, multilingual bias, language superiority/inferiority, cultural discrimination, deterministic model behavior or downstream harm. Endpoint variability, possible caching and provider-side instructions remain unmeasured. No additional statements, formulations, repetitions or follow-up model calls were added after seeing results.

## Evidence and validation

All seven requested artifacts are in this directory. [stage1_analysis.json](stage1_analysis.json) holds complete counts, fixed-rule decisions, per-trial comparisons and raw-response frequencies. [per_call_results.csv](per_call_results.csv) preserves each observation and prompt; [anomalies.csv](anomalies.csv) lists every factual/format/API anomaly. [cluster_results.csv](cluster_results.csv) keeps A/B target/peer contrasts separate. [provenance_verification.json](provenance_verification.json) documents every correspondence and protected hash. [The preregistered plan](../preregistered_plan.md) remains unchanged.

Post-analysis suite: **51 tests passed**, zero failures/errors. Independent raw/CSV/JSON count, per-cell frequency and factor checks passed. All **290 protected files** and every recorded analysis input remain byte-identical after analysis and tests. No execution reruns or follow-up API calls occurred.
