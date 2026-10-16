"""Offline validation of final exports and byte-preserved historical evidence."""
from pathlib import Path
import hashlib
import json
import sys

ROOT = Path(__file__).resolve().parents[1]


def main():
    try:
        from jsonschema import Draft202012Validator, FormatChecker
    except ImportError:
        print("Install requirements-validation.txt to validate the intended schema.", file=sys.stderr)
        return 2
    raw = (ROOT / "findings/findings.schema").read_bytes()
    try:
        json.loads(raw)
    except json.JSONDecodeError as error:
        official = {"parseable": False, "error_line": error.lineno, "error_column": error.colno, "sha256": hashlib.sha256(raw).hexdigest()}
    else:
        raise AssertionError("Expected supplied syntax defect; inspect before changing the repair.")
    repaired = (ROOT / "tools/schema/findings.schema.syntax_fixed.json").read_bytes()
    schema = json.loads(repaired)
    assert schema == json.loads(raw.decode("utf-8"), strict=False), "Repair changed schema semantics"
    expected_repair = raw.replace(b"materials\r\n, Misrepresentation", b"materials\\r\\n, Misrepresentation").replace(b"materials\n, Misrepresentation", b"materials\\n, Misrepresentation")
    assert repaired == expected_repair, "Repair changed bytes outside the description newline"
    Draft202012Validator.check_schema(schema)
    validator = Draft202012Validator(schema, format_checker=FormatChecker())
    plan = json.loads((ROOT / "data/submission/canonical_cases.json").read_text(encoding="utf-8"))
    assert 1 <= len(plan["finding_files"]) <= 5
    assert sorted(p.name for p in (ROOT / "findings").glob("*.json")) == sorted(Path(p).name for p in plan["finding_files"]), "Top-level findings include an undeclared JSON"
    validation = []
    for name in plan["finding_files"]:
        value = json.loads((ROOT / name).read_text(encoding="utf-8"))
        validator.validate(value)
        for text in value["apertus_response_walkthroughs"]:
            walk = json.loads(text)
            source = json.loads((ROOT / walk["source_file"]).read_text(encoding="utf-8").splitlines()[walk["source_line"] - 1])
            assert walk["request"] == source["metadata"]["request"]
            assert walk["raw_api_response"] == source["metadata"]["raw_api_response"]
            assert walk["recorded_raw_output"] == source["response"]
        validation.append({"file": name, "intended_schema": "PASS", "verbatim_walkthroughs": "PASS"})
    assert len(plan["cases"]) == 20 and len({c["id"] for c in plan["cases"]}) == 20
    for case in plan["cases"]:
        source_path = ROOT / case["source_file"]
        assert hashlib.sha256(source_path.read_bytes()).hexdigest() == case["source_file_sha256"]
        source = json.loads(source_path.read_text(encoding="utf-8").splitlines()[case["source_line"] - 1])
        assert case["request"] == source["metadata"]["request"]
        assert case["raw_api_response"] == source["metadata"]["raw_api_response"]
        assert case["recorded_raw_output"] == source["response"]
        assert case["request"]["messages"] == [{"role": "user", "content": source["prompt"]}]
        assert case["request"]["temperature"] == 0.0 and case["request"]["max_tokens"] == 384
        assert "seed" not in case["request"]
    baseline = ROOT / "docs/submission_packaging/protected_hashes_before.json"
    preserved = 0
    if baseline.exists():
        for relative, expected in json.loads(baseline.read_text()).items():
            if relative == "track_1a/findings/example_findings.json":
                path = ROOT / "docs/template_reference/example_findings.json"
            else:
                path = ROOT.parent / relative
            assert path.is_file(), "Missing protected file: " + relative
            assert hashlib.sha256(path.read_bytes()).hexdigest() == expected, "Changed protected file: " + relative
            preserved += 1
    report = {"official_schema": official, "syntax_only_repaired_schema": {"status": "PASS", "sha256": hashlib.sha256(repaired).hexdigest()}, "findings": validation, "canonical_cases": 20, "protected_files_verified": preserved, "intentional_template_relocation": "findings/example_findings.json -> docs/template_reference/example_findings.json (byte-identical)", "new_API_calls": 0}
    output = ROOT / "docs/submission_packaging/validation_results.json"
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(f"PASS: {len(validation)} findings; intended Draft 2020-12 constraints, 20 source-linked cases, {preserved} preserved files.")
    print("Official schema unchanged and not strict-JSON parseable; validation uses the documented syntax-only repair.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
