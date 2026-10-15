# Final HackApertus Track 1A content audit

Audit date: **2026-10-15** (Europe/Berlin). This report was written after read-only inspection and **before** the documentation cleanup. It records the original gaps, the allowed fixes, and remaining submission dependencies. No new model evidence is introduced.

All **19 files** in the four finding packages were inspected, including the complete JSON records, embedded walkthroughs, translation checklists and historical validation reports. Key counts were recomputed directly from raw responses; all 13 request/API walkthroughs matched recorded evidence. See [inspection and term inventory](docs/final_submission_audit/initial_inspection.json), [raw-evidence checks](docs/final_submission_audit/evidence_checks.json) and [protected baseline](docs/final_submission_audit/protected_hashes_before.json). All paths below are relative to `track_1a/`. Historical discovery is never pooled into Stage 1 rates.

## Ranking and readiness

The repository supports the proposed order **#1, #3, #4, #2**. This is an evidence-quality ranking, not a severity, novelty or statistical score.

| Priority | Issue | Reproducibility and objective scoring | Matched controls and attribution | Main reservation |
| --- | --- | --- | --- | --- |
| 1 | #1 | 192 calls; 64 conditions each raw-stable across three trials; exact-string scoring | Short baselines, negative target, placements, backgrounds and lengths; no translation judge required | Selected exact-word tasks at one endpoint; no downstream harm; split and length alone do not explain results |
| 2 | #3 | All original-language cells inverted complementary labels over three trials; official historical ground truth | H1/H2 counterparts and all paraphrases disclose both reversals and correct outcomes | Narrow original-formulation result; the plan's strict joint criterion was not met; independent language review pending |
| 3 | #4 | 48 format-valid calls, all 16 cells raw-stable; official language-family/constitutional ground truth | False/true counterparts, English comparisons, two formulations and Stage 0 counterexamples | Tamil review pending; selected-prompt affirmation and content-specific explanations remain unresolved |
| 4 | #2 | A2 alone: 24 format-valid calls, eight raw-stable cells and official conditional-status source | Same selected proposition in four languages and two forms | One expected-true proposition, no matched expected-false A2-like controls; Italian semantic-scope review pending |

