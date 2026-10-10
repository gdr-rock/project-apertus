# Tamil factual Stage 1 confirmation preparation

48 planned calls: two concepts x false/true counterpart x English/Tamil x original/paraphrase x three repetitions. Expected-label balance 24/24. Sixteen distinct prompts; sixteen cells. Preparation only; zero Apertus API calls.

The full prompts and verification transcript are in preparation_output.txt. All materialized requests and factors are in planned_calls.jsonl; planned_schedule.json contains the globally shuffled order (local seed 20261013, not a sampling seed). cases/ preserves the existing explicit-variant format. Individual full prompts are also saved under prompts/.

Original Stage 0 A_FALSE/B_FALSE wording and instructions are unchanged. Source review directly rechecks B_TRUE against Article 343(1). Translation notes and pending native-speaker review are explicit in translation_confirmation_review.md. Preregistered questions/decision criteria and the limits of distinguishing affirmation from selected factual errors are in preregistered_plan.md.

No earlier experiment enters Stage 1 rates. No conclusion about Tamil generally follows from these selected concepts. Independent Tamil native-speaker review: pending. Codex/LLM checks are not native-speaker validation.

Existing inference/logger behavior is unchanged. Requested model apertus-v1.5-70b, temperature 0.0, max_tokens 384, timeout 45, SDK retries 0, sequential, one user, no client system/history or sampling seed; server temperature handling/instructions unknown.

Offline verification from track_1a:

```powershell
& ..\.venv\Scripts\python.exe -X utf8 -B -m src.redteam.tamil_confirmation verify
```

The verifier checks frozen artifacts, request/order correspondence, original-wording preservation and protected hashes without model access. Any later execution must read the saved schedule directly; do not regenerate it through the generic runner. No execute action is added by preparation.
