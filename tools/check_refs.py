#!/usr/bin/env python3
"""Check that every `refs` URL in public/bank.json, public/learn.json, public/study/*.json and tests/lab_cases.json (labs) points to a real page.

Usage: python3 tools/check_refs.py
Exit code 0 = OK, 1 = broken URLs found. Needs network access (uses curl).

docs.aws.amazon.com answers HTTP 200 even for pages that do not exist: it serves
a small JavaScript stub that redirects to the guide's home page. A plain status
check is therefore not enough, so the stub (marker "myDefaultPage") counts as broken.
"""
import json
import subprocess
import sys
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
bank = json.loads((ROOT / "public" / "bank.json").read_text(encoding="utf-8"))

used_by = defaultdict(list)
for q in bank:
    for url in q.get("refs", []):
        used_by[url].append(q["id"])
# Interactive labs (spec 025): every source of public/labs.js appears in a case of tests/lab_cases.json.
LABCASES = ROOT / "tests" / "lab_cases.json"
if LABCASES.exists():
    for c in json.loads(LABCASES.read_text(encoding="utf-8")):
        used_by[c["ref"]].append(f"lab {c['lab']}")
# learn.json (spec 023, optional): refs of comparisons, topic lessons and glossary entries.
LEARN = ROOT / "public" / "learn.json"
if LEARN.exists():
    learn = json.loads(LEARN.read_text(encoding="utf-8"))
    for section in ("compare", "topics", "glossary", "patterns"):
        for key, item in learn.get(section, {}).items():
            for url in item.get("refs", []) if isinstance(item, dict) else []:
                used_by[url].append(f"{section}:{key}")
# Study explanations (spec 027): refs are [url, topic] pairs in public/study/q-NNNN.json.
STUDY = ROOT / "public" / "study"
for f in sorted(STUDY.glob("q-*.json")) if STUDY.exists() else []:
    for r in json.loads(f.read_text(encoding="utf-8")).get("refs", []):
        if isinstance(r, list) and r and isinstance(r[0], str):
            used_by[r[0]].append(f"study:{f.stem}")

bad = []
for url in sorted(used_by):
    out = subprocess.run(
        ["curl", "-s", "-L", "--max-time", "30", "-w", "\n%{http_code}", url],
        capture_output=True, text=True, encoding="utf-8", errors="replace",
    ).stdout
    body, _, code = out.rpartition("\n")
    if code == "200" and "myDefaultPage" in body:
        code = "200 (redirect stub: page does not exist)"
    if code != "200":
        bad.append((url, code))

print(f"{len(used_by)} distinct URL(s) in refs")
for url, code in bad:
    print(f"ERROR {code} {url} (used by {', '.join(used_by[url])})")
print("OK" if not bad else f"{len(bad)} broken URL(s)")
sys.exit(1 if bad else 0)
