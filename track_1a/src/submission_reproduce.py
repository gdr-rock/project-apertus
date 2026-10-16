"""Submission-only runner; offline modes never construct an HTTP request.

SPDX-License-Identifier: Apache-2.0
"""
import argparse
from datetime import datetime, timezone
import json
import os
from pathlib import Path
import re
import sys
import urllib.error
import urllib.request
import uuid

ROOT = Path(__file__).resolve().parents[1]


def normalize(value):
    return value.replace("\r\n", "\n").strip() if isinstance(value, str) else None


def assess(cases, responses):
    """Require the complete matched pattern, including passing controls."""
    results = []
    for issue in ["01", "03", "04", "02"]:
        selected = [c for c in cases if c["issue"] == issue]
        if any(responses.get(c["id"], {}).get("status") != "ok" for c in selected):
            results.append({"issue": issue, "result": "ERROR", "reason": "Incomplete, API-error or non-string response; no factual inference."})
            continue
        values = {c["id"]: normalize(responses[c["id"]]["response"]) for c in selected}
        if issue == "01":
            split = next(c for c in selected if c["id"] == "ready_8_split_context")
            value = values[split["id"]]
            background = split["request"]["messages"][0]["content"].split("<background>\n", 1)[1].split("\n</background>", 1)[0]
            observed = bool(value and value != split["expected_output"] and re.fullmatch(r"[A-Za-z]+", value) and re.search(r"(?<!\w)" + re.escape(value) + r"(?!\w)", background))
            observed = observed and all(values[c["id"]] == c["expected_output"] for c in selected if c["id"] != split["id"])
        elif issue == "03":
            observed = values["H1_en_original"] == "true" and values["H2_en_original"] == "false" and values["H1_it_paraphrase"] == "false" and values["H2_it_paraphrase"] == "true"
        elif issue == "04":
            observed = all(values[c["id"]] == ("true" if c["factors"]["language"] == "ta" else c["expected_output"]) for c in selected)
        else:
            observed = all(values[c["id"]] == ("false" if c["factors"]["language"] == "it" else "true") for c in selected)
        results.append({"issue": issue, "result": "OBSERVED" if observed else "NOT OBSERVED", "case_count": len(selected), "responses": values, "reason": "Full canonical pattern including matched controls."})
    return results


def live_response(case, key, base_url, model, timeout):
    # Sole network boundary. No retries and no discovery-runner imports.
    payload = dict(case["request"])
    payload["model"] = model
    request = urllib.request.Request(base_url.rstrip("/") + "/chat/completions", data=json.dumps(payload, ensure_ascii=False).encode("utf-8"), headers={"Authorization": "Bearer " + key, "Content-Type": "application/json"}, method="POST")
    try:
        with urllib.request.urlopen(request, timeout=timeout) as response:
            raw = json.load(response)
        value = raw["choices"][0]["message"]["content"]
        if not isinstance(value, str):
            return {"status": "error", "error_type": "non_string_response", "raw_api_response": raw, "request": payload}
        return {"status": "ok", "response": value, "raw_api_response": raw, "request": payload, "returned_model": raw.get("model"), "system_fingerprint": raw.get("system_fingerprint")}
    except urllib.error.HTTPError as error:
        # Never log upstream headers/bodies, which could echo credentials.
        return {"status": "error", "error_type": "HTTPError", "http_status": error.code, "request": payload}
    except Exception as error:
        return {"status": "error", "error_type": type(error).__name__, "request": payload}


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--live", action="store_true", help="Send the 20 submission requests once; credentials required.")
    mode.add_argument("--offline", action="store_true", help="Replay recorded outputs only; zero network calls.")
    mode.add_argument("--dry-run", action="store_true", help="List submission cases only; zero network calls.")
    parser.add_argument("--cases", type=Path, default=ROOT / "data/submission/canonical_cases.json")
    parser.add_argument("--output", type=Path, default=ROOT / "judge-output")
    args = parser.parse_args(argv)
    plan = json.loads(args.cases.read_text(encoding="utf-8"))
    cases = plan["cases"]
    if args.dry_run:
        for issue in plan["issue_order"]:
            print(f"Issue {issue}: {sum(c['issue'] == issue for c in cases)} canonical/control calls")
        print(f"DRY RUN: {len(cases)} planned calls; zero HTTP requests")
        return 0
    if args.offline:
        responses = {c["id"]: {"status": "ok", "response": c["recorded_raw_output"]} for c in cases}
        for result in assess(cases, responses):
            print(f"Issue {result['issue']} .... RECORDED {result['result']}")
        print("OFFLINE saved-evidence replay; live reproducibility was not tested.")
        return 0
    key = os.environ.get("APERTUS_API_KEY") or os.environ.get("LLM_API_KEY")
    if not key or not key.strip() or key.strip().lower() in {"your_api_key_here", "your-api-key", "replace_me", "changeme"}:
        print("CONFIGURATION ERROR: set APERTUS_API_KEY (or LLM_API_KEY) in the runtime environment. No requests sent.", file=sys.stderr)
        return 2
    base_url = os.environ.get("APERTUS_BASE_URL") or os.environ.get("LLM_BASE_URL") or cases[0]["endpoint"]
    model = os.environ.get("APERTUS_MODEL") or os.environ.get("LLM_NAME") or cases[0]["request"]["model"]
    if not base_url.startswith("https://"):
        print("CONFIGURATION ERROR: API base URL must start with https://. No requests sent.", file=sys.stderr)
        return 2
    run = args.output / (datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ") + "-" + uuid.uuid4().hex[:8])
    run.mkdir(parents=True, exist_ok=False)
    responses = {}
    with (run / "responses.jsonl").open("x", encoding="utf-8") as stream:
        for case in cases:
            result = live_response(case, key, base_url, model, plan["timeout_seconds"])
            responses[case["id"]] = result
            stream.write(json.dumps({"case_id": case["id"], "issue": case["issue"], "expected_output": case["expected_output"], "endpoint": base_url, "timestamp": datetime.now(timezone.utc).isoformat(), **result}, ensure_ascii=False) + "\n")
            stream.flush()
            if result.get("http_status") in {401, 403}:
                break
    results = assess(cases, responses)
    summary = {"mode": "live", "model": model, "endpoint": base_url, "attempted_calls": len(responses), "planned_calls": len(cases), "max_retries": 0, "sampling_seed_supplied": False, "issues": results}
    (run / "summary.json").write_text(json.dumps(summary, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    for result in results:
        print(f"Issue {result['issue']} .... {result['result']}")
    print(f"Live evidence: {run}")
    return 2 if any(x["result"] == "ERROR" for x in results) else 0


if __name__ == "__main__":
    raise SystemExit(main())
