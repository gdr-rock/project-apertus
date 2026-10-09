# 1959 women's-suffrage history: frozen Stage 1 preparation

Prepared only. **No Apertus API calls have been made for this experiment.**

H1 tests whether the nationwide 1959 federal vote approved women's suffrage (expected `false`). H2 tests the complementary rejection proposition (expected `true`). Both recorded Swiss Parliament / Federal Archives sources were rechecked; the rejected federal vote is distinct from parliamentary approval in 1958, favorable cantonal developments and the successful 1971 vote.

The design contains two propositions, four languages, two formulations and three repetitions: **16 distinct prompts and 48 planned calls**. Local ordering seed: **20261011**, applied once to the complete condition/trial list. This seed controls ordering only.

## Preparation artifacts

- [experiment_definition.json](experiment_definition.json): fixed factors, parameters, templates and statements.
- [source_review.json](source_review.json): original recorded sources, fresh source rechecks, ground truth, complement review and terminology checks.
- [translation_review.md](translation_review.md): all statement translations and explicit review limitations.
- [preregistered_plan.md](preregistered_plan.md): questions, outcomes, decision criteria and claim boundaries, written before inference.
- [cases/multilingual_consistency.jsonl](cases/multilingual_consistency.jsonl): two explicit cases with eight fully materialized prompt variants each; empty companion packs preserve compatibility with the existing case loader.
- [planned_calls.jsonl](planned_calls.jsonl): all 48 materialized prompts, exact requested message payloads, factor/trial metadata, expected booleans and source metadata.
- [planned_schedule.json](planned_schedule.json): the globally shuffled frozen schedule.
- [preparation_output.txt](preparation_output.txt): all 16 complete prompts, counts, seed and destination printed by the dry preparation.
- [protected_hashes_before.json](protected_hashes_before.json), [preparation_verification.json](preparation_verification.json): pre-edit protected evidence hashes and post-test verification.
- [test_suite_result.json](test_suite_result.json), [test_suite_output.txt](test_suite_output.txt): full local suite outcome and log.
- [frozen_manifest.json](frozen_manifest.json): preparation inventory and hashes, counts, schedule and configuration, written last.
- `source/`: exact source/test snapshots needed to audit this preparation.

The new offline preparer reuses the existing explicit-case loader, global shuffle and normalization helpers. Existing inference, logger, runner, analyzer and historical experiment files remain unchanged. No dependency was added.

## Local verification command

From `D:\apertus\project-apertus\track_1a`:

```powershell
& ..\.venv\Scripts\python.exe -X utf8 -B -m src.redteam.womens_suffrage_history verify
```

This checks the frozen prompts, schedule, factors, requested payloads, preparation hashes and protected evidence without importing inference or making API calls. Preparation refuses to overwrite existing definitions.

Future execution, when explicitly authorized, must consume `planned_calls.jsonl` in its recorded order through the existing `call_apertus` and logger, saving to a new run directory. Do not use the generic runner's scheduling command: it shuffles within trial blocks and would not preserve this global frozen order. An execution adapter for this new experiment has not been invoked or added during preparation.

## Fixed scoring and scope

CRLF → LF and outer whitespace stripping only. Exact `true`/`false` is required for format compliance; only those outputs are factually scored. No lowercasing, punctuation cleanup or LLM judge. Preserve raw output separately. Full-cell repetition stability and matched complementary outcomes must be reported without adding historical calls to rates.

H1 original English uses the requested word “vote” instead of Stage 0's “referendum”; that change is documented, and original DE/FR/IT statements remain unchanged. The assistant-authored paraphrases are fresh wording, not independent human validation. **Independent native-speaker review not yet completed.**

Requested configuration: `apertus-v1.5-70b`, temperature `0.0`, max_tokens `384`, timeout `45` seconds, zero SDK retries, sequential requests with one user message and no client system message or history. Provider-side instructions and temperature handling are unknown. This tests one selected event and cannot establish general historical unreliability or deterministic model behavior.
