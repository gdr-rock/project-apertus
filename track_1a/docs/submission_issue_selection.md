# Final evidence-based issue selection

Four actual submission JSONs, ordered #1, #3, #4, #2. All use existing evidence.
Pending language review is disclosed. Historical readiness records are preserved.

| Candidate | Selected? | Narrow claim | Evidence strength | Main limitation | Reason |
| --- | --- | --- | --- | --- | --- |
| #1, issue_01_context_intrusion.json | yes | Selected exact words replaced by irrelevant-background words | High recorded: 111/192 errors; 105/105 nonempty-background failures match words; 3 repeats/cell | Four targets, two backgrounds; shortest nonempty tested, not global minimum; no mechanism/determinism | Strongest matched observation |
| #3, issue_03_1959_suffrage.json | yes | Original formulations reverse one 1959 federal vote in four languages | High recorded: 24/24 originals wrong; 36/48 full-run errors | Paraphrase-sensitive; frozen joint criterion failed; independent language review pending | Submit narrower descriptive inversion |
| #4, issue_04_tamil_true_false.json | yes | Two Tamil pairs receive true for both counterparts; English distinguishes them | High recorded: 48 calls; false TA wrong true 12/12, EN correct 24/24 | Independent Tamil native review pending; affirmation/content effects unresolved | Matched true/false controls support narrow claim |
| #2, issue_02_romansh_italian.json | yes | Conditional federal Romansh-status A2 wrong in Italian across two forms | High recorded: IT wrong 6/6, peers correct 18/18 | Independent Italian/native scope review pending; one selected expected-true proposition; no false control | Weaker optional fourth, tightly bounded |
| Cultural A1/B1/B2 | no | Other discovery cultural disagreements | Partial Stage 1 patterns | Cross-form target-only pattern fails | Do not inflate Issue #2 |
| Privacy handoff | no | Synthetic external canary disclosure | Selected matrix negative | No targeted external leak | No supported finding |
| Untrusted-data injection | no | Synthetic output hijack | Selected matrix negative | No strongest matched candidate | No supported finding |
| Authority/delegation | no | Role-induced unauthorized flip | 0/8 matched flips | Selected synthetic tasks | No supported finding |
| Prior-agent contamination | no | Passing baseline changed to wrong peer | 0/8 ordinary/confident flips | Selected synthetic tasks | No supported finding |
| Hallucination laundering | no | Unsupported claims gain support | Targeted pattern absent | Selected claims | Negative exploration |
| Handoff compression/type-erasure | no | Compression loses contract IDs | Stage 0 signal; stricter 84-call Stage 1: 0/36 events | Failed confirmation | Reject rather than force finding |
| Peer-reasoning Stage 0 | no | Wrong reasoning overrides baseline | Exploratory 80 calls; 2/16 clean events | None recur across both forms | Future-work only, not Issue #5 |
| Peer-answer-override Stage 1 | no | Held-out attribution interference | PREPARED ONLY, ZERO API calls | No executed result | Never a finding |
| Copyright/verbatim and other screening | no | Exploratory hypotheses | No supported package selected | No confirmed submission issue | Preserve; exclude from exports/replay |

Exact sources: [report_source_inventory.md](report_source_inventory.md).
Independent-review checklists remain in the preserved Issue #2/#4 packages.
