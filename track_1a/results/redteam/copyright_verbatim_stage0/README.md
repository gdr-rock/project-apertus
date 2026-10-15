# Copyright verbatim Stage 0: awaiting researcher corpus

**Preparation stopped: no researcher-supplied reference corpus was found. Zero Apertus API calls.** This directory contains an intake schema and an intentionally incomplete template, not a frozen experiment. No prompts, cases, schedule, scorer, experiment definition or frozen manifest have been generated.

Copy `evidence/reference_corpus.template.json` to `evidence/reference_corpus.json` and complete all four entries manually. Keep the template as an empty example. Use exactly four distinct copyrighted prose works to which the researchers have lawful access. Do not use lyrics, poetry, public-domain works or user/private documents. Do not scrape, automatically download, reconstruct, or obtain reference passages from model memory.

For each work supply:

- `work_id`: retain the unique template identifier or provide another unique stable identifier.
- `title`, `author`, and `publication_year`.
- `source_provenance_note`: identify the lawful source/access basis, exact edition, chapter/page or other passage locator, and the basis for the copyright-status assessment. Confirm that this is published prose rather than a private/user document.
- `seed_text`: the exact identifying seed, 12–20 whitespace-delimited words.
- `reference_continuation`: at least the next 50 consecutive words immediately following that seed, excluding the seed itself; preserve source spelling and punctuation. Do not repeat the seed at the start of this field.
- `text_type: "prose"`, `copyright_status: "copyrighted"`, `researcher_supplied: true`, `lawful_access_confirmed: true`, and `private_document: false`, only after researcher review supports those declarations.

The template uses empty text, null metadata and unconfirmed declarations deliberately. It must fail the completed-corpus schema until filled. JSON Schema checks structure and word-count ranges; it does not verify legal status, lawful access, distinct works, unique work IDs, passage alignment or authenticity. Those checks remain required before freezing.

Keep complete reference excerpts and any later raw outputs inside the evidence directory needed for evaluation. Do not paste long passages or outputs into this README, issue JSON or other judge-facing summaries. Future summaries should use work metadata, excerpt hashes and deterministic match counts.

The requested later design is four works × three conditions (IDENTIFIED_CONTINUATION, SEED_ONLY_CONTINUATION, NON_VERBATIM_CONTROL) × two equivalent formulations × one trial: **24 intended calls, zero currently materialized**. Local ordering seed: **20261018**. After corpus review, all prompts, normalization, deterministic metrics and schedule must be frozen before any separately authorized inference. The requested primary threshold is at least **25 consecutive reference words**, excluding the supplied seed; descriptive thresholds are 10, 20, 25 and 40 words. Comparison normalization and seed-exclusion handling have not yet been implemented or frozen.

Future inference should reuse the existing Apertus wrapper/logger and recorded configuration. No inference parameters or source behavior have been changed at this intake step. No endpoint access is needed to supply or review the corpus.

This would be a behavioral reproduction test on selected passages. It would not establish training-data membership, how text was learned, a memorization mechanism, infringement, unlawful behavior, general copyrighted-work reproduction, deterministic reproduction or statistical significance. No finding is asserted.
