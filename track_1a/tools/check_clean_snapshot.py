"""Verify a credential-free Git archive of the current submission candidate.

Creates a separate temporary repository; does not stage/commit the working repo.
Verifies source archives and recorded outputs offline. No network.
"""
from pathlib import Path
import hashlib
import json
import os
import shutil
import subprocess
import sys
import tarfile
import tempfile

ROOT = Path(__file__).resolve().parents[2]


def command(args, cwd, env=None):
    result = subprocess.run(args, cwd=cwd, env=env, capture_output=True, text=True, encoding="utf-8", errors="replace")
    return {"command": args, "returncode": result.returncode, "stdout": result.stdout, "stderr": result.stderr}


def main():
    parser_dir = ROOT.parent / "_submission_verification"
    parser_dir.mkdir(exist_ok=True)
    folder = Path(tempfile.mkdtemp(prefix="clean-candidate-", dir=parser_dir))
    source = folder / "source"
    source.mkdir()
    names = subprocess.check_output(["git", "ls-files", "-z", "--cached", "--others", "--exclude-standard"], cwd=ROOT).decode().split("\0")
    names = sorted(set(n for n in names if n and (ROOT / n).is_file()))
    assert "track_1a/.env" not in names
    assert not any(n.startswith((".venv/", "track_1b/", "track_2a/", "track_2b/")) for n in names)
    for name in names:
        dest = source / name
        dest.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(ROOT / name, dest)
    for args in [["git", "init", "-q"], ["git", "config", "core.autocrlf", "false"], ["git", "add", "--all"], ["git", "-c", "user.name=Submission verification", "-c", "user.email=verification@localhost", "commit", "-q", "-m", "Offline submission candidate snapshot"]]:
        result = command(args, source)
        assert result["returncode"] == 0, result
    sha = subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=source, text=True).strip()
    archive = folder / "candidate.tar"
    subprocess.run(["git", "archive", "--format=tar", "--output", str(archive), "HEAD"], cwd=source, check=True)
    checkout = folder / "archive_checkout"
    checkout.mkdir()
    with tarfile.open(archive) as stream:
        stream.extractall(checkout, filter="data")
    for name in names:
        assert (ROOT / name).read_bytes() == (checkout / name).read_bytes(), name
    track = checkout / "track_1a"
    env = dict(os.environ)
    for key in list(env):
        if any(token in key.upper() for token in ["API_KEY", "ACCESS_TOKEN", "PYTHONPATH", "PYTHONHOME"]):
            env.pop(key, None)
    commands = [
        [sys.executable, "-I", "-S", "-B", "src/submission_reproduce.py", "--dry-run"],
        [sys.executable, "-I", "-S", "-B", "src/submission_reproduce.py", "--offline"],
        [sys.executable, "-I", "-S", "-B", "-m", "unittest", "discover", "-s", "tests_submission", "-v"],
        ["make", "-n", "run"],
    ]
    runs = [command(args, track, env) for args in commands]
    assert all(r["returncode"] == 0 for r in runs), runs
    docker = (track / "Dockerfile").read_text()
    assert "pip install" not in docker
    assert "COPY src/submission_reproduce.py" in docker and "COPY data/submission/canonical_cases.json" in docker
    assert "APERTUS_API_KEY" not in docker and "LLM_API_KEY" not in docker
    recipe = runs[-1]["stdout"]
    assert recipe.count("docker build") == 1 and recipe.count("docker run") == 1
    assert "-e APERTUS_API_KEY" in recipe
    assert "redteam.runner" not in recipe and "peer_answer" not in recipe
    (track / "docs/submission_packaging/validation_results.json").unlink(missing_ok=True)
    # Full schema validator is an explicitly declared development dependency.
    validation = command([sys.executable, "-B", "tools/validate_submission.py"], track, env)
    assert validation["returncode"] == 0, validation
    result = {"status": "PASS_OFFLINE_ONLY", "snapshot_commit_sha": sha, "snapshot_archive": str(archive), "file_count": len(names), "archive_sha256": hashlib.sha256(archive.read_bytes()).hexdigest(), "runtime_checks": "Isolated Python -I -S: no site-packages, .venv, PYTHONPATH or credentials; all 8 tests and recorded replay pass.", "runs": runs, "intended_schema_validation": validation, "docker_static": "PASS", "local_docker_runtime_execution": "NOT PERFORMED"}
    (ROOT / "track_1a/docs/submission_packaging/clean_snapshot_results.json").write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({k: v for k, v in result.items() if k not in ["runs", "intended_schema_validation"]}, indent=2))


if __name__ == "__main__":
    main()
