#!/usr/bin/env python3
"""Propose exam patterns (`pat`) for the questions of public/bank.json (spec 027, research R5).

The score of a pattern for a question adds up three overlaps:
  - services of the pattern (`svc`) and glossary keys of the question's mini-lesson (`gl`), 3 points each;
  - comparisons of the pattern (`cmp`) and comparisons of the mini-lesson (`cmp`), 2 points each;
  - words of the pattern's requirement (`req`) found in the question text, 1 point each.
Proposals are only a starting point: every `pat` is reviewed by hand before it goes into bank.json.

Usage:
  python3 tools/patterns.py --propose            top 2 candidates for each question without `pat`
  python3 tools/patterns.py --propose --all      same, also for questions that already have `pat`
  python3 tools/patterns.py --propose --topic s3 only the questions of one topic
  python3 tools/patterns.py                      coverage per topic
"""
import argparse
import json
import re
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
THRESHOLD = 4  # below this score a candidate is not worth reviewing

STOP = set("""a an the and or of to in on for with from by at as is are be it its this that these those than then
into over under only one two more most less least all any each every their them they your you our we can
without within between after before while when where which what who how not no do does using use used""".split())


def words(s):
    return {w for w in re.findall(r"[a-z0-9]+", s.lower()) if len(w) > 2 and w not in STOP}


def score(q, lesson, p):
    s = 3 * len(set(p["svc"]) & set(lesson.get("gl", [])))
    s += 2 * len(set(p.get("cmp", [])) & set(lesson.get("cmp", [])))
    s += len(words(p["req"]) & words(q["question"]))
    return s


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--propose", action="store_true")
    ap.add_argument("--all", action="store_true")
    ap.add_argument("--topic")
    a = ap.parse_args()
    bank = json.loads((ROOT / "public" / "bank.json").read_text(encoding="utf-8"))
    learn = json.loads((ROOT / "public" / "learn.json").read_text(encoding="utf-8"))
    pats, lessons = learn.get("patterns", {}), learn.get("questions", {})
    if not a.propose:
        tot, withp = Counter(q["topic"] for q in bank), Counter(q["topic"] for q in bank if q.get("pat"))
        for t in sorted(tot):
            print(f"{t:8} {withp[t]:3}/{tot[t]:3}")
        n = sum(withp.values())
        print(f"pattern: {n}/{len(bank)} questions ({n / len(bank):.0%})")
        return
    none = []
    for q in bank:
        if (q.get("pat") and not a.all) or (a.topic and q["topic"] != a.topic):
            continue
        ranked = sorted(((score(q, lessons.get(q["id"], {}), p), k) for k, p in pats.items()), reverse=True)[:2]
        good = [(s, k) for s, k in ranked if s >= THRESHOLD]
        if good:
            print(f"{q['id']} {q['topic']:7} " + "  ".join(f"{k}({s}) {pats[k]['req'][:50]}" for s, k in good))
        else:
            none.append(q["id"])
    print(f"\nwithout candidates >= {THRESHOLD}: {len(none)}")
    print(" ".join(none))


if __name__ == "__main__":
    main()
