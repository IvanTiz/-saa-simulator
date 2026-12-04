#!/usr/bin/env python3
"""Validate public/bank.json and public/topics.json.

Usage: python3 tools/validate.py
Exit code 0 = OK, 1 = errors found.

bank.json is a list of question objects (see docs/specs/001-stable-ids.md):
  id           str "q-NNNN", unique, never reused after a deletion
  domain       int 1-4 (1 Secure, 2 Resilient, 3 High-Performing, 4 Cost-Optimized)
  topic        key of topics.json
  question     str (English, exam style)
  options      list[str], 4 for single answer, 5 for "Choose two"
  answers      list[int], indexes into options (1 item, or 2 for "Choose two")
  explanation  str (English: why the right answer is right AND why the others are wrong)
  refs         optional list[str], https URLs on docs.aws.amazon.com or aws.amazon.com
  updated      str ISO date YYYY-MM-DD of the last substantive change
"""
import json
import re
import sys
from collections import Counter
from datetime import date
from pathlib import Path
from urllib.parse import urlparse

ROOT = Path(__file__).resolve().parent.parent
bank = json.loads((ROOT / "public" / "bank.json").read_text(encoding="utf-8"))
topics = json.loads((ROOT / "public" / "topics.json").read_text(encoding="utf-8"))

# Services that are retired or closed to new customers: they must never be the correct answer.
RETIRED = ["OpsWorks", "QLDB", "Spot block", "Data Pipeline", "Snowball", "Snow Family", "App Runner", "CodeCommit", "Cloud9"]

REQUIRED = ("id", "domain", "topic", "question", "options", "answers", "explanation", "updated")
OPTIONAL = ("refs",)
ID_RE = re.compile(r"^q-\d{4}$")
REF_HOSTS = ("docs.aws.amazon.com", "aws.amazon.com")


def valid_date(value) -> bool:
    try:
        return isinstance(value, str) and date.fromisoformat(value).isoformat() == value
    except ValueError:
        return False


def valid_ref(url) -> bool:
    if not isinstance(url, str):
        return False
    parts = urlparse(url)
    host = parts.hostname or ""
    return parts.scheme == "https" and any(host == h or host.endswith("." + h) for h in REF_HOSTS)


errors, warnings = [], []
seen_text, seen_id = {}, {}
valid = []
for i, q in enumerate(bank):
    where = f"#{i}"
    if isinstance(q, list):
        errors.append(f"{where}: positional array, old format (run tools/migrate_ids.py)")
        continue
    if not isinstance(q, dict):
        errors.append(f"{where}: must be an object")
        continue
    qid = q.get("id")
    if isinstance(qid, str):
        where = f"#{i} {qid}"
    missing = [f for f in REQUIRED if f not in q]
    if missing:
        errors.append(f"{where}: missing field(s) {', '.join(missing)}")
        continue
    unknown = [f for f in q if f not in REQUIRED + OPTIONAL]
    if unknown:
        errors.append(f"{where}: unknown field(s) {', '.join(unknown)}")

    if not (isinstance(qid, str) and ID_RE.match(qid)):
        errors.append(f"{where}: id {qid!r} must look like 'q-0001'")
    elif qid in seen_id:
        errors.append(f"{where}: duplicate id, already used by #{seen_id[qid]}")
    else:
        seen_id[qid] = i
    if not valid_date(q["updated"]):
        errors.append(f"{where}: updated {q['updated']!r} must be an ISO date YYYY-MM-DD")
    if "refs" in q:
        refs = q["refs"]
        if not isinstance(refs, list) or not refs:
            errors.append(f"{where}: refs must be a non-empty list of URLs")
        else:
            for url in refs:
                if not valid_ref(url):
                    errors.append(f"{where}: ref {url!r} is not an https URL on {' or '.join(REF_HOSTS)}")

    d, t, text, opts, ans, exp = (q[f] for f in ("domain", "topic", "question", "options", "answers", "explanation"))
    if d not in (1, 2, 3, 4):
        errors.append(f"{where}: domain {d!r} not in 1-4")
    if t not in topics:
        errors.append(f"{where}: unknown topic {t!r}")
    if not isinstance(text, str) or len(text) < 30:
        errors.append(f"{where}: question text missing or too short")
        continue
    if text in seen_text:
        errors.append(f"{where}: duplicate of #{seen_text[text]}")
    seen_text[text] = i
    if not isinstance(opts, list) or not opts or not all(isinstance(o, str) for o in opts) or len(set(opts)) != len(opts):
        errors.append(f"{where}: options missing or duplicated")
        continue
    if not isinstance(ans, list) or not ans or any((not isinstance(a, int)) or a < 0 or a >= len(opts) for a in ans):
        errors.append(f"{where}: answers out of range")
        continue
    if len(ans) == 1 and len(opts) != 4:
        warnings.append(f"{where}: single-answer question with {len(opts)} options (exam style is 4)")
    if len(ans) > 1:
        if len(opts) < 5:
            errors.append(f"{where}: multi-answer question needs 5 options")
        if "Choose" not in text:
            errors.append(f"{where}: multi-answer question must say '(Choose two.)'")
    if not isinstance(exp, str) or len(exp) < 60:
        errors.append(f"{where}: explanation missing or too short")
    for name in RETIRED:
        if any(name in opts[a] for a in ans):
            errors.append(f"{where}: correct answer uses retired service {name!r}")
    longest = max(range(len(opts)), key=lambda k: len(opts[k]))
    if len(ans) == 1 and longest == ans[0] and len(opts[longest]) > 1.6 * sorted(map(len, opts))[-2]:
        warnings.append(f"{where}: correct option is much longer than the others (gives the answer away)")
    valid.append(q)

for k, v in topics.items():
    for field in ("n", "m", "p", "l"):
        if field not in v:
            errors.append(f"topic {k}: missing field {field!r}")

used = Counter(q["topic"] for q in valid)
for k in topics:
    if used[k] < 3:
        warnings.append(f"topic {k}: only {used[k]} questions")

numbers = [int(qid[2:]) for qid in seen_id]
next_id = f"q-{max(numbers, default=0) + 1:04d}"
print(f"{len(bank)} questions · by domain {dict(sorted(Counter(q['domain'] for q in valid).items()))} · next id {next_id}")
for w in warnings:
    print("WARN ", w)
for e in errors:
    print("ERROR", e)
print("OK" if not errors else f"{len(errors)} error(s)")
sys.exit(1 if errors else 0)
