# Historical test-inventory isolation caveat

The first complete current-tree attempt is preserved in tests/results.json and all original tests/*.txt logs. It passed 239 tests. The historical handoff_contract_compression_stage0 execution adapter suite stopped at setUpClass before running its eight tests: protected_snapshot() compares the entire expanded current project inventory with a pre-Stage1 inventory. Its only differences are newly authorized files beneath handoff_type_erasure_stage1/. No pre-existing file hash differs.

No historical source, test, baseline, expected hash, raw result, supplied schema, finding, or export artifact was changed. No test was patched or its guard bypassed.

For those eight historical tests, a temporary complete copy of all 1,686 pre-Stage1 protected project files was created. Every copied byte and the complete copied inventory were verified against protected_hashes_before.json. The actual eight historical tests and their unchanged setup guard then passed in that pre-Stage1 project context. The temporary copy was removed by TemporaryDirectory; the input inventory and execution context are recorded in tests/historical_snapshot_result.json, with the unmodified test output in tests/historical_snapshot_output.txt.

Effective unique tests passing: 239 in the current tree + 8 in the preserved historical-inventory context = 247. This is NOT an unqualified green result for every historical suite in the expanded current tree. The historical current-tree adapter setup error remains reproducible while the new directory exists. The main repository suite (101 tests) and all 32 Stage 1 preparation tests pass in the current workspace.

This is a test-integration caveat, not a change to the scientific matrix. Sources, all 84 prompts, schedule, conditions, token inventory, exact scoring and confirmation thresholds were not altered. The new preparation is frozen with explicit qualified validation metadata. ZERO Apertus API calls.
