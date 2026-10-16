"""Download public template/license references only. Never contacts Apertus."""
from pathlib import Path
import hashlib
import json
import urllib.request

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "track_1a/docs/submission_packaging/official_template"
OUT.mkdir(parents=True, exist_ok=True)
checks = []
for track in ("track_1b", "track_2a", "track_2b"):
    for path in sorted((ROOT / track).rglob("*")):
        if not path.is_file():
            continue
        rel = path.relative_to(ROOT).as_posix()
        with urllib.request.urlopen("https://raw.githubusercontent.com/HackApertus/project-template/main/" + rel, timeout=30) as response:
            remote = response.read()
        checks.append({"path": rel, "official_match_ignoring_line_endings": path.read_bytes().replace(b"\r\n", b"\n") == remote.replace(b"\r\n", b"\n"), "sha256": hashlib.sha256(path.read_bytes()).hexdigest()})
for rel in ("README.md", "track_1a/README.md", "track_1a/technical_report.md", "track_1a/findings/findings.schema"):
    with urllib.request.urlopen("https://raw.githubusercontent.com/HackApertus/project-template/main/" + rel, timeout=30) as response:
        (OUT / rel.replace("/", "__")).write_bytes(response.read())
checks.append({"official_schema_matches_ignoring_line_endings": (ROOT / "track_1a/findings/findings.schema").read_bytes().replace(b"\r\n", b"\n") == (OUT / "track_1a__findings__findings.schema").read_bytes().replace(b"\r\n", b"\n")})
(OUT.parent / "template_comparison.json").write_text(json.dumps(checks, indent=2) + "\n", encoding="utf-8")
licenses = ROOT / "LICENSES"
licenses.mkdir(exist_ok=True)
(licenses / "Apache-2.0.txt").write_bytes((ROOT / "LICENSE").read_bytes())
for name in ("CC-BY-4.0", "CDLA-Permissive-2.0"):
    with urllib.request.urlopen("https://raw.githubusercontent.com/spdx/license-list-data/main/text/" + name + ".txt", timeout=30) as response:
        (licenses / (name + ".txt")).write_bytes(response.read())
print("Public reference downloads complete; other-track template matches:", all(x.get("official_match_ignoring_line_endings", True) for x in checks))
