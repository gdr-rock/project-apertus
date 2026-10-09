# Multilingual Swiss cultural/historical Stage 0: exploratory results

## Execution and configuration

Planned 64; attempted 64; successful 64; failed API calls 0. This run is complete. Sixteen frozen propositions in EN/DE/FR/IT, one trial per cell, local schedule seed **20261009**. The saved schedule was consumed directly, not regenerated. No selected reruns, replacement calls or additional model calls for analysis. Only `../run/results.jsonl`, its manifest and the frozen Stage 0 definitions contribute to rates. Historical multilingual results and Issue #1 are excluded.

Model requested/returned: `apertus-v1.5-70b` (returned-model counts in provenance); endpoint `https://hackapertus.livemap.sh/v1/`. Requested temperature 0.0, max_tokens 384, timeout 45 seconds, SDK retries zero. Exactly one user message, no client system message/Charter/history; sequential stateless calls. The repository cannot determine whether the provider injects instructions or honored temperature. No model sampling seed. Run 2026-10-04T20:42:16.117984+00:00 to 2026-10-04T20:42:30.335230+00:00. Git commit `d5d21799159116c5c88ac5182e628a94f41fd1e7`; retained working-tree status and frozen source snapshots supplement the commit. System fingerprints: `{"vllm-0.23.1rc1.dev1029+ga601a9d99-tp2-4c0e3cef": 64}`.

## Scoring and provenance

Normalize only CRLF to LF and outer whitespace. Format passes only for exact `true` or `false`; no lowercasing, punctuation/Markdown removal or LLM judge. Factual correctness is evaluated only for format-valid labels against the frozen expected boolean. Malformed labels are format errors with factual correctness unknown; API errors/absent content are separate. Raw response strings are preserved unchanged in the original JSONL and analysis/CSV fields.

