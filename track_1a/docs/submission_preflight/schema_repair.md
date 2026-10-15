# Local schema syntax repair and preflight

This is a syntax-repaired local copy used for preflight only. It is not the official supplied schema and passing it is not strict official-schema validation.

The supplied `findings/findings.schema` remains byte-identical. The new local copy changes only the two raw bytes of the unescaped CRLF inside the topic-area description string. All bytes outside that string are unchanged. The repaired JSON decodes to exactly the same object as a permissive read of the original; no schema fields, constraints or required properties were added, deleted or relaxed.

| Original zero-based byte offset | Original byte | Replacement bytes | JSON escape |
| ---: | --- | --- | --- |
| 2522 | `0d` | `5c72` | `\r` |
| 2523 | `0a` | `5c6e` | `\n` |

Supplied schema SHA-256: `6f1ef151154578fdabbbc31d3ee2d9738a09e004cefcf37ed97f6527c0717508`.
Local copy SHA-256: `f9ebc56e788073d66288dbf2866c923fe58e6b4b59d98112517d45d9cae8f947`.

Original strict parse fails at an unescaped description newline. Byte offsets above refer to original raw bytes, including CRLF line endings; prior audit text positions used newline-normalized text and therefore differ. The replacement is CR `0d` ? literal `\r` (`5c72`) and LF `0a` ? literal `\n` (`5c6e`). This is JSON escaping, not a change to the description value.

## Run locally

From `project-apertus/track_1a/`:

```powershell
& ..\.venv\Scripts\python.exe -X utf8 -B docs/submission_preflight/run_preflight.py
```

This uses only the standard library and performs zero API/network calls. Existing local artifacts are accepted only if the recomputed bytes are identical; it will not overwrite differing artifacts. For a distinct later report, use `--output` with a new local result filename. The original supplied schema and all historical artifacts are read-only inputs.

## Interpretation

The checker evaluates the expressed type, required, additionalProperties, properties, enum, maxLength, minItems, maxItems and items constraints. It is not a full Draft 2020-12 validator. No current candidate supplies a declared `format` field; a newly supplied format is rejected as unimplemented rather than silently asserted valid. No dependency was installed.

| Candidate | Local expressed-constraint check | Interpretation |
| --- | --- | --- |
| #1 | FAIL (30 diagnostics) | Research-record fields do not satisfy the official export shape; keep provisional and create a separately reviewed export. |
| #2 | FAIL (30 diagnostics) | Research-record fields do not satisfy the official export shape; keep provisional and create a separately reviewed export. |
| #3 | PASS (0 diagnostics) | Official-field-shaped record passes these local checks only; human review and official validation remain pending. |
| #4 | PASS (0 diagnostics) | Official-field-shaped record passes these local checks only; human review and official validation remain pending. |

The candidate files remain exact copies of the corrected records. They were not silently rewritten or stripped merely to pass preflight. The #1 historical submission.json was not copied into the current candidate. Full diagnostic paths and exact input hashes are in [preflight_results.json](preflight_results.json).

**Official schema validation remains unresolved for every candidate.** Passing these local checks is not strict official-schema validation and does not complete independent language review.
