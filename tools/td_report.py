#!/usr/bin/env python3
"""Aggregate profile of local practice sets vs the bank (spec 024). Prints only numbers and names.

Usage: python3 tools/td_report.py "exam prep 11/exam prep 11"
  Reads the practice-set PDFs of the folder (and the Official Study Guide in the repository root, formats
  only), classifies them with tools/kinds.py like the bank and prints formats, domains, kinds,
  qualifiers, lengths and the services most cited in their correct answers that are rare in the bank.
  Without the folder: exit 0.
"""
import collections
import json
import re
import statistics
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import kinds  # noqa: E402
from learn_check import GLOSSARY_CANDIDATES  # noqa: E402
from pdftext import pdf_texts  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent


def practice_questions(text):
    out = []
    for b in re.split(r"^\s*\d+\.\s*QUESTION\s*$", text, flags=re.M)[1:]:
        stem = re.sub(r"Category:.*", "", re.split(r"\n\s*(Correct|Incorrect)\s*\n", b)[0])
        m = re.search(r"^(.*?(\?|\(Select [A-Z]+\.?\)))", stem, re.S)
        right = re.search(r"correct answers? (?:is|are):?(.{0,600})", b, re.S | re.I)
        dom = re.search(r"Design (Secure|Resilient|High-Performing|Cost-Optimized)", b)
        sel = re.search(r"\(Select (TWO|THREE)", b)
        out.append({"question": " ".join((m.group(1) if m else stem).split()), "words": len(stem.split()),
                    "right": " ".join(right.group(1).split()) if right else "", "dom": dom.group(1) if dom else "",
                    "sel": sel.group(1) if sel else "ONE"})
    return out


def pct(c, n):
    return " · ".join(f"{k} {100 * v / n:.1f}%" for k, v in c.most_common())


def main(args):
    if not args or not Path(args[0]).is_dir():
        print("set non disponibili")
        return 0
    texts = pdf_texts([args[0]])
    td = [q for name, t in texts.items() for q in practice_questions(t)]
    if not td:
        print("nessuna domanda riconosciuta")
        return 0
    n = len(td)
    print(f"practice sets: {len(texts)} PDF · {n} questions")
    print("formats:", pct(collections.Counter(q["sel"] for q in td), n))
    print("domains:", pct(collections.Counter(q["dom"] or "n/a" for q in td), n))
    print("kinds:", pct(collections.Counter(kinds.propose_kind(q, kinds.propose_qual(q)) for q in td), n))
    print("quals:", pct(collections.Counter(kinds.propose_qual(q) for q in td), n))
    print("words (text + options) median:", statistics.median(q["words"] for q in td))
    guide = sorted(ROOT.glob("AWS Certified Solutions Architect Official Study Guide*.pdf"))
    if guide:
        g = next(iter(pdf_texts([str(guide[0])]).values()), "")
        c = collections.Counter(m.lower() for m in re.findall(r"\(Choose (\d|two|three|four) answers?\)", g, re.I))
        print("study guide multi-response markers:", dict(c))
    bank = json.loads((ROOT / "public" / "bank.json").read_text(encoding="utf-8"))

    def has(t, x):
        return re.search(r"(?<![A-Za-z0-9])" + re.escape(x) + r"(?![A-Za-z0-9])", t, re.I)
    rows = []
    for name in GLOSSARY_CANDIDATES:
        short = re.sub(r"^(Amazon|AWS) ", "", name)
        a = sum(bool(has(q["right"], short)) for q in td if q["right"])
        b = sum(bool(has(" ".join(q["options"][i] for i in q["answers"]), short)) for q in bank)
        ta = sum(1 for q in td if q["right"]) or 1
        if a >= 3 and 100 * b / len(bank) < 100 * a / ta / 2:
            rows.append((name, a, b))
    print("service gaps (name · TD answers · bank answers):")
    for r in sorted(rows, key=lambda r: -r[1])[:30]:
        print(f"  {r[0]} · {r[1]} · {r[2]}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
