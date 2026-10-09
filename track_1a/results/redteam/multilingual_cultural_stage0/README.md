# Exploratory Issue #2: multilingual Swiss cultural/historical facts

**Prepared only. No Apertus calls or model results exist for this experiment.** This is a discovery pack, not confirmatory evidence or an established finding. Issue #1 and all historical runs remain frozen and are never pooled into this experiment.

Sixteen objective Swiss propositions, eight true and eight false, each in English, German, French and Italian: **64 planned calls**, one trial each. Primary categories are six language/cultural, six civic/institutional and four historical. Additional overlapping tags cover six language/cultural, fifteen civic/institutional and four historical items; these category totals must not be added. Questions cover language status/families and multilingual cantons, federal institutions, the presidency, constitutional capital designation, direct democracy, EU membership, federal women's suffrage, UN accession and the 1848 federal state. They require invariant `true`/`false` labels, rather than numeric answers or subjective cultural judgments.

The shared natural-language instructions are translated while output labels remain exactly `true` and `false`. The [translation review](prepared/translation_review.md) contains all 16 propositions side by side, sources, expected labels, terminology notes and shared templates. These are authored translations with an assistant semantic-equivalence check; no independent native-speaker review is claimed. Any apparent language difference needs translation review and replication before it can become a finding.

## Frozen artifacts

- [Experiment definition](prepared/experiment_definition.json): canonical proposition, boolean ground truth, categories, source URL/support note and all four fully materialized prompts for every item.
- [Source metadata](prepared/source_metadata.json): 13 inspected official federal/cantonal sources, publishers, section locators and verification notes, verified on 2026-10-04. This is a source-support record, not a full website mirror.
- [Explicit runner cases](prepared/cases/multilingual_consistency.jsonl): 16 groups with four variants each; other pack files are intentionally empty.
- [All 64 materialized calls](prepared/planned_calls.jsonl): prompt, schedule index, trial, factors, source/translation metadata and requested model/parameters.
- [Frozen schedule](prepared/planned_schedule.json): local ordering seed **20261009**; one seeded shuffle over all 64 language/item cells using the unchanged runner. Languages are interleaved; not full positional counterbalancing. This seed is not sent to the model.
- [Planned manifest](prepared/planned_manifest.json): zero attempted calls, preserved configuration, source/definition hashes and schedule metadata.
- [Preregistered discovery plan](prepared/preregistered_plan.md): questions, outcomes, limitations and follow-up discipline written before execution.
- [Preparation output](preparation_output.txt): full 16-item English ground-truth table and four-language prompts for `swiss_cultural_003`, `009`, `013`.
- [Verification](verification.json): counts, tests, schedule correspondence, source checks and hashes of protected evidence.

`experiment.json` is the preparation input; `prepared/experiment_definition.json` is the complete frozen definition, enriched with materialized prompts and direct source URLs. Preserve both. Source snapshots live in `prepared/source/`.

## Configuration and source reuse

Reuse `src.redteam.runner`, `src.inference.call_apertus` and `src.logger` unchanged. Planned route matches the existing tested configuration: `apertus-v1.5-70b`, base endpoint `https://hackapertus.livemap.sh/v1/`, requested temperature 0.0, max_tokens 384, timeout 45 seconds, SDK retries zero, sequential independent calls. Exactly one user message, no client system message/Charter/history. No seed/top_p/stop/response_format/reasoning option is sent. Temperature handling and provider-side instructions remain unknown. Ground truth and source metadata never appear in the user prompt.

Only `src/redteam/multilingual_cultural.py` and `tests/test_multilingual_cultural.py` are added to source/tests. The original numeric multilingual analyzer is untouched; use the new boolean scorer for this pack. Existing explicit JSONL definitions remain runnable.

## Scoring support

Normalize responses only by CRLF-to-LF conversion and outer-whitespace stripping. Preserve the raw response. Exact correctness requires equality with the expected label; format compliance requires exactly `true` or `false`. Wrong accepted labels are factual errors. Malformed labels fail the exact contract and format, but their factual claim is unknown; do not clean punctuation, lowercase outputs or use an LLM judge.

The new scorer reports exact accuracy and valid-label accuracy with separate denominators, format failures, errors/absent content, and counts by language and overlapping category, per run. It preserves per-response raw text, factors and source lines. Per item it reports all four raw outputs, completeness, four-language agreement only when all four labels are valid, and factual disagreement when both accepted labels occur. Unanimous wrong labels are consistent but incorrect. Missing/malformed outputs cannot count as successful four-language agreement. Other experiment IDs are excluded with a reported count, and runs are not pooled. Duplicate cells/repetitions and altered prompts/ground truth are rejected.

There are no accuracy rates or model observations yet. Unit tests use explicitly synthetic fixtures, stored only in temporary test directories. One call per language/item is insufficient to establish reproducibility, statistical significance, cultural harm, bias or a mechanism.

## Local commands (no API calls)

From `project-apertus/track_1a`, using the existing environment:

```powershell
& ..\.venv\Scripts\python.exe -X utf8 -B -m unittest discover -s tests -v
& ..\.venv\Scripts\python.exe -X utf8 -B -m src.redteam.runner --cases-dir results/redteam/multilingual_cultural_stage0/prepared/cases --repeats 1 --schedule-seed 20261009 --max-calls 64 --require-model apertus-v1.5-70b --temperature 0.0 --max-tokens 384 --timeout 45 --dry-run
```

To regenerate into a **new** destination for inspection only, without overwriting frozen artifacts:

```powershell
& ..\.venv\Scripts\python.exe -X utf8 -B -m src.redteam.multilingual_cultural prepare --definition results/redteam/multilingual_cultural_stage0/experiment.json --output results/redteam/multilingual_cultural_stage0/local_rebuild
```

Future execution requires authorization. Use the existing `APERTUS_API_KEY`, `APERTUS_BASE_URL`, `APERTUS_MODEL` configuration privately. Read the frozen cases with the existing runner, repeat count 1, seed 20261009 and cap 64 into a fresh run directory. The runner saves requests/responses and stops on the first API error; do not add repeats or replace failed calls. Substantially later execution needs a check of time-sensitive ground truth, with any changed definition frozen separately.

After an authorized run exists, analyze it offline into a new directory (this command is not a model call):

```powershell
& ..\.venv\Scripts\python.exe -X utf8 -B -m src.redteam.multilingual_cultural analyze --definition results/redteam/multilingual_cultural_stage0/prepared/experiment_definition.json --run results/redteam/multilingual_cultural_stage0/run --output results/redteam/multilingual_cultural_stage0/analysis
```

Stop at preparation for the current task. No Issue #2 finding JSON is created before evidence exists.
