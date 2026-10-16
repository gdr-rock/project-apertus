# Syntax-only local schema repair

`findings/findings.schema` is the supplied official file and remains byte-identical
(SHA256 `6f1ef151154578fdabbbc31d3ee2d9738a09e004cefcf37ed97f6527c0717508`).
A strict JSON reader rejects its unescaped CRLF in the topic-area description.

`findings.schema.syntax_fixed.json` changes exactly the original CR and LF bytes
at zero-based offsets 2522 and 2523 into the JSON escapes `\r` and `\n`.
It changes no other bytes, definitions, types, limits, required fields or
`additionalProperties` rules. Its decoded object equals a permissive read of
the supplied file. SHA256:
`f9ebc56e788073d66288dbf2866c923fe58e6b4b59d98112517d45d9cae8f947`.

`tools/validate_submission.py` uses the complete `jsonschema` Draft 2020-12
validator and format checker against this repaired copy, checks all four final
exports, then checks exact source-linked walkthroughs and protected-file hashes.
Passing means validation of the intended schema constraints; it is never claimed
as strict validation against the unparseable raw official file.
