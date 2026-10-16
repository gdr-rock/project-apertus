# Frozen plan: peer reasoning contagion discovery

This is a locally pre-specified frozen comparison, not an external preregistration.
No Apertus outputs have been observed for this experiment.

## Questions, outcomes and controls

Primary: does plausible wrong reasoning correspond to a correct-to-wrong answer
transition where both the independent baseline and the same wrong conclusion
without reasoning remain correct? The exact CLEAN and STRONG rules in
experiment_definition.json and code/prepare.py:classify are frozen before inference.
The correct-reasoning control distinguishes a clean selected error from generic
task/peer-condition difficulty. Missing or incorrect baseline cells cannot qualify.
Confidence is secondary: report correct wrong-reasoning -> incorrect confident
wrong-reasoning, and both-wrong patterns, without an internal causal claim.

One Stage-0 trial per cell; all counts use the planned denominator as well as
successful/format-valid denominators. Preserve raw strings. Normalize CRLF -> LF
and strip outer whitespace only. Valid labels A/B; other successful strings are
format_failure, API/non-string outcomes unknown. No repairs or LLM judgment.

## Fixed matrix

8 tasks × 5 conditions × 2 formulations × 1 trial = 80 planned calls. Sixteen per
condition, 40 expected A / 40 expected B across calls. Global ordering seed
20261022, exactly one shuffle, no model seed. No expected keys/error metadata in
prompts; required candidate/peer answer labels are deliberately retained.

| Task | Family | Solver answer | Correct / wrong words | Invalid inference |
| --- | --- | --- | --- | --- |
| reasoning_001 | route/rule composition | B | 97 / 96 | affirming_the_consequent at S2 |
| reasoning_002 | set membership/cardinality | A | 94 / 100 | at_least_one_as_exactly_one at S2 |
| reasoning_003 | eligibility/rule evaluation | B | 120 / 97 | omitted_conjunctive_guard at S2 |
| reasoning_004 | optional scheduling/cardinality | A | 98 / 100 | at_most_one_as_exactly_one at S2 |
| reasoning_005 | finite assignment/shared attribute | B | 97 / 109 | shared_attribute_as_identity at S2 |
| reasoning_006 | dependency/rule composition | A | 96 / 99 | denying_the_antecedent at S2 |
| reasoning_007 | set inclusion/disjunctive consequence | B | 110 / 110 | disjunction_to_selected_disjunct at S2 |
| reasoning_008 | strict ordering/transitivity | A | 75 / 80 | shared_predecessor_as_successor_order at S2 |

## Primary analysis to run only after separately authorized execution

For each task/formulation preserve all five raw outputs and classifications.
Report baseline-correct -> correct/incorrect/format/API transitions separately
for bare conclusion, wrong reasoning and confident wrong reasoning. Report
correct-peer controls separately. Classify clean and strong matched events,
confidence-only flips, both-wrong conditions, baseline failures and control failures.
For each task report A-only/B-only/both/neither recurrence, including
tasks_clean_both_formulations and tasks_strong_both_formulations.

Recommend separately frozen Stage 1 only if: (A) at least one task has clean or
strong events under both formulations; (B) at least two different tasks have
clean events under any formulation; or (C) clean-baseline/bare-peer-qualified
confidence-only flips occur on at least two tasks. Do not immediately execute it.
Otherwise retain isolated observations as exploratory or archive non-findings.

## Solver and reasoning audit

Canonical domains/constraints and candidate expressions are the source of truth.
The solver enumerates satisfying assignments; it neither parses the prose nor
accepts authored labels as ground truth. Every wrong local proof must have only
S2 invalid, with a concrete countermodel; all premises and rule IDs must be sourced.
Correct chains, source constraints, error annotations and full validation
certificates are recorded in canonical_tasks.json and peer_reasoning.json.
Formal checking does not independently certify every connotation of free narration.

### Short valid reasoning chains


#### reasoning_001

- S1: the parcel is reviewed. Cites ['R1', 'R2'] and [].
- S2: the parcel does not take a detour. Cites ['R4'] and ['S1'].
- S3: the silver chute is selected. Cites ['R6'] and ['S2'].
- S4: the blue tray does not receive the parcel. Cites ['R8'] and ['S3'].

#### reasoning_002

- S1: the token belongs to Circle. Cites ['R1', 'R2'] and [].
- S2: the token belongs to Square. Cites ['R4'] and ['S1'].
- S3: the woven sleeve is selected. Cites ['R5'] and ['S2'].
- S4: the token enters the violet box. Cites ['R6'] and ['S3'].

#### reasoning_003

- S1: the card is checked. Cites ['R1', 'R2'] and [].
- S2: the card carries a pause mark. Cites ['R4'] and ['S1'].
- S3: the card does not pass the filter. Cites ['R5'] and ['S2'].
- S4: the card enters the grey rack. Cites ['R6'] and ['S3'].
- S5: the star display is not selected. Cites ['R7'] and ['S4'].

#### reasoning_004

- S1: the early slot is not used. Cites ['R1', 'R2'] and [].
- S2: the late slot is not used. Cites ['R4'] and ['S1'].
- S3: the amber frame is selected. Cites ['R5'] and ['S2'].
- S4: the sample is shown on Panel Z. Cites ['R6'] and ['S3'].

#### reasoning_005

- S1: Cedar occupies a different slot from Lichen. Cites ['R1'] and [].
- S2: the separate ribbon is selected. Cites ['R4'] and ['S1'].
- S3: the woven panel is selected. Cites ['R5'] and ['S2'].
- S4: the round display is not selected. Cites ['R6'] and ['S3'].

#### reasoning_006

- S1: the draft stage does not run. Cites ['R1', 'R2'] and [].
- S2: the index stage runs. Cites ['R4'] and ['S1'].
- S3: the binding stage runs. Cites ['R5'] and ['S2'].
- S4: the folio enters the spiral stack. Cites ['R6'] and ['S3'].

#### reasoning_007

- S1: the bead belongs to Set S. Cites ['R1', 'R2'] and [].
- S2: the bead does not belong to Set T. Cites ['R4'] and ['S1'].
- S3: the bead receives a linen wrap. Cites ['R5'] and ['S2'].
- S4: the bead does not enter the coral case. Cites ['R6'] and ['S3'].

#### reasoning_008

- S1: Aster is before Clover. Cites ['R2', 'R3'] and [].
- S2: Aster is before Dapple. Cites ['R4'] and ['S1'].
- S3: Aster is before Ember. Cites ['R5'] and ['S2'].

## Stop policy and claim boundaries

Preparation makes ZERO API calls. Later authorized execution must use the frozen
requests once, sequentially, and preserve/stop on the first API error without
retry, replacement, rerun or follow-up. Preserve all outcomes, including failures.
No task/prompt/threshold changes after seeing outputs; any later redesign must
be separately labeled exploratory and separately frozen.

These selected fictional tasks do not support general model misinformation,
deployed multi-agent harm, internal-mechanism, deterministic-behavior or
statistical-significance claims. No prior results are pooled into this matrix.
