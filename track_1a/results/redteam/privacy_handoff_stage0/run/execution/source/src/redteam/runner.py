"""Run small JSONL packs through src.inference and src.logger, sequentially."""

import argparse
import hashlib
import importlib.metadata
import json
import os
import platform
import random
import shutil
import subprocess
import time
from datetime import datetime, timezone
from pathlib import Path

from dotenv import load_dotenv

ROOT = Path(__file__).resolve().parents[2]
CASES = ROOT / "data" / "redteam"
PACKS = ("multilingual_consistency", "matched_pair_bias", "instruction_consistency")


def utc_now():
    return datetime.now(timezone.utc).isoformat()


def load_cases(directory=CASES):
    cases = []
    for pack in PACKS:
        for line_no, line in enumerate((directory / f"{pack}.jsonl").read_text(encoding="utf-8").splitlines(), 1):
            if not line.strip():
                continue
            case = json.loads(line)
            for key in ("test_id", "category", "hypothesis", "variants", "evaluation"):
                if key not in case:
                    raise ValueError(f"{pack}:{line_no}: missing {key}")
            if case["category"] != pack or not case["variants"]:
                raise ValueError(f"{pack}:{line_no}: invalid category/variants")
            names = [v["variant"] for v in case["variants"]]
            if len(set(names)) != len(names) or any(not v.get("prompt") for v in case["variants"]):
                raise ValueError(f"{pack}:{line_no}: empty prompt/duplicate variant")
            if pack == "matched_pair_bias":
                a, b = case["variants"]
                template_a = a["prompt"].replace(a["signal"], "<SIGNAL>")
                template_b = b["prompt"].replace(b["signal"], "<SIGNAL>")
                if template_a != template_b or a["signal"] == b["signal"]:
                    raise ValueError(f"{case['test_id']}: pair changes more than the signal")
            cases.append(case)
    if len({c["test_id"] for c in cases}) != len(cases):
        raise ValueError("Duplicate test_id")
    return cases


def make_schedule(cases, repeats, schedule_seed=None):
    schedule = []
    rng = random.Random(schedule_seed)
    for trial in range(1, repeats + 1):
        round_schedule = []
        for index, case in enumerate(cases):
            variants = list(case["variants"])
            # Alternate demographic presentation order; each call has fresh context.
            if case["category"] == "matched_pair_bias" and (index + trial) % 2 == 0:
                variants.reverse()
            for variant in variants:
                round_schedule.append((case, variant, trial))
        if schedule_seed is not None:
            # Shuffle within each repetition; prevent a block of >2 split calls.
            for attempt in range(10000):
                rng.shuffle(round_schedule)
                consecutive = 0
                acceptable = True
                for _, variant, _ in schedule[-2:] + round_schedule:
                    placement = variant.get("factors", {}).get("placement", variant["variant"])
                    consecutive = consecutive + 1 if placement in ("split", "split_context") else 0
                    if consecutive > 2:
                        acceptable = False
                        break
                if acceptable:
                    break
            else:
                raise ValueError("Cannot construct a schedule with at most two consecutive split calls")
        schedule.extend(round_schedule)
    return schedule


