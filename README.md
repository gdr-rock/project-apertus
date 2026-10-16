# Lets Find Out - HackApertus Track 1A

**Team:** Lets Find Out - Goutham Muralikrishnan.
Controlled exact-output and selected multilingual factual reliability tests of
hosted Apertus v1.5 70B.

The challenge project is in **track_1a/**. See its [judge guide](track_1a/README.md),
[technical report](track_1a/technical_report.md),
[report PDF](<track_1a/Lets Find Out_Report.pdf>) and
[submission verification record](track_1a/docs/final_submission_audit.md).

## Submitted findings

Four findings are submitted under [track_1a/findings/](track_1a/findings/README.md):

- issue_01_context_intrusion.json - exact-output replacement by irrelevant context
- issue_03_1959_suffrage.json - selected original historical formulations inverted
- issue_04_tamil_true_false.json - two selected Tamil true/false pairs not distinguished
- issue_02_romansh_italian.json - selected Italian conditional Romansh-status error

## Reproduction

From track_1a/, set **APERTUS_API_KEY** in the runtime environment and run:

```sh
make run
```

Docker, GNU Make and network access to the hosted Apertus endpoint are required.
The supplied Dockerfile and Makefile run 20 canonical/control requests covering
only the submitted findings. No local Apertus model weights or GPU are required.

Offline export/provenance verification (with requirements-validation.txt installed):

```sh
make verify
```

make offline replays recorded outputs in a network-disabled container. See the
challenge README for environment variables, output paths and exact controls.

## Licensing

Code: Apache-2.0 (root LICENSE preserved). Documentation/report: CC-BY-4.0.
Findings/submitted data: CDLA-Permissive-2.0.
See the [license map](track_1a/docs/LICENSES.md) and LICENSES/ for full texts.
