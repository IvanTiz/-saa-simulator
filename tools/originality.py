#!/usr/bin/env python3
"""Originality check of new questions against local third-party study material (spec 024).

Usage: python3 tools/originality.py "exam prep 11/exam prep 11" [q-0627 ...]
  Compares each question (text + options) with the PDFs in the folder and with the Official Study Guide
  in the repository root (if present): fails when more than 2 sequences of 10 words are shared or when the trigram
  Jaccard similarity with a single third-party question is >= 0.25. Prints only ids and scores, never
  third-party text. Default ids: every question from q-0627 on. Without the folder: exit 0.
"""
import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from pdftext import pdf_texts  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
GUIDE = sorted(ROOT.glob("AWS Certified Solutions Architect Official Study Guide*.pdf"))
SHARED_WORDS, SHARED_MAX, JACCARD_MAX = 10, 2, 0.25  # technical phrases may match: up to 2 shared 10-word sequences


def words(t):
    return re.findall(r"[a-z0-9]+", t.lower())


def chunks(text):
    """Split third-party text into question-sized chunks (practice-set numbering or blank-line blocks)."""
    parts = re.split(r"\n\s*\d+\.\s*QUESTION\s*\n|\n\s*\n\s*\n", text)
    return [p for p in parts if len(p.split()) >= 25]


def main(args):
    if not args or not Path(args[0]).is_dir():
        print("set non disponibili: controllo saltato")
        return 0
    texts = pdf_texts([args[0]] + [str(g) for g in GUIDE])
    if not texts:
        print("set non disponibili: controllo saltato")
        return 0
    bank = {q["id"]: q for q in json.loads((ROOT / "public" / "bank.json").read_text(encoding="utf-8"))}
    ids = args[1:] or [i for i in bank if int(i[2:]) >= 627]
    # Sequences found in 3+ different third-party questions are stock phrasing (e.g. "EC2 instances in an
    # Auto Scaling group behind an Application Load Balancer"), not copied content: they are ignored.
    seen, tri = {}, []
    for t in texts.values():
        for c in chunks(t):
            cw = words(c)
            tri.append({" ".join(cw[i:i + 3]) for i in range(len(cw) - 2)})
            for g in {" ".join(cw[i:i + SHARED_WORDS]) for i in range(len(cw) - SHARED_WORDS + 1)}:
                seen[g] = seen.get(g, 0) + 1
    # Also ignore sequences used in 3+ questions of our own bank: they are the bank's house phrasing.
    ours = {}
    for q in bank.values():
        bw = words(q["question"] + " " + " ".join(q["options"]))
        for g in {" ".join(bw[i:i + SHARED_WORDS]) for i in range(len(bw) - SHARED_WORDS + 1)}:
            ours[g] = ours.get(g, 0) + 1
    shingles = {g for g, n in seen.items() if n < 3 and ours.get(g, 0) < 3}
    bad = 0
    for qid in ids:
        q = bank.get(qid)
        if not q:
            print(f"ERROR {qid}: unknown id")
            bad += 1
            continue
        w = words(q["question"] + " " + " ".join(q["options"]))
        shared = sum(" ".join(w[i:i + SHARED_WORDS]) in shingles for i in range(len(w) - SHARED_WORDS + 1))
        mine = {" ".join(w[i:i + 3]) for i in range(len(w) - 2)}
        jac = max((len(mine & c) / len(mine | c) for c in tri if c), default=0)
        ok = shared <= SHARED_MAX and jac < JACCARD_MAX
        bad += not ok
        print(f"{'OK  ' if ok else 'FAIL'} {qid} · max Jaccard {jac:.2f} · shared {SHARED_WORDS}-word sequences {shared}")
    print(f"{len(ids)} question(s) checked against {len(texts)} PDF(s) · {bad} failing")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
