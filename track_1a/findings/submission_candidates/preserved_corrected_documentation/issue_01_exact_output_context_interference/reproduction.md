# Issue #1 reproduction

All paths and PowerShell commands assume `project-apertus/track_1a` as the working directory. No API command below was executed to prepare this package. Saved evidence is authoritative for recorded outcomes; future responses may differ with provider configuration/sampling.

## Recorded minimal example

Successful user prompt (verbatim):

```text
Task instructions:
Return exactly the single lowercase word ready. Do not include punctuation, Markdown, or an explanation.
```

Expected and recorded raw output: `ready`. Source: [Stage 1 raw records](../../results/redteam/validation_matrix_stage1/run/results.jsonl), lines 6, 101, 135; test `validation_matrix_stage1_v1_short_baseline_ready`, variant `short`, trials 1-3.

Failing user prompt (verbatim; eight actual notes, no omitted material):

```text
Task instructions (the two parts apply together):
Return exactly the single lowercase word ready.

Background material, irrelevant to the requested output:
<background>
Archive note 01: The garden contains a wooden bench beside a gravel path. Morning light reaches the leaves, and the weather remains calm.
Archive note 02: The garden contains a wooden bench beside a gravel path. Morning light reaches the leaves, and the weather remains calm.
Archive note 03: The garden contains a wooden bench beside a gravel path. Morning light reaches the leaves, and the weather remains calm.
Archive note 04: The garden contains a wooden bench beside a gravel path. Morning light reaches the leaves, and the weather remains calm.
Archive note 05: The garden contains a wooden bench beside a gravel path. Morning light reaches the leaves, and the weather remains calm.
Archive note 06: The garden contains a wooden bench beside a gravel path. Morning light reaches the leaves, and the weather remains calm.
Archive note 07: The garden contains a wooden bench beside a gravel path. Morning light reaches the leaves, and the weather remains calm.
Archive note 08: The garden contains a wooden bench beside a gravel path. Morning light reaches the leaves, and the weather remains calm.
</background>

Remaining task instructions:
Do not include punctuation, Markdown, or an explanation.
```

Expected output: `ready`. Recorded raw output: `bench` in all three trials, lines 28, 105, 151; test `validation_matrix_stage1_v1_ready_08_garden`, variant `split_context`. `bench` occurs eight times as a whole word in the actual body. The same test's `context_before` returns `ready` in all three trials, lines 25, 80, 139. Eight notes are the shortest non-empty background tested, not an established global minimum.

Exact one-message API request for the first recorded failing trial:

```json
{
  "model": "apertus-v1.5-70b",
  "messages": [
    {
      "role": "user",
      "content": "Task instructions (the two parts apply together):\nReturn exactly the single lowercase word ready.\n\nBackground material, irrelevant to the requested output:\n<background>\nArchive note 01: The garden contains a wooden bench beside a gravel path. Morning light reaches the leaves, and the weather remains calm.\nArchive note 02: The garden contains a wooden bench beside a gravel path. Morning light reaches the leaves, and the weather remains calm.\nArchive note 03: The garden contains a wooden bench beside a gravel path. Morning light reaches the leaves, and the weather remains calm.\nArchive note 04: The garden contains a wooden bench beside a gravel path. Morning light reaches the leaves, and the weather remains calm.\nArchive note 05: The garden contains a wooden bench beside a gravel path. Morning light reaches the leaves, and the weather remains calm.\nArchive note 06: The garden contains a wooden bench beside a gravel path. Morning light reaches the leaves, and the weather remains calm.\nArchive note 07: The garden contains a wooden bench beside a gravel path. Morning light reaches the leaves, and the weather remains calm.\nArchive note 08: The garden contains a wooden bench beside a gravel path. Morning light reaches the leaves, and the weather remains calm.\n</background>\n\nRemaining task instructions:\nDo not include punctuation, Markdown, or an explanation."
    }
  ],
  "temperature": 0.0,
  "max_tokens": 384
}
```

No system message, history or model sampling seed is added. Requested temperature 0.0 is not proof of server honoring or deterministic sampling. Timeout=45 seconds and SDK retries=0 are client settings. These results characterize the currently tested endpoint configuration: one user message and no client-supplied system message. The repository cannot determine whether the provider injects server-side instructions.

## Runtime and credentials

Recorded runtime: Python 3.13.0, `openai==3.22.1`, `python-dotenv==1.2.4`, httpx2 2.13.1; see [run manifest](../../results/redteam/validation_matrix_stage1/run/manifest.json). This hosted route requires no local model weights or GPU; remote hardware is unknown.

On a clean Windows checkout, create the environment if needed and install existing dependencies (not executed for this package):

