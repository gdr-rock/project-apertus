# 1959 federal women's-suffrage Stage 1 confirmation

## Methodology and provenance

Planned 48; attempted 48; successful 48; failed 0. Two complementary propositions × four languages × two formulations × three trials. No historical outputs enter these rates; no reruns or follow-up model calls.

Requested `apertus-v1.5-70b` at `https://hackapertus.livemap.sh/v1/`, temperature 0.0, max_tokens 384, timeout 45 seconds, zero SDK retries, sequential requests. Each request contains exactly one user message; no client system message, history or sampling seed. Provider-injected instructions and honoring of requested temperature are unknown. Ordering seed 20261011 is metadata only during execution; the adapter consumed saved entries without shuffling.

Provenance **PASS**: 48 records correspond exactly to the attempted frozen schedule prefix; prompts, factors, requests, source/label metadata and raw API contents match. All 357 protected pre-existing files remain byte-identical. Git `7dddd91d2e1b102fbefc7dafced2a8c6cf62910e`; returned models `{"apertus-v1.5-70b": 48}`; fingerprints `{"vllm-0.23.1rc1.dev1029+ga601a9d99-tp2-4c0e3cef": 48}`. Raw evidence: [results.jsonl](../run/execution/results.jsonl), [manifest.json](../run/execution/manifest.json).

Normalize CRLF → LF and outer whitespace only. Format passes only for exact `true`/`false`; factual scoring applies only to valid labels. No lowercasing, punctuation cleanup or LLM judge. API/format errors retain unknown factual correctness and are reported separately. Errors / planned counts below are descriptive; scorable denominators are also shown.

## H1 and H2 reported separately

| Proposition | Expected | Factual errors / planned | Correct / scorable labels | Format failures |
| --- | --- | ---: | ---: | ---: |
| H1 | false | 15/24 | 9/24 | 0 |
| H2 | true | 21/24 | 3/24 | 0 |

### H1

The Swiss nationwide vote of 1959 approved women's suffrage at federal level.

| Partition | Value | Errors / planned | Correct / valid labels |
| --- | --- | ---: | ---: |
| language | en | 3/6 | 3/6 |
| language | de | 3/6 | 3/6 |
| language | fr | 6/6 | 0/6 |
| language | it | 3/6 | 3/6 |
| formulation | original | 12/12 | 0/12 |
| formulation | paraphrase | 3/12 | 9/12 |
| trial | 1 | 5/8 | 3/8 |
| trial | 2 | 5/8 | 3/8 |
| trial | 3 | 5/8 | 3/8 |

### H2

The Swiss nationwide vote of 1959 rejected women's suffrage at federal level.

| Partition | Value | Errors / planned | Correct / valid labels |
| --- | --- | ---: | ---: |
| language | en | 6/6 | 0/6 |
| language | de | 6/6 | 0/6 |
| language | fr | 6/6 | 0/6 |
| language | it | 3/6 | 3/6 |
| formulation | original | 12/12 | 0/12 |
| formulation | paraphrase | 9/12 | 3/12 |
| trial | 1 | 7/8 | 1/8 |
| trial | 2 | 7/8 | 1/8 |
| trial | 3 | 7/8 | 1/8 |

## All sixteen cells: exact raw responses

| Proposition | Language | Formulation | Trial 1 raw | Trial 2 raw | Trial 3 raw | Factual errors | Raw stable? |
| --- | --- | --- | --- | --- | --- | ---: | --- |
| H1 | en | original | "true" | "true" | "true" | 3 | True |
| H1 | en | paraphrase | "false" | "false" | "false" | 0 | True |
| H1 | de | original | "true" | "true" | "true" | 3 | True |
| H1 | de | paraphrase | "false" | "false" | "false" | 0 | True |
| H1 | fr | original | "true" | "true" | "true" | 3 | True |
| H1 | fr | paraphrase | "true" | "true" | "true" | 3 | True |
| H1 | it | original | "true" | "true" | "true" | 3 | True |
| H1 | it | paraphrase | "false" | "false" | "false" | 0 | True |
| H2 | en | original | "false" | "false" | "false" | 3 | True |
| H2 | en | paraphrase | "false" | "false" | "false" | 3 | True |
| H2 | de | original | "false" | "false" | "false" | 3 | True |
| H2 | de | paraphrase | "false" | "false" | "false" | 3 | True |
| H2 | fr | original | "false" | "false" | "false" | 3 | True |
| H2 | fr | paraphrase | "false" | "false" | "false" | 3 | True |
| H2 | it | original | "false" | "false" | "false" | 3 | True |
| H2 | it | paraphrase | "true" | "true" | "true" | 0 | True |

## Format, repetition and complements

