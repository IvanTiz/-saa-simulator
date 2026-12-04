#!/usr/bin/env python3
"""Validate public/bank.json and public/topics.json.

Usage: python3 tools/validate.py
Exit code 0 = OK, 1 = errors found.

bank.json is a list of questions; each question is an array:
  [domain, topic, question, options, answers, explanation]
  domain       int 1-4 (1 Secure, 2 Resilient, 3 High-Performing, 4 Cost-Optimized)
  topic        key of topics.json
  question     str (English, exam style)
  options      list[str], 4 for single answer, 5 for "Choose two"
  answers      list[int], indexes into options (1 item, or 2 for "Choose two")
  explanation  str (English: why the right answer is right AND why the others are wrong)
"""
import json
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
bank = json.loads((ROOT / "public" / "bank.json").read_text(encoding="utf-8"))
topics = json.loads((ROOT / "public" / "topics.json").read_text(encoding="utf-8"))

# Services that are retired or closed to new customers: they must never be the correct answer.
RETIRED = ["OpsWorks", "QLDB", "Spot block", "Data Pipeline", "Snowball", "Snow Family", "App Runner", "CodeCommit", "Cloud9"]

errors, warnings = [], []
seen = {}
for i, q in enumerate(bank):
    where = f"#{i}"
    if not (isinstance(q, list) and len(q) == 6):
        errors.append(f"{where}: must be an array of 6 elements")
        continue
    d, t, text, opts, ans, exp = q
    if d not in (1, 2, 3, 4):
        errors.append(f"{where}: domain {d!r} not in 1-4")
    if t not in topics:
        errors.append(f"{where}: unknown topic {t!r}")
    if not isinstance(text, str) or len(text) < 30:
        errors.append(f"{where}: question text missing or too short")
    if text in seen:
        errors.append(f"{where}: duplicate of #{seen[text]}")
    seen[text] = i
    if not isinstance(opts, list) or len(set(opts)) != len(opts):
        errors.append(f"{where}: options missing or duplicated")
        continue
    if not ans or any((not isinstance(a, int)) or a < 0 or a >= len(opts) for a in ans):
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

for k, v in topics.items():
    for field in ("n", "m", "p", "l"):
        if field not in v:
            errors.append(f"topic {k}: missing field {field!r}")

used = Counter(q[1] for q in bank if isinstance(q, list) and len(q) == 6)
for k in topics:
    if used[k] < 3:
        warnings.append(f"topic {k}: only {used[k]} questions")

print(f"{len(bank)} questions · by domain {dict(sorted(Counter(q[0] for q in bank).items()))}")
for w in warnings:
    print("WARN ", w)
for e in errors:
    print("ERROR", e)
print("OK" if not errors else f"{len(errors)} error(s)")
sys.exit(1 if errors else 0)