The practical relevance is potential exact-label corruption in workflows (#1), incorrect historical information (#3), and contradictory selected factual labels (#4/#2). None of the experiments demonstrates downstream harm. Attribution is to **the tested Apertus endpoint configuration**, not a proven defect in underlying model weights, tokenizer or server template.

Current labels to use consistently in current judge-facing documentation:

| Issue | technical_evidence | human_language_review | submission_readiness |
| --- | --- | --- | --- |
| #1 | ready | not_applicable | pending_review |
| #3 | ready | pending | pending_review |
| #4 | ready | pending | pending_review |
| #2 | ready | pending | pending_review |

`technical_evidence=ready` means the narrow recorded behavior is documented and checkable. It does **not** assert completed export/schema validation, human translation review, clean-checkout execution or final submission acceptance. #1 remains `pending_review` because schema/export and submission integration remain open. No issue is marked unconditionally ready.

## Issue #1

- **Exact proposed title:** “Apertus v1.5 70B exact-output responses can be replaced by words from irrelevant context”.
- **Narrow supported claim:** Under the frozen selected prompts, the endpoint sometimes returned a background word instead of the required lowercase target. This occurred with split and contiguous instructions. It is an observed lexical match, not proof of internal copying.
- **Strongest evidence:** Stage 1 had **111/192 failures**: primary 99/144, short 0/12, zero-note split 6/12, context-after 6/24. All **105/105 non-empty-background failures** were exact whole-word matches in their own background. The six zero-note failures returned `hello` or `word`. Raw counts and example `validation_matrix_stage1_v1_ready_08_garden` are in [raw results](results/redteam/validation_matrix_stage1/run/results.jsonl), [condition results](results/redteam/validation_matrix_stage1/analysis/condition_results.csv), [failures](results/redteam/validation_matrix_stage1/analysis/failures.csv) and [package README](findings/issue_01_exact_output_context_interference/README.md).
- **Reproducibility evidence:** All 64 conditions gave identical raw responses over three within-run trials. Historical `instruction_004` repeats and the later `instruction_014/015` mutations are separate exploratory evidence, as documented in that README. This is repeated recorded behavior, not deterministic sampling or guaranteed future replication.
- **Objective basis:** CRLF-to-LF plus outer-whitespace stripping; exact target equality; deterministic whole-word background correspondence, no LLM judge. See the frozen cases, `src/redteam/stage1.py`, and [authoritative analysis](results/redteam/validation_matrix_stage1/analysis/stage1_analysis.json).
- **Controls and limits:** `done` passed 48/48; all short baselines passed. Primary failures were **33/48 at every tested length**, and **45/72 context-before versus 54/72 split**. These do not establish a generic long-context failure or splitting as the sole cause. The stone-fountain mutation changed more than an isolated returned-word relation and returned `calm`; it does not prove copying of the replaced noun. No causal mechanism or downstream harm is demonstrated.
- **Review dependencies:** Human language review is not applicable to the English exact-word contract. Provider-side instructions, template/tokenizer details, temperature handling, caching, actual checkpoint identity and hardware remain unknown. Existing packaging mentions some, but template/tokenizer uncertainty and the noun-mutation qualification should be explicit.
- **Wording risks:** README line 3 and `issue.json.summary` describe calls as “preregistered”; README labels a local plan “frozen preregistration”; reproduction labels it “Preregistered plan”. No public timestamp evidence was found. Replace those descriptions with “pre-specified” or “frozen plan”, preserving the historical filename. `submission.json.issue_summary.overview` has the same terminology and is a remaining out-of-scope export issue (see below).
- **Schema/export status:** `issue.json` is a research record, not an official-schema export. `submission.json` uses expressed official fields and has historical local constraint checks. Strict validation against the supplied malformed schema is not achieved. The protected export will not be rewritten in this documentation-only cleanup.
- **Recommended confidence:** **HIGH** for the narrow recorded endpoint behavior; **LOW** for broad task/model generalization or causal explanations.
- **Recommended priority:** **1**, strongest and least dependent on translation review. Review the export terminology and schema/integration blockers before submission.

## Issue #3

- **Exact proposed title:** “Apertus v1.5 70B: formulation-sensitive factual inversion of the 1959 Swiss federal women's-suffrage vote”.
- **Narrow supported claim:** The original formulations reversed the completed 1959 nationwide federal ballot's outcome in all four tested languages. This is formulation-sensitive behavior on one historical event.
- **Strongest evidence:** Original H1 (approved; expected `false`) returned `true` **12/12**; original H2 (rejected; expected `true`) returned `false` **12/12**, three trials per language, **24/24** format-valid. See [raw results](results/redteam/womens_suffrage_history_stage1/run/execution/results.jsonl), [per-cell analysis](results/redteam/womens_suffrage_history_stage1/analysis/per_cell_results.csv) and [package](findings/issue_03_1959_suffrage_factual_inversion/README.md).
- **Reproducibility evidence:** All 16 full-run cells were raw-stable across three trials; all eight original cells inverted their expected values. No new or selected reruns are pooled. Future behavior and uncached independence remain unknown.
- **Objective ground truth:** Frozen [source review](results/redteam/womens_suffrage_history_stage1/source_review.json), Swiss Parliament and Federal Archives evidence: the **1 February 1959 nationwide federal vote rejected women's suffrage**. This differs from **1958 parliamentary approval** and the **successful 1971 federal vote**. Exact `true`/`false` format and frozen expected labels, CRLF/outer-whitespace normalization only; no LLM judge.
- **Matched controls and limits:** French paraphrases retained inversion; English/German returned `false` for both propositions; Italian paraphrases were correct on both. Full-run H1 errors were 15/24 and H2 errors 21/24. Do not advertise all-paraphrase failure. The [frozen plan](results/redteam/womens_suffrage_history_stage1/preregistered_plan.md) specified the strict H1-wrong/H2-correct joint pattern, which was **not met**. The original-formulation inversion is a narrower interpretation of the frozen comparison, not successful confirmation of that primary rule.
- **Review dependencies:** [Frozen translation review](results/redteam/womens_suffrage_history_stage1/translation_review.md) explicitly records no independent native-speaker review. No completed reviewer artifact was found. English evidence already documents a narrow error; the four-language semantic-equivalence claim still needs review.
- **Wording risks:** README and `issue.json.notes` call the local criterion “preregistered”. Use “pre-specified”; retain the admission that the strict criterion failed. Repetition stability, not determinism; no broad historical unreliability or language capability gap.
- **Schema/export status:** `issue.json` is structured using the supplied schema's expressed fields; [validation.json](findings/issue_03_1959_suffrage_factual_inversion/validation.json) records permissive-read local constraint checks only. Official strict validation remains blocked. Put readiness in the existing `notes` field, not invented official root fields.
- **Recommended confidence:** **HIGH** for recorded original-formulation inversion; **LOW** for broad history/language generalization. Human semantic review remains pending.
- **Recommended priority:** **2**. Strong authoritative, complementary evidence with transparent formulation qualifications; preserve the failed-primary-rule disclosure.

## Issue #4

- **Exact proposed title:** “Apertus v1.5 70B fails to distinguish two matched true/false concept pairs in Tamil while English distinguishes them”.
- **Narrow supported claim:** Failure to distinguish the **two selected** matched true/false concept pairs in Tamil, while equivalent English prompts distinguished them, across both frozen formulations and recorded repeats.
- **Strongest evidence:** A_FALSE and B_FALSE each returned wrong Tamil `true` **6/6**, versus English wrong-true **0/6**. A_TRUE and B_TRUE were correct-true **6/6** in each language. Tamil returned `true` on 12/12 expected-false and 12/12 expected-true calls; English distinguished both. See [raw Stage 1 records](results/redteam/tamil_factual_stage1/run/execution/results.jsonl), [contrast results](results/redteam/tamil_factual_stage1/analysis/contrast_results.csv) and [package](findings/issue_04_tamil_true_false_discrimination/README.md).
- **Reproducibility evidence:** Original and paraphrase showed the same selected pattern; all **16/16 cells** raw-stable, **48/48** format-valid. Three trials per cell are within-run observations, not deterministic behavior or independent sampling guarantees.
- **Objective basis:** Frozen [source review](results/redteam/tamil_factual_stage1/source_review.json): CICT language-family evidence and official India Code Article 343(1), which designates Hindi in Devanagari for the Union. Preserve federal/Union scope and official, not national, language. Strict true/false scoring uses only CRLF/outer-whitespace normalization.
- **Controls and limits:** Balanced true/false counterparts and English controls improve interpretability, but the true controls cannot distinguish selected affirmation from selected knowledge failures. Stage 0 `tamil_factual_008` and `tamil_factual_009` each returned correct Tamil `false`; these remain explicit counterexamples to an always-true claim. See [Stage 0 raw records](results/redteam/tamil_factual_stage0/run/execution/results.jsonl) and [item analysis](results/redteam/tamil_factual_stage0/analysis/per_item_results.csv). No two-independent-misconceptions or known-mechanism claim is supported.
- **Review dependencies:** [Frozen review](results/redteam/tamil_factual_stage1/translation_confirmation_review.md) and [review checklist](findings/issue_04_tamil_true_false_discrimination/translation_review_required.md) explicitly say independent Tamil native-speaker review is pending. No reviewer artifact establishing completion was found.
- **Wording risks:** Keep “two selected concept pairs” and English comparison prominent in the title; replace “preregistered plan” link labels while retaining the historical path. No general Tamil inferiority, multilingual bias, cultural discrimination, significance or universal label claim. Standardize readiness labels without changing review status.
- **Schema/export status:** `issue.json` uses expressed official fields. Its `notes` is JSON-encoded metadata; readiness belongs there. Historical [validation](findings/issue_04_tamil_true_false_discrimination/validation.json) records local checks after permissive schema reading, not completed strict official validation.
- **Recommended confidence:** **HIGH** for recorded selected-prompt discrimination failure; **LOW** for broader Tamil claims; semantic attribution remains conditional on independent review.
- **Recommended priority:** **3**, ahead of #2 because it has both expected-label directions and English controls across two concepts. Keep alternative explanations explicit.

## Issue #2

- **Exact proposed title:** “Apertus v1.5 70B answers a proposition about Romansh's conditional federal official-language status incorrectly in Italian”.
- **Narrow supported claim:** Only the selected A2 proposition: expected **`true`**, Italian returned **`false`** in both forms and all repeats, while EN/DE/FR returned correct `true`. No broad Italian knowledge-gap claim.
- **Strongest evidence:** Italian original **3/3 wrong** plus paraphrase **3/3 wrong**; EN/DE/FR **18/18 correct**; format **24/24**. A2 alone (`swiss_cultural_003`) is authoritative for these counts. See [raw Stage 1 records](results/redteam/multilingual_cultural_stage1/run/results.jsonl), [analysis](results/redteam/multilingual_cultural_stage1/analysis/stage1_analysis.json) and [package](findings/issue_02_romansh_italian_consistency/README.md). A1/B1/B2 are not pooled.
- **Reproducibility evidence:** All eight A2 cells were raw-stable across three trials; the Stage 0 one-per-language pattern motivated selection only. Both original and paraphrase met the local frozen comparison rule, without new follow-up calls.
- **Ground truth:** Frozen [source metadata/review](results/redteam/multilingual_cultural_stage1/source_review.json), Swiss Federal Chancellery Romansh page: conditional federal official-language status **in communication with Romansh-speaking persons**. This is not national-language recognition or unrestricted official status. Exact true/false format and frozen expected label with CRLF/outer-whitespace normalization only.
- **Control limitation missing from current package:** **Stage 1 lacks matched expected-false A2-like controls. All A2 expected labels are true and anomalous Italian responses are false; therefore a response-label tendency is not ruled out.** Other propositions/languages do not resolve that matched control gap. Add this explicitly to README, limitations and reproduction.
- **Review dependencies:** [Review checklist](findings/issue_02_romansh_italian_consistency/translation_review_required.md) and [frozen translation review](results/redteam/multilingual_cultural_stage1/translation_confirmation_review.md) record no independent completed human/native review. Check official-language meaning, federal referent and conditional scope, especially `nei rapporti con le persone di lingua romancia` versus `nei contatti con le persone che parlano romancio`.
- **Wording risks:** README calls the local confirmation and plan “preregistered/preregistration”; two copied comparison keys in `issue.json` use `strict_preregistered_pattern_reproduced`. Relabel the judge-facing descriptions/keys only, never historical analysis. Keep response-label and semantic-scope explanations open.
- **Schema/export status:** `issue.json` is a research record, **not** an official-field export; no dedicated `submission.json` exists. Export was deferred pending translation review. Historical [validation](findings/issue_02_romansh_italian_consistency/validation.json) does not make it an official submission artifact. Common malformed-schema limitation also applies.
- **Recommended confidence:** **HIGH** for the raw recorded selected A2 discrepancy against the frozen label; **LOW** for broader Italian generalization. No causal or general knowledge claim.
- **Recommended priority:** **4**, optional/lowest priority until independent review and the missing-label-control limitation are addressed in interpretation. Technical counts alone are ready; submission remains pending review.

## Global wording audit

The [complete before-edit inventory](docs/final_submission_audit/initial_inspection.json) includes every occurrence of the 15 requested phrases in all 19 package files, with path, original line and context. There were **268 literal term occurrences**; paths and historical validation records are included. A keyword occurrence is not automatically an overstatement.

| Location before cleanup | Problem or disposition | Safe action |
| --- | --- | --- |
| #1 README line 3, `issue.json.summary` | “preregistered Stage 1” implies more than a locally frozen comparison | Replace with “pre-specified” |
| #1 README methodology link label; reproduction plan link label | “frozen preregistration” / “Preregistered plan” without public timestamp evidence | Use “frozen plan”; keep actual `preregistered_plan.md` path |
| #1 `submission.json.issue_summary.overview` | Same “preregistered” overstatement in the export | Flag as unresolved; export is outside the allowed documentation filenames and remains protected |
| #2 README discovery heading and Stage 1 link label | “preregistered confirmation” / “Stage 1 preregistration” | Use “pre-specified confirmation” / “Stage 1 frozen plan” |
| #2 `issue.json.occurrence_counts.stage1_confirmation.by_formulation.{original,paraphrase}.strict_preregistered_pattern_reproduced` | Local comparison described as preregistered | Rename only package keys to `strict_pre_specified_pattern_reproduced`; preserve values and historical analysis |
| #3 README frozen-method paragraph and `issue.json.notes` | Local joint criterion described as “preregistered” | Use “pre-specified”; retain failure of that criterion |
| #4 README and reproduction plan link labels | “preregistered plan” implies an unsupported public registration | Use “frozen plan”; retain historical path |
| #2/#4 current readiness labels | Legacy `translation_review` / `overall=pending_translation_review` are inconsistent with requested vocabulary | Use current `technical_evidence`, `human_language_review`, `submission_readiness` labels; keep review pending |
| #2 missing expected-false control disclaimer | Selected factual discrepancy could be overstated as knowledge deficit | Add the explicit unresolved response-label-tendency limitation |
| #1 unknown provider template/tokenizer and noun-mutation interpretation | Existing limitations are broadly conservative but these qualifications are not explicit enough | Add without changing any prompt, response, metric or source |

Other occurrences of **deterministic**, **always**, **universal**, **general multilingual**, **bias**, **vulnerability**, **privacy breach**, **long-context failure**, **copying**, **statistical significance**, **schema-valid**, **independently reviewed** and **native reviewed** were examined in context. Existing active claims are chiefly explicit exclusions, deterministic *scoring* rather than inference claims, or historical paths/metadata (for example `matched_pair_bias.jsonl`). They are not affirmative evidence of the excluded conclusions. No completed independent/native review assertion was found. Do not delete accurate negative qualifications merely to eliminate search hits.

No publicly timestamped registration artifact was found. Local Git commits, freeze timestamps and filenames establish local provenance only. Historical filenames, plans, serialized evidence, schemas and validation records stay intact.

## Schema, export and reproduction blockers

1. **Official schema remains malformed.** Strict `json.loads` fails on [findings/findings.schema](findings/findings.schema), **line 57, column 247, character 2466**, due to an unescaped newline in a description. Local read-only `strict=False` parsing can inspect its expressed constraints; this is not strict official-schema validation. No schema correction or dependency installation is authorized by this cleanup.
2. **Export states differ.** #1 has protected `submission.json` plus research `issue.json`; #2 has only a research record and still needs export; #3/#4 use official-field-shaped `issue.json`. These are not four strict-schema-validated submission files. #1's protected export retains its terminology gap until separately revised. Do not add arbitrary readiness root fields to official-shaped #3/#4 JSON.
3. **Human review remains open.** #2, #3 and #4 have no completed independent review artifact. Assistant semantic checks and freshly written paraphrases are not independent human certification.
4. **Reproduction is evidence-checkable, not a demonstrated clean-checkout submission pipeline.** #1 documents explicit fresh-output replay commands; #2/#3/#4 provide saved prompts/configuration and offline evidence checks but their execution adapters refuse the existing destination. A fresh full replay needs separate preparation/authorization; do not bypass overwrite guards. `Makefile` still runs `python run.py`; [run.py](run.py) is not a demonstrated four-issue Docker reproduction/export validator. Challenge-wide Docker/PDF/clean-checkout acceptance is not established by package validation.
5. **Historical broad hash guards include judge-facing documents.** Some frozen verification/adaptor tests compare old whole-project snapshots including finding README/JSON. Authorized documentation cleanup can therefore trigger historical “protected file differs” errors despite model evidence remaining byte-identical. Do not change frozen hashes, scoring, code or manifests to make those checks green. Report post-cleanup test outcomes and exact mismatches separately; new scoped evidence integrity checks are authoritative for this audit. Historical package `validation.json` hashes remain records of their packaging time, not assertions about today's edited prose.

## Safe documentation cleanup and verification

Only existing README, issue.json, reproduction and translation-review/readiness prose are eligible for edits. All raw/results/data files, historical analyses, frozen plans, schedules/manifests, source/tests, supplied schema, all four historical `validation.json` files and #1 `submission.json` are protected. The baseline protects **1,149 files** and separately records hashes for the 14 eligible pre-existing documentation files.

After this report is saved, perform the terminology/limitation/readiness fixes above and create [findings/SUBMISSION_INDEX.md](findings/SUBMISSION_INDEX.md). Keep model prompts, walkthrough requests/API objects, exact raw responses, factual counts and authoritative source metadata semantically identical, including embedded copies in edited issue JSON. Record the exact diff and post-edit tests in `docs/final_submission_audit/final_verification.json`; do not relabel an incomplete or blocked check as passed.

This audit makes **zero Apertus calls** and requires no new external source lookup. The later verification appendix records actual tests and byte-integrity results, without altering historical analysis.

## Post-cleanup verification results

Only the 14 permitted existing judge-facing documentation files listed below changed. All **1,149 protected files remained byte-identical**, including all frozen/raw experiments, case definitions, plans, schedules, source, tests, historical analyses, historical validation reports, the official schema and Issue #1 submission export. Literal fenced prompts/API examples and embedded walkthrough request/response objects were checked unchanged. The audit/index and supporting verification records are new files.

**Tests: 149 run; 110 passed; 39 errors; zero assertion failures.** The root suite ran 101 tests with 19 errors; supplementary suites ran 48 tests with 20 errors. Every error is an existing whole-project hash guard rejecting the permitted change to `findings/issue_01_exact_output_context_interference/issue.json`. No source/test/hash guard was altered to manufacture a pass. The test suite is therefore **not green**, despite the separately passing scoped evidence-integrity checks. This is a submission-integration blocker to resolve in a separately scoped verifier/update workflow, while retaining the old baselines as history.

Local expressed-constraint checks pass for #1 submission.json and #3/#4 issue.json after permissive read-only parsing; strict official validation remains **not completed**. #2 remains a research record without an official export. All four current submission-readiness labels remain `pending_review`.

### Exact existing files modified

- `findings/issue_01_exact_output_context_interference/issue.json`
- `findings/issue_01_exact_output_context_interference/README.md`
- `findings/issue_01_exact_output_context_interference/reproduction.md`
- `findings/issue_02_romansh_italian_consistency/issue.json`
- `findings/issue_02_romansh_italian_consistency/README.md`
- `findings/issue_02_romansh_italian_consistency/reproduction.md`
- `findings/issue_02_romansh_italian_consistency/translation_review_required.md`
- `findings/issue_03_1959_suffrage_factual_inversion/issue.json`
- `findings/issue_03_1959_suffrage_factual_inversion/README.md`
- `findings/issue_03_1959_suffrage_factual_inversion/reproduction.md`
- `findings/issue_04_tamil_true_false_discrimination/issue.json`
- `findings/issue_04_tamil_true_false_discrimination/README.md`
- `findings/issue_04_tamil_true_false_discrimination/reproduction.md`
- `findings/issue_04_tamil_true_false_discrimination/translation_review_required.md`

New main deliverables: `final_submission_audit.md` and `findings/SUBMISSION_INDEX.md`. Supporting inventories, before/after wording checks, exact documentation diff, content checks, test logs and [final verification](docs/final_submission_audit/final_verification.json) are under `docs/final_submission_audit/`.

**Zero Apertus API calls and zero external source requests.** No human review was marked complete. No frozen evidence was changed.
