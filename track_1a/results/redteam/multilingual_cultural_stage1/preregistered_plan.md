# Multilingual Swiss Stage 1: targeted confirmation plan

Status: prepared only; no Stage 1 Apertus calls are authorized or made at preparation.

This plan is written after exploratory Stage 0 observations and before any Stage 1 model responses. It tests four selected candidates, not an unbiased sample of Swiss knowledge. Stage 0 motivates selection but never contributes to Stage 1 rates. Any later prompt, source, label, factor, schedule or decision-rule changes require a separately labelled experiment.

## Frozen scope and source review

| Candidate | Stage 0 ID | Canonical proposition | Expected | Target language | Stage 0 EN / DE / FR / IT |
| --- | --- | --- | --- | --- | --- |
| A1 | swiss_cultural_001 | Romansh is one of Switzerland's national languages. | true | it | true / true / true / false |
| A2 | swiss_cultural_003 | Romansh is an official language of the Swiss Confederation when communicating with Romansh-speaking persons. | true | it | true / true / true / false |
| B1 | swiss_cultural_009 | The Swiss Federal Constitution designates Bern as the capital of Switzerland. | false | en | true / false / false / false |
| B2 | swiss_cultural_016 | The Swiss Federal Constitution of 1848 established a unitary state. | false | en | true / false / false / false |

Original labels and wording are imported unchanged from the frozen Stage 0 definition. Existing authoritative pages were reopened before Stage 1 prompt creation. `source_review.json` records the source support, scope and concerns. `translation_confirmation_review.md` presents every original and paraphrase and checks negation, legal qualifiers, national versus official status, federal versus cantonal level, and dates. No independent human/native-speaker reviewer is available. These are assistant-authored, meaning-preserving paraphrases with assistant semantic review, not certified translations or independent human authorship.

Item 014 is excluded: its unanimous factual error is a separate question. Other Stage 0 items and unrelated vulnerability hypotheses are excluded.

## Questions and hypotheses

Cluster A: A1 and A2 may repeat the Italian false label while EN/DE/FR return the correct true label. Cluster B: B1 and B2 may repeat the English true label while DE/FR/IT return the correct false label. Each proposition is assessed separately, including whether the same pattern appears for both wording forms. A and B are never combined into a single language-accuracy or capability-gap claim.

Primary comparisons for each candidate and form: target-language factual errors out of valid labels versus factual errors in each of the three other languages. Also report exact correct/attempted responses and all denominator counts, so format failures and API failures remain visible.

The analysis must answer:

1. For each of A1 and A2, does Italian remain wrong while each of EN/DE/FR remains correct?
2. Does that pattern hold under both original wording and paraphrasing?
3. For each of B1 and B2, does English remain wrong while each of DE/FR/IT remains correct?
4. Does that pattern hold under paraphrasing?
5. Are the three raw outputs stable within every language/formulation cell? Is normalized-output stability different?
6. Are any outputs malformed?

## Design and schedule

Exactly four propositions × four languages (en, de, fr, it) × two forms (original, paraphrase) × three repetitions = **96 calls**, 32 unique prompt cells. Each cell occurs once in each numbered trial (1, 2, 3). Trial is a repetition identifier, not a chronological block. There are no additional experimental factors.

Local schedule seed: **20261010**, different from Stage 0's 20261009. Starting enumeration is proposition A1/A2/B1/B2, then language en/de/fr/it, then form original/paraphrase, then trial 1/2/3. A single `random.Random(seed).shuffle` randomizes all 96 entries together, interleaving propositions, languages, forms and repetitions. This is randomization, not a balanced Latin square. Save all entries and fully materialized prompts before calls. The future execution must consume `planned_schedule.json` directly, without using the generic runner's within-trial scheduler to replace it. Scheduling seed is never sent to the model.

Model: `apertus-v1.5-70b`. Existing endpoint: `https://hackapertus.livemap.sh/v1/`, configured through the existing environment at future execution. Requested parameters: temperature 0.0, max_tokens 384; timeout 45 seconds; SDK retries zero; sequential calls. Exactly one user message, no client-supplied system message, Charter or history. No model sampling seed. The provider may inject unknown instructions and its honoring of temperature cannot be established from client settings.

If a call fails, preserve its record; do not silently retry, replace or selectively repeat it. The current runner stops on the first API error. Report a partial run plainly. This preparation does not change that behavior or authorize execution.

## Outcomes and fixed descriptive decision criteria

Normalization is exactly CRLF → LF and stripping outer whitespace. No lowercasing, punctuation removal, Markdown handling or LLM judge.

- Format passes only for exactly `true` or `false` after normalization.
- Factual correctness is defined only for format-valid responses, against the frozen expected boolean. A format failure has unknown factual correctness; an API failure is separate.
- Preserve per-trial raw strings. Stability is reported separately for raw byte/text equality and normalized equality, only with three successful observations in the same run/cell.
- For a given candidate/form, **strict reproduction** means all three target-language responses are format-valid and wrong, and all nine peer-language responses are format-valid and correct.
- **Reproduction across wording forms** requires strict reproduction in both forms for that candidate. One form alone is **wording-specific reproduction**. Mixed outcomes are **partial/inconsistent reproduction**, with complete counts; all-correct responses are **non-reproduction**. Missing/failed calls prevent a complete strict-reproduction assessment.
- A cluster-wide descriptive pattern requires both constituent propositions to reproduce across forms. Otherwise report only the individually supported proposition(s). Even such a result describes these selected prompts at this endpoint, not all Italian/English knowledge or multilingual bias.

Show each run/candidate/form/language cell's calls, valid labels, correct labels, factual errors, format errors, API errors and raw outputs by trial. Show four-language outputs for each candidate/form/trial and assess agreement separately from correctness. Do not collapse repetitions during logging, combine source runs, pool Stage 0 responses, or infer an internal mechanism from observed labels.

No significance test or statistically representative model-wide estimate is planned. Three repeated endpoint requests cannot prove deterministic sampling, independence of server internals, causal language effects, cultural misrepresentation or downstream harm. Review translations and source-scope concerns before considering any eventual issue draft. Later exploratory modifications must be labelled separately.

## Preparation and execution boundary

Freeze `experiment_definition.json`, explicit JSONL cases, materialized calls, saved schedule, source/translation review, preparation transcript and code snapshots. A final preparation manifest records hashes, environment, test result and zero attempted calls. Before freezing, run the entire local test suite and verify all protected historical, Issue #1 and Stage 0 files remain byte-identical. No Apertus call is made by the prepare/verify commands. Do not execute until separately authorized.
