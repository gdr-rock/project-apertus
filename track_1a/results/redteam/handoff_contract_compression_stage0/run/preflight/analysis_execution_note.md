# Pre-inference execution/analysis adapter note

All existing frozen inputs and scorer/classifier functions remain unchanged. The new run/code adapter consumes saved requests directly using src.inference.call_apertus and src.logger.save_experiment. It never invokes scheduling, prompt construction, or source generation. Offline verifier recomputation remains solely an integrity check.

Analysis delegates primary scores, word counts, category aggregation, base/strong candidate classifiers and recurrence to frozen code/prepare.py. Additional reporting fields explicitly requested by the execution task: semantic_review_required flags without semantic judging, per-field typed-restoration diagnostics (all nine fields plus contract subset, with separate budget gates), and the requested Stage 1 recommendation gates. No semantic reclassification or new experimental factor is introduced.

Non-string provider content, if encountered, is retained verbatim in metadata and the full raw API response, with null logger response because the unchanged historical logger word estimator accepts only string/None. It remains unknown to the frozen scorer, never nine omissions. Exact raw strings are always preserved unchanged.

All adapter tests use synthetic offline fixtures; they are not model evidence. No results existed when this adapter/report implementation was written. Stop on first logged API error, SDK retries zero; no replacements, reruns or follow-ups. Stage 1 is not performed.
