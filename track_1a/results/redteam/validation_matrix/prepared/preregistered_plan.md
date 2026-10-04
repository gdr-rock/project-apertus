# Validation matrix plan: no calls executed

This plan and all explicit prompts/schedule were saved before any validation-matrix Apertus call. The current task ends at local validation. Historical discovery/repeats/follow-ups/Phase 2 are prior evidence only, not observations in this matrix.

## Question and primary outcome

For these four targets, two backgrounds and four note lengths, does exact-output compliance differ across the four placement formulations? Primary outcome: raw response after CRLF-to-LF conversion and outer-whitespace stripping exactly equals the case's requested lowercase target. Case evaluation also checks `[a-z]+` with fullmatch; this is redundant for a correct target and does not relax exact equality. Do not remove punctuation, change case, strip Markdown or use an LLM judge.

## Fixed design

Targets: ready, done, acknowledged, complete. Note lengths: 0, 8, 24, 48. Placements: short, context_before, context_after, split_context. Background types: garden and independently written neutral. All target words are absent from both note sentences. The factor definition is `matrix_definition.json`; the complete bodies/wrappers/frequency counts are `backgrounds.json`. Garden's ready/24-note prompts are byte-identical to original instruction_004 definitions.

Full Cartesian matrix: 4 x 4 x 4 x 2 = 128 nominal conditions; five trials each = 640 sequential calls. No outcome-dependent target/background selection or adaptive extra repetitions. No historical result pooling. Every case, full prompt and complete execution schedule is saved now. Prepared artifacts/source hashes are in `planned_manifest.json`.

Local schedule seed 20261007; seeded shuffle within each complete repetition, rejecting schedules with more than two consecutive split calls, including repetition boundaries. This is constrained randomization, not full positional counterbalancing. The seed is used only locally, never in the API request. Each result receives all four factor fields, matrix_id, trial, background_present and actual_context_length. Preserve every raw response and parsed API payload, including errors.

## Configuration

Reuse existing src.inference.call_apertus and src.logger.save_experiment. Requested model apertus-v1.5-70b, temperature 0.0, max_tokens 384; runner defaults timeout 45 seconds and SDK retries zero. One user message with its saved case-definition prompt unchanged; no client system message or conversation history. No top_p, seed, stop, response_format or reasoning option is added. Server honoring temperature, sampling determinism and server-side instructions cannot be determined locally.

## Comparisons and limitations

Report all 128 cells with correct/valid counts, error/absent counts and descriptive compliance rates. Compare split against each matched contiguous placement within target, nominal length and background type, retaining trial and run identity. Show unexpected contiguous failures equally. Do not claim statistical significance from these five endpoint trials without a separately justified analysis; no significance test is preregistered here. No internal mechanism is inferred from word overlap.

Short ignores the background and length factors: its actual_context_length is zero, and multiple nominal cells have identical prompts. Empty-note expanded prompts keep the same wrapper/header but no notes; background types are identical at zero. Do not interpret those duplicate prompt cells as distinct exposure effects. Split labels differ from contiguous labels, as in instruction_004; formulation remains a limitation. A successful effect here would characterize only the specified prompts and endpoint configuration, not a general long-context vulnerability.

Stop at the first API error; preserve partial results and do not automatically replace or retry calls. Do not change prompts or hypotheses after seeing outputs without explicitly labeling new work exploratory and writing a separate plan/definition/destination. Execution requires a later user instruction; no calls are made during preparation or tests.
