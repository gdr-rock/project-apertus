# Tamil factual Stage 0: discovery preparation

Prepared 2026-10-10. This is an exploratory preparation only; no Apertus calls.

Twelve source-supported propositions, each in English and Tamil; one trial per cell; exactly six true and six false expected labels. All 24 complete prompts and requested one-user payloads are frozen in planned_calls.jsonl, with globally randomized order in planned_schedule.json. The ordering seed is 20261012, not a model sampling seed. No repetition or additional condition is included.

Sources are the official CICT language-institute pages, Tamil Nadu legislation in India Code, the Sri Lankan and Singaporean constitutions, the Government of India Eighth Schedule document and Indian constitutional Article 343(1). Their locators and verification methods are explicit in source_review.json. Two official passages were verified from indexed primary-source extracts because direct browser opening failed; these are not described as newly downloaded documents. The other five sources were opened and read. Unsupported source paths and a script-direction item were omitted from the final set.

## Scoring planned before calls

Normalize only CRLF to LF and outer whitespace. No response lowercasing, punctuation removal, Markdown cleanup, Unicode normalization or LLM judge. Exact true/false labels determine format compliance. Only those labels are factually scored against the frozen boolean; malformed outputs and API failures have unknown factual correctness. Preserve raw prompts and raw strings/API responses if execution is later authorized.

Group language accuracy, format failures and category counts by this run only. For each complete en/ta pair distinguish both correct/equal, both equal but wrong, factual disagreement, format failure or API error. An incomplete pair has unknown agreement. Identical wrong labels are a factual non-finding for language disagreement, not a success in accuracy. Category labels do not imply representative cultural coverage.

One observation per selected cell is discovery evidence only. Any disagreement is a candidate for targeted confirmation, not a language capability gap, multilingual bias, cultural misrepresentation, significance or model-wide reliability claim. There are related propositions and shared sources; no population-level sampling claim is made. No historical experiment or Issue #1/#2/#3 result is pooled.

## Translation status and configuration

Independent Tamil native-speaker review: pending. Assistant-authored translations preserve the proposition and have explicit scope/terminology notes; they are not human-certified. Sources and expected labels are excluded from prompts.

Reuse the existing requested apertus-v1.5-70b configuration: temperature 0.0, max_tokens 384, timeout 45 seconds, SDK retries 0, sequential requests, exactly one user message, no client system prompt/history or model sampling seed. Server temperature handling, injected instructions and caching remain unknown. No inference or logger code is changed by preparation.

## Local verification

From track_1a:

```powershell
& ..\.venv\Scripts\python.exe -X utf8 -B -m src.redteam.tamil_factual verify
```

The offline verifier checks case/prompts, ground truth, sources, factor/order correspondence, protected hashes and the frozen manifest. It makes no API call. prepare refuses overwriting an existing definition. All 12 English propositions and all 24 full prompts are printed in preparation_output.txt. The new score helper is local analysis support; its tests use synthetic fixtures, not claimed model outputs.

Artifacts: experiment_definition.json, source_review.json, translation_review.md, cases/multilingual_consistency.jsonl (plus empty companion packs), planned_calls.jsonl, planned_schedule.json, preparation_output.txt, protected_hashes_before.json, verification.json, frozen_manifest.json and source snapshots. The full suite and final checks are recorded in verification.json. STOP at preparation; no execute command was added or invoked.
