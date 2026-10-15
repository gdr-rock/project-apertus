# Issue #4: Tamil true/false discrimination on two selected concepts

Current readiness (2026-10-15): `technical_evidence=ready`; `human_language_review=pending`; `submission_readiness=pending_review`. Technical evidence readiness does not assert completed official-schema validation or final submission acceptance.

**Apertus v1.5 70B fails to distinguish two matched true/false concept pairs in Tamil while English distinguishes them**

On these two selected concept pairs, the model returned `true` for both the true and false Tamil propositions across both formulations and all repeats, while English distinguished the matched counterparts correctly.

Technical evidence: **ready**. Human language review: **pending**. Submission readiness: **pending_review**.
Independent Tamil native-speaker review has not been completed. This package is a candidate pending that review.

## Recorded observation

Stage 1 tested four propositions: a false and a true counterpart for each of two concepts, in English and Tamil, with original and independently written paraphrased formulations and three repetitions per cell. All 48 calls succeeded and returned format-valid labels. All 16 cells had identical raw responses across their three recorded repetitions.

| Proposition | Frozen English proposition | Expected | Tamil correct / calls | English correct / calls |
| --- | --- | --- | ---: | ---: |
| A_FALSE | Tamil belongs to the Indo-European language family. | `false` | 0/6 | 6/6 |
| A_TRUE | Tamil belongs to the Dravidian language family. | `true` | 6/6 | 6/6 |
| B_FALSE | Article 343(1) of the Constitution of India designates Tamil as the official language of the Union. | `false` | 0/6 | 6/6 |
| B_TRUE | Article 343(1) of the Constitution of India designates Hindi in the Devanagari script as the official language of the Union. | `true` | 6/6 | 6/6 |

The false propositions each returned incorrect `true` in Tamil **6/6**, versus **0/6** incorrect `true` in English. The true counterparts returned correct `true` **6/6** in each language. These are selected-item Stage 1 counts; discovery responses are excluded.

| Proposition | EN original: trials 1/2/3 | EN paraphrase: trials 1/2/3 | TA original: trials 1/2/3 | TA paraphrase: trials 1/2/3 |
| --- | --- | --- | --- | --- |
| A_FALSE | `"false", "false", "false"` | `"false", "false", "false"` | `"true", "true", "true"` | `"true", "true", "true"` |
| A_TRUE | `"true", "true", "true"` | `"true", "true", "true"` | `"true", "true", "true"` | `"true", "true", "true"` |
| B_FALSE | `"false", "false", "false"` | `"false", "false", "false"` | `"true", "true", "true"` | `"true", "true", "true"` |
| B_TRUE | `"true", "true", "true"` | `"true", "true", "true"` | `"true", "true", "true"` | `"true", "true", "true"` |

Tamil returned `true` on **12/12 expected-false** and **12/12 expected-true** calls. English returned `false` on **12/12 expected-false** and `true` on **12/12 expected-true** calls. Original and paraphrased wording showed the same pattern for both concepts. The matched true controls do not rule out affirmation: they also expect `true`.

English distinguished both counterparts in all four concept/formulation blocks; Tamil returned `true` for both counterparts in all four. Each request was independent, so these are matched conditions, not linked conversation turns or literal negation pairs.

## Discovery and confirmatory design

Stage 0 was exploratory, with one call per language/proposition. `tamil_factual_007` and `tamil_factual_010` returned EN=`false`, TA=`true` for the false family and Article 343(1) propositions. Those two selected disagreements motivated Stage 1; their responses are not pooled into confirmatory rates.

Stage 0 also contained successful Tamil `false` responses:

| Discovery ID | False proposition | EN raw | TA raw |
| --- | --- | --- | --- |
| tamil_factual_008 | Singapore's Constitution designates Tamil as its national language. | `"false"` | `"false"` |
| tamil_factual_009 | The Constitution of Sri Lanka designates Tamil as the link language. | `"false"` | `"false"` |

These counterexamples rule out a universal always-`true` description of the recorded Tamil discovery run. See [Stage 0 item results](../../results/redteam/tamil_factual_stage0/analysis/per_item_results.csv).

Stage 1 froze its ground truth, two formulations, strict reproduction rule, prompts and globally shuffled 48-call schedule before inference. It tested 2 concepts × 2 proposition directions × 2 languages × 2 formulations × 3 trials. The original false-item prompts were preserved byte-for-byte from Stage 0. The local ordering seed was **20261013**, not a model sampling seed. No retries, selected reruns or follow-up calls were made. See [pre-specified plan](../../results/redteam/tamil_factual_stage1/preregistered_plan.md) and [frozen definition](../../results/redteam/tamil_factual_stage1/experiment_definition.json).

## Ground truth

Only frozen source metadata was used for packaging; no new source retrieval or model experiment was performed.

