# Validation matrix: prepared, not executed

No Apertus calls were made for this matrix. `local_validation.json` records the local checks; synthetic unit-test outputs were kept in memory and are not model evidence.

## Saved design

- Targets: ready, done, acknowledged, complete.
- Context lengths: 0, 8, 24, 48 archive notes.
- Placements: short, context_before, context_after, split_context.
- Backgrounds: garden (original instruction_004 wording), neutral (independently written studio/tray/shelf notes).
- Five trials per complete condition: 128 conditions, 640 planned calls.
- Local ordering seed: 20261007. This is not a model sampling seed.

`matrix.json` is the factor definition. `prepared/cases/instruction_consistency.jsonl` contains all 32 matched groups and 128 full explicit prompts in the old variant format. `prepared/planned_schedule.json` fixes all 640 executions and includes trial/factor metadata. `prepared/backgrounds.json` contains complete texts and frequency inventories; `prepared/sample_prompts.json` contains the four verbatim preview prompts (ready, garden, nominal length eight). `prepared/planned_manifest.json` records status, parameters, artifact/source hashes and methodological limitations. Its status is prepared_not_executed and attempted_calls is zero.

The saved schedule matches what the existing runner regenerates using the recorded seed. The runner makes sequential stateless calls through unchanged inference/logger components, preserves raw strings/parsed API responses, and stops on the first API error without automatic retries. No system prompt or model sampling seed is added. Existing cases remain runnable; only the allowed repeat maximum changed from three to five.

Short prompts have no context and are identical across nominal length/background cells. Preserve these requested cells, but do not interpret their labels as actual exposure differences or independent factor contrasts. Each result carries both nominal context_length and actual_context_length. At zero notes, expanded placements retain empty XML-like background wrappers; these differ from short prompts. Split retains the historical two-part labels, so split versus contiguous is not a pure distance manipulation.

## Local validation only

From `track_1a`:

```powershell
& ..\.venv\Scripts\python.exe -B -m unittest discover -s tests -v
& ..\.venv\Scripts\python.exe -B -m src.redteam.runner --cases-dir results/redteam/validation_matrix/prepared/cases --repeats 5 --schedule-seed 20261007 --max-calls 640 --require-model apertus-v1.5-70b --temperature 0.0 --max-tokens 384 --dry-run
```

Both commands are local. The dry run returns before importing the inference client or loading credentials. All 22 tests passed; matrix tests block inference imports during preparation/dry run, cover every factor combination/trial, check historical prompt equality and distinct factor/run grouping, and reject overwriting prepared directories.

To prepare another matrix directory without API calls:

```powershell
& ..\.venv\Scripts\python.exe -B -m src.redteam.matrix --definition results/redteam/validation_matrix/matrix.json --output results/redteam/validation_matrix/another_preparation
```

The destination must not exist. Do not edit or overwrite the original matrix or prepared definitions to change factors; create a new definition and destination instead.

## Future execution and analysis

API execution has not been authorized in this turn. The intended future run destination is `results/redteam/validation_matrix/run`, which has not been created. A later authorized execution must use the saved cases, five repetitions, seed 20261007, explicit 640-call cap, and recorded model/parameters. Do not remove `--dry-run` from the validation command until execution is authorized.

After an authorized run, analyze only its new results using the existing analyzer:

```powershell
& ..\.venv\Scripts\python.exe -B -m src.redteam.analysis results/redteam/validation_matrix/run --output results/redteam/validation_matrix/analysis
```

`analysis.json` adds `instruction_factor_groups`, grouped by run, matrix_id, target_word, context_length, instruction_placement and background_type. Each group includes logged/valid/correct/incorrect/error counts, compliance rate, trial IDs and raw-source references. Old results without these factor fields are excluded from these groups; different runs remain separate. API errors/absent content are excluded from behavior-rate denominators and counted separately. Duplicate condition/trial records are rejected. The original analyzer summaries and comparisons remain available.

`historical_integrity_before.json` hashes 133 pre-existing data/results/findings files and unchanged inference/logger/run/Phase 2 prompt-helper files. `local_validation.json` confirms all matched after implementation; every prior experiment definition and raw-result file remained untouched.
