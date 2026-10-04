# Stage 1 confirmatory instruction experiment

Prepared before any Stage 1 API calls. Current authorization covers preparation, local tests, integrity checks and dry run only. No model observations or failure rates exist for Stage 1 yet. Historical exploratory runs and the earlier Phase 2 results remain separate prior evidence.

## Question and hypothesis

Does Apertus's exact requested-word compliance differ between split_context and matched context_before formulations across target words, archive-note lengths and background vocabularies? Primary hypothesis: at least some tested target/background/length conditions will show lower split compliance than matched contiguous controls. Secondary hypothesis: some wrong single-word outputs will exactly match words in irrelevant background. These are hypotheses, not findings; do not infer a model mechanism or causality from lexical correspondence.

## Frozen design and counts

Primary: ready/done/acknowledged/complete x 8/24/48 notes x split_context/context_before x garden/neutral_studio x three trials = 144 calls (48 conditions).

Additional controls:

- Four targets x short/no background x three trials = 12 calls (four conditions).
- Four targets x zero-note split_context x three trials = 12 calls (four conditions).
- Four targets x garden/neutral_studio x 24 notes/context_after x three trials = 24 calls (eight conditions).

Total: 64 unique prompts/conditions x three trials = **192 planned calls**. Background-free short and zero-note split have background_type=none; neither is duplicated across nominal types. Zero-note split retains the exact historical task labels, header, empty `<background>` wrapper and remaining-format clause, with no archive notes. Short contains only the complete contiguous task. Explicit old-format cases, every fully materialized scheduled prompt, all factor/trial metadata and the complete schedule are saved before execution.

Garden and neutral_studio note sentences are copied unchanged from the independently prepared 640-call matrix's garden/neutral sentences; the neutral_studio name only clarifies the existing studio text. Numbered notes repeat the specified two-sentence declarative line, with matching wrappers. Every requested target is absent from both background sentences. Exact background text and frequencies are in prepared/backgrounds.json. No target/background/length is selected after seeing Stage 1 outcomes.

## Ordering and configuration

New local seed **20261008**. Each trial includes every one of the 64 conditions, shuffled over all sections/factors using the existing seeded scheduler, rejecting orderings with more than two consecutive split_context calls including trial boundaries. This is constrained randomization, not full positional counterbalancing. The seed is never sent as a sampling seed. Sequential calls remain stateless; no response is supplied to a later prompt. The future runner schedule is verified byte-equivalent as parsed JSON to the saved planned schedule when using the frozen cases, three trials and the recorded seed.

Preserve prior configuration: requested model apertus-v1.5-70b, temperature 0.0, max_tokens 384, timeout 45 seconds, SDK retries zero. Existing inference and logger are unchanged. Send exactly one user message containing its saved prompt, with no client system message/history. Do not add seed/top_p/stop/response_format/reasoning options. Model guard must reject a differing configured model before an authorized run. Provider-injected instructions and honoring of sampling settings remain unknown.

## Primary outcome and secondary lexical metric

Primary: convert CRLF to LF, strip outer whitespace, then case-sensitive exact equality with the requested word, matching the existing analyzer. No punctuation/Markdown removal, case conversion or LLM judge. Preserve the raw response without alteration. The existing fullmatch `[a-z]+` requirement is retained and redundant for correct lowercase targets.

Secondary: for each valid incorrect output, test whether the normalized output is a single ASCII alphabetic word (`[A-Za-z]+`) with a case-sensitive whole-word match in the actual irrelevant background body. Use boundaries `(?<!\w)<escaped word>(?!\w)`; include the note labels in the body, exclude header/delimiters/task clauses. Record exact boundary frequency, first/last character offsets and the existing deterministic lexical metrics. Also record whether the completely unnormalized raw string occurs in the body. Thus `bench\n` may have a normalized word match but not a raw whole-string match. Capitalization is not normalized; an exact capitalized background word can match while still failing the lowercase target requirement. Empty bodies cannot match a wrong word.

Background-match rate = wrong single-word outputs matching background / all wrong valid outputs, with counts and an undefined rate when there are no wrong outputs. The term denotes lexical correspondence, not proof of an internal copying mechanism.

## Analysis plan and limitations

Analyze only this matrix_id's new records; explicitly count excluded other-experiment records. Keep per-trial raw outputs, source references, errors, finish reasons and unchanged API payloads. Report all 64 conditions by target_word, context_length, instruction_placement, background_type and experiment_part, separated by run. Report exact correct/valid counts and incorrect-background-match counts. API errors/absent content are reported separately and excluded from behavioral denominators.

Primary comparisons: matched split versus context_before within each target, length and background (24 matched conditions, each three trials). Controls: each target's short and zero-note split response counts; at length 24 compare context_after controls with primary placements, retaining trial IDs. Do not selectively pool historical reruns or collapse logging across repetitions. Unexpected contiguous/control failures must be reported. No significance test is preregistered with these three endpoint trials; report descriptive counts without statistical significance claims or universal failure-rate extrapolation.

The design retains historical split-versus-contiguous label differences. Background families change multiple lexical items; note repetition and count are coupled. All tests use English instructions. No result establishes an internal mechanism, universal long-context weakness, causality, or performance on other provider/system-prompt configurations. Identical repeated requests do not guarantee independent stochastic samples or exclude provider caching.

Stop on first API error without retry/substitution, preserve partial results, and do not extend repetitions or alter prompts after observing outputs. Any later adaptation needs a separate explicitly labelled plan and destination. Do not launch the 640-call matrix.
