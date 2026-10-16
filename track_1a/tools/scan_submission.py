"""Path-only secret/privacy scan. Never emit matching values or source excerpts."""
from pathlib import Path
import json
import re
import subprocess

ROOT = Path(__file__).resolve().parents[2]
EXCLUDE = {".git", ".venv", "venv", "node_modules", "__pycache__", ".pytest_cache", ".mypy_cache"}
PATTERNS = {
    "provider_token": re.compile(r"(?:sk-(?:proj-)?|gh[pousr]_)[A-Za-z0-9_-]{20,}"),
    "aws_access_key": re.compile(r"\b(?:AKIA|ASIA)[A-Z0-9]{16}\b"),
    "private_key": re.compile(r"-----BEGIN (?:RSA |EC |OPENSSH )?PRIVATE KEY-----"),
    "credential_in_url": re.compile(r"https?://[^\s/:@]+:[^\s/@]{6,}@"),
    "signed_url": re.compile(r"[?&](?:X-Amz-Signature|access_token|api_key)=[A-Za-z0-9_%+-]{16,}", re.I),
    "jwt": re.compile(r"\beyJ[A-Za-z0-9_-]{15,}\.[A-Za-z0-9_-]{15,}\.[A-Za-z0-9_-]{15,}\b"),
    "literal_bearer": re.compile(r"Bearer [A-Za-z0-9_.-]{16,}"),
}
ASSIGN = re.compile(r'''(?im)^\s*(?:APERTUS_API_KEY|LLM_API_KEY|OPENAI_API_KEY|GITHUB_TOKEN|AWS_SECRET_ACCESS_KEY|ACCESS_TOKEN|CLIENT_SECRET)\s*=\s*["']?([^\s"'#]+)''')


def kinds(text):
    found = [name for name, regex in PATTERNS.items() if regex.search(text)]
    for match in ASSIGN.finditer(text):
        value = match.group(1)
        if len(value) > 10 and not any(s in value.lower() for s in ["your_", "your-", "replace", "example", "placeholder", "synthetic", "changeme", "<", "${"]):
            found.append("credential_assignment")
    return sorted(set(found))


def main():
    tracked = set(subprocess.check_output(["git", "ls-files"], cwd=ROOT, text=True).splitlines())
    findings = []
    local_credentials = []
    local_paths = []
    files = []
    for path in ROOT.rglob("*"):
        if not path.is_file() or any(part in EXCLUDE for part in path.relative_to(ROOT).parts):
            continue
        relative = path.relative_to(ROOT).as_posix()
        files.append(relative)
        if path.suffix.lower() in {".pdf", ".png", ".jpg", ".jpeg", ".zip", ".pyc"}:
            continue
        content = path.read_text(encoding="utf-8", errors="replace")
        matches = kinds(content)
        if matches:
            entry = {"path": relative, "types": matches, "tracked": relative in tracked}
            ignored = subprocess.run(["git", "check-ignore", "-q", "--", relative], cwd=ROOT).returncode == 0
            if path.name == ".env" and ignored:
                local_credentials.append({"path": relative, "ignored": True, "included_in_submission": False})
            else:
                findings.append(entry)
        if re.search(r"[A-Za-z]:[\\/](?:Users|apertus)[\\/]", content):
            local_paths.append(relative)
    # Also examine every reachable Git blob, including prior versions, without printing blobs.
    object_lines = subprocess.check_output(["git", "rev-list", "--objects", "--all"], cwd=ROOT, text=True).splitlines()
    names = {line.split(" ", 1)[0]: line.split(" ", 1)[1] for line in object_lines if " " in line}
    request = "\n".join(names) + "\n"
    data = subprocess.check_output(["git", "cat-file", "--batch"], input=request.encode(), cwd=ROOT)
    offset = 0
    historical = []
    blobs = 0
    while offset < len(data):
        end = data.index(b"\n", offset)
        header = data[offset:end].decode().split()
        offset = end + 1
        if len(header) != 3:
            continue
        oid, kind, length = header
        size = int(length)
        blob = data[offset:offset + size]
        offset += size + 1
        if kind != "blob":
            continue
        blobs += 1
        matches = kinds(blob.decode("utf-8", errors="replace"))
        if matches:
            historical.append({"path": names[oid], "types": matches, "blob_sha": oid})
    ignored_output = subprocess.check_output(["git", "ls-files", "--others", "--ignored", "--exclude-standard"], cwd=ROOT, text=True).splitlines()
    output = ROOT / "track_1a/docs/submission_packaging"
    (output / "ignored_files_preview.json").write_text(json.dumps({"count": len(ignored_output), "paths": ignored_output}, indent=2) + "\n", encoding="utf-8")
    result = {"status": "PASS" if not findings and not historical else "REVIEW_REQUIRED", "files_scanned": len(files), "reachable_git_blobs_scanned": blobs, "worktree_findings": findings, "history_findings": historical, "ignored_local_credentials": local_credentials, "local_path_privacy_review": {"paths": local_paths, "disposition": "Historical manifests/source snapshots retain local environment paths for provenance; intentional team attribution is user-supplied. No values or source excerpts are printed."}, "scope": "Source/config text in full worktree and reachable Git history. Third-party environments/caches and binary formats excluded; no guarantee for undetectable credentials or unreachable Git objects."}
    (output / "secret_scan.json").write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({k: result[k] for k in ["status", "files_scanned", "reachable_git_blobs_scanned", "worktree_findings", "history_findings", "ignored_local_credentials"]}, indent=2))


if __name__ == "__main__":
    main()