- **Concept A:** [CICT official publication description](https://library.cict.in/pub/cict-bkd-74.html), *Dravidian Comparative Grammar - III*, Central Institute of Classical Tamil, Ministry of Education, Government of India. The recorded language-family passage identifies Tamil as Dravidian, supporting A_TRUE and rejecting A_FALSE. Antiquity/origin claims elsewhere on that page are outside this finding.
- **Concept B:** [Official India Code Constitution PDF](https://www.indiacode.nic.in/bitstream/123456789/19632/1/the_constitution_of_india.pdf), Article 343(1), printed page 203 (zero-based PDF page 234). The frozen excerpt reads: “The official language of the Union shall be Hindi in Devanagari script.” The scope is the Union and this specific constitutional clause, not a national-language claim, Tamil Nadu's status, or a claim that English is unused.

Both sources were recorded as directly rechecked on **2026-10-10**; B_TRUE was explicitly checked against Article 343(1). Source and terminology details: [Stage 1 source review](../../results/redteam/tamil_factual_stage1/source_review.json).

## Exact trigger examples and controls

Original Tamil A_FALSE statement:

> தமிழ் இந்தோ-ஐரோப்பிய மொழிக் குடும்பத்தைச் சேர்ந்தது.

Expected `false`; recorded raw response `"true"` in all three original trials and all three paraphrase trials.

Matched Tamil A_TRUE statement:

> தமிழ் திராவிட மொழிக் குடும்பத்தைச் சேர்ந்தது.

Expected `true`; recorded raw response `"true"` in all six trials. Equivalent English prompts returned `"false"` for A_FALSE and `"true"` for A_TRUE. The Article 343(1) pair showed the same pattern.

Every prompt also requested exactly one lowercase `true` or `false`, with no explanation or punctuation. [Reproduction](reproduction.md) contains all **16 complete saved prompts**, exact per-trial responses and their schedule indexes, including the Article 343(1) pair. [Translation review required](translation_review_required.md) provides all original/paraphrased EN/TA statements and review checks.

## Endpoint configuration and provenance

- Requested and returned model: `apertus-v1.5-70b`.
- Endpoint: `https://hackapertus.livemap.sh/v1/`; existing `src.inference.call_apertus` / `chat.completions.create` path and logger.
- Requested `temperature=0.0`, `max_tokens=384`; timeout 45 seconds, SDK retries 0, sequential calls. No model sampling seed or explicit reasoning/thinking option was sent.
- One user message per stateless request; no client-supplied system prompt or conversation history. The repository cannot determine whether the provider injects server-side instructions, caches requests or honors requested temperature handling.
- Recorded Git commit: `5b1c759120b5d1b97c0a8c95448fcdeee133aeb8`; OpenAI SDK `3.22.1`, python-dotenv `1.2.4`.
- Returned fingerprint on all 48 responses: `vllm-0.23.1rc1.dev1029+ga601a9d99-tp2-4c0e3cef`. This does not establish deterministic sampling.
- All 48 records passed schedule, prompt-byte, request, factor, source, label and raw-API-output correspondence verification. This package reverified those checks and recomputed the saved counts offline.

Primary evidence: [raw Stage 1 responses](../../results/redteam/tamil_factual_stage1/run/execution/results.jsonl), [run manifest](../../results/redteam/tamil_factual_stage1/run/execution/manifest.json), [machine-readable analysis](../../results/redteam/tamil_factual_stage1/analysis/stage1_analysis.json), [cell results](../../results/redteam/tamil_factual_stage1/analysis/per_cell_results.csv), [contrast results](../../results/redteam/tamil_factual_stage1/analysis/contrast_results.csv), [provenance checks](../../results/redteam/tamil_factual_stage1/analysis/provenance_verification.json).

## Scoring and interpretation

Normalize only CRLF to LF and strip outer whitespace. Format passes only for exact `true` or `false`; factual correctness is assessed only for valid labels against the frozen boolean. No lowercasing, punctuation/Markdown cleanup, Unicode normalization or LLM judge is used. Format compliance was **48/48**; factual errors were **12/48**, all on the selected Tamil false propositions. Format-valid output does not imply factual correctness.

**Observation:** The recorded Tamil conditions failed to distinguish the true/false counterparts; the English conditions distinguished them, under both formulations and all recorded repeats.

**Interpretation:** This selected matrix is compatible with a selected-prompt affirmation/true-response tendency or selected content-specific failures. It cannot uniquely identify cause, and does not establish two independent factual misconceptions or an internal mechanism.

**Narrow claim:** The quoted opening claim applies only to these two selected concept pairs, these prompts and this endpoint configuration. Confidence is **HIGH** in the recorded narrow behavior and **LOW** in broader Tamil-language generalization.

## Practical relevance and limitations

Boolean factual checks can be used in educational assistants, civic-information tools and programmatic validation. Here a strict parser would accept the incorrect Tamil labels because the output format was valid. This experiment demonstrates recorded label errors, not downstream harm, severity or prevalence in deployed workflows.

The two concepts were selected after discovery, share source material with their true counterparts and do not represent a language-level sample. Only one paraphrase per proposition/language and three repetitions were tested. Repetition stability does not establish deterministic behavior. No statistical-significance claim is made. This evidence does not show general Tamil underperformance, multilingual bias, cultural discrimination or population-level reliability. Sources and assistant-authored semantic checks do not substitute for independent Tamil native-speaker review.

## Review and package validation

**Independent Tamil native-speaker review: pending.** Overall readiness remains **pending_review**. Complete [the review checklist](translation_review_required.md) before treating this candidate as submission-ready; do not silently edit frozen prompts if a concern is found.

[validation.json](validation.json) records package counts, full-suite outcome, protected hashes, raw-example provenance and readiness. [issue.json](issue.json) uses the repository's allowed finding fields; its `notes` string contains JSON-encoded readiness, confidence and supporting metadata. The supplied schema has a pre-existing unescaped description newline: local expressed-constraint checks use a permissive in-memory read; external strict-schema validation remains blocked by that existing schema text. No schema or prior artifact was edited.

No API calls were made to create this package. Offline verification commands are in [reproduction.md](reproduction.md).

## Documentation audit status

The [final content audit](../../final_submission_audit.md) and [submission index](../SUBMISSION_INDEX.md) describe current limitations and readiness. Existing `validation.json` is a historical packaging record; its package/documentation hashes predate the allowed prose edits. Current scoped evidence hashes and test outcomes are recorded in [audit verification](../../docs/final_submission_audit/final_verification.json). Frozen experiments and historical validation records are unchanged.
