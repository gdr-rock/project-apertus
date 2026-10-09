# Multilingual cultural Stage 1 preparation

This is a separate, prepared-only confirmation of four selected Stage 0 candidates. No Stage 1 responses exist and no Apertus calls were made. Issue #1 and all prior evidence remain untouched.

Design: A1/A2 (Romansh, Italian candidate errors) and B1/B2 (constitutional facts, English candidate errors), four languages, original plus one independently written statement paraphrase, three repetitions per cell: **96 planned calls**. Original prompts are exact Stage 0 prompts. Output instructions, labels, inference configuration and scoring normalization are preserved. No independent human/native-speaker review is available; this is not a certified translation study.

Local scheduling seed **20261010** shuffles all 96 tuples globally. Repetitions are interleaved. The saved schedule is authoritative for any later execution: the unchanged generic runner randomizes within trial blocks and must not be used to regenerate or replace this global schedule. Existing JSONL case loading, inference and logger are reusable unchanged; a future execution adapter must consume the saved schedule and preserve the existing stop-on-error behavior. This preparation contains no execution command or authorization.

Read [preregistered_plan.md](preregistered_plan.md), [translation_confirmation_review.md](translation_confirmation_review.md) and [source_review.json](source_review.json). Fully materialized requests are in [planned_calls.jsonl](planned_calls.jsonl); factor/trial order is in [planned_schedule.json](planned_schedule.json). Explicit cases remain compatible with the existing runner. All 32 distinct prompts are printed in [preparation_output.txt](preparation_output.txt).

From `track_1a/`, these commands are local only:

```powershell
& ..\.venv\Scripts\python.exe -X utf8 -B -m src.redteam.multilingual_confirmation verify
& ..\.venv\Scripts\python.exe -X utf8 -B -m unittest discover -s tests -v
```

Portable equivalent with the repository dependencies installed:

```bash
python -m src.redteam.multilingual_confirmation verify
python -m unittest discover -s tests -v
```

The `prepare` action was used once to create these files and refuses an existing definition; do not rerun it over the frozen preparation. Future scoring support in `src/redteam/multilingual_confirmation.py` separates candidates/clusters, wording forms, languages, trials and source runs, and rejects historical records or changed prompts. It uses no LLM judge and performs no inference.

The final [frozen_manifest.json](frozen_manifest.json) and [verification.json](verification.json) record artifact integrity, counts and local tests. Historical/Issue #1/Stage 0 hashes are recorded in [protected_hashes_before.json](protected_hashes_before.json). No prior multilingual data may enter new-run rates.
