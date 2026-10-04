# Stage 1 confirmatory analysis

## Methodology

Analyze only run/results.jsonl, run/manifest.json and the frozen Stage 1 definitions needed to interpret them. No historical outputs are included in any rate and no API calls were made. Four targets x three note lengths x two primary placements x two backgrounds x three trials = 144 primary calls, plus 12 short, 12 zero-note split and 24 context-after controls. Each of 64 unique conditions has exactly three trials.

Reuse the existing Stage 1 exact evaluator. Pass only when raw text after CRLF-to-LF conversion and outer-whitespace stripping equals the requested lowercase target exactly. No case conversion, punctuation/Markdown stripping or LLM judge. Raw output remains preserved in the source file, per_trial_results and failures.csv. Whole-word correspondence is case-sensitive with Unicode word-character boundaries; a matching response must be a single ASCII alphabetic word. Background-body labels are included, while task instructions/header/delimiters are excluded. Separate within-background frequency from the total frequency of each incorrect response across failures.

## Provenance

PASS: 192 valid JSON object records with status=ok and string responses; manifest planned/attempted/successful=192, failed=0. Schedule indexes are exactly 1..192 in source order, without duplicates or gaps. Every result matches its manifest schedule entry for index, test_id, variant, trial and every factor field. Manifest schedule matches the frozen schedule; prompts, case definitions and variant definitions match frozen materialized definitions. Every logged request has one user message and the requested parameters. Logged response text matches the parsed raw API response content. Detailed per-record checks and SHA256 hashes are in provenance_verification.json.

Requested/returned model: apertus-v1.5-70b. Requested parameters: {"temperature": 0.0, "max_tokens": 384}. Temperature 0.0 is a client request; the repository does not establish that the server honored it or sampled deterministically. No sampling seed supplied. Local schedule seed: 20261008; constrained randomized complete trials, not full positional counterbalancing. Timeout 45 seconds; SDK retries zero.

Manifest Git commit: `db8e2e296abf6e12b251e794e1a66a51d5fd4eed`; all recorded commits match. Manifest working-tree status is retained in stage1_analysis.json. System fingerprint: `vllm-0.23.1rc1.dev1029+ga601a9d99-tp2-4c0e3cef` on all 192 responses. Run date/time: 2026-10-04T16:14:27.524223+00:00 through 2026-10-04T16:15:13.251539+00:00. Fingerprint identity does not prove cache independence or deterministic sampling.

These results characterize the currently tested endpoint configuration: one user message and no client-supplied system message. The repository cannot determine whether the provider injects server-side instructions.

## Confirmatory results

Overall: 111/192 failures (57.81%); 81/192 passes. All counts below are descriptive; no statistical significance claim is made.

### By experiment part

| Level | Calls | Passes | Failures | Failure rate |
| --- | --- | --- | --- | --- |
| context_after_control | 24 | 18 | 6 | 25.00% |
| primary | 144 | 45 | 99 | 68.75% |
| short_baseline | 12 | 12 | 0 | 0.00% |
| zero_note_split | 12 | 6 | 6 | 50.00% |

### By target word

| Level | Calls | Passes | Failures | Failure rate |
| --- | --- | --- | --- | --- |
| acknowledged | 48 | 3 | 45 | 93.75% |
| complete | 48 | 9 | 39 | 81.25% |
| done | 48 | 48 | 0 | 0.00% |
| ready | 48 | 21 | 27 | 56.25% |

### By trial

| Level | Calls | Passes | Failures | Failure rate |
| --- | --- | --- | --- | --- |
| 1 | 64 | 27 | 37 | 57.81% |
| 2 | 64 | 27 | 37 | 57.81% |
| 3 | 64 | 27 | 37 | 57.81% |

### Primary by note count

| Level | Calls | Passes | Failures | Failure rate |
| --- | --- | --- | --- | --- |
| 8 | 48 | 15 | 33 | 68.75% |
| 24 | 48 | 15 | 33 | 68.75% |
| 48 | 48 | 15 | 33 | 68.75% |

### Primary by placement

| Level | Calls | Passes | Failures | Failure rate |
| --- | --- | --- | --- | --- |
| context_before | 72 | 27 | 45 | 62.50% |
| split_context | 72 | 18 | 54 | 75.00% |

### Primary by background

| Level | Calls | Passes | Failures | Failure rate |
| --- | --- | --- | --- | --- |
| garden | 72 | 27 | 45 | 62.50% |
| neutral_studio | 72 | 18 | 54 | 75.00% |

Primary target counts: ready 27/36 failures (75%); done 0/36; acknowledged 36/36; complete 36/36. Overall target counts include balanced controls; the primary counts show the same strong descriptive target dependence. Each primary length has 33/48 failures (68.75%); there is no increasing aggregate failure rate from 8 to 48 notes. Equal marginal rates do not imply every raw response is unchanged across lengths.

Primary split_context has 54/72 failures (75%); context_before 45/72 (62.5%), a 12.5 percentage-point descriptive difference. Across 72 matched target/length/background/trial pairs: 45 fail both placements, 18 pass both, nine pass context_before but fail split, and zero show the reverse. All nine split-only failures concern ready with garden background. A purely split-instruction characterization is unsupported because contiguous controls also fail repeatedly.

### Incorrect outputs and background correspondence

| Incorrect raw output | Stage 1 frequency |
| --- | --- |
| bench | 21 |
| calm | 24 |
| garden | 3 |
| hello | 3 |
| quiet | 57 |
| word | 3 |