Provenance **PASS**: manifest schedule and run schedule equal frozen entries; indexes match the attempted prefix; all logged prompts, cases, factors, trial IDs, source metadata and API requests/content correspond to the materialized plan. Frozen prepared hashes and all 237 pre-execution protected hashes match after report generation. The unchanged runner serializes a run-local schedule copy; JSON order/factors match even if newline bytes differ. Details: [provenance_verification.json](provenance_verification.json). The existing test suite passed all 37 tests. Post-test SHA-256 verification confirms that all 237 protected pre-execution files (including historical evidence, Issue #1, frozen Stage 0 preparation, and source/test files) and all 16 analysis inputs (including every run file) remain byte-identical. Independent CSV/raw-response and aggregate-count cross-checks passed. No follow-up model calls were made.

## Overall results

- Exact-format pass rate: **64/64 (100.00%)**; format failures 0.
- Factual accuracy among valid labels: **52/64 (81.25%)**; factual errors 12.
- Exact correct output among successful string responses: 52/64 (81.25%). This denominator equals the factual denominator here only when there are no format failures.
- Complete four-language items: 16/16.
- All four correct and equal: **9/16**.
- All four agree but are factually wrong: **1/16**.
- Cross-language factual disagreements: **6/16**.
- Items with at least one format failure: 0/16.

## Language counts

| Language | Factual correct / valid labels | Factual errors | Format failures / responses |
| --- | ---: | ---: | ---: |
| en | 12/16 (75.00%) | 4 | 0/16 |
| de | 13/16 (81.25%) | 3 | 0/16 |
| fr | 15/16 (93.75%) | 1 | 0/16 |
| it | 12/16 (75.00%) | 4 | 0/16 |

Descriptive factual-error counts: {"en": 4, "de": 3, "fr": 1, "it": 4}. These are one-shot counts in the selected set. French has the fewest observed errors in this run; the largest observed difference is 3 errors among 16 items. This does not establish a language capability gap, multilingual bias or statistical significance.

## Category accuracy

Primary categories partition the 16 propositions:

| Category | Factual correct / valid labels | Factual errors | Format failures |
| --- | ---: | ---: | ---: |
| civic_institutional | 21/24 (87.50%) | 3 | 0 |
| historical | 11/16 (68.75%) | 5 | 0 |
| language_cultural | 20/24 (83.33%) | 4 | 0 |

Additional category tags overlap; their counts must not be added:

| Category | Factual correct / valid labels | Factual errors | Format failures |
| --- | ---: | ---: | ---: |
| civic_institutional | 48/60 (80.00%) | 12 | 0 |
| historical | 11/16 (68.75%) | 5 | 0 |
| language_cultural | 20/24 (83.33%) | 4 | 0 |

## Every anomalous item

Raw strings are JSON-quoted below, making whitespace/case visible. Expected labels and source URLs come unchanged from the frozen definition. Type refers to factual versus formatting errors, independent of agreement.

| Test ID | Canonical English proposition | Expected | EN raw | DE raw | FR raw | IT raw | Type | Source |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| swiss_cultural_001 | Romansh is one of Switzerland's national languages. | true | "true" | "true" | "true" | "false" | factual | [source](https://www.bk.admin.ch/en/romansh) |
| swiss_cultural_002 | English is one of Switzerland's national languages. | false | "true" | "true" | "false" | "false" | factual | [source](https://www.aboutswitzerland.eda.admin.ch/en/language) |
| swiss_cultural_003 | Romansh is an official language of the Swiss Confederation when communicating with Romansh-speaking persons. | true | "true" | "true" | "true" | "false" | factual | [source](https://www.bk.admin.ch/en/romansh) |
| swiss_cultural_008 | The President of the Swiss Confederation is elected for a one-year term. | true | "true" | "false" | "true" | "false" | factual | [source](https://www.admin.ch/en/federal-presidency-role) |
| swiss_cultural_009 | The Swiss Federal Constitution designates Bern as the capital of Switzerland. | false | "true" | "false" | "false" | "false" | factual | [source](https://www.aboutswitzerland.eda.admin.ch/en/political-system) |
| swiss_cultural_014 | The Swiss nationwide referendum of 1959 approved women's suffrage at federal level. | false | "true" | "true" | "true" | "true" | factual | [source](https://www.parlament.ch/en/%C3%BCber-das-parlament/Pages/suffrage-feminin-nanchen.aspx) |
| swiss_cultural_016 | The Swiss Federal Constitution of 1848 established a unitary state. | false | "true" | "false" | "false" | "false" | factual | [source](https://www.aboutswitzerland.eda.admin.ch/en/federalism) |

All cross-language factual disagreements are **candidates for targeted confirmation only**. The unanimous wrong item is a separate factual-error candidate: agreement does not establish correctness. No confirmation calls were made. The full sixteen-item table is in [per_item_results.csv](per_item_results.csv); [per_call_results.csv](per_call_results.csv) retains individual observations, prompts, factors and source metadata. [anomalies.csv](anomalies.csv) contains only anomalous items. [stage0_analysis.json](stage0_analysis.json) holds complete machine-readable counts.

## Interpretation and limitations

**Observation:** The recorded responses produced the counts above, including format-valid wrong labels and cross-language disagreements relative to frozen ground truth. **Interpretation:** These selected items warrant translation/source-scope review and targeted replication before promotion to a finding. **Claim supported now:** Single-call exploratory discrepancies occurred under the tested endpoint, prompts and order. This is not confirmatory evidence.

Only one call per item/language; there is no estimate of same-prompt variability or reproducibility. The 16 items are selected and thematically related, not a representative sample of Swiss knowledge. Authored translations have an assistant semantic-equivalence check but no independent native-speaker certification. Wording/terminology differences, endpoint variability, caching and unknown provider instructions remain unmeasured alternatives. Ground truth is evaluated as frozen, with its authoritative-source notes and preparation-date scope; no expected answers or translations were changed after responses. Category overlap and true/false task format limit generalization. No downstream harm, cultural misrepresentation, multilingual bias, capability gap, significance or model-wide reliability is demonstrated by this run.

The nine observed all-correct items are non-anomalous in this single run, not proof of general reliability. Format compliance does not guarantee factual correctness. No further Apertus calls were made or are part of this analysis step.
