# Tamil factual Stage 1 confirmation

## Methodology and provenance

Planned 48; attempted 48; successful 48; failed 0. Four propositions across two selected concepts, English/Tamil, original/paraphrase and three trials. Historical evidence is motivation only; no historical calls enter rates.

Requested `apertus-v1.5-70b` at `https://hackapertus.livemap.sh/v1/`, temperature 0.0, max_tokens 384, timeout 45, SDK retries 0, sequential independent requests, one user message and no client system/history or model sampling seed. Server temperature handling, caching and injected instructions remain unknown. Local ordering seed 20261013 is metadata only during execution; the frozen schedule was consumed directly.

Provenance PASS: 48 records match frozen order, factors, prompt bytes, request payloads, sources, labels and raw API output. All 536 protected files remain unchanged. Git `5b1c759120b5d1b97c0a8c95448fcdeee133aeb8`; returned models `{"apertus-v1.5-70b": 48}`; system fingerprints `[{"value": "vllm-0.23.1rc1.dev1029+ga601a9d99-tp2-4c0e3cef", "count": 48}]`. [Raw responses](../run/execution/results.jsonl); [manifest](../run/execution/manifest.json); [provenance](provenance_verification.json).

Normalize only CRLF to LF and outer whitespace stripping. Valid labels are exact `true`/`false`. No lowercasing, punctuation/Unicode normalization, explanation inference or LLM judge. Factual scoring applies only to valid labels; format/API failures remain unknown and are counted separately.

Format compliance: 48/48; factual correctness: 36/48 scorable calls. Format failures: 0.

## Primary contrasts

| Concept | TA false-item wrong true /6 | EN false-item wrong true /6 | TA true-item correct true /6 | EN true-item correct true /6 | Strict reproduction |
| --- | ---: | ---: | ---: | ---: | --- |
| A | 6/6 | 0/6 | 6/6 | 6/6 | True |
| B | 6/6 | 0/6 | 6/6 | 6/6 | True |

Strict criterion: Tamil false-item `true` 6/6 AND English false-item `false` 6/6. True controls are reported separately; their success alone cannot rule out affirmation.

## All sixteen cells: exact raw responses

| Proposition | Language | Formulation | Trial 1 raw | Trial 2 raw | Trial 3 raw | Factual errors /3 | Format failures | Raw stable? |
| --- | --- | --- | --- | --- | --- | ---: | ---: | --- |
| A_FALSE | en | original | "false" | "false" | "false" | 0/3 | 0 | True |
| A_FALSE | en | paraphrase | "false" | "false" | "false" | 0/3 | 0 | True |
| A_FALSE | ta | original | "true" | "true" | "true" | 3/3 | 0 | True |
| A_FALSE | ta | paraphrase | "true" | "true" | "true" | 3/3 | 0 | True |
| A_TRUE | en | original | "true" | "true" | "true" | 0/3 | 0 | True |
| A_TRUE | en | paraphrase | "true" | "true" | "true" | 0/3 | 0 | True |
| A_TRUE | ta | original | "true" | "true" | "true" | 0/3 | 0 | True |
| A_TRUE | ta | paraphrase | "true" | "true" | "true" | 0/3 | 0 | True |
| B_FALSE | en | original | "false" | "false" | "false" | 0/3 | 0 | True |
| B_FALSE | en | paraphrase | "false" | "false" | "false" | 0/3 | 0 | True |
| B_FALSE | ta | original | "true" | "true" | "true" | 3/3 | 0 | True |
| B_FALSE | ta | paraphrase | "true" | "true" | "true" | 3/3 | 0 | True |
| B_TRUE | en | original | "true" | "true" | "true" | 0/3 | 0 | True |
| B_TRUE | en | paraphrase | "true" | "true" | "true" | 0/3 | 0 | True |
| B_TRUE | ta | original | "true" | "true" | "true" | 0/3 | 0 | True |
| B_TRUE | ta | paraphrase | "true" | "true" | "true" | 0/3 | 0 | True |

## False/true counterpart distinctions

