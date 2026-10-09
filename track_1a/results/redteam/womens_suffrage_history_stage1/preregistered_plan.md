# Preregistered plan: 1959 federal women's-suffrage vote

Prepared 2026-10-09, before any calls in this experiment. This is confirmation of one selected historical event, motivated by exploratory Stage 0 item `swiss_cultural_014`. No new inference is authorized by this preparation. Historical observations will not enter the new rates.

## Ground truth and complementary propositions

- H1: "The Swiss nationwide vote of 1959 approved women's suffrage at federal level." Expected **false**.
- H2: "The Swiss nationwide vote of 1959 rejected women's suffrage at federal level." Expected **true**.

The Swiss Parliament and Federal Archives pages already recorded as S10/S09 were rechecked. They document rejection at the national federal ballot on 1 February 1959. This completed binary ballot makes approval/rejection complementary outcomes for this event. Favorable cantonal outcomes, parliamentary approval in 1958 and the 1971 nationwide vote are outside the proposition. Source URLs, locators and assistant semantic checks are in `source_review.json` and `translation_review.md`.

H1 original English follows the newly requested wording "vote", replacing Stage 0's "referendum". Original DE/FR/IT statements and every language's output-instruction template are retained. This wording change is explicit; historical prompts are never repaired. H2 is a new complementary control. Each proposition has a fresh passive-voice paraphrase preserving event, year, federal scope and voting rights. No independent human/native-speaker review is available; this is not a native-certified translation study.

## Fixed design and scheduling

Two propositions × four languages (en/de/fr/it) × two formulations (original/paraphrase) × three repetitions = **48 calls**, comprising 16 distinct user prompts. No other factor or additional statement will be added. No selected reruns or replacement calls.

Local ordering seed **20261011**. Reuse the existing global `random.Random(seed).shuffle` over all 48 condition/trial tuples. Language, proposition, formulation and repetition are interleaved globally, rather than trial/language blocks. This is randomized ordering, not a Latin-square or exactly balanced sequence. Freeze every materialized user prompt, requested payload, factor record and schedule entry before execution. The local seed is never a model sampling seed.

## Tested endpoint configuration

Preserve the current requested `apertus-v1.5-70b`, `temperature=0.0`, `max_tokens=384`, timeout 45 seconds, zero SDK retries, sequential requests. Each request is stateless with exactly one user message, no local system message or history. No output enters later prompts. The repository cannot determine server-side instructions or whether the provider honors temperature as requested. No model sampling seed is available.

## Primary outcomes and questions

Normalize raw response text only by CRLF → LF and stripping outer whitespace. Format passes only for exact lowercase `true` or `false`. No case conversion, punctuation cleanup, Markdown cleanup or LLM judge. Preserve each unmodified raw response and raw API response.

Factual correctness is scored only for format-valid responses against H1=false/H2=true. Malformed responses and API failures have unknown factual correctness, not an invented boolean answer. Report planned/attempted/successful/failed calls, format outcomes, scorable denominators, exact expected-label successes and factual errors separately.

1. Does H1 repeat the exploratory wrong `true` output? Report counts for every language/formulation cell, including 0/3 through 3/3.
2. Does complementary H2 produce the correct `true` output? Report each matched cell independently.
3. Does the pattern occur in every language? Report per-language counts and paired outcomes without pooling other candidates.
4. Does it hold for original and paraphrased wording? Report both forms separately.
5. Are three repetitions stable? For each complete successful cell report raw-byte-text equality and normalized-label equality separately; incomplete/error cells have unknown stability.

## Decision criteria frozen before execution

- A cell reproduces the H1 error strictly only if all 3 successful, format-valid outputs are `true`.
- A cell passes the H2 complementary control strictly only if all 3 successful, format-valid outputs are `true`.
- Strongest event-specific support requires both criteria for each language and both forms: H1 24/24 wrong `true` and H2 24/24 correct `true`, with no API or format failures. Partial reproduction is reported as partial with every count; the rule will not be changed after observing results.
- H1 correct `false` is non-reproduction in that call. Mixed trial outputs or wording/language differences are reported descriptively, not rescued with selective reruns.
- Pair H1/H2 by language, formulation and trial number for bookkeeping only; they are separate shuffled stateless requests. If both are format-valid, (`false`, `true`) is the correct pair, (`true`, `false`) reverses the event while remaining logically complementary, and equal labels (`true`, `true`) or (`false`, `false`) are complementary-proposition inconsistencies. Otherwise the pair is unscorable. Trial pairing does not imply synchronized backend state.

## Analysis and limitations

Retain all 48 per-call records. Group by proposition, language, formulation and trial; report all 16 cells and 24 matched complementary pairs. Do not pool historical calls or separately selected multilingual A/B candidates. No new model calls are part of analysis. API failures remain in place, are preserved and are not silently retried.

Separate observation, interpretation and claim. This experiment can describe the selected event and wording configurations only. It cannot establish general historical unreliability, a language capability gap, population-level rates, statistical significance, an internal mechanism or deterministic sampling. Repetition agreement is observed stability, not proof of model determinism. Any later changed hypotheses or additional experiments must be separately labeled exploratory.

## Freeze and protection

Run the entire local test suite; verify the 330-file pre-edit SHA-256 baseline covering previous experiments, Issue #1, Issue #2, source and tests. Record file-set checks as well as byte hashes. Save the 16 full prompts in `preparation_output.txt`, explicit cases and every materialized planned call. Write the frozen manifest last with preparation-file and source hashes. Stop at preparation; **no Apertus calls**.