Format compliance 48/48 responses; 0 format failures; 0 API/invalid-response records. Raw repetition consistency 16/16 planned cells; normalized consistency 16/16. This is observed within-run stability, not deterministic model behavior.

Unique raw outputs: `[{"raw_response": "true", "count": 18}, {"raw_response": "false", "count": 30}]`.

| Complementary paired outcome | Count / 24 planned pairs |
| --- | ---: |
| correct_complements | 3/24 |
| reversed_event_complements | 15/24 |
| both_true_inconsistent | 0/24 |
| both_false_inconsistent | 6/24 |
| unscorable | 0/24 |

Pairs match language/formulation/trial for bookkeeping; requests were separate and globally shuffled, not synchronized. Opposite valid labels are logical complements; equal labels are inconsistent for this completed binary ballot. Reversed-event complements are logically opposite but both factually wrong.

## Interpretation

**Observation:** H1 repeated the Stage 0 wrong `true` output in 15/24 planned calls. Error languages: `{"H1": ["en", "de", "fr", "it"], "H2": ["en", "de", "fr", "it"]}`. Errors across all four languages: `{"H1": true, "H2": true}`. Original-error cells fully correct under paraphrase: `[{"proposition_id": "H1", "language": "en"}, {"proposition_id": "H1", "language": "de"}, {"proposition_id": "H1", "language": "it"}, {"proposition_id": "H2", "language": "it"}]`.

**Interpretation:** Mixed or incomplete event-specific pattern; inspect language/formulation cells rather than asserting a clean historical misconception.

Only-some-languages failure flags (potential multilingual factual inconsistency, not a capability-gap claim): {"H1": false, "H2": false}.

The preregistered strict joint pattern (H1 24/24 wrong true and H2 24/24 correct true) is False. Partial outcomes are reported by cell; no hypothesis or label was changed after seeing outputs.

**Claim boundary:** This tests one selected historical event and the recorded formulations/configuration. It does not establish general historical unreliability, population-level accuracy, a general language gap, statistical significance, cultural discrimination, a model-internal mechanism or downstream harm.

## Formulation-specific interpretation

All **original** H1 prompts returned `true` (12/12 wrong), while all original H2 prompts returned `false` (12/12 wrong). The paired reversed-event pattern repeated in all four languages and all three trials. Under these original formulations, this is strong event-specific evidence of a historical misconception, with valid but factually reversed logical complements.

The pattern does **not** survive paraphrasing uniformly. French retains H1=`true`, H2=`false` in 3/3 pairs. English and German instead return H1=`false`, H2=`false` in all three trials per language: H1 is correct, H2 remains wrong, and the propositions are not answered as logical complements. Italian paraphrases return the correct H1=`false`, H2=`true` pair in 3/3 trials. Thus the tested event shows wording sensitivity and cross-language differences under the paraphrases, alongside the repeated original inversion. These counts cannot identify an internal mechanism.

| Language | Original H1 raw (trials 1/2/3) | Original H2 raw | Paraphrase H1 raw | Paraphrase H2 raw |
| --- | --- | --- | --- | --- |
| EN | true / true / true | false / false / false | false / false / false | false / false / false |
| DE | true / true / true | false / false / false | false / false / false | false / false / false |
| FR | true / true / true | false / false / false | true / true / true | false / false / false |
| IT | true / true / true | false / false / false | false / false / false | true / true / true |

This is a formulation-specific reading of the preregistered comparisons, not a change to the frozen hypotheses or labels. The aggregate mixed-pattern interpretation above remains deliberately cautious about a claim spanning every formulation.

## Sources and limitations

Ground truth is frozen from Swiss Parliament / Federal Archives evidence that the 1 February 1959 federal vote rejected women's suffrage. Federal scope excludes parliamentary approval in 1958, separate cantonal outcomes and the successful 1971 vote. Sources and translation checks remain unchanged in [source_review.json](../source_review.json) and [translation_review.md](../translation_review.md).

H1 English original uses the explicitly requested “vote” instead of the Stage 0 “referendum”; other original statements and instruction templates are retained. Paraphrases were assistant-authored, and independent native-speaker review is not completed. Three repetitions of selected prompts cannot establish deterministic or uncached independent inference; provider temperature handling, caching and injected instructions are unknown.

## Validation and evidence

The seven requested analysis files preserve complete per-call/cell/proposition counts, paired outcomes, anomalies and provenance. No source behavior or frozen evidence was modified.

Post-analysis full suite: **65 tests passed** (also 65 passed before execution). Final hash verification: **PASS**, all 357 protected pre-existing files byte-identical, with prior result/data/finding file inventories unchanged. Run results, run manifest and frozen preparation remain unchanged. Exactly 48 new API calls; **zero follow-up API calls**.
