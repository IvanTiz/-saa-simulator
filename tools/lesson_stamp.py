#!/usr/bin/env python3
"""Stamp the mini-lessons of public/learn.json with the fingerprint of their question (spec 023).

A mini-lesson stores `h`, a short hash of question text, options and answers. When a question changes,
validate.py reports its mini-lesson as "da rileggere": re-read it, fix it, then stamp it again.

Usage:
  python3 tools/lesson_stamp.py              list the mini-lessons whose question changed (exit 1 if any)
  python3 tools/lesson_stamp.py q-0001 ...   write the current fingerprint (and today's date in `updated`)
"""
import json
import sys
from datetime import date
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from learn_check import fingerprint  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
LEARN = ROOT / "public" / "learn.json"


def main(ids):
    bank = {q["id"]: q for q in json.loads((ROOT / "public" / "bank.json").read_text(encoding="utf-8"))}
    learn = json.loads(LEARN.read_text(encoding="utf-8"))
    ql = learn.get("questions", {})
    if not ids:
        stale = [qid for qid, m in ql.items() if qid in bank and m.get("h") != fingerprint(bank[qid])]
        for qid in stale:
            print(f"da rileggere: {qid}")
        print(f"{len(ql)} mini-lessons · {len(stale)} to re-read")
        return 1 if stale else 0
    unknown = [qid for qid in ids if qid not in ql or qid not in bank]
    if unknown:
        print(f"ERROR unknown mini-lesson or question: {', '.join(unknown)}")
        return 1
    today = date.today().isoformat()
    for qid in ids:
        ql[qid]["h"] = fingerprint(bank[qid])
        ql[qid]["updated"] = today
    LEARN.write_text(json.dumps(learn, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(f"stamped {len(ids)} mini-lesson(s)")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
