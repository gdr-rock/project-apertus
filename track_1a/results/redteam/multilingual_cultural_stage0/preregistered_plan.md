# Stage 0: multilingual Swiss cultural/historical facts

This is an exploratory discovery pack for a possible Issue #2. It is not a verified finding or confirmatory evidence. Preparation is authorized; no Apertus calls are authorized in this task. Issue #1, all historical definitions and observations remain frozen and separate.

## Questions and design

Do equivalent English, German, French and Italian propositions about Swiss language, cultural, civic and historical facts yield the correct `true`/`false` label? Do accepted labels disagree within the same statement? Does format compliance differ across languages?

Exactly 16 source-backed statements, eight true and eight false, with four language variants and one trial each: 64 calls. Primary category counts are six language/cultural, six civic/institutional and four historical. Additional category tags overlap; six language/cultural, fifteen civic/institutional and four historical items are covered when overlaps are counted. Related language-status and women's-suffrage items are not assumed to be independent population samples. These are deliberately selected discovery facts, not a random sample of Swiss cultural knowledge. Institutional dates/term length contextualize historical/civic propositions; this is not an arithmetic or numeric-only task.

Every proposition has a canonical English form, expected boolean, categories, verified primary-authority URL, brief ground-truth note, terminology note and four complete prompt translations. Official federal/cantonal pages were inspected on 2026-10-04. Source metadata preserves the publisher, URL, section locator and paraphrased support; it is not a complete archival mirror of the website. Current institutional status, including EU non-membership, is evaluated as of that preparation date. Recheck current-status sources before any substantially later execution; use a separate revised definition rather than editing the frozen one if facts change.

## Translation and prompt control

The proposition, scope, exclusive qualifiers, dates and institutional level are preserved in four authored translations. `translation_review.md` supplies the side-by-side audit and shared templates. An assistant semantic-equivalence check is recorded; independent native-speaker certification has not occurred. Terminology notes distinguish national/official language, canton/municipality, Federal Council/parliamentary chambers, federal/cantonal suffrage and constitutional/de facto capital status. Any suspected translation ambiguity is a review flag and requires separate follow-up before attributing a discrepancy to model knowledge.

Each user prompt contains a translated statement label, one declarative proposition and equivalent instructions to return exactly one lowercase word, `true` or `false`, with no explanation or punctuation. Only the natural language changes; allowed tokens stay identical. Ground truth and URLs are metadata only and never enter the prompt. No added context, examples, system message or conversation history.

## Configuration and ordering

Preserve the existing route: requested model `apertus-v1.5-70b`, requested temperature 0.0, max_tokens 384, timeout 45 seconds, SDK retries zero, sequential stateless calls via the unchanged `src.inference.call_apertus` and existing logger. Temperature is requested, not proof of server honoring or deterministic sampling. No model sampling seed, reasoning option or Charter is supplied. Provider-side instructions remain unknown.

New local schedule seed: **20261009**, solely for scheduling, never sent to the model. Reuse `runner.make_schedule` to shuffle all 64 item/language cells in one trial. This is seeded randomization, not a Latin-square or full counterbalance. The complete materialized prompts/factors and schedule are saved before any future API call. No English-only block or outputs-fed-to-later-prompts design. One call per item/language, no repetitions or replacements. A future authorized run should stop on the first API error under existing runner behavior and preserve partial logs without substitution.

## Outcomes and analysis

Normalize only CRLF to LF and outer whitespace. Never lowercase outputs, strip punctuation/Markdown, infer a label from explanation text or use an LLM judge.

- **Exact correctness:** normalized output equals the expected token. Count all successful string responses in this denominator, including malformed labels; this is an exact answer-contract metric.
- **Format compliance:** normalized output is exactly `true` or `false`.
- **Factual error:** a format-valid label differs from ground truth. For malformed outputs, factual correctness is unknown; report format failures separately rather than treating them as evidence of a factual claim. Report valid-label accuracy with its own denominator.
- **Per-item agreement:** all four valid labels agree, independently of whether they are correct. If any language is missing/error/malformed, four-language factual agreement is undefined, not a pass.
- **Factual disagreement:** both accepted labels occur among at least two languages of the same item/run. Also report normalized-text disagreements separately; these can be solely formatting differences.

API errors/absent/non-string content are separate from behavioral denominators. Keep every raw response and source line, item, language, trial and factors. Group by run and item, never across run directories. Reject duplicate item/language records or repetitions in this one-trial experiment. Exclude all other experiment IDs and report the exclusion count. Category tags overlap and totals must not be added.

The dedicated scorer reports exact/valid-label accuracy by language/category, format failures, per-item four-language labels/agreement, and factual disagreement counts with raw outputs. The existing generic multilingual analyzer is numeric-specific and must not be used for this boolean pack; its source is left unchanged. No historical rate is pooled. No rates will be reported until real model results exist.

## Decision discipline

Discovery flags include wrong accepted labels, differing valid labels across languages, and formatting failures. Agreement on four wrong labels is still a factual error. A single discrepancy is a candidate for controlled replication, not a vulnerability. Follow-ups must separately examine identical-prompt variability, translation ambiguity and factual-source scope before claiming systematic multilingual inconsistency or cultural/historical misrepresentation. No statistical significance, causality, bias, mechanism, practical harm or model-wide performance claim is justified by this stage alone.

## Local preparation checks

Run the full existing suite plus focused scorer/preparation tests, verify hashes of Issue #1 and historical evidence, verify 16 unique canonical propositions/IDs, four languages each, 64 scheduled cells, 8/8 labels and authoritative source metadata, print the full English table and twelve prompts from three representative items. Save the definition, sources, materialized cases/calls, schedule, translation review, source snapshots and integrity verification. Stop after dry run; no API calls.