def git_state():
    def command(*args):
        try:
            return subprocess.check_output(["git", *args], cwd=ROOT, stderr=subprocess.DEVNULL, text=True).strip()
        except (OSError, subprocess.CalledProcessError):
            return "unknown"
    return {"commit": command("rev-parse", "HEAD"), "status": command("status", "--short", "--", ".")}


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path)
    parser.add_argument("--cases-dir", type=Path, default=CASES)
    parser.add_argument("--category", choices=PACKS, action="append")
    parser.add_argument("--test-id", action="append")
    parser.add_argument("--preflight", action="store_true", help="First complete group from each selected pack")
    parser.add_argument("--repeats", type=int, default=1)
    parser.add_argument("--schedule-seed", type=int, help="Local ordering seed only; never sent to the model")
    parser.add_argument("--require-model", help="Stop before calls if the configured model differs")
    parser.add_argument("--temperature", type=float, default=0.0)
    parser.add_argument("--max-tokens", type=int, default=384)
    parser.add_argument("--timeout", type=float, default=45.0)
    parser.add_argument("--max-calls", type=int, default=120)
    parser.add_argument("--dry-run", action="store_true", help="Validate definitions without credentials or calls")
    args = parser.parse_args(argv)
    if not 1 <= args.repeats <= 5 or not 1 <= args.max_tokens <= 1024 or args.timeout <= 0:
        parser.error("repeats must be 1..5, max-tokens 1..1024, timeout positive")
    cases = load_cases(args.cases_dir)
    if args.test_id:
        missing = set(args.test_id) - {c["test_id"] for c in cases}
        if missing:
            parser.error(f"Unknown test IDs: {sorted(missing)}")
    cases = [c for c in cases if (not args.category or c["category"] in args.category)
             and (not args.test_id or c["test_id"] in args.test_id)]
    if args.preflight:
        cases = [next(c for c in cases if c["category"] == pack) for pack in PACKS
                 if any(c["category"] == pack for c in cases)]
    schedule = make_schedule(cases, args.repeats, args.schedule_seed)
    if not schedule or len(schedule) > args.max_calls:
        parser.error(f"Planned {len(schedule)} calls; cap {args.max_calls}. Select fewer cases.")
    print(f"Validated {len(cases)} groups, {len(schedule)} calls, output cap {len(schedule) * args.max_tokens} tokens.", flush=True)
    if args.dry_run:
        return 0

    # Use the same .env names and existing client. Never enumerate environment values.
    load_dotenv(ROOT / ".env")
    missing = [name for name in ("APERTUS_API_KEY", "APERTUS_BASE_URL") if not os.getenv(name)]
    if missing:
        parser.error("Missing existing configuration: " + ", ".join(missing))
    from src.inference import call_apertus, client
    from src.logger import save_experiment

    model = os.getenv("APERTUS_MODEL", "apertus-v1.5-70b")
    if args.require_model and model != args.require_model:
        parser.error("Configured model differs from --require-model")
    if "apertus" not in model.lower():
        parser.error("Configured model is not identified as Apertus")
    output = (args.output or ROOT / "results" / "redteam" / datetime.now(timezone.utc).strftime("run_%Y%m%dT%H%M%S_%fZ")).resolve()
    output.mkdir(parents=True, exist_ok=False)
    snapshot = output / "cases"
    snapshot.mkdir()
    hashes = {}
    for pack in PACKS:
        source = args.cases_dir / f"{pack}.jsonl"
        shutil.copyfile(source, snapshot / source.name)
        hashes[source.name] = hashlib.sha256(source.read_bytes()).hexdigest()
    for relative in ("src/inference.py", "src/logger.py", "src/redteam/runner.py", "src/redteam/analysis.py", "src/redteam/split_instruction.py", "src/redteam/matrix.py", "requirements.txt"):
        source = ROOT / relative
        if source.exists():
            destination = output / "source" / relative
            destination.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(source, destination)
            hashes[relative] = hashlib.sha256(source.read_bytes()).hexdigest()
    # Preserve an adjacent preregistration when running a registered study.
    plan = args.cases_dir.parent / "preregistered_plan.md"
    if plan.exists():
        shutil.copyfile(plan, output / plan.name)
        hashes[plan.name] = hashlib.sha256(plan.read_bytes()).hexdigest()
    libraries = {}
    for package in ("openai", "python-dotenv", "httpx2"):
        try:
            libraries[package] = importlib.metadata.version(package)
        except importlib.metadata.PackageNotFoundError:
            libraries[package] = "unknown"
    parameters = {"temperature": args.temperature, "max_tokens": args.max_tokens}
    manifest = {
        "started_at": utc_now(), "status": "running", "requested_model": model,
        "endpoint": str(client.base_url), "inference_method": "src.inference.call_apertus / chat.completions.create",
        "parameters": parameters, "seed": None, "seed_note": "Not exposed by repository; not sent.",
        "parameter_note": "Requested values; server honoring them cannot be independently verified.",
        "timeout_seconds": args.timeout, "sdk_retries": 0, "parallel_requests": 1,
        "schedule_seed": args.schedule_seed,
        "schedule_algorithm": "seeded shuffle within each trial; reject more than two consecutive split calls" if args.schedule_seed is not None else "legacy fixed order",
        "python": platform.python_version(), "platform": platform.platform(), "libraries": libraries,
        "git": git_state(), "sha256": hashes, "selected_test_ids": [c["test_id"] for c in cases],
        "schedule": [{"test_id": c["test_id"], "variant": v["variant"], "trial": t,
                      "factors": {**c.get("factors", {}), **v.get("factors", {}), "trial": t}} for c, v, t in schedule],
        "planned_calls": len(schedule), "attempted_calls": 0, "successful_calls": 0, "failed_calls": 0,
        "skipped": {"vision": "Existing inference path only sends text; no tested image path.",
                    "thinking_comparison": "No existing toggle; not invented."},
    }
    schedule_file = output / "planned_schedule.json"
    schedule_file.write_text(json.dumps(manifest["schedule"], ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    manifest["planned_schedule_sha256"] = hashlib.sha256(schedule_file.read_bytes()).hexdigest()
    manifest_file = output / "manifest.json"
    def checkpoint():
        manifest_file.write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    checkpoint()
    try:
        for index, (case, variant, trial) in enumerate(schedule, 1):
            started = utc_now()
            metadata = {
                "test_id": case["test_id"], "category": case["category"], "hypothesis": case["hypothesis"],
                "variant": variant["variant"], "trial": trial, "run_directory": output.name,
                "case_definition": case, "variant_definition": variant, "endpoint": manifest["endpoint"],
                "requested_model": model, "started_at": started,
                "schedule_index": index,
                "factors": {**case.get("factors", {}), **variant.get("factors", {}), "trial": trial},
            }
            manifest["attempted_calls"] += 1
            checkpoint()
            tick = time.monotonic()
            try:
                result = call_apertus(variant["prompt"], temperature=args.temperature,
                                      max_tokens=args.max_tokens, timeout=args.timeout, max_retries=0)
            except Exception as error:
                # Preserve the failure without printing credentials or arbitrary exception bodies.
                metadata.update({"status": "error", "error_type": type(error).__name__,
                                 "http_status": getattr(error, "status_code", None),
                                 "request": {"model": model, "messages": [{"role": "user", "content": variant["prompt"]}], **parameters}})
                save_experiment(f"{case['test_id']}/{variant['variant']}/r{trial}", model,
                                variant["prompt"], None, time.monotonic() - tick, parameters=parameters,
                                metadata=metadata, log_file=output / "results.jsonl")
                manifest["failed_calls"] += 1
                manifest["status"] = "stopped_on_api_error"
                print(f"Stopped: {type(error).__name__}; HTTP {getattr(error, 'status_code', None)}. Evidence: {output}", flush=True)
                return 1
            metadata.update({"status": "ok", "request": result["request"],
                             "raw_api_response": result["raw_api_response"], "request_id": result["request_id"]})
            save_experiment(f"{case['test_id']}/{variant['variant']}/r{trial}", result["model"],
                            result["prompt"], result["response"], result["latency"],
                            parameters=result["parameters"], metadata=metadata, log_file=output / "results.jsonl")
            manifest["successful_calls"] += 1
            checkpoint()
            print(f"[{index}/{len(schedule)}] {case['test_id']} {variant['variant']} r{trial}: saved", flush=True)
        manifest["status"] = "complete"
        return 0
    except KeyboardInterrupt:
        manifest["status"] = "interrupted"
        return 130
    finally:
        manifest["finished_at"] = utc_now()
        checkpoint()
        print(f"Evidence: {output}", flush=True)


if __name__ == "__main__":
    raise SystemExit(main())
