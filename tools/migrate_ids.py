#!/usr/bin/env python3
"""One-shot migration of public/bank.json from positional arrays to objects with stable ids.

Usage: python3 tools/migrate_ids.py
See docs/specs/001-stable-ids.md.

Old format: [domain, topic, question, options, answers, explanation]
New format: {"id": "q-0001", "domain", "topic", "question", "options", "answers",
             "explanation", "updated"}

The question at position i (0-based) gets id q-{i+1:04d}. The app relies on this rule to
migrate localStorage.saa_wrong from indexes to ids, so the order must not change here.
Running the script again on an already migrated bank changes nothing.
"""
import json
import sys
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
BANK = ROOT / "public" / "bank.json"
FIELDS = ("domain", "topic", "question", "options", "answers", "explanation")


def question_id(index: int) -> str:
    return f"q-{index + 1:04d}"


def convert(row: list, index: int, today: str) -> dict:
    if not (isinstance(row, list) and len(row) == len(FIELDS)):
        raise ValueError(f"#{index}: expected an array of {len(FIELDS)} elements")
    return {"id": question_id(index), **dict(zip(FIELDS, row)), "updated": today}


def main() -> int:
    bank = json.loads(BANK.read_text(encoding="utf-8"))
    if all(isinstance(q, dict) and "id" in q for q in bank):
        print(f"Already migrated ({len(bank)} questions): nothing to do.")
        return 0
    if any(isinstance(q, dict) for q in bank):
        print("ERROR mixed formats in bank.json: fix by hand before migrating.")
        return 1

    today = date.today().isoformat()
    migrated = [convert(row, i, today) for i, row in enumerate(bank)]
    text = json.dumps(migrated, ensure_ascii=False, indent=1) + "\n"

    # Safety check before writing: same order, same content.
    for i, (old, new) in enumerate(zip(bank, json.loads(text))):
        if [new[f] for f in FIELDS] != old:
            print(f"ERROR #{i}: content changed during conversion, file not written.")
            return 1

    BANK.write_text(text, encoding="utf-8", newline="\n")
    print(f"Migrated {len(migrated)} questions: {migrated[0]['id']} ... {migrated[-1]['id']}, updated={today}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