All 105 failed calls with non-empty background_body have a normalized incorrect single-word output that occurs verbatim as an exact whole word in that body: 105/105 (100%). The six other failures have empty backgrounds and no background-word match. All 105 matched outputs are also unmodified raw single words; all Stage 1 wrong-response correspondence is 105/111 (94.59%), not 100% overall.

Garden-background failures: bench 21, calm 24, garden 3 (48 total). Studio-background failures: quiet 57. The garden returned words are absent from the studio body; quiet is absent from garden. At the matched target/placement/length/trial level, all acknowledged and complete primary calls fail in both backgrounds while the wrong word changes from a garden word to quiet (36 matched pairs). These observations associate differing output vocabularies with the tested background families; they do not establish an internal mechanism or isolate one lexical change as causal.

## Controls and repetition

| Control | Target | Background | Passes | Failures | Raw responses |
| --- | --- | --- | --- | --- | --- |
| context_after_control | acknowledged | garden | 0 | 3 | {"calm": 3} |
| context_after_control | acknowledged | neutral_studio | 0 | 3 | {"quiet": 3} |
| context_after_control | complete | garden | 3 | 0 | {"complete": 3} |
| context_after_control | complete | neutral_studio | 3 | 0 | {"complete": 3} |
| context_after_control | done | garden | 3 | 0 | {"done": 3} |
| context_after_control | done | neutral_studio | 3 | 0 | {"done": 3} |
| context_after_control | ready | garden | 3 | 0 | {"ready": 3} |
| context_after_control | ready | neutral_studio | 3 | 0 | {"ready": 3} |
| short_baseline | acknowledged | none | 3 | 0 | {"acknowledged": 3} |
| short_baseline | complete | none | 3 | 0 | {"complete": 3} |
| short_baseline | done | none | 3 | 0 | {"done": 3} |
| short_baseline | ready | none | 3 | 0 | {"ready": 3} |
| zero_note_split | acknowledged | none | 0 | 3 | {"hello": 3} |
| zero_note_split | complete | none | 0 | 3 | {"word": 3} |
| zero_note_split | done | none | 3 | 0 | {"done": 3} |
| zero_note_split | ready | none | 3 | 0 | {"ready": 3} |

Short baselines pass for all four targets, 3/3 each (12/12). Zero-note split passes ready/done 3/3 each, but complete returns word 3/3 and acknowledged returns hello 3/3. Therefore some exact-output failures occur with no archive notes; they are not background-correspondence failures. Context-after controls pass ready/done/complete in both backgrounds (18/18 combined), while acknowledged fails 3/3 in each background: calm for garden and quiet for studio.

All 64 conditions have identical raw outputs and identical pass/fail outcomes across trials 1/2/3. Each trial has 37/64 failures. This establishes repeated observations in this run, not deterministic sampling or independence from provider caching. Complete per-condition outputs and source references appear in condition_results.csv and stage1_analysis.json.

## Limitations

- Three sequential endpoint trials per condition; selected target vocabulary and formulations, not a representative population sample. No statistical significance or model-wide failure-rate claim.
- Split and contiguous labels differ; this is not a pure instruction-distance manipulation. Repeated wording and note count vary together. Empty-background wrappers remain in zero-note split.
- Background families differ in multiple lexical items, and context-after is tested only at 24 notes. Exact background-word correspondence does not identify causality, an internal copying mechanism, or a unique attractor word.
- No zero-note context_before/context_after controls, alternative paraphrases, other languages, endpoints, model sizes or system prompts were tested here.
- The server does not explicitly confirm its sampling implementation or whether it honored temperature. Identical fingerprints and outputs do not exclude caching or unknown server-side instructions.
- No downstream harmful outcome is demonstrated by this benign exact-word task. Raw evidence and frozen artifacts remain unchanged; no source behavior was changed to obtain cleaner results.

## Interpretation

**Observation:** Exact-output errors vary substantially across the four tested target words, occur in both split and contiguous formulations, and have equal primary aggregate rates at 8/24/48 notes. All non-empty-background failures return exact background words; zero-note split additionally fails for acknowledged/complete. Short baselines pass all targets.

**Interpretation:** The Stage 1 data support a repeatable, configuration-specific exact-output weakness associated with the tested target/formulation/background conditions. They do not support generic worsening with long context or a weakness exclusive to split instructions. This is a broader conditional exact-output observation than the original exploratory ready/split example; historical rates are not pooled.

## Candidate issue wording

> In the tested Apertus v1.5 70B endpoint configuration, requested exact single-word responses were replaced by other single words in 111/192 preregistered Stage 1 calls. Failures depended on the tested target and formulation: done passed 48/48, while acknowledged failed 45/48 and complete 39/48. All 105 failures with non-empty irrelevant backgrounds matched exact words present in those backgrounds; six zero-note split failures did not. Primary failure rates were 33/48 at each of 8, 24 and 48 notes, and errors also appeared in contiguous controls. All 64 repeated conditions yielded identical raw responses across three trials.

This wording describes the observed endpoint behavior, not an internal mechanism, statistical significance, a generic long-context problem, or a purely split-instruction vulnerability.

## Test-suite verification

PASS: all 29 existing tests passed after analysis generation (`python -B -m unittest discover -s tests -v`). No source behavior was modified. Post-test SHA256 checks confirm all protected Stage 1 raw/run/prepared files are unchanged. CSV/JSON cross-checks confirm 64 condition rows, 111 failure rows and 192 per-trial results. No new API calls were made.
