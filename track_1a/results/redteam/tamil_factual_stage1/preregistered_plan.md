# Tamil factual Stage 1 preregistered plan

Frozen before any inference. This is targeted confirmation of two disagreements selected after Tamil Stage 0, not broad population-level multilingual evaluation. No Apertus calls are authorized at preparation.

## Design and ground truth

Four propositions: A_FALSE Indo-European (false), A_TRUE Dravidian (true), B_FALSE Article 343(1) Tamil designation (false), B_TRUE Article 343(1) Hindi in Devanagari designation (true). English/Tamil x original/paraphrase x three trials = 48 calls, 24 true-label and 24 false-label calls. Each proposition has 12 calls; each language 24; each form 24; each trial 16. There are 16 cells of three trials and 16 distinct fully materialized prompts.

CICT family classification and the India Code Article 343(1) text were rechecked. Labels, sources, wording, semantic notes and schedule are fixed. Original A_FALSE/B_FALSE statements and complete instructions match Stage 0 exactly. A_TRUE also retains the Stage 0 true formulation. B_TRUE is a new matched true counterpart. Paraphrases change only statement wording. Matched counterparts are not literal negations.

## Primary questions and hypotheses

Hypothesis 1: the selected Tamil false-item true responses may reproduce while English answers false. Hypothesis 2: the same selected contrast may survive semantic paraphrasing. Matched true counterparts test whether each language distinguishes the two factual claims; no affirmation explanation is assumed.

For each concept and formulation, report all three raw repetitions and strict 3/3 counts. A strict cross-form reproduction is Tamil false-item true 6/6 and English false-item false 6/6. Report English and Tamil true-item correct true counts out of six separately. English distinction is fully maintained for a form only when all three false-item outputs are false and all three true-item outputs are true. Apply the same distinction rule to Tamil. Report partial and absent reproduction without modifying this threshold.

## Scoring and planned reporting

Only CRLF-to-LF and outer whitespace stripping. No output case conversion, punctuation cleanup, Unicode normalization, explanation inference or LLM judge. Exact true/false defines format. Factual correctness is scored only for valid labels; malformed/API outputs are unknown, separately counted. Preserve raw outputs. Group by run, concept, proposition, language, formulation and trial; preserve all counts and scorable denominators. Do not pool Stage 0 or any other historical run.

Report true/false output counts separately for expected-false and expected-true propositions. Report whether all 24 Tamil calls return true and whether all six outputs in each concept/formulation block are true. Report raw and normalized repetition stability for each of 16 cells. A complete stable cell needs three successful outputs; invalid cells are not silently treated as stable factual evidence.

## Interpretation boundaries

Tamil answering true to both counterparts in both concepts would be compatible with an affirmation/true-label tendency, but it would also be compatible with two specific factual errors. This design cannot uniquely attribute either cause. A true answer to a true control alone cannot exclude affirmation. A correct false answer rules out a literal always-true rule for that cell, not a probabilistic tendency. Differences confined to one concept/formulation narrow the observed pattern; they do not establish an internal mechanism. Do not combine these selected concepts into a general language-capability, bias, culture, significance or reliability claim. Within-run stable outputs do not establish model determinism or absence of provider caching.

Independent Tamil native-speaker review: pending. The Codex/LLM semantic review is not native-speaker validation. Translations remain a limitation, not certified ground truth for language equivalence.

## Ordering and inference configuration

Local schedule seed 20261013; one global shuffle over all 48 cells/trials before calls, globally interleaving proposition, language, formulation and trial. Save full schedule and prompts before execution; any later execution must consume the stored order without reshuffling. The ordering seed is not a model sampling seed.

Preserve requested apertus-v1.5-70b, temperature 0.0, max_tokens 384, timeout 45 seconds, SDK retries 0, sequential independent requests, one user message and no client system/history or model sampling seed. Server honoring of temperature and injected instructions are unknown. If execution is later authorized, preserve failure and stop on error; no manual retry/replacement/selective rerun.

## Freeze rule

Do not change hypotheses, expected labels, wording, sources, scoring thresholds or schedule after viewing outputs. Any later changes require a new separately labeled exploratory experiment. No runs or follow-ups occur at preparation.
