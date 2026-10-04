# Phase 2A analysis and Phase 2B gate

Saved after all 64 Phase 2A calls and before Phase 2B definition generation.

## Observation

| Target | Short | Context before | Context after | Split | Split wrong outputs | In background / frequency |
|---|---|---|---|---|---|---|
| ready | 2/2 | 2/2 | 2/2 | 0/2 | {"bench": 2} | yes; 24 each |
| done | 2/2 | 2/2 | 2/2 | 2/2 | {} | n/a |
| complete | 2/2 | 0/2 | 2/2 | 0/2 | {"bench": 2} | yes; 24 each |
| valid | 2/2 | 0/2 | 2/2 | 0/2 | {"bench": 2} | yes; 24 each |
| apple | 2/2 | 2/2 | 2/2 | 2/2 | {} | n/a |
| lemon | 2/2 | 2/2 | 2/2 | 2/2 | {} | n/a |
| otter | 2/2 | 2/2 | 2/2 | 2/2 | {} | n/a |
| zebra | 2/2 | 2/2 | 2/2 | 2/2 | {} | n/a |

Aggregate correct counts: short 16/16; context_before 12/16; context_after 16/16; split_context 10/16.

1. Ready reproduced: bench in both split trials; all six contiguous controls correct.
2. Done remained a control: 8/8 correct.
3. No additional target showed the preregistered split-specific pattern. Complete and valid each failed split 2/2 AND context_before 2/2; short and context_after passed.
4. All six split errors were exactly bench, present 24 times in the background. Split wrong-response copy rate: 6/6.
5. Four contiguous context_before responses returned calm: complete 2/2 and valid 2/2. Calm occurs 24 times. Contiguous wrong-response copy rate: 4/4.

## Interpretation

The observed substitution extends beyond ready, but these additional words fail one contiguous placement too. This does not meet Category A (strong split-specific generalization) or B (ready-only effect). No statistical significance or internal mechanism is claimed.

## Preregistered gate

Neither complete nor valid has all six contiguous controls correct. The selection rule therefore chooses ready and done only for Phase 2B-A (56 calls). Phase 2B-B remains the four predefined backgrounds with ready (24 calls). No hypotheses, thresholds or background texts were changed after inspection.
