#!/usr/bin/env python3
"""Reasoning type and qualifier of the questions (docs/specs/024-question-types-gaps.md).

Usage:
  python3 tools/classify.py              print the distribution by kind, qual and format
  python3 tools/classify.py --propose    fill missing kind/qual with the rules of tools/kinds.py
                                         (never touches updated, ids, answers or text) and list
                                         the uncertain questions to review by hand
  python3 tools/classify.py --uncertain  list questions with more than one structural signal
"""
import json
import sys
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import kinds  # noqa: E402

BANK = Path(__file__).resolve().parent.parent / "public" / "bank.json"


def main(args):
    bank = json.loads(BANK.read_text(encoding="utf-8"))
    if "--propose" in args:
        n = 0
        for q in bank:
            if "qual" not in q:
                q["qual"] = kinds.propose_qual(q)
                n += 1
            if "kind" not in q:
                q["kind"] = kinds.propose_kind(q, q["qual"])
        BANK.write_text(json.dumps(bank, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
        print(f"proposed kind/qual for {n} question(s)")
    if "--propose" in args or "--uncertain" in args:
        for q in bank:
            if kinds.uncertain(q):
                sig = ",".join(k for k, v in kinds.kind_signals(q).items() if v)
                print(f"uncertain {q['id']} [{q['topic']}] {q.get('kind', '?')} ({sig})")
    n = len(bank)
    for field, values in (("kind", kinds.KINDS), ("qual", kinds.QUALS)):
        c = Counter(q.get(field, "missing") for q in bank)
        print(f"{field}: " + " · ".join(f"{v} {100 * c[v] / n:.1f}%" for v in values) + (f" · missing {c['missing']}" if c["missing"] else ""))
    f = Counter(len(q["answers"]) for q in bank)
    print(f"format: single {f[1]} · choose two {f[2]} · choose three {f[3]} · multi {100 * (f[2] + f[3]) / n:.1f}%")
    print(f"uncertain: {sum(kinds.uncertain(q) for q in bank)}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
