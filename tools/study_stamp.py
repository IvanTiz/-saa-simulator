#!/usr/bin/env python3
"""Stamp the study explanations in public/study/ with the fingerprint of their question (spec 027, research R9).

Each explanation stores `h`, a short hash of question text, options and answers (the same one as the
mini-lessons). When a question changes, validate.py reports its explanation as "da rileggere":
re-read it, fix it, then stamp it again.

Usage:
  python3 tools/study_stamp.py              list the explanations whose question changed (exit 1 if any)
  python3 tools/study_stamp.py q-0001 ...   write the current fingerprint (and today's date in `updated`)
"""
import json
import sys
from datetime import date
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from learn_check import fingerprint  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
STUDY = ROOT / "public" / "study"


def main(ids):
    bank = {q["id"]: q for q in json.loads((ROOT / "public" / "bank.json").read_text(encoding="utf-8"))}
    files = {p.stem: p for p in STUDY.glob("q-*.json")} if STUDY.exists() else {}
    if not ids:
        stale = [qid for qid, p in sorted(files.items())
                 if qid in bank and json.loads(p.read_text(encoding="utf-8")).get("h") != fingerprint(bank[qid])]
        for qid in stale:
            print(f"da rileggere: {qid}")
        print(f"{len(files)} study explanation(s) · {len(stale)} to re-read")
        return 1 if stale else 0
    unknown = [qid for qid in ids if qid not in files or qid not in bank]
    if unknown:
        print(f"ERROR unknown study explanation or question: {', '.join(unknown)}")
        return 1
    today = date.today().isoformat()
    for qid in ids:
        x = json.loads(files[qid].read_text(encoding="utf-8"))
        x["h"] = fingerprint(bank[qid])
        x["updated"] = today
        files[qid].write_text(json.dumps(x, ensure_ascii=False, indent=1) + "\n", encoding="utf-8", newline="\n")
    print(f"stamped {len(ids)} study explanation(s)")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