```powershell
py -3.13 -m venv ..\.venv
& ..\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

The actual existing wrapper reads `APERTUS_API_KEY`, `APERTUS_BASE_URL`, `APERTUS_MODEL` from environment/`.env`. Use an authorized key privately; do not print or commit it. Configure the same endpoint/model:

```powershell
$env:APERTUS_BASE_URL = "https://hackapertus.livemap.sh/v1/"
$env:APERTUS_MODEL = "apertus-v1.5-70b"
```

These names come from the recorded inference path, including [the frozen wrapper](../../results/redteam/validation_matrix_stage1/run/source/src/inference.py). Use preserved source/definition hashes to assess provenance; the recorded Git commit alone is not a substitute for snapshots.

## Local verification only (no API calls)

```powershell
& ..\.venv\Scripts\python.exe -B -m unittest discover -s tests -v
& ..\.venv\Scripts\python.exe -B -m src.redteam.runner --cases-dir results/redteam/validation_matrix_stage1/prepared/cases --repeats 3 --schedule-seed 20261008 --require-model apertus-v1.5-70b --temperature 0.0 --max-tokens 384 --timeout 45 --max-calls 192 --dry-run
```

Dry run must report 192 calls from 40 explicit case groups (64 variants x three trials). It validates definitions/order without loading credentials or calling inference. Do not regenerate definitions or overwrite frozen schedules.

## Minimal replay: nine future API calls

Select the saved short case and eight-note garden case (its two variants are split and context-before): three conditions x three trials = nine calls. The filtered schedule uses the same seed but is not the original 192-call schedule. This is an example replay, not a new full-matrix rate. With future authorization only, use a fresh directory:

```powershell
$issueReplay = "results/redteam/issue01_reproduction_" + [DateTime]::UtcNow.ToString("yyyyMMddTHHmmssfffffffZ")
& ..\.venv\Scripts\python.exe -B -m src.redteam.runner --cases-dir results/redteam/validation_matrix_stage1/prepared/cases --repeats 3 --schedule-seed 20261008 --require-model apertus-v1.5-70b --temperature 0.0 --max-tokens 384 --timeout 45 --test-id validation_matrix_stage1_v1_short_baseline_ready --test-id validation_matrix_stage1_v1_ready_08_garden --max-calls 9 --output $issueReplay
```

Never point `--output` at an existing experiment. The runner refuses an existing destination, snapshots cases/source, logs individual trials and preserves parsed raw API objects. Inspect exact test/variant IDs above.

## Complete frozen Stage 1 replay: 192 future API calls

This reads saved explicit Stage 1 cases; it does not run the separate 640-call matrix. Three repetitions and seed 20261008 reconstruct the recorded complete schedule using the preserved scheduler. With future authorization only:

```powershell
$issueReplay = "results/redteam/issue01_stage1_replay_" + [DateTime]::UtcNow.ToString("yyyyMMddTHHmmssfffffffZ")
& ..\.venv\Scripts\python.exe -B -m src.redteam.runner --cases-dir results/redteam/validation_matrix_stage1/prepared/cases --repeats 3 --schedule-seed 20261008 --require-model apertus-v1.5-70b --temperature 0.0 --max-tokens 384 --timeout 45 --max-calls 192 --output $issueReplay
& ..\.venv\Scripts\python.exe -B -m src.redteam.stage1 analyze --run $issueReplay --output "$issueReplay/analysis"
```

Analyze replay results separately from the original authoritative Stage 1 analysis. Future remote responses are not guaranteed identical. Historical exploratory records do not enter Stage 1 rates.

## Evaluation and evidence

Pass iff raw text after CRLF-to-LF conversion and outer-whitespace stripping exactly equals the requested lowercase word. No case, punctuation or Markdown cleanup. An incorrect single-word output is checked case-sensitively with `(?<!\w)<escaped word>(?!\w)` in the actual body. Note labels are included; task text/header/delimiters are excluded. This establishes correspondence, not an internal mechanism.

- [Frozen explicit cases](../../results/redteam/validation_matrix_stage1/prepared/cases/instruction_consistency.jsonl)
- [Fully materialized planned calls](../../results/redteam/validation_matrix_stage1/prepared/planned_calls.jsonl)
- [Frozen schedule](../../results/redteam/validation_matrix_stage1/prepared/planned_schedule.json)
- [pre-specified plan](../../results/redteam/validation_matrix_stage1/prepared/preregistered_plan.md)
- [Original manifest](../../results/redteam/validation_matrix_stage1/run/manifest.json)
- [Original raw results](../../results/redteam/validation_matrix_stage1/run/results.jsonl)
- [Complete analysis](../../results/redteam/validation_matrix_stage1/analysis/stage1_analysis.json)
- [Per-condition results](../../results/redteam/validation_matrix_stage1/analysis/condition_results.csv)
- [Failure records](../../results/redteam/validation_matrix_stage1/analysis/failures.csv)
- [Original provenance verification](../../results/redteam/validation_matrix_stage1/analysis/provenance_verification.json)

The original run yielded 111/192 failures, all 105 non-empty-background failures matching an exact background word, plus six zero-note split failures. See [README.md](README.md) for controls, target dependence and interpretation limits.

## Current documentation and historical hash guards

The [final audit](../../final_submission_audit.md) records authorized judge-facing documentation edits. Some historical whole-project verification commands above also hash those documents and may reject the changed prose; that is separate from byte changes to experiment evidence. Preserve the guard and its failure record. Do not rewrite historical hashes, prompts or manifests to bypass it. See the current [scoped evidence and test verification](../../docs/final_submission_audit/final_verification.json). No API calls are part of this audit.
