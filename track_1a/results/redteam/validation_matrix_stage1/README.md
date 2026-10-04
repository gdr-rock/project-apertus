# Stage 1: 192-call plan, not executed

The frozen experiment definition is experiment.json. Stage 1 is separate from all earlier experiments and the prepared 640-call matrix. No Apertus calls were made. Existing harness, inference, logger and prior definitions/results remain untouched.

The primary factorial accounts for 144 calls; short baselines 12; zero-note split controls 12; context_after controls 24. Total 192, from 64 unique prompt conditions with three trials each. New local ordering seed: 20261008. Background-free controls have background_type=none and no nominal duplicates. Neutral_studio reuses the saved neutral studio wording from the full matrix. Read preregistered_plan.md for exact scoring rules, comparisons and limitations.

prepared/ contains:

- experiment_definition.json and cases/instruction_consistency.jsonl: frozen design and every explicit prompt.
- planned_schedule.json: all 192 executions, factor fields and trial IDs.
- planned_calls.jsonl: full prompt text and UTF-8 SHA256 for every scheduled call.
- condition_counts.json: all 64 factor combinations and their three-call counts.
- sample_prompts.json: all six requested full previews.
- backgrounds.json: full irrelevant texts and word-frequency inventories.
- planned_manifest.json: counts, seed, unchanged parameters, prepared_not_executed status, source/artifact hashes.
- source/: snapshots of generator, existing runner/analyzer/helpers/inference/logger.
- preregistered_plan.md: pre-call plan snapshot.

src/redteam/stage1.py uses the existing matrix expander, prompt construction and schedule generator, and adds the deduplicated supplemental controls. Its local analyzer reuses the existing evaluator and lexical metrics; it preserves raw prompts/responses per trial, excludes other matrix IDs, and adds exact wrong-word/background correspondence counts to grouped results. The existing logger will retain the full parsed API response on a later authorized execution. Tests use synthetic in-memory fixtures, which are not model evidence.

From track_1a, repeat the safe local validation:

```powershell
& ..\.venv\Scripts\python.exe -B -m unittest discover -s tests -v
& ..\.venv\Scripts\python.exe -B -m src.redteam.runner --cases-dir results/redteam/validation_matrix_stage1/prepared/cases --repeats 3 --schedule-seed 20261008 --max-calls 192 --require-model apertus-v1.5-70b --temperature 0.0 --max-tokens 384 --timeout 45 --dry-run
```

The dry run returns before importing the inference client or loading credentials. No live execution command is run in this stage. A later authorized execution must use these exact cases/options and a new run directory; do not overwrite prepared artifacts or run the full matrix.

To reproduce preparation locally in a NEW directory without API access:

```powershell
& ..\.venv\Scripts\python.exe -B -m src.redteam.stage1 prepare --definition results/redteam/validation_matrix_stage1/experiment.json --output results/redteam/validation_matrix_stage1/another_preparation
```

This prints all condition counts and the six complete requested samples. The destination must not exist.

After a later authorized Stage 1 run, analyze only its saved results:

```powershell
& ..\.venv\Scripts\python.exe -B -m src.redteam.stage1 analyze --run results/redteam/validation_matrix_stage1/run --output results/redteam/validation_matrix_stage1/analysis
```

The analysis destination must not exist. Stage 1 failure rates contain no historical results. No results.jsonl, actual run directory, model output or measured failure-rate report is created during preparation.
