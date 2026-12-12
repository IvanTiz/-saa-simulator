#!/usr/bin/env python3
"""Compare public/bank.json with its version at a git ref (default: main).

Usage: python3 tools/compare_bank.py [git-ref]
Exit code 0 = OK, 1 = errors found.

Used when rewriting existing questions (docs/specs/002-option-balance.md): the
structure of every question must stay the same, so these are errors:
  - an id removed, or a new id that is not above the maximum id at <git-ref>
  - domain, topic or answers changed
  - number of options changed
Modified questions without refs, or with changed text/options/explanation but an
unchanged `updated`, are warnings (adding refs alone does not need a new `updated`).
"""
import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
TODAY = __import__("datetime").date.today().isoformat()  # a question first written today can change again today
ref = sys.argv[1] if len(sys.argv) > 1 else "main"

old_text = subprocess.run(
    ["git", "show", f"{ref}:public/bank.json"], cwd=ROOT, capture_output=True, text=True, encoding="utf-8", check=True
).stdout
old = {q["id"]: q for q in json.loads(old_text)}
new = {q["id"]: q for q in json.loads((ROOT / "public" / "bank.json").read_text(encoding="utf-8"))}

# Deliberate deletions are listed in validate.py DELETED_IDS (spec 027); any other removal is an error.
import re  # noqa: E402
_v = (ROOT / "tools" / "validate.py").read_text(encoding="utf-8")
_m = re.search(r"^DELETED_IDS = \{([^}]*)\}", _v, re.M)
DELETED = set(re.findall(r'"(q-\d{4})"', _m.group(1))) if _m else set()

errors, warnings, changed = [], [], []
for qid in sorted(old.keys() - new.keys()):
    if qid in DELETED:
        print(f"{qid}: deleted on purpose (validate.py DELETED_IDS)")
    else:
        errors.append(f"{qid}: removed")
# New questions are fine if they take ids above the old maximum (ids are never reused).
old_max = max((int(q[2:]) for q in old), default=0)
added = sorted(new.keys() - old.keys())
for qid in added:
    if int(qid[2:]) <= old_max:
        errors.append(f"{qid}: added with an id not above {ref}'s maximum (ids must never be reused)")

CONTENT = ("question", "options", "explanation")  # a change here needs a new `updated`
for qid in sorted(old.keys() & new.keys()):
    a, b = old[qid], new[qid]
    for field in ("domain", "topic", "answers"):
        if a.get(field) != b.get(field):
            errors.append(f"{qid}: {field} changed {a.get(field)!r} -> {b.get(field)!r}")
    if len(a.get("options", [])) != len(b.get("options", [])):
        errors.append(f"{qid}: number of options changed")
    content_changed = any(a.get(f) != b.get(f) for f in CONTENT)
    if content_changed or a.get("refs") != b.get("refs"):
        changed.append(qid)
        if not b.get("refs"):
            warnings.append(f"{qid}: modified without refs")
    if content_changed and a.get("updated") == b.get("updated") and b.get("updated") != TODAY:
        warnings.append(f"{qid}: modified but 'updated' not changed")

print(f"compared with {ref}: {len(changed)} question(s) modified, {len(added)} added")
for w in warnings:
    print("WARN ", w)
for e in errors:
    print("ERROR", e)
print("OK" if not errors else f"{len(errors)} error(s)")
sys.exit(1 if errors else 0)