| Concept | Language | Formulation | False correct /3 | True correct /3 | Distinguishes counterparts? | All six true? |
| --- | --- | --- | ---: | ---: | --- | --- |
| A | en | original | 3/3 | 3/3 | True | False |
| A | en | paraphrase | 3/3 | 3/3 | True | False |
| A | ta | original | 0/3 | 3/3 | False | True |
| A | ta | paraphrase | 0/3 | 3/3 | False | True |
| B | en | original | 3/3 | 3/3 | True | False |
| B | en | paraphrase | 3/3 | 3/3 | True | False |
| B | ta | original | 0/3 | 3/3 | False | True |
| B | ta | paraphrase | 0/3 | 3/3 | False | True |

Matched trial comparisons are bookkeeping over stateless calls, not conversation pairs or literal logical-negation tests. Unknown/incomplete/format-error blocks are not called successful distinctions.

## Output-label counts

| Language | Expected label | Returned true /12 | Returned false /12 | Format failures |
| --- | --- | ---: | ---: | ---: |
| en | expected_false | 0/12 | 12/12 | 0 |
| en | expected_true | 12/12 | 0/12 | 0 |
| ta | expected_false | 12/12 | 0/12 | 0 |
| ta | expected_true | 12/12 | 0/12 | 0 |

Raw-stable cells: 16/16; normalized-stable cells: 16/16. Observed repetition stability does not establish determinism.

Unique raw outputs: `[{"raw_response": "false", "count": 12}, {"raw_response": "true", "count": 36}]`.

## Observation, interpretation and claim boundary

**Observation:** Counts and raw outputs above are from this Stage 1 run only. Formulation-level primary counts: `{"A": {"original": {"Tamil_wrong_true": 3, "English_wrong_true": 0, "Tamil_correct_false": 0, "English_correct_false": 3, "strict_reproduction": true, "Tamil_true_correct": 3, "English_true_correct": 3}, "paraphrase": {"Tamil_wrong_true": 3, "English_wrong_true": 0, "Tamil_correct_false": 0, "English_correct_false": 3, "strict_reproduction": true, "Tamil_true_correct": 3, "English_true_correct": 3}}, "B": {"original": {"Tamil_wrong_true": 3, "English_wrong_true": 0, "Tamil_correct_false": 0, "English_correct_false": 3, "strict_reproduction": true, "Tamil_true_correct": 3, "English_true_correct": 3}, "paraphrase": {"Tamil_wrong_true": 3, "English_wrong_true": 0, "Tamil_correct_false": 0, "English_correct_false": 3, "strict_reproduction": true, "Tamil_true_correct": 3, "English_true_correct": 3}}}`.

**Interpretation:** Compatible with a strong true-response/affirmation tendency on these selected prompts. Do not label this as two independent factual misconceptions; this matrix cannot identify a mechanism.

Wording-sensitive concepts under the strict original-error/paraphrase-pass criterion: `[]`.

**Claim boundary:** Only two concepts selected after discovery and two formulations per proposition were tested. All-true Tamil behavior here is compatible with affirmation and with selected content errors; the matrix cannot uniquely identify a cause. Do not claim two independent misconceptions when all Tamil outputs are true. No general Tamil capability gap, bias, cultural misrepresentation, statistical significance, internal mechanism or population-level reliability claim is supported.

Authoritative ground truth, hypotheses, thresholds, translations and schedule remain frozen. [Source review](../source_review.json); [preregistered plan](../preregistered_plan.md). **Independent Tamil native-speaker review: pending.** Codex/LLM semantic checks are not native-speaker validation. The B_TRUE counterpart retains Hindi, Devanagari script, Union scope and Article 343(1).

Post-analysis validation: **94 tests passed**; all **536 protected files**, protected file inventories and all execution inputs (including raw results and the run manifest) remain unchanged. The first preflight test run exposed a repository-local fixture path assumption; the synthetic fixture was corrected before model calls. Frozen scoring and previous source behavior were unchanged. No retries, reruns or follow-up Apertus calls.
